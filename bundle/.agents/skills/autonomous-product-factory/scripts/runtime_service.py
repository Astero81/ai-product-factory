#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "2.6"

def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()

def default_registry() -> Path:
    return Path(".product-factory/runtime/services.json")

def load_registry(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schema_version": SCHEMA_VERSION, "services": []}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    data.setdefault("schema_version", SCHEMA_VERSION)
    data.setdefault("services", [])
    return data

def save_registry(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def find_service(reg: dict[str, Any], sid: str) -> dict[str, Any] | None:
    return next((s for s in reg["services"] if s.get("id") == sid), None)

def process_alive(pid: int | None) -> bool:
    if not pid:
        return False
    if os.name == "nt":
        r = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}", "/NH"],
            capture_output=True, text=True
        )
        return r.returncode == 0 and str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False

def tcp_open(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

def http_ready(url: str, timeout: float = 2.0) -> bool:
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "ProductFactoryRuntime/2.6"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return 200 <= r.status < 400
    except urllib.error.HTTPError as e:
        # 401/403 can still prove the application server is listening.
        return e.code in {401, 403}
    except Exception:
        return False

def service_healthy(s: dict[str, Any]) -> bool:
    if not process_alive(s.get("pid")):
        return False
    health = s.get("health_url")
    if health:
        return http_ready(health)
    url = s.get("url")
    if url:
        return http_ready(url)
    port = s.get("port")
    if port:
        return tcp_open(s.get("host", "127.0.0.1"), int(port))
    return True

def port_registered(reg: dict[str, Any], port: int, exclude_id: str | None = None) -> dict[str, Any] | None:
    active = {"STARTING", "READY", "IN_USE", "UNHEALTHY"}
    for s in reg["services"]:
        if s.get("id") != exclude_id and s.get("status") in active and s.get("port") == port:
            return s
    return None

def stop_pid_tree(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
        return
    try:
        os.killpg(pid, signal.SIGTERM)
        deadline = time.time() + 5
        while time.time() < deadline:
            if not process_alive(pid):
                return
            time.sleep(0.2)
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass

def command_from_json(raw: str) -> list[str]:
    cmd = json.loads(raw)
    if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) and x for x in cmd):
        raise SystemExit("--command-json must be a non-empty JSON string array")
    return cmd

def ensure_logs(registry: Path, sid: str) -> tuple[Path, Path]:
    logdir = registry.parent / "logs"
    logdir.mkdir(parents=True, exist_ok=True)
    return logdir / f"{sid}.out.log", logdir / f"{sid}.err.log"

def cmd_start(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    existing = find_service(reg, a.id)

    if existing and existing.get("status") in {"STARTING", "READY", "IN_USE", "UNHEALTHY"}:
        if service_healthy(existing):
            if a.consumer and a.consumer not in existing.setdefault("consumers", []):
                existing["consumers"].append(a.consumer)
            existing["status"] = "READY"
            existing["updated_at"] = now()
            save_registry(registry, reg)
            print(json.dumps({"result": "REUSED", "service": existing}, ensure_ascii=False, indent=2))
            return 0
        existing["status"] = "CRASHED" if not process_alive(existing.get("pid")) else "UNHEALTHY"
        existing["updated_at"] = now()
        save_registry(registry, reg)
        if process_alive(existing.get("pid")) and a.restart_unhealthy:
            stop_pid_tree(int(existing["pid"]))
        elif process_alive(existing.get("pid")):
            print(json.dumps({"result": "UNHEALTHY_EXISTING", "service": existing}, ensure_ascii=False, indent=2))
            return 3

    port = int(a.port) if a.port is not None else None
    if port is not None:
        owner = port_registered(reg, port, exclude_id=a.id)
        if owner:
            print(json.dumps({"result": "PORT_OWNED_BY_REGISTERED_SERVICE", "owner": owner}, ensure_ascii=False, indent=2))
            return 4
        if tcp_open(a.host, port):
            print(json.dumps({
                "result": "PORT_IN_USE_UNOWNED",
                "host": a.host,
                "port": port,
                "message": "Port is open but no active registry entry owns it. Do not kill or switch ports silently."
            }, ensure_ascii=False, indent=2))
            return 5

    cmd = command_from_json(a.command_json)
    cwd = Path(a.cwd).resolve()
    if not cwd.exists():
        raise SystemExit(f"cwd does not exist: {cwd}")

    outlog, errlog = ensure_logs(registry, a.id)
    outf = outlog.open("ab", buffering=0)
    errf = errlog.open("ab", buffering=0)

    kwargs: dict[str, Any] = {
        "cwd": str(cwd),
        "stdout": outf,
        "stderr": errf,
        "stdin": subprocess.DEVNULL,
    }
    if os.name == "nt":
        kwargs["creationflags"] = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "DETACHED_PROCESS", 0)
        )
    else:
        kwargs["start_new_session"] = True

    try:
        proc = subprocess.Popen(cmd, **kwargs)
    finally:
        outf.close()
        errf.close()

    record = {
        "id": a.id,
        "status": "STARTING",
        "pid": proc.pid,
        "host": a.host,
        "port": port,
        "url": a.url,
        "health_url": a.health_url,
        "cwd": str(cwd),
        "command": cmd,
        "owner_task": a.owner_task,
        "owner_role": a.owner_role,
        "shareable": a.shareable,
        "cleanup_required": a.cleanup_required,
        "consumers": [x for x in [a.consumer or a.owner_task] if x],
        "stdout_log": str(outlog),
        "stderr_log": str(errlog),
        "created_at": now(),
        "updated_at": now(),
    }
    if existing:
        reg["services"].remove(existing)
    reg["services"].append(record)
    save_registry(registry, reg)

    deadline = time.time() + a.startup_timeout
    ready = False
    while time.time() < deadline:
        if proc.poll() is not None:
            record["status"] = "FAILED_START"
            record["updated_at"] = now()
            save_registry(registry, reg)
            print(json.dumps({"result": "FAILED_START", "service": record}, ensure_ascii=False, indent=2))
            return 6

        if a.health_url:
            ready = http_ready(a.health_url)
        elif a.url:
            ready = http_ready(a.url)
        elif port is not None:
            ready = tcp_open(a.host, port)
        else:
            # Process-liveness-only readiness: give an immediately-crashing
            # child one interval to die before declaring READY. poll() reaps
            # the child, so a finished zombie is correctly seen as dead.
            time.sleep(a.poll_interval)
            ready = proc.poll() is None

        if ready:
            record["status"] = "READY"
            record["updated_at"] = now()
            save_registry(registry, reg)
            print(json.dumps({"result": "READY", "service": record}, ensure_ascii=False, indent=2))
            return 0
        time.sleep(a.poll_interval)

    record["status"] = "FAILED_START"
    record["updated_at"] = now()
    save_registry(registry, reg)
    stop_pid_tree(proc.pid)
    print(json.dumps({"result": "STARTUP_TIMEOUT", "service": record}, ensure_ascii=False, indent=2))
    return 7

def cmd_status(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    s = find_service(reg, a.id)
    if not s:
        print(json.dumps({"result": "NOT_REGISTERED", "id": a.id}, indent=2))
        return 2
    healthy = service_healthy(s)
    if s.get("status") in {"READY", "IN_USE"} and not healthy:
        s["status"] = "CRASHED" if not process_alive(s.get("pid")) else "UNHEALTHY"
        s["updated_at"] = now()
        save_registry(registry, reg)
    print(json.dumps({"healthy": healthy, "service": s}, ensure_ascii=False, indent=2))
    return 0 if healthy else 3

def cmd_list(a: argparse.Namespace) -> int:
    reg = load_registry(Path(a.registry))
    for s in reg["services"]:
        if s.get("status") in {"STARTING", "READY", "IN_USE", "UNHEALTHY"}:
            if not process_alive(s.get("pid")):
                s["status"] = "CRASHED"
            elif s.get("status") in {"READY", "IN_USE"} and not service_healthy(s):
                s["status"] = "UNHEALTHY"
    save_registry(Path(a.registry), reg)
    print(json.dumps(reg, ensure_ascii=False, indent=2))
    return 0

def cmd_add_consumer(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    s = find_service(reg, a.id)
    if not s:
        raise SystemExit(f"service not registered: {a.id}")
    if a.consumer not in s.setdefault("consumers", []):
        s["consumers"].append(a.consumer)
    if service_healthy(s):
        s["status"] = "IN_USE"
    s["updated_at"] = now()
    save_registry(registry, reg)
    print(json.dumps(s, ensure_ascii=False, indent=2))
    return 0

def cmd_remove_consumer(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    s = find_service(reg, a.id)
    if not s:
        raise SystemExit(f"service not registered: {a.id}")
    s["consumers"] = [x for x in s.get("consumers", []) if x != a.consumer]
    if not s["consumers"] and service_healthy(s):
        s["status"] = "READY"
    s["updated_at"] = now()
    save_registry(registry, reg)
    print(json.dumps(s, ensure_ascii=False, indent=2))
    return 0

def cmd_stop(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    s = find_service(reg, a.id)
    if not s:
        print(json.dumps({"result": "NOT_REGISTERED", "id": a.id}, indent=2))
        return 0
    if s.get("consumers") and not a.force:
        print(json.dumps({
            "result": "STILL_IN_USE",
            "consumers": s.get("consumers"),
            "message": "Refusing to stop a service with active consumers. Use --force only intentionally."
        }, ensure_ascii=False, indent=2))
        return 8
    pid = s.get("pid")
    s["status"] = "STOPPING"
    s["updated_at"] = now()
    save_registry(registry, reg)
    if pid and process_alive(pid):
        stop_pid_tree(int(pid))
    s["status"] = "STOPPED"
    s["updated_at"] = now()
    save_registry(registry, reg)
    print(json.dumps({"result": "STOPPED", "service": s}, ensure_ascii=False, indent=2))
    return 0

def cmd_cleanup(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    stopped = []
    skipped = []
    for s in reg["services"]:
        if s.get("status") not in {"STARTING", "READY", "IN_USE", "UNHEALTHY", "CRASHED", "ORPHANED"}:
            continue
        if not s.get("cleanup_required", True):
            skipped.append({"id": s.get("id"), "reason": "cleanup_required=false"})
            continue
        consumers = s.get("consumers", [])
        if consumers and not a.force:
            skipped.append({"id": s.get("id"), "reason": "active_consumers", "consumers": consumers})
            continue
        pid = s.get("pid")
        if pid and process_alive(pid):
            stop_pid_tree(int(pid))
        s["status"] = "STOPPED"
        s["updated_at"] = now()
        stopped.append(s.get("id"))
    save_registry(registry, reg)
    print(json.dumps({"stopped": stopped, "skipped": skipped}, ensure_ascii=False, indent=2))
    return 0

def cmd_adopt(a: argparse.Namespace) -> int:
    registry = Path(a.registry)
    reg = load_registry(registry)
    if find_service(reg, a.id):
        raise SystemExit(f"service id already exists: {a.id}")
    if not process_alive(a.pid):
        raise SystemExit(f"pid is not alive: {a.pid}")
    if a.port and not tcp_open(a.host, a.port):
        raise SystemExit(f"port {a.port} is not open on {a.host}")
    if a.health_url and not http_ready(a.health_url):
        raise SystemExit(f"health URL is not ready: {a.health_url}")
    record = {
        "id": a.id, "status": "READY", "pid": a.pid, "host": a.host,
        "port": a.port, "url": a.url, "health_url": a.health_url,
        "cwd": a.cwd, "command": None, "owner_task": a.owner_task,
        "owner_role": a.owner_role, "shareable": a.shareable,
        "cleanup_required": a.cleanup_required, "consumers": [],
        "stdout_log": None, "stderr_log": None, "adopted": True,
        "created_at": now(), "updated_at": now()
    }
    reg["services"].append(record)
    save_registry(registry, reg)
    print(json.dumps({"result": "ADOPTED", "service": record}, ensure_ascii=False, indent=2))
    return 0

def main() -> int:
    ap = argparse.ArgumentParser(description="Product Factory runtime service manager")
    ap.add_argument("--registry", default=str(default_registry()))
    sp = ap.add_subparsers(dest="cmd", required=True)

    start = sp.add_parser("start")
    start.add_argument("--id", required=True)
    start.add_argument("--cwd", required=True)
    start.add_argument("--command-json", required=True)
    start.add_argument("--owner-task")
    start.add_argument("--owner-role")
    start.add_argument("--consumer")
    start.add_argument("--host", default="127.0.0.1")
    start.add_argument("--port", type=int)
    start.add_argument("--url")
    start.add_argument("--health-url")
    start.add_argument("--startup-timeout", type=float, default=60.0)
    start.add_argument("--poll-interval", type=float, default=1.0)
    start.add_argument("--shareable", action=argparse.BooleanOptionalAction, default=True)
    start.add_argument("--cleanup-required", action=argparse.BooleanOptionalAction, default=True)
    start.add_argument("--restart-unhealthy", action="store_true")
    start.set_defaults(func=cmd_start)

    status = sp.add_parser("status")
    status.add_argument("--id", required=True)
    status.set_defaults(func=cmd_status)

    ls = sp.add_parser("list")
    ls.set_defaults(func=cmd_list)

    addc = sp.add_parser("add-consumer")
    addc.add_argument("--id", required=True)
    addc.add_argument("--consumer", required=True)
    addc.set_defaults(func=cmd_add_consumer)

    remc = sp.add_parser("remove-consumer")
    remc.add_argument("--id", required=True)
    remc.add_argument("--consumer", required=True)
    remc.set_defaults(func=cmd_remove_consumer)

    stop = sp.add_parser("stop")
    stop.add_argument("--id", required=True)
    stop.add_argument("--force", action="store_true")
    stop.set_defaults(func=cmd_stop)

    cleanup = sp.add_parser("cleanup")
    cleanup.add_argument("--force", action="store_true")
    cleanup.set_defaults(func=cmd_cleanup)

    adopt = sp.add_parser("adopt")
    adopt.add_argument("--id", required=True)
    adopt.add_argument("--pid", type=int, required=True)
    adopt.add_argument("--cwd")
    adopt.add_argument("--owner-task")
    adopt.add_argument("--owner-role")
    adopt.add_argument("--host", default="127.0.0.1")
    adopt.add_argument("--port", type=int)
    adopt.add_argument("--url")
    adopt.add_argument("--health-url")
    adopt.add_argument("--shareable", action=argparse.BooleanOptionalAction, default=True)
    adopt.add_argument("--cleanup-required", action=argparse.BooleanOptionalAction, default=False)
    adopt.set_defaults(func=cmd_adopt)

    a = ap.parse_args()
    return a.func(a)

if __name__ == "__main__":
    raise SystemExit(main())
