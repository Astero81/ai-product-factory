#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = 1
PHASES = {
    "EXECUTION_MODE","ADAPTIVE_INTAKE","DISCOVER","DEFINE","DEVELOP","VISUAL_DIRECTION",
    "DELIVERY_PLANNING","DELIVER","RELEASE","OBSERVE","STOPPED","BLOCKED"
}
STATUSES = {"ACTIVE","GATE_PENDING","GATE_PASS","GATE_FAIL","PAUSED","NEEDS_EVIDENCE","COMPLETE"}

def die(msg):
    raise SystemExit("INVALID: " + msg)

def mismatch(msg):
    print("MISMATCH: " + msg)
    raise SystemExit(2)

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def sha256_hex(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()

def artifact_hashes(initiative_dir: Path) -> dict:
    out = {}
    for p in sorted(initiative_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(initiative_dir)
        if rel.parts and rel.parts[0] == "checkpoints":
            continue
        key = "/".join(rel.parts)
        out[key] = sha256_hex(p.read_bytes())
    return out

def load_envelope(path: Path) -> dict:
    try:
        env = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e:
        die(f"{path.name}: unreadable json ({e})")
    for f in ("schema_version","checkpoint_id","created_at","phase","status","artifact_hashes","payload_hash"):
        if f not in env:
            die(f"{path.name}: missing {f}")
    if env["schema_version"] != SCHEMA_VERSION:
        die(f"{path.name}: unsupported schema_version {env['schema_version']}")
    return env

def envelope_integrity(env: dict, filename: str) -> None:
    body = {k: v for k, v in env.items() if k != "payload_hash"}
    actual = sha256_hex(canonical(body))
    if actual != env["payload_hash"]:
        mismatch(f"{filename}: payload_hash does not match content")

def verify_against_disk(env: dict, initiative_dir: Path, filename: str) -> dict:
    envelope_integrity(env, filename)
    problems = {}
    recorded = env["artifact_hashes"]
    for key, expected in sorted(recorded.items()):
        p = initiative_dir / Path(*key.split("/"))
        if not p.is_file():
            problems[key] = "missing"
        else:
            actual = sha256_hex(p.read_bytes())
            if actual != expected:
                problems[key] = "modified"
    return problems

def seq_of(checkpoint_id: str) -> int:
    try:
        return int(checkpoint_id.rsplit("-", 1)[1])
    except Exception:
        return -1

def cmd_create(a):
    d = Path(a.initiative_dir)
    if not d.is_dir():
        die(f"initiative dir not found: {d}")
    if a.phase not in PHASES:
        die(f"unknown phase {a.phase}")
    if a.status not in STATUSES:
        die(f"unknown status {a.status}")
    ck_dir = d / "checkpoints"
    ck_dir.mkdir(exist_ok=True)
    seq = 1 + max((seq_of(p.stem) for p in ck_dir.glob("CKPT-*.json")), default=0)
    cid = f"CKPT-{seq:04d}"
    target = ck_dir / f"{cid}.json"
    if target.exists():
        die(f"checkpoint already exists: {target.name}")
    env = {
        "schema_version": SCHEMA_VERSION,
        "checkpoint_id": cid,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "initiative_dir": d.name,
        "phase": a.phase,
        "status": a.status,
        "artifact_hashes": artifact_hashes(d),
    }
    if a.gate:
        env["gate"] = a.gate
    if a.note:
        env["note"] = a.note
    env["payload_hash"] = sha256_hex(canonical({k: v for k, v in env.items()}))
    target.write_text(json.dumps(env, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "checkpoint_id": cid,
        "file": str(target),
        "phase": a.phase,
        "status": a.status,
        "artifacts": len(env["artifact_hashes"]),
    }, ensure_ascii=False))

def cmd_verify(a):
    p = Path(a.file)
    env = load_envelope(p)
    initiative_dir = p.parent.parent
    problems = verify_against_disk(env, initiative_dir, p.name)
    if problems:
        for k, v in problems.items():
            print(f"MISMATCH: {p.name}: artifact {k} {v}")
        raise SystemExit(2)
    print(f"VALID: {p.name}; phase={env['phase']}; status={env['status']}; artifacts={len(env['artifact_hashes'])}")

def cmd_latest(a):
    d = Path(a.initiative_dir)
    ck_dir = d / "checkpoints"
    files = sorted(ck_dir.glob("CKPT-*.json"), key=lambda p: seq_of(p.stem))
    if not files:
        die("no checkpoints found")
    newest = files[-1]
    env = load_envelope(newest)
    try:
        problems = verify_against_disk(env, d, newest.name)
        verified = not problems
    except SystemExit as e:
        if e.code == 2:
            verified = False
        else:
            raise
    print(json.dumps({
        "checkpoint_id": env["checkpoint_id"],
        "file": str(newest),
        "phase": env["phase"],
        "status": env["status"],
        "gate": env.get("gate"),
        "created_at": env["created_at"],
        "verified": verified,
    }, ensure_ascii=False))

def cmd_list(a):
    d = Path(a.initiative_dir)
    ck_dir = d / "checkpoints"
    files = sorted(ck_dir.glob("CKPT-*.json"), key=lambda p: seq_of(p.stem))
    if not files:
        die("no checkpoints found")
    for p in files:
        try:
            env = load_envelope(p)
            verify_against_disk(env, d, p.name)
            state = "VALID"
        except SystemExit:
            state = "BROKEN"
        print(f"{env.get('checkpoint_id', p.stem)}\t{env.get('phase', '?')}\t{env.get('status', '?')}\t{state}")

def cmd_resume_plan(a):
    p = Path(a.file)
    env = load_envelope(p)
    initiative_dir = p.parent.parent
    problems = verify_against_disk(env, initiative_dir, p.name)
    if problems:
        for k, v in problems.items():
            print(f"MISMATCH: {p.name}: artifact {k} {v}")
        raise SystemExit(2)
    plan = {
        "resume_from": env["checkpoint_id"],
        "resume_phase": env["phase"],
        "resume_status": env["status"],
        "gate_to_resolve": env.get("gate"),
        "revalidate_artifacts": sorted(env["artifact_hashes"].keys()),
        "policy": [
            "re-run deterministic validators for listed artifacts before continuing",
            "do not trust gate outcomes recorded here without re-checking evidence",
            "create a new checkpoint after the next material state change",
        ],
    }
    print(json.dumps(plan, ensure_ascii=False, indent=2))

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("create")
    c.add_argument("--initiative-dir", required=True)
    c.add_argument("--phase", required=True)
    c.add_argument("--status", required=True)
    c.add_argument("--gate")
    c.add_argument("--note")
    c.set_defaults(fn=cmd_create)

    v = sub.add_parser("verify")
    v.add_argument("file")
    v.set_defaults(fn=cmd_verify)

    l = sub.add_parser("latest")
    l.add_argument("initiative_dir")
    l.set_defaults(fn=cmd_latest)

    ls = sub.add_parser("list")
    ls.add_argument("initiative_dir")
    ls.set_defaults(fn=cmd_list)

    r = sub.add_parser("resume-plan")
    r.add_argument("file")
    r.set_defaults(fn=cmd_resume_plan)

    a = p.parse_args()
    a.fn(a)

if __name__ == "__main__":
    main()
