import json
import tempfile
import unittest
from pathlib import Path

from helpers import run_script

GRAPH = {
    "tasks": [
        {
            "id": "T1", "title": "First task", "role": "backend-engineer",
            "status": "PROPOSED", "dependencies": [],
            "scope": ["src/a.ts"], "out_of_scope": ["docs"],
            "acceptance_criteria": ["works", "tested"],
            "verification": ["npm test"],
            "delivery_priority": "Critical",
        },
        {
            "id": "T2", "title": "Release gate", "dependencies": ["T1"],
            "release_blocker": True, "delivery_priority": "High",
            "acceptance_criteria": ["all green"],
        },
    ]
}


class ExportIssuesTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="apf-exp-"))
        self.graph = self.dir / "work-graph.json"
        self.graph.write_text(json.dumps(GRAPH), encoding="utf-8")

    def parse_ndjson(self, stdout):
        return [json.loads(l) for l in stdout.splitlines() if l.strip()]

    def test_export_all_tasks(self):
        r = run_script("export_issues.py", str(self.graph))
        self.assertEqual(r.returncode, 0, r.stderr)
        issues = self.parse_ndjson(r.stdout)
        self.assertEqual(len(issues), 2)
        first = issues[0]
        self.assertEqual(first["title"], "[T1] First task")
        self.assertIn("**Role:** backend-engineer", first["body"])
        self.assertIn("- [ ] works", first["body"])
        self.assertIn("- `src/a.ts`", first["body"])
        self.assertIn("<!-- apf-task: T1 -->", first["body"])
        self.assertIn("apf:priority-critical", first["labels"])
        self.assertIn("apf:role-backend-engineer", first["labels"])

    def test_release_blocker_filter(self):
        r = run_script("export_issues.py", str(self.graph), "--only-release-blockers")
        self.assertEqual(r.returncode, 0)
        issues = self.parse_ndjson(r.stdout)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["title"], "[T2] Release gate")
        self.assertIn("apf:release-blocker", issues[0]["labels"])

    def test_out_file_written(self):
        out = self.dir / "issues.ndjson"
        r = run_script("export_issues.py", str(self.graph), "--out", str(out))
        self.assertEqual(r.returncode, 0)
        self.assertIn("EXPORTED: 2 issues", r.stdout)
        lines = [l for l in out.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(lines), 2)

    def test_invalid_graph_exit_1(self):
        bad = self.dir / "bad.json"
        bad.write_text('{"nope": true}', encoding="utf-8")
        r = run_script("export_issues.py", str(bad))
        self.assertEqual(r.returncode, 1)
        self.assertIn("INVALID", r.stderr)


if __name__ == "__main__":
    unittest.main()
