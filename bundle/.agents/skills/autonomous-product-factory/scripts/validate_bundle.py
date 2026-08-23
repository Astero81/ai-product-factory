#!/usr/bin/env python3
from pathlib import Path
import re,sys,py_compile,tomllib
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
skill=root/".agents/skills/autonomous-product-factory"
agents=root/".codex/agents"
errs=[]
sp=skill/"SKILL.md"
if not sp.exists(): errs.append("missing SKILL.md")
else:
    t=sp.read_text(encoding="utf-8")
    if not re.match(r"^---\s*\n.*?name:\s*autonomous-product-factory.*?description:.*?\n---",t,re.S):
        errs.append("bad skill frontmatter")
for py in (skill/"scripts").glob("*.py"):
    try: py_compile.compile(str(py),doraise=True)
    except Exception as e: errs.append(f"python compile failed {py.name}: {e}")
required_agents=["requirements-interviewer.toml","requirements-auditor.toml","documentation-builder.toml","visual-direction-designer.toml","work-planner.toml","product-designer.toml","solution-architect.toml","frontend-engineer.toml",
                 "backend-engineer.toml","qa-engineer.toml","product-critic.toml","recovery-specialist.toml"]
for name in required_agents:
    if not (agents/name).exists(): errs.append("missing agent "+name)
for f in agents.glob("*.toml"):
    try:
        d=tomllib.loads(f.read_text(encoding="utf-8"))
        for k in ["name","description","developer_instructions"]:
            if not d.get(k): errs.append(f"{f.name}: missing {k}")
    except Exception as e: errs.append(f"TOML invalid {f.name}: {e}")
required_refs=["execution-mode.md","adaptive-interview-engine.md","decision-register.md","decision-coverage.md","decision-dependency-graph.md","documentation-from-decisions.md","interview-gate.md","runtime-service-management.md","runtime-registry.md","runtime-timeouts.md","runtime-cleanup-recovery.md","visual-direction-workflow.md","visual-direction-gate.md","imagegen-policy.md","visual-feedback-protocol.md","decomposition-policy.md","planning-gate.md","task-contract.md","design-native-ui-lifecycle.md",
               "impeccable-integration.md","ui-quality-gate.md","verification-policy.md","checkpoint-policy.md","budget-policy.md","telemetry-policy.md","external-tracker-sync.md"]
for name in required_refs:
    if not (skill/"references"/name).exists(): errs.append("missing ref "+name)
required_scripts=["set_execution_mode.py","new_decision_register.py","validate_question_batch.py","apply_decision_answers.py","compute_decision_coverage.py","validate_interview_gate.py","validate_decision_graph.py","propagate_decision_change.py","runtime_service.py","run_with_timeout.py","validate_runtime_registry.py","new_visual_round.py","record_visual_feedback.py","validate_visual_direction_gate.py","checkpoint.py","validate_budget.py","record_metric.py","export_issues.py"]
for name in required_scripts:
    if not (skill/"scripts"/name).exists(): errs.append("missing script "+name)
for name in ["checkpoint.schema.json","usage-ledger.schema.json"]:
    if not (skill/"schemas"/name).exists(): errs.append("missing schema "+name)
if errs:
    [print("ERROR:",e) for e in errs]; raise SystemExit(1)
print("VALID CODEX BUNDLE")
