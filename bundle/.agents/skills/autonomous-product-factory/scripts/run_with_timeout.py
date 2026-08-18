#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from pathlib import Path

def kill_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

p = argparse.ArgumentParser(description="Run one-shot command with hard timeout.")
p.add_argument("--timeout", type=float, required=True)
p.add_argument("--cwd", default=".")
p.add_argument("--command-json", required=True)
a = p.parse_args()

cmd = json.loads(a.command_json)
if not isinstance(cmd, list) or not cmd:
    raise SystemExit("--command-json must be non-empty JSON array")

kwargs = {"cwd": str(Path(a.cwd).resolve())}
if os.name != "nt":
    kwargs["start_new_session"] = True
else:
    kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)

proc = subprocess.Popen(cmd, **kwargs)
try:
    rc = proc.wait(timeout=a.timeout)
except subprocess.TimeoutExpired:
    kill_tree(proc)
    print(json.dumps({"result": "TIMEOUT", "pid": proc.pid, "timeout_seconds": a.timeout, "command": cmd}, indent=2))
    raise SystemExit(124)

print(json.dumps({"result": "EXITED", "returncode": rc, "pid": proc.pid, "command": cmd}, indent=2))
raise SystemExit(rc)
