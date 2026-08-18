import json
import unittest
from pathlib import Path

from helpers import REPO_ROOT, SCRIPTS, run_script, run_script_json, write_json


def tmp_file(testcase, data, suffix=".json"):
    p = Path(testcase._testMethodName + "-" + suffix)
    if isinstance(data, str):
        p.write_text(data, encoding="utf-8")
    else:
        write_json(p, data)
    testcase.addCleanup(lambda: p.unlink(missing_ok=True))
    return str(p)


class TestWorkGraph(unittest.TestCase):
    def run_graph(self, tasks):
        f = tmp_file(self, {"tasks": tasks})
        return run_script("validate_work_graph.py", f)

    def test_valid_dag(self):
        r = self.run_graph([
            {"id": "A", "status": "DONE"},
            {"id": "B", "status": "READY", "dependencies": ["A"]},
        ])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("VALID", r.stdout)

    def test_duplicate_id(self):
        r = self.run_graph([{"id": "A", "status": "DONE"}, {"id": "A", "status": "DONE"}])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("duplicate", r.stderr.lower() + r.stdout.lower())

    def test_missing_dependency(self):
        r = self.run_graph([{"id": "A", "status": "DONE", "dependencies": ["GHOST"]}])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("GHOST", r.stdout + r.stderr)

    def test_self_dependency(self):
        r = self.run_graph([{"id": "A", "status": "DONE", "dependencies": ["A"]}])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("self dependency", r.stdout + r.stderr)

    def test_cycle(self):
        r = self.run_graph([
            {"id": "A", "status": "DONE", "dependencies": ["B"]},
            {"id": "B", "status": "DONE", "dependencies": ["A"]},
        ])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("cycle", r.stdout + r.stderr)

    def test_ready_with_non_done_dependency(self):
        r = self.run_graph([
            {"id": "A", "status": "IN_PROGRESS"},
            {"id": "B", "status": "READY", "dependencies": ["A"]},
        ])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("READY but dependencies not DONE", r.stdout + r.stderr)


def planning_gate(decision="PASS", criteria=None, blockers=None, evidence="done"):
    return {
        "gate": "PLANNING_GATE",
        "decision": decision,
        "criteria": criteria or [
            {"name": n, "result": "PASS"} for n in [
                "solution_selected", "task_contracts_valid", "dag_valid",
                "acceptance_coverage", "verification_topology",
                "parallel_write_conflicts", "interfaces_frozen",
                "release_blockers_explicit", "role_assignments_plausible",
                "critical_path_identified",
            ]
        ],
        "blockers": blockers or [],
        "evidence": evidence,
    }


class TestPlanningGate(unittest.TestCase):
    def test_valid_pass(self):
        r = run_script("validate_planning_gate.py", tmp_file(self, planning_gate()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_gate_name(self):
        g = planning_gate()
        g["gate"] = "OTHER"
        r = run_script("validate_planning_gate.py", tmp_file(self, g))
        self.assertNotEqual(r.returncode, 0)

    def test_missing_criteria(self):
        g = planning_gate()
        g["criteria"] = [{"name": "solution_selected", "result": "PASS"}]
        r = run_script("validate_planning_gate.py", tmp_file(self, g))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("missing criteria", r.stdout + r.stderr)

    def test_pass_with_failed_criteria(self):
        g = planning_gate()
        g["criteria"][0]["result"] = "NEEDS_REPLAN"
        r = run_script("validate_planning_gate.py", tmp_file(self, g))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("PASS contains failed criteria", r.stdout + r.stderr)

    def test_pass_with_blockers(self):
        r = run_script("validate_planning_gate.py", tmp_file(self, planning_gate(blockers=["b1"])))
        self.assertNotEqual(r.returncode, 0)

    def test_pass_needs_evidence(self):
        r = run_script("validate_planning_gate.py", tmp_file(self, planning_gate(evidence="")))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("evidence", r.stdout + r.stderr)

    def test_needs_replan_allowed_without_pass_constraints(self):
        r = run_script("validate_planning_gate.py", tmp_file(self, planning_gate(
            decision="NEEDS_REPLAN", blockers=["b1"], evidence=""
        )))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_decision(self):
        r = run_script("validate_planning_gate.py", tmp_file(self, planning_gate(decision="MAYBE")))
        self.assertNotEqual(r.returncode, 0)


def gate(decision="PASS", criteria=None, evidence="proof", blockers=None):
    return {
        "gate": "SOME_GATE", "decision": decision,
        "evaluated_by": "auditor-1", "evidence": evidence,
        "criteria": criteria if criteria is not None else [{"id": "c1", "result": "PASS"}],
        "blockers": blockers or [], "residual_risks": [], "confidence": "high",
    }


class TestGate(unittest.TestCase):
    def test_valid_pass(self):
        r = run_script("validate_gate.py", tmp_file(self, gate()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_field(self):
        g = gate()
        del g["confidence"]
        r = run_script("validate_gate.py", tmp_file(self, g))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("missing confidence", r.stdout + r.stderr)

    def test_bad_decision(self):
        r = run_script("validate_gate.py", tmp_file(self, gate(decision="MAYBE")))
        self.assertNotEqual(r.returncode, 0)

    def test_pass_without_evidence(self):
        r = run_script("validate_gate.py", tmp_file(self, gate(evidence="")))
        self.assertNotEqual(r.returncode, 0)

    def test_pass_with_blockers(self):
        r = run_script("validate_gate.py", tmp_file(self, gate(blockers=["b"])))
        self.assertNotEqual(r.returncode, 0)

    def test_pass_with_non_pass_criterion(self):
        r = run_script("validate_gate.py", tmp_file(self, gate(criteria=[{"id": "c1", "result": "FAIL"}])))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("non-PASS criterion", r.stdout + r.stderr)

    def test_pass_without_criteria(self):
        r = run_script("validate_gate.py", tmp_file(self, gate(criteria=[])))
        self.assertNotEqual(r.returncode, 0)


class TestTaskContract(unittest.TestCase):
    CONTRACT = {
        "id": "T-1", "title": "Task", "stage": "DEVELOP", "status": "READY",
        "role": "engineer", "delivery_priority": "High", "risk": "Low",
        "dependencies": [], "inputs": [], "acceptance_criteria": ["works"],
        "verification": ["test passes"], "artifacts": ["code"],
    }

    def run_contract(self, **overrides):
        d = {**self.CONTRACT, **overrides}
        return run_script("validate_task_contract.py", tmp_file(self, d))

    def test_valid(self):
        self.assertEqual(self.run_contract().returncode, 0)

    def test_missing_field(self):
        d = {k: v for k, v in self.CONTRACT.items() if k != "role"}
        r = run_script("validate_task_contract.py", tmp_file(self, d))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("missing fields", r.stdout + r.stderr)

    def test_bad_priority(self):
        self.assertNotEqual(self.run_contract(delivery_priority="Urgent").returncode, 0)

    def test_bad_status(self):
        self.assertNotEqual(self.run_contract(status="DOING").returncode, 0)

    def test_bad_risk(self):
        self.assertNotEqual(self.run_contract(risk="Unknown").returncode, 0)

    def test_non_list_fields(self):
        self.assertNotEqual(self.run_contract(dependencies="a").returncode, 0)
        self.assertNotEqual(self.run_contract(artifacts="code").returncode, 0)

    def test_empty_acceptance(self):
        self.assertNotEqual(self.run_contract(acceptance_criteria=[]).returncode, 0)

    def test_high_risk_requires_review_role(self):
        self.assertNotEqual(self.run_contract(risk="High").returncode, 0)
        self.assertEqual(self.run_contract(risk="High", review_role="auditor").returncode, 0)


def interview_gate(decision="PASS", coverage=None, auditor="PASS", unknowns=None,
                   contradictions=None, evidence="done"):
    return {
        "gate": "INTERVIEW_GATE", "decision": decision, "stage": "DEFINE",
        "coverage": coverage or {"critical_pct": 100, "important_pct": 100},
        "requirements_auditor": auditor, "blocking_unknowns": unknowns or [],
        "contradictions": contradictions or [], "evidence": evidence,
    }


class TestInterviewGate(unittest.TestCase):
    def test_valid_pass(self):
        r = run_script("validate_interview_gate.py", tmp_file(self, interview_gate()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_gate(self):
        g = interview_gate()
        g["gate"] = "OTHER"
        r = run_script("validate_interview_gate.py", tmp_file(self, g))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("bad gate", r.stdout + r.stderr)

    def test_critical_coverage_less_than_100(self):
        r = run_script("validate_interview_gate.py", tmp_file(
            self, interview_gate(coverage={"critical_pct": 90, "important_pct": 100})))
        self.assertNotEqual(r.returncode, 0)

    def test_auditor_not_pass(self):
        r = run_script("validate_interview_gate.py", tmp_file(self, interview_gate(auditor="CONCERN")))
        self.assertNotEqual(r.returncode, 0)

    def test_blocking_unknowns(self):
        r = run_script("validate_interview_gate.py", tmp_file(self, interview_gate(unknowns=["u1"])))
        self.assertNotEqual(r.returncode, 0)

    def test_contradictions(self):
        r = run_script("validate_interview_gate.py", tmp_file(self, interview_gate(contradictions=["c"])))
        self.assertNotEqual(r.returncode, 0)

    def test_needs_questions_allowed(self):
        r = run_script("validate_interview_gate.py", tmp_file(
            self, interview_gate(decision="NEEDS_QUESTIONS",
                                 coverage={"critical_pct": 50, "important_pct": 50})))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


def question(qid, **overrides):
    q = {
        "id": qid, "stage": "DISCOVER", "domain": "domain-x",
        "required_level": "IMPORTANT", "question": "Question?",
        "why_it_matters": "Because", "status": "UNRESOLVED",
        "affects": ["domain-x"],
        "options": [
            {"code": "A", "value": "opt-a", "label": "A", "description": "d", "pros": [], "cons": []},
            {"code": "B", "value": "opt-b", "label": "B", "description": "d", "pros": [], "cons": []},
        ],
        "recommendation": {"option": "A", "reason": "best"},
        "allow_ai_decide": False, "allow_custom": True,
    }
    q.update(overrides)
    return q


class TestQuestionBatch(unittest.TestCase):
    def run_batch(self, questions, extra=None):
        d = {"questions": questions}
        args = [tmp_file(self, d)]
        if extra:
            args.extend(extra)
        return run_script("validate_question_batch.py", *args)

    def test_valid(self):
        r = self.run_batch([question("q1")])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("VALID: 1 questions", r.stdout)

    def test_count_bounds(self):
        r = self.run_batch([question(f"q{i}") for i in range(3)], ["--min=1", "--max=2"])
        self.assertNotEqual(r.returncode, 0)

    def test_missing_field(self):
        q = question("q1")
        del q["stage"]
        self.assertNotEqual(self.run_batch([q]).returncode, 0)

    def test_duplicate_id(self):
        self.assertNotEqual(self.run_batch([question("q1"), question("q1")]).returncode, 0)

    def test_bad_stage(self):
        self.assertNotEqual(self.run_batch([question("q1", stage="NOW")]).returncode, 0)

    def test_bad_level(self):
        self.assertNotEqual(self.run_batch([question("q1", required_level="NICE")]).returncode, 0)

    def test_bad_status(self):
        self.assertNotEqual(self.run_batch([question("q1", status="PENDING")]).returncode, 0)

    def test_option_count_outside_bounds(self):
        one = question("q1")
        one["options"] = one["options"][:1]
        self.assertNotEqual(self.run_batch([one]).returncode, 0)
        six = question("q2")
        six["options"] = [dict(six["options"][0], code=f"C{i}") for i in range(6)]
        self.assertNotEqual(self.run_batch([six]).returncode, 0)

    def test_duplicate_option_code(self):
        q = question("q1")
        q["options"][1]["code"] = "A"
        self.assertNotEqual(self.run_batch([q]).returncode, 0)

    def test_recommendation_references_nonexistent_option(self):
        q = question("q1")
        q["recommendation"] = {"option": "Z", "reason": "x"}
        self.assertNotEqual(self.run_batch([q]).returncode, 0)

    def test_affects_must_be_list(self):
        self.assertNotEqual(self.run_batch([question("q1", affects="file")]).returncode, 0)


class TestDecisionGraph(unittest.TestCase):
    def run_graph(self, nodes, edges):
        return run_script("validate_decision_graph.py", tmp_file(self, {"nodes": nodes, "edges": edges}))

    def test_valid(self):
        r = self.run_graph([{"id": "a"}, {"id": "b"}], [{"from": "a", "to": "b"}])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_cycle(self):
        r = self.run_graph([{"id": "a"}, {"id": "b"}],
                           [{"from": "a", "to": "b"}, {"from": "b", "to": "a"}])
        self.assertNotEqual(r.returncode, 0)

    def test_self_edge(self):
        r = self.run_graph([{"id": "a"}], [{"from": "a", "to": "a"}])
        self.assertNotEqual(r.returncode, 0)

    def test_edge_to_missing_node(self):
        r = self.run_graph([{"id": "a"}], [{"from": "a", "to": "zzz"}])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("zzz", r.stdout + r.stderr)

    def test_duplicate_node(self):
        r = self.run_graph([{"id": "a"}, {"id": "a"}], [])
        self.assertNotEqual(r.returncode, 0)


class TestRuntimeRegistry(unittest.TestCase):
    def run_registry(self, services):
        return run_script("validate_runtime_registry.py", tmp_file(self, {"services": services}))

    def service(self, sid, **overrides):
        s = {"id": sid, "status": "READY", "pid": 1, "cleanup_required": True,
             "shareable": True, "consumers": []}
        s.update(overrides)
        return s

    def test_valid(self):
        r = self.run_registry([self.service("s1")])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_field(self):
        s = self.service("s1")
        del s["consumers"]
        self.assertNotEqual(self.run_registry([s]).returncode, 0)

    def test_duplicate_id(self):
        self.assertNotEqual(self.run_registry([self.service("s1"), self.service("s1")]).returncode, 0)

    def test_invalid_state(self):
        self.assertNotEqual(self.run_registry([self.service("s1", status="DONE")]).returncode, 0)

    def test_consumers_must_be_list(self):
        self.assertNotEqual(self.run_registry([self.service("s1", consumers="x")]).returncode, 0)

    def test_active_port_collision(self):
        r = self.run_registry([
            self.service("s1", port=8000), self.service("s2", port=8000)
        ])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("port", r.stdout + r.stderr)

    def test_stopped_service_may_reuse_port(self):
        r = self.run_registry([
            self.service("s1", port=8000, status="STOPPED"),
            self.service("s2", port=8000, status="STOPPED"),
        ])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestVisualDirectionGate(unittest.TestCase):
    def gate(self, decision="PASS", **overrides):
        g = {
            "gate": "VISUAL_DIRECTION_GATE", "decision": decision,
            "user_selection": "yes", "selected_direction": "A",
            "artifacts": {"style_guide": "sg", "ui_kit": "uk",
                          "key_screens": "ks", "direction_json": "dj"},
            "feedback_resolved": "yes", "structured_direction": "sd", "evidence": "e",
        }
        g.update(overrides)
        return g

    def run_gate(self, **overrides):
        return run_script("validate_visual_direction_gate.py", tmp_file(self, self.gate(**overrides)))

    def test_valid(self):
        self.assertEqual(self.run_gate().returncode, 0)

    def test_bad_gate_name(self):
        self.assertNotEqual(self.run_gate(gate="OTHER").returncode, 0)

    def test_missing_user_selection(self):
        self.assertNotEqual(self.run_gate(user_selection="").returncode, 0)

    def test_missing_artifacts(self):
        g = self.gate()
        g["artifacts"] = {"style_guide": "sg"}
        self.assertNotEqual(run_script("validate_visual_direction_gate.py", tmp_file(self, g)).returncode, 0)

    def test_awaiting_user_allowed_without_artifacts(self):
        g = self.gate(decision="AWAITING_USER", user_selection="", selected_direction="",
                      feedback_resolved="", structured_direction="",
                      artifacts={}, evidence="")
        r = run_script("validate_visual_direction_gate.py", tmp_file(self, g))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_decision(self):
        self.assertNotEqual(self.run_gate(decision="MAYBE").returncode, 0)


class TestExecutionTrace(unittest.TestCase):
    def run_trace(self, records, policy=None):
        p = Path(self._testMethodName + ".trace")
        p.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
        self.addCleanup(lambda: p.unlink(missing_ok=True))
        args = [str(p)]
        if policy:
            pf = Path(self._testMethodName + ".policy.json")
            pf.write_text(json.dumps(policy), encoding="utf-8")
            self.addCleanup(lambda: pf.unlink(missing_ok=True))
            args.append("--policy=" + str(pf))
        return run_script("validate_execution_trace.py", *args)

    def iteration(self, i, ev="PROGRESS", evidence="ev", sig=None, strategy=None):
        r = {"iteration": i, "evaluation": ev}
        if evidence:
            r["progress_evidence"] = evidence
        if sig:
            r["failure_signature"] = sig
        if strategy:
            r["strategy"] = strategy
        return r

    def test_valid_trace(self):
        r = self.run_trace([
            self.iteration(1),
            self.iteration(2, ev="ACCEPTANCE_MET"),
        ])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_empty_trace(self):
        r = self.run_trace([])
        self.assertNotEqual(r.returncode, 0)

    def test_budget_exceeded(self):
        r = self.run_trace([self.iteration(i) for i in range(1, 8)])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("budget", r.stdout + r.stderr)

    def test_bad_sequence(self):
        r = self.run_trace([self.iteration(2)])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sequence", r.stdout + r.stderr)

    def test_progress_requires_evidence(self):
        r = self.run_trace([self.iteration(1, evidence=None)])
        self.assertNotEqual(r.returncode, 0)

    def test_no_progress_requires_signature(self):
        r = self.run_trace([self.iteration(1, ev="NO_PROGRESS", evidence=None, strategy="x")])
        self.assertNotEqual(r.returncode, 0)

    def test_no_progress_budget(self):
        r = self.run_trace([
            self.iteration(1, ev="NO_PROGRESS", sig="s", strategy="a"),
            self.iteration(2, ev="NO_PROGRESS", sig="s", strategy="b"),
            self.iteration(3, ev="NO_PROGRESS", sig="s", strategy="c"),
        ])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no-progress budget", r.stdout + r.stderr)

    def test_same_signature_without_strategy_change(self):
        r = self.run_trace([
            self.iteration(1, ev="NO_PROGRESS", sig="s", strategy="a"),
            self.iteration(2, ev="NO_PROGRESS", sig="s", strategy="a"),
            self.iteration(3, ev="NO_PROGRESS", sig="s", strategy="a"),
        ])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("same failure", r.stdout + r.stderr)

    def test_strategy_change_resets_signature_counter(self):
        r = self.run_trace([
            self.iteration(1, ev="NO_PROGRESS", sig="s", strategy="a"),
            self.iteration(2, ev="PROGRESS"),
            self.iteration(3, ev="NO_PROGRESS", sig="s", strategy="b"),
            self.iteration(4, ev="NO_PROGRESS", sig="s", strategy="b"),
        ])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_custom_policy(self):
        r = self.run_trace(
            [self.iteration(i) for i in range(1, 9)],
            policy={"max_execution_iterations": 10},
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
