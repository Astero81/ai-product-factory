# Changelog

## v2.3 — Codex Edition

- Ported Autonomous Product Factory to native Codex skill/custom-agent layout.
- Added dedicated `work_planner` subagent.
- Added formal Delivery Planning phase and Planning Gate.
- Added explicit WBS / Task Contract / DAG / critical-path decomposition.
- Added re-decomposition on BAD_DECOMPOSITION.
- Added Product Critic planning review.
- Integrated Impeccable into new UI design during DEVELOP, not only final QA.
- Added UI Quality Gate.
- Preserved bounded execution, independent verify/rework, recovery/backtracking, release, and product-learning loops.
- Added current Codex custom agents with role-specific model/reasoning settings.
- Added Impeccable Codex project installer and `/hooks` approval instructions.


## v2.4 — ImageGen Visual Direction Gate

- Added `visual_direction_designer` Codex subagent.
- Added Codex `$imagegen` visual divergence before frontend decomposition.
- Greenfield material UI now generates 3 visual directions by default.
- Each direction includes Style Guide, UI Kit, Key Screens, direction metadata, and reusable prompts.
- Added human Visual Direction Gate: SELECT / REGENERATE / HYBRID / RESTART.
- Added immutable visual rounds and structured feedback protocol.
- Added `new_visual_round.py`, `record_visual_feedback.py`, and `validate_visual_direction_gate.py`.
- Added explicit ImageGen built-in vs API fallback policy.
- Work Planner refuses greenfield frontend decomposition until visual selection is approved.


## v2.5 — Decision-Driven Adaptive Interview

- Added mandatory Execution Mode Gate: AUTONOMOUS vs GUIDED_FULL_INTERVIEW.
- Added `requirements_interviewer` subagent.
- Added `requirements_auditor` independent completeness subagent.
- Added `documentation_builder` derived-documentation subagent.
- Added Decision Register with provenance: USER / AI_AUTONOMOUS / AI_DELEGATED / INFERRED.
- Added Decision Coverage Matrix and Interview Gate.
- Added adaptive branching and stage-aware interview rules.
- Added compact answer batches and option/recommendation contract.
- Added Decision Dependency Graph and downstream invalidation propagation.
- Added scripts for mode, questions, decisions, coverage, interview gate, decision graph, and impact propagation.
- Updated Visual Direction Gate: human-required in Guided mode, AI-owned in Autonomous mode.
- Documentation is now a derived view of authoritative evidence + decisions rather than a competing source of truth.


## v2.6 — Runtime-Managed Autonomous Execution

- Added deterministic Runtime Service Manager.
- Added canonical service registry with PID/port/url/log/owner/consumer state.
- Added service states: DECLARED/STARTING/READY/IN_USE/STOPPING/STOPPED plus failure states.
- Added bounded HTTP/TCP readiness polling.
- Added healthy-service reuse across frontend/QA/UI/integration subagents.
- Added port ownership checks and `PORT_IN_USE_UNOWNED`.
- Added deterministic foreground command timeout helper.
- Added owned-service cleanup and orphan recovery semantics.
- Added Runtime Service Contracts to Delivery Planning.
- Frontend agent now treats `Ready` as PROGRESS and continues instead of waiting for dev-server exit.
- Added runtime registry validation and failure-mode eval cases.
