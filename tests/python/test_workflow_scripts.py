import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import REPO_ROOT, SCRIPTS, run_script, run_script_json, write_json


def make_initiative_json(initiative_id, mode="AUTONOMOUS", owner="USER", **extra):
    data = {
        "initiative": {"id": initiative_id},
        "execution_mode": mode,
        "execution_mode_history": [
            {"mode": mode, "owner": owner, "at": "2026-01-01T00:00:00+00:00"}
        ],
        "questions": [],
        "decisions": [],
    }
    data.update(extra)
    return data


class BaseTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="apf-py-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_ok(self, name, *args, **kw):
        r = run_script(name, *args, **kw)
        if r.returncode != 0:
            self.fail(f"{name} exited {r.returncode}: {r.stdout}{r.stderr}")
        return r

    def path(self, *parts):
        p = self.tmp
        for part in parts:
            p = p / part
        return p


class TestNewInitiative(BaseTestCase):
    def test_creates_initiative(self):
        root = self.tmp / "initiatives"
        self.run_ok("new_initiative.py", "--id", "fast-user-onboarding",
                    "--title", "Fast onboarding", "--root", str(root))
        f = root / "fast-user-onboarding" / "initiative.json"
        self.assertTrue(f.exists())
        data = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(data["id"], "fast-user-onboarding")
        self.assertEqual(data["title"], "Fast onboarding")
        self.assertEqual(data["business_priority"], "Medium")
        for sub in ["gates", "evidence", "decisions", "planning"]:
            self.assertTrue((root / "fast-user-onboarding" / sub).is_dir())

    def test_refuses_overwrite(self):
        root = self.tmp / "initiatives"
        self.run_ok("new_initiative.py", "--id", "x", "--title", "T", "--root", str(root))
        r = run_script("new_initiative.py", "--id", "x", "--title", "T2", "--root", str(root))
        self.assertNotEqual(r.returncode, 0)
        data = json.loads((root / "x" / "initiative.json").read_text(encoding="utf-8"))
        self.assertEqual(data["title"], "T")

    def test_slugified_id(self):
        root = self.tmp / "initiatives"
        self.run_ok("new_initiative.py", "--id", "My Idea!", "--title", "T", "--root", str(root))
        self.assertTrue((root / "my-idea").exists())


class TestNewDecisionRegister(BaseTestCase):
    def test_creates_register(self):
        root = self.tmp / "decisions"
        self.run_ok("new_decision_register.py", "--root", str(root))
        f = root / "decision-register.json"
        self.assertTrue(f.exists())
        data = json.loads(f.read_text(encoding="utf-8"))
        self.assertIn("decisions", data)
        self.assertIn("schema_version", data)

    def test_refuses_overwrite(self):
        root = self.tmp / "decisions"
        self.run_ok("new_decision_register.py", "--root", str(root))
        r = run_script("new_decision_register.py", "--root", str(root))
        self.assertNotEqual(r.returncode, 0)


class TestSetExecutionMode(BaseTestCase):
    def test_sets_mode_and_appends_history(self):
        f = self.tmp / "initiative.json"
        write_json(f, make_initiative_json("i1"))
        self.run_ok("set_execution_mode.py", str(f), "--mode", "GUIDED_FULL_INTERVIEW",
                 "--owner", "PRODUCT_MANAGER")
        data = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(data["execution_mode"], "GUIDED_FULL_INTERVIEW")
        self.assertEqual(len(data["execution_mode_history"]), 2)
        self.assertEqual(data["execution_mode_history"][-1]["owner"], "PRODUCT_MANAGER")

    def test_invalid_mode_rejected(self):
        f = self.tmp / "initiative.json"
        write_json(f, make_initiative_json("i1"))
        r = run_script("set_execution_mode.py", str(f), "--mode", "RANDOM")
        self.assertNotEqual(r.returncode, 0)


class TestApplyDecisionAnswers(BaseTestCase):
    def test_applies_answers(self):
        register = self.tmp / "register.json"
        answers = self.tmp / "answers.json"
        write_json(register, {"schema_version": "1", "decisions": []})
        write_json(answers, [{"id": "q1", "selected": "A", "decision_owner": "USER",
                              "question": "Q?", "stage": "DISCOVER", "domain": "d"}])
        r = run_script("apply_decision_answers.py", str(register), str(answers))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        data = json.loads(register.read_text(encoding="utf-8"))
        self.assertEqual(len(data["decisions"]), 1)
        self.assertEqual(data["decisions"][0]["selected"], "A")
        self.assertEqual(data["decisions"][0]["decision_owner"], "USER")
        self.assertEqual(data["decisions"][0]["status"], "RESOLVED")
        self.assertEqual(data["decisions"][0]["version"], 1)

    def test_reapplying_decision_bumps_version_and_keeps_previous(self):
        register = self.tmp / "register.json"
        answers = self.tmp / "answers.json"
        write_json(register, {"schema_version": "1", "decisions": []})
        write_json(answers, [{"id": "q1", "selected": "A", "decision_owner": "USER"}])
        self.run_ok("apply_decision_answers.py", str(register), str(answers))
        write_json(answers, [{"id": "q1", "selected": "B", "decision_owner": "USER"}])
        self.run_ok("apply_decision_answers.py", str(register), str(answers))
        data = json.loads(register.read_text(encoding="utf-8"))
        self.assertEqual(len(data["decisions"]), 2)
        self.assertEqual(data["decisions"][-1]["version"], 2)
        self.assertEqual(data["decisions"][-1]["previous"], "A")

    def test_invalid_owner_rejected(self):
        register = self.tmp / "register.json"
        answers = self.tmp / "answers.json"
        write_json(register, {"schema_version": "1", "decisions": []})
        write_json(answers, [{"id": "q1", "selected": "A", "decision_owner": "ROBOT"}])
        r = run_script("apply_decision_answers.py", str(register), str(answers))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("invalid owner", r.stdout + r.stderr)

    def test_answers_file_must_be_list(self):
        register = self.tmp / "register.json"
        answers = self.tmp / "answers.json"
        write_json(register, {"schema_version": "1", "decisions": []})
        write_json(answers, {"answers": [{"id": "q1", "selected": "A", "decision_owner": "USER"}]})
        r = run_script("apply_decision_answers.py", str(register), str(answers))
        self.assertNotEqual(r.returncode, 0)


class TestComputeDecisionCoverage(BaseTestCase):
    def question(self, qid, level="CRITICAL", status="UNRESOLVED"):
        return {
            "id": qid, "stage": "DISCOVER", "domain": "d", "required_level": level,
            "question": "Q?", "why_it_matters": "w", "status": status,
            "affects": ["d"],
            "options": [
                {"code": "A", "value": "a", "label": "A", "description": "d",
                 "pros": [], "cons": []},
                {"code": "B", "value": "b", "label": "B", "description": "d",
                 "pros": [], "cons": []},
            ],
            "recommendation": {"option": "A", "reason": "best"},
            "allow_ai_decide": True, "allow_custom": False,
        }

    def test_full_coverage(self):
        f = self.tmp / "questions.json"
        write_json(f, {"questions": [
            self.question("q1", "CRITICAL", "RESOLVED"),
            self.question("q2", "IMPORTANT", "RESOLVED"),
        ]})
        out = run_script_json("compute_decision_coverage.py", str(f))
        self.assertEqual(out["critical"]["pct"], 100)
        self.assertEqual(out["important"]["pct"], 100)
        self.assertTrue(out["pass_candidate"])

    def test_partial_coverage_with_pass_candidate(self):
        f = self.tmp / "questions.json"
        write_json(f, {"questions": [
            self.question("q1", "CRITICAL", "RESOLVED"),
            self.question("q2", "CRITICAL", "UNRESOLVED"),
        ]})
        out = run_script_json("compute_decision_coverage.py", str(f))
        self.assertEqual(out["critical"]["pct"], 50)
        self.assertEqual(out["blocking_unresolved"], ["q2"])
        self.assertFalse(out["pass_candidate"])

    def test_not_applicable_excluded_from_denominator(self):
        f = self.tmp / "questions.json"
        write_json(f, {"questions": [
            self.question("q1", "CRITICAL", "RESOLVED"),
            self.question("q2", "CRITICAL", "NOT_APPLICABLE"),
        ]})
        out = run_script_json("compute_decision_coverage.py", str(f))
        self.assertEqual(out["critical"]["pct"], 100)

    def test_output_file(self):
        f = self.tmp / "questions.json"
        out = self.tmp / "coverage.json"
        write_json(f, {"questions": [self.question("q1", "CRITICAL", "RESOLVED")]})
        self.run_ok("compute_decision_coverage.py", str(f), "--output", str(out))
        self.assertTrue(out.exists())


class TestPropagateDecisionChange(BaseTestCase):
    def test_marks_downstream_invalidated(self):
        g = self.tmp / "graph.json"
        write_json(g, {
            "nodes": [{"id": "a", "status": "RESOLVED", "decision": "a-opt"},
                      {"id": "b", "status": "RESOLVED", "decision": "b-opt"}],
            "edges": [{"from": "a", "to": "b"}],
        })
        out = run_script_json("propagate_decision_change.py", str(g), "--decision", "a")
        self.assertEqual(out["changed_decision"], "a")
        invalidated = {n["id"]: n["status"] for n in out["invalidated"]}
        self.assertEqual(invalidated, {"b": "INVALIDATED"})

    def test_output_file(self):
        g = self.tmp / "graph.json"
        out = self.tmp / "prop.json"
        write_json(g, {"nodes": [{"id": "a"}, {"id": "b"}], "edges": [{"from": "a", "to": "b"}]})
        self.run_ok("propagate_decision_change.py", str(g), "--decision", "a", "--output", str(out))
        self.assertTrue(out.exists())

    def test_unknown_decision(self):
        g = self.tmp / "graph.json"
        write_json(g, {"nodes": [{"id": "a"}], "edges": []})
        r = run_script("propagate_decision_change.py", str(g), "--decision", "ghost")
        self.assertNotEqual(r.returncode, 0)


class TestRecordIteration(BaseTestCase):
    def test_progress_iteration(self):
        trace = self.tmp / "trace.jsonl"
        trace.write_text("", encoding="utf-8")
        self.run_ok("record_iteration.py",
                 "--trace", str(trace), "--task-id", "T1",
                 "--strategy", "s1", "--hypothesis", "h",
                 "--planned-step", "p", "--observation", "o",
                 "--evaluation", "PROGRESS", "--progress-evidence", "proof",
                 "--next-action", "n")
        lines = trace.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)
        rec = json.loads(lines[0])
        self.assertEqual(rec["evaluation"], "PROGRESS")
        self.assertEqual(rec["progress_evidence"], ["proof"])

    def test_no_progress_requires_signature(self):
        trace = self.tmp / "trace.jsonl"
        trace.write_text("", encoding="utf-8")
        r = run_script("record_iteration.py",
                       "--trace", str(trace), "--task-id", "T1",
                       "--strategy", "s1", "--hypothesis", "h",
                       "--planned-step", "p", "--observation", "o",
                       "--evaluation", "NO_PROGRESS", "--next-action", "n")
        self.assertNotEqual(r.returncode, 0)

    def test_appends_iterations_in_order(self):
        trace = self.tmp / "trace.jsonl"
        trace.write_text("", encoding="utf-8")
        for ev, extra in [("PROGRESS", ["--progress-evidence", "e1"]),
                          ("ACCEPTANCE_MET", ["--progress-evidence", "e2"])]:
            self.run_ok("record_iteration.py",
                     "--trace", str(trace), "--task-id", "T1",
                     "--strategy", "s1", "--hypothesis", "h",
                     "--planned-step", "p", "--observation", "o",
                     "--evaluation", ev, *extra, "--next-action", "n")
        lines = [json.loads(x) for x in trace.read_text(encoding="utf-8").strip().splitlines()]
        self.assertEqual([r["iteration"] for r in lines], [1, 2])


class TestCheckImpeccable(BaseTestCase):
    def test_missing_skill_detected(self):
        r = run_script("check_impeccable.py", str(self.tmp))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MISSING", (r.stdout + r.stderr).upper())

    def test_installed_skill_found(self):
        project = self.tmp / "project"
        skill = project / ".agents" / "skills" / "impeccable"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: impeccable\nversion: 1.0.0\n---\n",
                                        encoding="utf-8")
        r = run_script("check_impeccable.py", str(project))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("FOUND", r.stdout.upper())
        self.assertIn("IMPECCABLE INTEGRATION READY", r.stdout)


class TestRecordVisualFeedback(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.round_dir = self.tmp / "round-01"
        self.round_dir.mkdir()
        write_json(self.round_dir / "round.json",
                   {"round": 1, "status": "OPEN", "directions": ["A.1", "B.1"],
                    "selected": None, "feedback": []})

    def test_select_without_direction_rejected(self):
        r = run_script("record_visual_feedback.py", str(self.round_dir),
                       "--action", "SELECT")
        self.assertNotEqual(r.returncode, 0)

    def test_select_direction(self):
        self.run_ok("record_visual_feedback.py", str(self.round_dir),
                    "--action", "SELECT", "--direction", "A.1")
        round_data = json.loads((self.round_dir / "round.json").read_text(encoding="utf-8"))
        self.assertEqual(round_data["status"], "SELECTED")
        self.assertEqual(round_data["selected"], "A.1")
        self.assertEqual(len(round_data["feedback"]), 1)
        self.assertEqual(round_data["feedback"][0]["action"], "SELECT")

    def test_regenerate_direction_creates_feedback(self):
        self.run_ok("record_visual_feedback.py", str(self.round_dir),
                    "--action", "REGENERATE", "--direction", "A.1", "--change", "colors")
        round_data = json.loads((self.round_dir / "round.json").read_text(encoding="utf-8"))
        self.assertEqual(round_data["status"], "FEEDBACK_PENDING")
        self.assertEqual(len(round_data["feedback"]), 1)
        self.assertEqual(round_data["feedback"][0]["change"], ["colors"])


class TestNewVisualRound(BaseTestCase):
    def test_creates_round_with_directions(self):
        root = self.tmp / "rounds"
        self.run_ok("new_visual_round.py", "--root", str(root), "--directions", "A,B,C")
        r1 = root / "round-01"
        self.assertTrue((r1 / "round.json").exists())
        manifest = json.loads((r1 / "round.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(manifest["directions"]), ["A.1", "B.1", "C.1"])
        for did in manifest["directions"]:
            d = r1 / f"direction-{did[0].lower()}-1"
            self.assertTrue((d / "direction.json").exists(), f"{did} direction missing")
            meta = json.loads((d / "direction.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["id"], did)
            self.assertEqual(meta["status"], "PROPOSED")

    def test_round_numbering_increments(self):
        root = self.tmp / "rounds"
        self.run_ok("new_visual_round.py", "--root", str(root))
        self.run_ok("new_visual_round.py", "--root", str(root))
        self.assertTrue((root / "round-02").exists())


class TestValidateBundle(BaseTestCase):
    def test_repo_bundle_is_valid(self):
        r = run_script("validate_bundle.py", str(REPO_ROOT / "bundle"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("VALID", r.stdout)

    def test_broken_fixture_rejected(self):
        broken = self.tmp / "bundle"
        (broken / ".agents" / "skills" / "x").mkdir(parents=True)
        (broken / ".codex").mkdir(parents=True)
        write_json(broken / "models.json", {"models": []})
        (broken / ".agents" / "skills" / "x" / "SKILL.md").write_text("# x", encoding="utf-8")
        r = run_script("validate_bundle.py", str(broken))
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
