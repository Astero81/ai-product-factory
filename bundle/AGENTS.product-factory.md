# Autonomous Product Factory — Codex project rules

For substantial product/feature work, use the `autonomous-product-factory` skill.

## Lifecycle
- Do not jump from ambiguous idea directly to code.
- Use Discover → Define → Develop → Delivery Planning → Deliver → Release → Observe.
- For material implementation, do not start coding before Planning Gate PASS.

## Subagents
- Keep the main Codex thread as orchestrator.
- Delegate bounded work to specialized subagents.
- Prefer parallelism for read-heavy work and independent reviews.
- Parallelize writes only across disjoint ownership with stable interfaces.
- Separate author and verifier for material/high-risk work.

## Decomposition
- Use `work_planner` after a solution is selected.
- Produce Task Contracts, dependency DAG, critical path, role assignment, parallelization boundaries, and verification topology.
- Have `product_critic` independently review the plan.
- Validate the DAG before implementation.

## Iteration
- Use bounded Understand → Plan → Act → Observe → Evaluate → Adapt loops.
- Do not repeat the same failed strategy without new evidence.
- Re-plan, reassign, decompose, or backtrack after stagnation.
- `SUBMITTED` is not `DONE`.

## UI
- For substantial UI, use Impeccable during design creation in DEVELOP, not only final polish.
- Freeze a Design Direction Contract before frontend decomposition.
- Require independent UI Quality Gate before release.

## Evidence
- Never invent research, analytics, tests, deployment state, or product impact.
- Never report an unrun check as PASS.

## Release
- Use RELEASED only with authoritative deployment + post-deploy evidence.
- Otherwise use RELEASE_READY, BLOCKED, or STOPPED.


## Human visual direction
- For greenfield material UI, generate multiple visual directions with `$imagegen` before frontend decomposition.
- Require explicit human SELECT / REGENERATE / HYBRID / RESTART decision.
- Do not auto-pass the Visual Direction Gate in autonomous mode.
- Keep generated variants immutable/versioned.
- Treat generated images as concept evidence; normalize into a Design Direction Contract before implementation.


## Execution Mode and adaptive interview
- At the start of every new Initiative/Feature, resolve mode: AUTONOMOUS or GUIDED_FULL_INTERVIEW.
- Do not infer the mode silently.
- In GUIDED mode, ask structured high-value decision questions with meaningful options, recommendation, AI_DECIDE, and CUSTOM.
- Use adaptive branching and 3–7 question batches by default.
- Do not pass Guided interview readiness without Critical/Important coverage = 100%, no blockers/contradictions, and Requirements Auditor PASS.
- In AUTONOMOUS mode, resolve the same decision model internally and record provenance as AI_AUTONOMOUS.
- Treat Decision Register as source of truth; PRD/UX/architecture docs are derived views.
- A changed decision invalidates affected downstream docs/gates/tasks through the Decision Dependency Graph.


## Runtime services
- Never wait indefinitely on long-running dev servers/workers.
- Use `.product-factory/runtime/services.json` and deterministic Runtime Service Manager.
- Once a service reaches READY, continue the task immediately.
- Reuse healthy registered services across frontend/QA/UI/integration agents.
- Do not silently switch ports.
- Do not kill unknown/unregistered user processes.
- Use bounded startup/readiness polling and explicit foreground command/test timeouts.
- Clean up owned services when no longer needed.
