import json
import tempfile
import unittest
from pathlib import Path

from helpers import run_script


class ValidateBudgetTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="apf-bud-"))
        self.budgets = self.dir / "budgets.json"
        self.ledger = self.dir / "ledger.jsonl"
        self.budgets.write_text(json.dumps({
            "unit": "tokens",
            "initiative_limit": 1000,
            "task_default_limit": 400,
            "task_limits": {"T7": 600},
            "cost_usd_limit": 5.0,
        }), encoding="utf-8")

    def write_ledger(self, lines):
        self.ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    @staticmethod
    def line(task, tin, tout, cost=None):
        ev = {
            "ts": "2026-08-23T10:00:00Z", "initiative_id": "A", "task_id": task,
            "role": "backend-engineer", "model": "m", "tokens_in": tin, "tokens_out": tout,
        }
        if cost is not None:
            ev["cost_usd"] = cost
        return json.dumps(ev)

    def test_within_budget_exit_0(self):
        self.write_ledger([self.line("T7", 300, 200), self.line(None, 100, 50)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("VALID BUDGET", r.stdout)
        self.assertIn("initiative=650/1000", r.stdout)

    def test_initiative_over_exit_2(self):
        self.write_ledger([self.line("T7", 500, 400), self.line("T1", 100, 50)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 2)
        self.assertIn("OVER_BUDGET: INITIATIVE", r.stdout)

    def test_task_over_via_default_and_explicit_limits(self):
        self.write_ledger([self.line("T1", 350, 100), self.line("T7", 600, 50)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 2)
        self.assertIn("TASK T1 over budget: used 450 > limit 400", r.stdout)
        self.assertIn("TASK T7 over budget: used 650 > limit 600", r.stdout)
        self.assertNotIn("TASK T9", r.stdout)

    def test_task_filter_checks_only_requested_task(self):
        self.write_ledger([self.line("T1", 350, 100), self.line("T9", 600, 50)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets), "--task", "T9")
        self.assertEqual(r.returncode, 2)
        self.assertIn("TASK T9 over budget", r.stdout)
        self.assertNotIn("TASK T1 over budget", r.stdout)

    def test_cost_over(self):
        self.write_ledger([self.line("T1", 10, 10, cost=3.0), self.line("T2", 10, 10, cost=3.0)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 2)
        self.assertIn("COST over budget", r.stdout)

    def test_malformed_line_exit_1(self):
        self.write_ledger(['{"ts": "x"}'])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 1)
        self.assertIn("INVALID", r.stderr)

    def test_bad_unit_exit_1(self):
        self.budgets.write_text('{"unit":"usd","initiative_limit":1,"task_default_limit":1}', encoding="utf-8")
        self.write_ledger([self.line("T1", 1, 1)])
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 1)
        self.assertIn("INVALID", r.stderr)

    def test_empty_ledger_valid(self):
        self.ledger.write_text("", encoding="utf-8")
        r = run_script("validate_budget.py", str(self.ledger), str(self.budgets))
        self.assertEqual(r.returncode, 0)
        self.assertIn("initiative=0/1000", r.stdout)


class RecordMetricTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="apf-met-"))
        self.events = self.dir / "events.jsonl"

    def test_append_and_validate(self):
        r = run_script(
            "record_metric.py", "append", "--file", str(self.events),
            "--type", "GATE_OUTCOME", "--field", "gate=PLANNING_GATE",
            "--field", "outcome=PASS", "--field", "waves=2",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        ev = json.loads(self.events.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(ev["type"], "GATE_OUTCOME")
        self.assertEqual(ev["gate"], "PLANNING_GATE")
        self.assertEqual(ev["waves"], 2)
        v = run_script("record_metric.py", "validate", str(self.events))
        self.assertEqual(v.returncode, 0)
        self.assertIn("VALID LEDGER: 1 events", v.stdout)

    def test_reserved_field_rejected(self):
        r = run_script(
            "record_metric.py", "append", "--file", str(self.events),
            "--type", "X", "--field", "ts=123",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("reserved", r.stderr)

    def test_data_collision_rejected(self):
        r = run_script(
            "record_metric.py", "append", "--file", str(self.events),
            "--type", "X", "--data", '{"type": "Y"}',
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("collide", r.stderr)

    def test_data_merge_ok(self):
        r = run_script(
            "record_metric.py", "append", "--file", str(self.events),
            "--type", "BUDGET_CHECK", "--data", '{"used": 650, "limit": 1000}',
        )
        self.assertEqual(r.returncode, 0)
        ev = json.loads(self.events.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(ev["used"], 650)
        self.assertEqual(ev["limit"], 1000)

    def test_validate_bad_file_exit_1(self):
        self.events.write_text('not json\n', encoding="utf-8")
        r = run_script("record_metric.py", "validate", str(self.events))
        self.assertEqual(r.returncode, 1)
        self.assertIn("INVALID", r.stderr)


if __name__ == "__main__":
    unittest.main()
