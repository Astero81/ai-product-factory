#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from datetime import datetime, timezone
from pathlib import Path

RESERVED = {"ts", "type"}

def die(msg):
    raise SystemExit("INVALID: " + msg)

def coerce(v: str):
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    if v.lower() in ("null", "none"):
        return None
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        pass
    return v

def validate_file(path: Path):
    count = 0
    types_seen = {}
    for lineno, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception as e:
            die(f"line {lineno}: bad json ({e})")
        if not isinstance(ev, dict):
            die(f"line {lineno}: event must be object")
        for f in ("ts", "type"):
            if f not in ev or not isinstance(ev[f], str) or not ev[f]:
                die(f"line {lineno}: missing/non-empty string field {f}")
        types_seen[ev["type"]] = types_seen.get(ev["type"], 0) + 1
        count += 1
    return count, types_seen

def cmd_append(a):
    if not a.type:
        die("--type must be non-empty")
    event = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "type": a.type}
    for kv in (a.field or []):
        if "=" not in kv:
            die(f"--field expects key=value, got {kv!r}")
        k, v = kv.split("=", 1)
        if k in RESERVED or k in event:
            die(f"field {k!r} is reserved")
        if not k:
            die("--field key must be non-empty")
        event[k] = coerce(v)
    if a.data:
        try:
            extra = json.loads(a.data)
        except Exception as e:
            die(f"--data bad json ({e})")
        if not isinstance(extra, dict):
            die("--data must be a JSON object")
        overlap = (RESERVED | set(event)) & set(extra)
        if overlap:
            die(f"--data keys collide with reserved/event fields: {sorted(overlap)}")
        event.update(extra)
    path = Path(a.file)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(json.dumps({"ok": True, "appended_to": str(path), "type": event["type"]}))

def cmd_validate(a):
    count, types_seen = validate_file(Path(a.file))
    breakdown = ", ".join(f"{k}={v}" for k, v in sorted(types_seen.items()))
    print(f"VALID LEDGER: {count} events; {breakdown}")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("append")
    c.add_argument("--file", required=True)
    c.add_argument("--type", required=True)
    c.add_argument("--field", action="append", metavar="KEY=VALUE")
    c.add_argument("--data", help="JSON object merged into the event")
    c.set_defaults(fn=cmd_append)

    v = sub.add_parser("validate")
    v.add_argument("file")
    v.set_defaults(fn=cmd_validate)

    a = p.parse_args()
    a.fn(a)

if __name__ == "__main__":
    main()
