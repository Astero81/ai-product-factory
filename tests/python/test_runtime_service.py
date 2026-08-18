import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from helpers import REPO_ROOT, SCRIPTS, free_port, run_script, write_json


class TestRunWithTimeout(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="apf-tmo-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def invoke(self, command, timeout=5, cwd=None):
        return run_script(
            "run_with_timeout.py",
            "--timeout", str(timeout),
            "--cwd", str(cwd or self.tmp),
            "--command-json", json.dumps(command),
        )

    def test_exited_zero(self):
        r = self.invoke([sys.executable, "-c", "pass"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('"result": "EXITED"', r.stdout)
        self.assertIn('"returncode": 0', r.stdout)

    def test_exited_nonzero(self):
        r = self.invoke([sys.executable, "-c", "raise SystemExit(5)"])
        self.assertEqual(r.returncode, 5)
        self.assertIn('"returncode": 5', r.stdout)

    def test_timeout_kills_and_returns_124(self):
        r = self.invoke([sys.executable, "-c", "import time; time.sleep(30)"], timeout=1)
        self.assertEqual(r.returncode, 124)
        self.assertIn('"result": "TIMEOUT"', r.stdout)

    def test_invalid_command_json(self):
        r = run_script("run_with_timeout.py", "--timeout", "5", "--cwd", str(self.tmp),
                       "--command-json", '"not-an-array"')
        self.assertNotEqual(r.returncode, 0)


class TestRuntimeService(unittest.TestCase):
    """End-to-end tests against the real process manager."""

    SERVICE = str(REPO_ROOT / "bundle" / ".agents" / "skills"
                  / "autonomous-product-factory" / "scripts" / "runtime_service.py")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="apf-rt-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.registry = self.tmp / "registry.json"
        self.spawned = []
        self.addCleanup(self.kill_spawned)

    def kill_spawned(self):
        for p in list(self.spawned):
            try:
                p.terminate()
                p.wait(timeout=5)
            except Exception:
                pass

    def wait_port(self, port, timeout=15):
        deadline = time.time() + timeout
        while time.time() < deadline:
            with socket.socket() as s:
                s.settimeout(0.5)
                try:
                    s.connect(("127.0.0.1", port))
                    return
                except OSError:
                    time.sleep(0.2)
        self.fail(f"port {port} never became reachable")

    def service(self, *args):
        return run_script("runtime_service.py", "--registry", str(self.registry), *args)

    def http_server_command(self, port, extra=None):
        cmd = [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"]
        return cmd + (extra or [])

    def start(self, sid, port, cwd=None, **extra):
        args = ["start", "--id", sid, "--cwd", str(cwd or self.tmp),
                "--command-json", json.dumps(self.http_server_command(port)),
                "--health-url", f"http://127.0.0.1:{port}/",
                "--port", str(port),
                "--startup-timeout", "20", "--poll-interval", "0.2",
                "--no-shareable"]
        for k, v in extra.items():
            flag = f"--{k}".replace("_", "-")
            if v is True:
                args.append(flag)
            elif v is False:
                args.append(f"--no-{k}".replace("_", "-"))
            else:
                args.append(flag)
                args.append(str(v))
        return self.service(*args)

    def test_start_ready_status_stop_lifecycle(self):
        port = free_port()
        r = self.start("svc-a", port)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["result"], "READY")
        sid = out["service"]["id"]

        r = self.service("status", "--id", sid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(json.loads(r.stdout)["healthy"])

        r = self.service("list")
        self.assertEqual(r.returncode, 0)
        services = json.loads(r.stdout)["services"]
        self.assertEqual(len(services), 1)

        r = self.service("stop", "--id", sid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["result"], "STOPPED")

    def test_reuse_same_id(self):
        port = free_port()
        self.start("svc-reuse", port)
        r = self.start("svc-reuse", port)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["result"], "REUSED")

    def test_consumers_block_stop_until_force(self):
        port = free_port()
        self.start("svc-cons", port)
        self.service("add-consumer", "--id", "svc-cons", "--consumer", "task-7")
        r = self.service("stop", "--id", "svc-cons")
        self.assertEqual(r.returncode, 8)
        self.assertIn("STILL_IN_USE", r.stdout)
        r = self.service("stop", "--id", "svc-cons", "--force")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["result"], "STOPPED")

    def test_port_owned_by_registered_service(self):
        port = free_port()
        self.start("svc-owner", port)
        r = self.start("svc-intruder", port)
        self.assertEqual(r.returncode, 4)
        self.assertIn("PORT_OWNED_BY_REGISTERED_SERVICE", r.stdout)

    def test_port_in_use_unowned(self):
        port = free_port()
        blocker = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
            cwd=self.tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.spawned.append(blocker)
        self.wait_port(port)
        r = self.start("svc-unowned", port)
        self.assertEqual(r.returncode, 5)
        self.assertIn("PORT_IN_USE_UNOWNED", r.stdout)

    def test_failed_start(self):
        r = self.service("start", "--id", "svc-fail", "--cwd", str(self.tmp),
                         "--command-json", json.dumps(
                             [sys.executable, "-c", "raise SystemExit(1)"]),
                         "--startup-timeout", "10", "--poll-interval", "0.2")
        self.assertEqual(r.returncode, 6)
        self.assertIn("FAILED_START", r.stdout)
        s = json.loads(r.stdout)["service"]
        self.assertEqual(s["status"], "FAILED_START")

    def test_stop_unregistered_is_idempotent(self):
        r = self.service("stop", "--id", "nope")
        self.assertEqual(r.returncode, 0)
        self.assertIn("NOT_REGISTERED", r.stdout)

    def test_status_unregistered(self):
        r = self.service("status", "--id", "nope")
        self.assertEqual(r.returncode, 2)

    def test_adopt_live_process(self):
        port = free_port()
        proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
            cwd=self.tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.spawned.append(proc)
        time.sleep(1)
        r = self.service("adopt", "--id", "svc-adopted", "--pid", str(proc.pid),
                         "--port", str(port), "--host", "127.0.0.1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["result"], "ADOPTED")
        r = self.service("status", "--id", "svc-adopted")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_adopt_rejects_dead_pid_and_duplicate_id(self):
        r = self.service("adopt", "--id", "svc-dead", "--pid", "999999999")
        self.assertNotEqual(r.returncode, 0)

        port = free_port()
        self.start("svc-dupe", port)
        proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(free_port()), "--bind", "127.0.0.1"],
            cwd=self.tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.spawned.append(proc)
        time.sleep(1)
        r = self.service("adopt", "--id", "svc-dupe", "--pid", str(proc.pid))
        self.assertNotEqual(r.returncode, 0)

    def test_cleanup_respects_flags(self):
        p1, p2, p3 = free_port(), free_port(), free_port()
        self.start("svc-kill", p1)
        self.start("svc-keep-consumer", p2, consumer="task-9")
        self.start("svc-keep-flag", p3, cleanup_required=False)
        r = self.service("cleanup")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = json.loads(r.stdout)
        self.assertIn("svc-kill", out["stopped"])
        skipped_ids = [s["id"] for s in out["skipped"]]
        self.assertIn("svc-keep-consumer", skipped_ids)
        self.assertIn("svc-keep-flag", skipped_ids)
        reg = json.loads(self.registry.read_text(encoding="utf-8"))
        states = {s["id"]: s["status"] for s in reg["services"]}
        self.assertEqual(states["svc-kill"], "STOPPED")
        self.assertEqual(states["svc-keep-consumer"], "READY")
        consumers = {s["id"]: s.get("consumers", []) for s in reg["services"]}
        self.assertEqual(consumers["svc-keep-consumer"], ["task-9"])
        r = self.service("cleanup", "--force")
        self.assertEqual(r.returncode, 0)
        reg = json.loads(self.registry.read_text(encoding="utf-8"))
        states = {s["id"]: s["status"] for s in reg["services"]}
        self.assertEqual(states["svc-keep-consumer"], "STOPPED")

    def test_registry_valid_after_lifecycle(self):
        port = free_port()
        self.start("svc-v", port)
        self.service("add-consumer", "--id", "svc-v", "--consumer", "t1")
        self.service("remove-consumer", "--id", "svc-v", "--consumer", "t1")
        self.service("stop", "--id", "svc-v")
        r = run_script("validate_runtime_registry.py", str(self.registry))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("VALID", r.stdout)

    def test_failed_start_then_registry_valid(self):
        r = self.service("start", "--id", "svc-bad", "--cwd", str(self.tmp),
                         "--command-json", json.dumps(
                             [sys.executable, "-c", "raise SystemExit(9)"]),
                         "--startup-timeout", "5", "--poll-interval", "0.2")
        self.assertEqual(r.returncode, 6)
        r = run_script("validate_runtime_registry.py", str(self.registry))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
