import json
import os
import socket
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "bundle" / ".agents" / "skills" / "autonomous-product-factory" / "scripts"


def run_script(name, *args, timeout=30):
    """Run a bundle script as a subprocess; return CompletedProcess."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def run_script_json(name, *args, timeout=30):
    r = run_script(name, *args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(f"{name} exited {r.returncode}: {r.stdout}{r.stderr}")
    return json.loads(r.stdout)


_used_ports = set()


def free_port():
    """Return a free port, avoiding ports already handed out in this process."""
    while True:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        if port not in _used_ports:
            _used_ports.add(port)
            return port


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
