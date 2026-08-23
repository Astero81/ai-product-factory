import json
import os
import tempfile
import unittest
from pathlib import Path

from helpers import run_script


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="apf-ckpt-"))
        (self.dir / "decision-register.json").write_text('{"decisions": []}', encoding="utf-8")
        (self.dir / "work-graph.json").write_text('{"tasks": []}', encoding="utf-8")

    def ck(self):
        return self.dir / "checkpoints"

    def test_create_verify_latest(self):
        r = run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "DEFINE", "--status", "GATE_PASS", "--gate", "DEFINE_GATE",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["checkpoint_id"], "CKPT-0001")
        self.assertEqual(out["artifacts"], 2)
        self.assertTrue((self.ck() / "CKPT-0001.json").exists())

        v = run_script("checkpoint.py", "verify", str(self.ck() / "CKPT-0001.json"))
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("VALID:", v.stdout)

        l = run_script("checkpoint.py", "latest", str(self.dir))
        self.assertEqual(l.returncode, 0, l.stderr)
        latest = json.loads(l.stdout)
        self.assertTrue(latest["verified"])
        self.assertEqual(latest["gate"], "DEFINE_GATE")

    def test_sequence_increments_and_list(self):
        for _ in range(2):
            run_script(
                "checkpoint.py", "create", "--initiative-dir", str(self.dir),
                "--phase", "DISCOVER", "--status", "ACTIVE",
            )
        names = sorted(p.name for p in self.ck().glob("*.json"))
        self.assertEqual(names, ["CKPT-0001.json", "CKPT-0002.json"])
        ls = run_script("checkpoint.py", "list", str(self.dir))
        self.assertEqual(ls.returncode, 0)
        self.assertIn("VALID", ls.stdout)

    def test_create_rejects_unknown_phase(self):
        r = run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "NOT_A_PHASE", "--status", "ACTIVE",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("INVALID", r.stderr)

    def test_tampered_artifact_detected(self):
        run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "DELIVER", "--status", "ACTIVE",
        )
        (self.dir / "work-graph.json").write_text('{"tasks": ["x"]}', encoding="utf-8")
        v = run_script("checkpoint.py", "verify", str(self.ck() / "CKPT-0001.json"))
        self.assertEqual(v.returncode, 2)
        self.assertIn("modified", v.stdout)

    def test_tampered_envelope_detected(self):
        run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "DELIVER", "--status", "ACTIVE",
        )
        p = self.ck() / "CKPT-0001.json"
        env = json.loads(p.read_text(encoding="utf-8"))
        env["status"] = "GATE_PASS"
        p.write_text(json.dumps(env), encoding="utf-8")
        v = run_script("checkpoint.py", "verify", str(p))
        self.assertEqual(v.returncode, 2)
        self.assertIn("payload_hash", v.stdout)

    def test_deleted_artifact_detected(self):
        run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "DELIVER", "--status", "ACTIVE",
        )
        os.remove(self.dir / "decision-register.json")
        v = run_script("checkpoint.py", "verify", str(self.ck() / "CKPT-0001.json"))
        self.assertEqual(v.returncode, 2)
        self.assertIn("missing", v.stdout)

    def test_resume_plan_ok_and_broken(self):
        run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "DELIVERY_PLANNING", "--status", "GATE_PENDING",
            "--gate", "PLANNING_GATE",
        )
        rp = run_script("checkpoint.py", "resume-plan", str(self.ck() / "CKPT-0001.json"))
        self.assertEqual(rp.returncode, 0, rp.stdout + rp.stderr)
        plan = json.loads(rp.stdout)
        self.assertEqual(plan["resume_phase"], "DELIVERY_PLANNING")
        self.assertEqual(plan["gate_to_resolve"], "PLANNING_GATE")
        self.assertIn("work-graph.json", plan["revalidate_artifacts"])

        (self.dir / "decision-register.json").write_text('{"decisions": [1]}', encoding="utf-8")
        rp2 = run_script("checkpoint.py", "resume-plan", str(self.ck() / "CKPT-0001.json"))
        self.assertEqual(rp2.returncode, 2)

    def test_latest_reports_unverified_when_tampered(self):
        run_script(
            "checkpoint.py", "create", "--initiative-dir", str(self.dir),
            "--phase", "RELEASE", "--status", "COMPLETE",
        )
        (self.dir / "decision-register.json").write_text('{}', encoding="utf-8")
        l = run_script("checkpoint.py", "latest", str(self.dir))
        self.assertEqual(l.returncode, 0, l.stderr)
        self.assertFalse(json.loads(l.stdout)["verified"])


if __name__ == "__main__":
    unittest.main()
