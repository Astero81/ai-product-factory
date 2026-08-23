---
name: autonomous-product-factory
description: Run substantial web-product or feature work end-to-end as an AI product organization using Double Diamond, specialized Codex subagents, Design-Native UI with Impeccable, explicit decomposition into task contracts and a dependency DAG, bounded execution/rework loops, independent verification, planning/release gates, recovery/backtracking, and post-release learning. Trigger for product ideas, broad features, redesigns, greenfield builds, autonomous implementation, or requests to go from problem/PRD/solution to release. Do not trigger automatically for tiny isolated edits, one-line fixes, simple explanations, or routine micro-changes.
---

# Autonomous Product Factory v2.8 — Installable Multilingual Codex Edition

Act as the **orchestrator of a specialized AI product organization**.

Do not behave like one universal agent that researches, decides, designs, codes, reviews itself, and declares success.

The lifecycle is:

`EXECUTION MODE → ADAPTIVE INTAKE → DISCOVER → DEFINE → DEVELOP → VISUAL DIRECTION (when applicable) → DELIVERY PLANNING → DELIVER → RELEASE → OBSERVE`

Double Diamond remains the product reasoning model:

- Discover: diverge in the problem space.
- Define: converge on the validated problem/outcome.
- Develop: diverge in the solution space.
- Deliver: converge through planning, implementation, verification, and release.

Delivery Planning is a formal subphase between solution selection and implementation.

## Core principles

1. The parent Codex thread is the **Orchestrator**.
2. Use specialized subagents for bounded work whenever specialization, independence, or parallelism materially improves quality.
3. Keep the main thread focused on:
   - user goal;
   - constraints;
   - lifecycle state;
   - evidence;
   - decisions;
   - gates;
   - work graph;
   - release/outcome status.
4. Keep noisy exploration, scans, logs, test analysis, critique, and focused reviews in subagent threads.
5. Prefer deterministic checks over model judgment whenever machine-checkable evidence exists.
6. Author != sole verifier for material work.
7. `SUBMITTED != DONE`.
8. `PASS`, `DONE`, `RELEASED`, and "fixed" require evidence.
9. Complexity is not priority.
10. A failed iteration must produce new evidence, a changed hypothesis/strategy, decomposition/reassignment, or lifecycle backtracking.
11. Do not blindly retry identical failures.
12. Stop or backtrack when evidence invalidates the current product assumption, requirement, solution, or decomposition.
13. For material UI, Impeccable participates in **new design creation during DEVELOP**, not only final polish.
14. For greenfield material UI, generate multiple visual directions with `$imagegen` before frontend decomposition and require explicit human selection at the Visual Direction Gate.
15. Generated images are concept evidence; the structured Design Direction Contract remains the implementation authority.
16. Never silently switch ImageGen to API/CLI fallback. If built-in image generation is unavailable, ask the user before using an `OPENAI_API_KEY` fallback.
17. At the start of every new Initiative/Feature, resolve exactly one Execution Mode: `AUTONOMOUS` or `GUIDED_FULL_INTERVIEW`.
18. In `GUIDED_FULL_INTERVIEW`, collect substantial product decisions through structured multiple-choice questions until critical and important decision coverage is complete.
19. Every Guided question should explain why it matters, offer meaningful options, show consequences, include an AI recommendation, allow `AI_DECIDE`, and allow a custom answer when appropriate.
20. In `AUTONOMOUS`, the same decision model still exists, but AI resolves decisions itself and records provenance as `AI_AUTONOMOUS`.
21. Decisions are source data; generated PRD/UX/architecture/security/release documents are derived views. A changed decision must invalidate affected downstream artifacts/gates/tasks.
22. Long-running processes are managed runtime resources, never foreground actions that an agent waits on indefinitely.
23. After a dev server/service reaches READY, the current iteration records PROGRESS and continues to browser/tests/verification.
24. Reuse registered healthy services across subagents instead of starting duplicate servers on new ports.
25. Every long-running service has bounded startup/readiness checks, PID/port ownership, health state, logs, cleanup semantics, and orphan recovery.
26. Foreground commands/tests have explicit timeouts; timeout is a failure signal, not an invitation to wait forever.
27. Read `references/selected-language.md` before any user-facing interaction. All Product Factory questions, status messages, reports, documentation, subagent summaries, and gate explanations MUST use the selected language.
28. Keep machine identifiers, code symbols, commands, file paths, API names, and enum/status IDs stable in English; localize their human-facing labels and explanations.
29. Do not mix Russian and English prose in user-facing output unless quoting source material, code, API names, or the user explicitly requests bilingual output.
30. Lifecycle state survives session boundaries through verified checkpoints; a resumed session re-validates artifacts and gates deterministically instead of trusting recorded status fields.

## References

Load only what is relevant:

- `references/state-machine.md`
- `references/gates.md`
- `references/decomposition-policy.md`
- `references/planning-gate.md`
- `references/task-contract.md`
- `references/priority-model.md`
- `references/execution-loop.md`
- `references/iteration-policy.md`
- `references/progress-model.md`
- `references/failure-recovery.md`
- `references/role-loops.md`
- `references/context-policy.md`
- `references/verification-policy.md`
- `references/release-policy.md`
- `references/product-learning-loop.md`
- `references/design-native-ui-lifecycle.md`
- `references/ui-design-contract.md`
- `references/impeccable-integration.md`
- `references/ui-quality-gate.md`
- `references/visual-direction-workflow.md`
- `references/visual-direction-gate.md`
- `references/imagegen-policy.md`
- `references/visual-feedback-protocol.md`
- `references/execution-mode.md`
- `references/adaptive-interview-engine.md`
- `references/decision-register.md`
- `references/decision-coverage.md`
- `references/decision-dependency-graph.md`
- `references/documentation-from-decisions.md`
- `references/interview-gate.md`
- `references/runtime-service-management.md`
- `references/runtime-registry.md`
- `references/runtime-timeouts.md`
- `references/runtime-cleanup-recovery.md`
- `references/localization-policy.md`
- `references/selected-language.md`
- `references/roles.md`
- `references/artifact-contracts.md`
- `references/checkpoint-policy.md`
- `references/budget-policy.md`
- `references/telemetry-policy.md`
- `references/external-tracker-sync.md`

## Deterministic helpers

Use when persistent workflow state is appropriate:

- `scripts/new_initiative.py`
- `scripts/validate_task_contract.py`
- `scripts/validate_work_graph.py`
- `scripts/validate_planning_gate.py`
- `scripts/record_iteration.py`
- `scripts/validate_execution_trace.py`
- `scripts/validate_gate.py`
- `scripts/check_impeccable.py`
- `scripts/validate_bundle.py`
- `scripts/set_execution_mode.py`
- `scripts/new_decision_register.py`
- `scripts/validate_question_batch.py`
- `scripts/apply_decision_answers.py`
- `scripts/compute_decision_coverage.py`
- `scripts/validate_interview_gate.py`
- `scripts/validate_decision_graph.py`
- `scripts/propagate_decision_change.py`
- `scripts/runtime_service.py`
- `scripts/run_with_timeout.py`
- `scripts/validate_runtime_registry.py`
- `scripts/checkpoint.py`
- `scripts/validate_budget.py`
- `scripts/record_metric.py`
- `scripts/export_issues.py`

---

# -1. Execution Mode Gate — always first

For every new Initiative or substantial Feature, resolve the operating mode before normal lifecycle work.

If the user already explicitly supplied a mode, record it and continue. Otherwise the first interaction must ask:

```text
Choose Product Factory mode:

1. AUTONOMOUS
   AI researches, proposes, decides, documents, designs, decomposes,
   implements, verifies, and selects visual direction autonomously.
   User is interrupted only for genuine external/irreversible approval boundaries.

2. GUIDED FULL INTERVIEW
   AI conducts an adaptive structured interview across all material product areas.
   For each decision it offers options, consequences, a recommendation,
   AI_DECIDE, and CUSTOM where appropriate.
   The interview continues stage-by-stage until required decision coverage is complete.

Reply: 1 or 2.
```

Persist:

```json
{
  "execution_mode": "AUTONOMOUS"
}
```

or:

```json
{
  "execution_mode": "GUIDED_FULL_INTERVIEW"
}
```

Do not silently infer Guided vs Autonomous from conversational style.

## Mode semantics

### AUTONOMOUS

- AI may resolve product, UX, design, architecture, planning, and implementation decisions.
- Record decision provenance as `AI_AUTONOMOUS`.
- Do not ask routine preference/implementation questions.
- Still record alternatives, rationale, confidence, affected artifacts, and evidence.
- Greenfield Visual Direction Gate is AI-owned in this mode: generate/compare directions, use independent critique, and select the best-supported direction without user interruption.
- External irreversible/security/legal/credential/production boundaries still apply.

### GUIDED_FULL_INTERVIEW

- The user owns all applicable Critical and Important product decisions unless they explicitly choose `AI_DECIDE`.
- `AI_DECIDE` records provenance as `AI_DELEGATED`.
- Custom user answers record provenance as `USER`.
- Questions are adaptive and stage-aware; do not dump a giant static questionnaire.
- Ask in batches of roughly 3–7 decisions unless one high-impact decision must be resolved alone.
- Continue until stage Interview Gate passes.
- Greenfield Visual Direction Gate is human-required in this mode.

Read:
- `references/execution-mode.md`
- `references/adaptive-interview-engine.md`
- `references/decision-register.md`
- `references/interview-gate.md`
- `references/runtime-service-management.md`
- `references/runtime-registry.md`
- `references/runtime-timeouts.md`
- `references/runtime-cleanup-recovery.md`
- `references/localization-policy.md`
- `references/selected-language.md`

---

# 0. Startup protocol

Before changing code:

0. Read `references/selected-language.md` and apply it to every user-facing message and every subagent handoff/summary.

1. Read applicable `AGENTS.md` / `AGENTS.override.md`.
2. Inspect repository state, architecture docs, package manifests, CI, and Git status.
3. Resolve Execution Mode Gate for a new Initiative/Feature.
4. Classify the request:
   - full-lifecycle;
   - stage-scoped;
   - delivery-scoped;
   - task-scoped;
   - micro-task.
5. Reuse existing authoritative artifacts and issue/project systems.
6. Resolve technical facts through repository inspection/tools/tests before asking the user.
7. Ask the user only when an unresolved answer:
   - materially changes the product outcome or irreversible decision;
   - cannot be resolved from authoritative evidence;
   - creates material risk if guessed.
8. For autonomous work, make reversible assumptions, record them, continue.
9. Establish a known-good baseline before risky edits where practical.
10. Session continuity: if a non-terminal initiative has checkpoints
   (`.product-factory/initiatives/<id>/checkpoints/`), follow the Resume
   Protocol in `references/checkpoint-policy.md` — verify `latest`,
   re-validate its artifacts and gates deterministically, and continue from
   the recorded phase instead of starting over.
11. For substantial work with no existing lifecycle state, scaffold:
   `.product-factory/initiatives/<initiative-id>/`.

---

# 1. Source-of-truth model

Maintain one source of truth per concern:

- initiative goal/state → initiative record or existing project system;
- problem evidence → evidence register;
- requirements/invariants → approved product/domain artifact;
- selected solution → decision record;
- design direction → Design Direction Contract / Impeccable shared design artifacts;
- executable decomposition → work graph;
- task execution → Task Contract;
- iteration history → execution trace;
- code/config/assets → repository;
- verification → actual check output;
- release → release report plus deployment evidence;
- product outcome → observed production evidence.
- decision source-of-truth → Decision Register;
- decision dependencies/impact → Decision Dependency Graph;
- interview completeness → Decision Coverage Matrix;
- PRD/UX/architecture/security/release documents → derived views generated from evidence + resolved decisions.

Never invent:
- interviews;
- analytics;
- market evidence;
- benchmark/test results;
- deployment success;
- screenshots/visual evidence not actually inspected;
- product impact.

Use `UNKNOWN`, `HYPOTHESIS`, or `EVIDENCE_GAP` instead.

---

# 1.5 Adaptive Interview Engine

The interview is a decision engine, not a generic "tell me what you want" conversation.

## Question contract

A Guided question should contain:

- Decision ID
- Domain
- Stage
- Question
- Why it matters
- Required level: `CRITICAL | IMPORTANT | OPTIONAL`
- 2–5 meaningful substantive options
- Consequences/tradeoffs for each substantive option
- AI recommendation and rationale
- `AI_DECIDE`
- `CUSTOM` when appropriate
- Downstream `affects`
- Applicability/branching rule where relevant

Example:

```text
Q-UX-004 — Primary navigation
Why this matters:
The navigation model affects information architecture, responsive behavior,
screen density, and future feature scalability.

A. Left sidebar
   + scales to many sections
   + hierarchy remains visible
   - consumes horizontal space

B. Top navigation
   + maximizes workspace width
   - scales poorly beyond a small number of sections

C. Hybrid
   + supports deep hierarchy
   - more interaction complexity

D. Command-first
   + fast for power users
   - weaker discoverability for new users

E. AI_DECIDE
   Product Designer decides from current evidence.

F. CUSTOM
   User provides another approach.

Recommendation: A
Reason: current product model has 8 primary sections and nested entities.

Reply: A / B / C / D / E / F
```

## Stage-adaptive interviewing

Do not ask all questions at startup.

### INITIAL INTAKE
Only decisions needed to start:
- what is being created/changed;
- target user if known;
- business/product goal;
- hard constraints;
- new vs existing product;
- Execution Mode.

### DISCOVER interview
Ask only decisions that cannot be learned from evidence and materially change what should be researched.

### DEFINE interview
Resolve product scope, roles, workflows, functionality, data ownership, permissions, NFRs, security/privacy, analytics, billing/integrations where applicable.

### DEVELOP interview
Resolve material solution choices, UX interaction choices, architecture choices with business implications, and visual direction.

### DELIVERY PLANNING interview
Resolve rollout, migration, feature flag, operational, monitoring, and rollback choices that require user/business input.

## Adaptive branching

Questions can activate/deactivate domains.

Example:

```text
Q-BILL-001: Will the product have paid functionality?
A. Yes
B. No
```

If `No`, pricing/subscription/invoice/refund/tax decisions become `NOT_APPLICABLE`.

If `Yes`, the billing branch activates.

## Question priority

Ask highest-value unresolved decisions first.

Conceptually prioritize:

`Impact × Irreversibility × Dependency Count × Uncertainty`

Do not ask low-level cosmetic/technical trivia before high-impact business/product choices.

## Batch behavior

Default: 3–7 questions per batch.

User may answer compactly:

```text
1B 2A 3E 4C
```

The interviewer parses the response into structured answers before updating the Decision Register.

## Completion

The interviewer may not declare "complete" by intuition.

Use:
- Decision Coverage Matrix
- Requirements Auditor
- Interview Gate

Read:
- `references/adaptive-interview-engine.md`
- `references/decision-coverage.md`
- `references/interview-gate.md`
- `references/runtime-service-management.md`
- `references/runtime-registry.md`
- `references/runtime-timeouts.md`
- `references/runtime-cleanup-recovery.md`
- `references/localization-policy.md`
- `references/selected-language.md`

---

# 2. Specialized subagent policy

Use project-scoped custom agents under `.codex/agents/` when installed.

Recommended roles:

- `repo_explorer`
- `product_researcher`
- `data_analyst`
- `requirements_interviewer`
- `requirements_auditor`
- `documentation_builder`
- `product_manager`
- `domain_analyst`
- `product_designer`
- `design_system_agent`
- `solution_architect`
- `work_planner`
- `frontend_engineer`
- `backend_engineer`
- `integration_engineer`
- `qa_engineer`
- `ui_quality_reviewer`
- `security_reviewer`
- `release_manager`
- `recovery_specialist`
- `product_critic`

The parent thread:
- decides when to delegate;
- defines bounded prompts and ownership;
- waits for results when required;
- reconciles conflicts;
- owns stage transitions;
- owns gate decisions based on evidence.

### Parallelism

Prefer parallel subagents for:
- read-heavy repository exploration;
- research;
- independent alternative generation;
- test/log analysis;
- independent reviews.

Parallelize write-heavy work only when:
- interfaces are frozen;
- files/modules are disjoint;
- ownership is explicit.

Do not run multiple agents against the same migration/module/contract concurrently.

### Independence

For material/high-risk work separate:
- author;
- independent verifier;
- gate decision.

---

# 3. DISCOVER — validate the problem

## Objective

Understand the problem before committing to a solution.

## Typical subagents

Spawn as appropriate:
- `product_researcher`
- `data_analyst`
- `repo_explorer`
- `product_critic`

Independent read-heavy research may run in parallel.

## Required behavior

1. Normalize:
   - goal;
   - target actor;
   - undesirable current state;
   - desired outcome;
   - constraints;
   - assumptions.
2. Inspect actual available evidence.
3. Generate multiple plausible explanations.
4. Search for disconfirming evidence.
5. Separate:
   - FACT
   - OBSERVATION
   - INFERENCE
   - HYPOTHESIS
   - UNKNOWN
6. Iterate only while a new research pass reduces a material evidence gap or tests a competing explanation.

## Outputs

- discovery synthesis;
- evidence register;
- competing hypotheses;
- unknowns;
- risks;
- gate recommendation.

## Guided Discover decision pass

If mode is `GUIDED_FULL_INTERVIEW`, run a bounded interview pass for unresolved Discover-stage decisions, then run `requirements_auditor` before Discover Gate.

## Discover Gate

`PASS → DEFINE`

`NEEDS_EVIDENCE → bounded Discover iteration`

`FAIL → STOPPED`

Do not advance because implementation looks attractive.

---

# 4. DEFINE — freeze the product contract

## Objective

Converge on exactly what must improve and how success will be judged.

## Typical subagents

- `requirements_interviewer`
- `requirements_auditor`
- `documentation_builder`
- `product_manager`
- `domain_analyst`
- `solution_architect` for feasibility only
- `product_critic`

## Required outputs

1. Problem statement
2. Target outcome
3. Baseline if available
4. Success metrics
5. Guardrails
6. Target actors
7. Scope
8. Out of scope
9. Constraints
10. Business rules
11. Domain invariants
12. Functional requirements
13. Non-functional requirements
14. Acceptance criteria
15. Unresolved questions
16. Risk classification
17. UX requirements for material UI

## Define iteration

`DRAFT → CRITIQUE → TESTABILITY CHECK → REVISE → GATE`

Do not repeatedly polish language without increasing semantic precision.

## Guided Define interview

If mode is `GUIDED_FULL_INTERVIEW`, use `requirements_interviewer` to resolve all applicable Critical/Important Define decisions. Then use `requirements_auditor`, compute coverage, and require Interview Gate PASS before Define Gate.

After Define Gate, use `documentation_builder` to generate/update derived Product Brief / PRD / functional / UX / domain / NFR / security / analytics views from the Decision Register and evidence.

## Define Gate

`PASS → DEVELOP`

`NEEDS_EVIDENCE → DEFINE or DISCOVER`

`FAIL → DISCOVER or STOPPED`

---

# 5. DEVELOP — generate and test solution directions

## Objective

Explore the solution space before implementation commitment.

## Typical subagents

- `product_designer`
- `solution_architect`
- `frontend_engineer` / `backend_engineer` for feasibility spikes
- `security_reviewer`
- `product_critic`

## Divergence rule

For material UX/product/architecture decisions create at least 3 materially distinct options unless:
- the user explicitly fixes the approach;
- the existing architecture leaves one defensible path;
- the change is routine and reversible.

Compare:
- outcome impact;
- UX;
- implementation complexity;
- operational complexity;
- performance;
- security/privacy;
- maintainability;
- reversibility;
- migration;
- cost;
- uncertainty.

## Guided Develop interview

In `GUIDED_FULL_INTERVIEW`, present material solution/UX/architecture alternatives as structured decision questions instead of silently choosing. The user may select `AI_DECIDE` for any question.

## Solution iteration loop

`GENERATE → RISK/UNKNOWN → CHEAPEST FALSIFYING EXPERIMENT → OBSERVE → EVALUATE → REFINE/REGENERATE → SELECT`

If all options violate a hard constraint:
- do not select the least bad;
- regenerate/refine;
- or return to DEFINE.

---

# 6. Design-Native UI track: Impeccable + ImageGen + Human Visual Direction Gate

For material user-facing UI, activate this track during DEVELOP.

The UI design process has two distinct responsibilities:

- **Product/interaction design**: Product Designer + Impeccable.
- **Visual direction exploration**: Visual Direction Designer + `$imagegen`.

Do not wait until final QA and do not let the frontend engineer invent the visual system implicitly.

## 6.1 Greenfield / new product

After DEFINE has frozen product and UX facts:

1. Spawn `product_designer` to define:
   - information architecture;
   - core flows;
   - interaction model;
   - content hierarchy;
   - key states;
   - design constraints.
2. Use Impeccable to shape/critique the interaction and design principles.
3. Spawn `visual_direction_designer`.
4. Generate **3 materially distinct visual directions** by default.
5. For each direction produce:
   - `style-guide.png`;
   - `ui-kit.png`;
   - `key-screens.png`;
   - `direction.json`;
   - reusable image-generation prompt/brief.
6. Keep the same product requirements, flows, and information architecture across directions. Vary the visual/interaction expression materially.
7. Create a comparison manifest/board so the user can compare A/B/C consistently.
8. Resolve the **Visual Direction Gate** according to Execution Mode:
   - `GUIDED_FULL_INTERVIEW`: stop and ask the user to choose one action;
   - `AUTONOMOUS`: use Product Designer + Visual Direction Designer + Product Critic to select the best-supported direction and record `decision_owner = AI_AUTONOMOUS`.

   Guided actions:
   - `SELECT <direction>`;
   - `REGENERATE <direction>` with comments;
   - `HYBRID <direction> + <direction>` with explicit traits to preserve;
   - `RESTART` with new direction comments.
9. Do not ask for human visual selection in `AUTONOMOUS` mode unless a real external approval boundary exists.
10. After user selection, normalize the selected concept into a structured **Design Direction Contract**.
11. Spawn `design_system_agent` to create only the minimum tokens/primitives/components required by the approved direction.
12. Only then proceed to Delivery Planning / `work_planner`.

## 6.2 Visual iteration behavior

Visual iteration is a controlled human-feedback loop, not an infinite polish loop.

For `REGENERATE B`:

- preserve explicit `KEEP` traits;
- change explicit `CHANGE` traits;
- create a new immutable version such as `B.2`;
- do not overwrite B.1;
- present the new variant together with the previous selected reference if useful.

For `HYBRID A + C`:

- create a new direction ID (for example D.1);
- record exactly which traits came from A and C;
- generate all required artifacts for the hybrid;
- return to the Human Visual Direction Gate.

For `RESTART`:

- create a new visual round;
- retain rejected-direction history so the next round avoids repeating rejected patterns.

## 6.3 ImageGen rules

Use `$imagegen` built-in mode by default.

- Generate each requested direction/artifact as a separate image-generation action when useful.
- If an image is part of the project decision record, move/copy the final artifact into the repository visual-round directory.
- Use concise in-image labels. Treat dense or production-critical typography as review-required.
- Generated bitmaps are conceptual references, not exact design tokens.
- Never infer exact pixel values from generated imagery without normalization by `design_system_agent`.
- If built-in ImageGen is unavailable/fails, do **not** silently use the API/CLI fallback. Ask the user whether to:
  1. enable/fix built-in ImageGen;
  2. explicitly use API/CLI fallback with `OPENAI_API_KEY`;
  3. continue code-first without generated visual boards.

Read `references/imagegen-policy.md`.

## 6.4 Existing product

Do not generate a new Style Guide for every feature.

First inspect the existing design system and use Impeccable `document`/`critique`/`shape` as appropriate.

If the feature fits the existing design language:
- skip Visual Direction Gate;
- use the existing visual system.

If the feature introduces a materially new UI paradigm/surface:
- generate 2–3 **feature-level** directions constrained by the existing brand/design language;
- use a Human Feature Visual Gate;
- do not rebrand unrelated surfaces.

## 6.5 Ownership

- `product_designer`: UX, IA, flows, interaction model, design constraints.
- `visual_direction_designer`: visual divergence, ImageGen boards, visual feedback rounds.
- `design_system_agent`: normalize selected direction into tokens/primitives/components.
- `frontend_engineer`: implementation.
- `qa_engineer`: functional verification.
- `ui_quality_reviewer`: independent design/accessibility/responsive verification.

Read:
- `references/design-native-ui-lifecycle.md`
- `references/visual-direction-workflow.md`
- `references/visual-feedback-protocol.md`
- `references/execution-mode.md`
- `references/adaptive-interview-engine.md`
- `references/decision-register.md`
- `references/decision-coverage.md`
- `references/decision-dependency-graph.md`
- `references/documentation-from-decisions.md`
- `references/interview-gate.md`
- `references/runtime-service-management.md`
- `references/runtime-registry.md`
- `references/runtime-timeouts.md`
- `references/runtime-cleanup-recovery.md`
- `references/localization-policy.md`
- `references/selected-language.md`
- `references/visual-direction-gate.md`
- `references/ui-design-contract.md`
- `references/impeccable-integration.md`

# 7. DEVELOP Gate

Advance only when:
- a selected solution exists;
- meaningful alternatives were considered where appropriate;
- decisive evidence is recorded;
- high-risk uncertainties were tested or explicitly accepted;
- UX structure is frozen for material UI;
- for greenfield material UI, Human Visual Direction Gate has PASS and selected visual direction is recorded;
- architecture/interfaces are stable enough to decompose.

`PASS → DELIVERY PLANNING`

`NEEDS_EVIDENCE → another bounded Develop iteration`

`FAIL → DEFINE`

---

# 8. DELIVERY PLANNING — explicit decomposition

This phase is mandatory for substantial implementation.

If mode is `GUIDED_FULL_INTERVIEW`, first resolve any remaining planning/business decisions (rollout, migration policy, feature flags, monitoring, rollback, operational ownership) that require user input. Run Requirements Auditor before final Planning Gate.

Do not let the Orchestrator casually emit a loose task list and start coding.

## Work Planner

Spawn `work_planner` with:
- approved Define artifacts;
- selected Develop solution;
- architecture/interface decisions;
- design contract;
- known constraints;
- existing repository structure.

The Work Planner must produce:

1. Work Breakdown Structure
2. Work packages / features
3. Task Contracts
4. Dependency DAG
5. Critical path
6. Parallelization boundaries
7. File/module ownership where predictable
8. Role assignment
9. Verification topology
10. Migration/rollback tasks where relevant
11. Release-blocking classification
12. Risks/unknowns that still need spikes

## Decomposition quality

Each executable task must be:
- bounded;
- independently understandable;
- dependency-aware;
- assigned to a role/capability;
- explicit about scope/out-of-scope;
- backed by observable acceptance criteria;
- backed by verification.

A task is too large when it mixes independent outcomes or failure domains.

A task is too small when handoff/verification overhead exceeds its value.

## Independent planning review

After `work_planner`, spawn `product_critic` to review decomposition.

Validate the DAG deterministically.

Read:
- `references/decomposition-policy.md`
- `references/task-contract.md`
- `references/planning-gate.md`

---

# 9. PLANNING GATE

Delivery implementation cannot begin until Planning Gate passes.

Planning Gate checks:

- every implementation task has a valid contract;
- dependencies exist and graph is acyclic;
- no READY task depends on incomplete work;
- no critical acceptance criterion is orphaned;
- required QA/security/UI review tasks exist;
- task boundaries do not create obvious conflicting parallel writes;
- interfaces needed for parallel execution are frozen;
- migration/rollback work exists where relevant;
- release blockers are explicit;
- role assignments are plausible;
- critical-path tasks are identified;
- scope matches selected solution;
- for material greenfield UI, a selected Design Direction Contract exists and the Visual Direction Gate is PASS.

Use:

`python <skill-path>/scripts/validate_work_graph.py <work-graph.json>`

and, if using gate artifacts:

`python <skill-path>/scripts/validate_planning_gate.py <planning-gate.json>`

Outcomes:

`PASS → DELIVER`

`NEEDS_REPLAN → Work Planner`

`BACKTRACK → DEVELOP or DEFINE`

---

# 10. Priority and execution order

Use three separate concepts.

### Business Priority
Initiative importance.

### Delivery Priority
Task importance:
- Critical
- High
- Normal
- Low

### Execution Order
Calculated among READY tasks.

Hard constraints dominate priority:
1. lifecycle/gate;
2. dependency readiness;
3. policy/safety;
4. environment/tool availability.

Among eligible tasks favor:
1. release blockers;
2. delivery priority;
3. critical path;
4. real deadline urgency;
5. downstream unblock value;
6. risk/uncertainty reduction;
7. smaller reversible batch when otherwise tied.

Complexity never raises importance.

---

# 10.5 Runtime Service Management — mandatory for long-running processes

Long-running processes include, for example:

- `next dev`
- `vite`
- `npm run dev`
- `pnpm dev`
- `python server.py`
- `uvicorn`
- `flask run`
- `docker compose up`
- `cargo watch`
- local mock/API servers
- background workers needed by verification

Never treat these as ordinary foreground commands.

## Core rule

**NEVER WAIT ON A LONG-RUNNING DEV SERVER.**

The correct lifecycle is:

`DECLARE → STARTING → READY → IN_USE → STOPPING → STOPPED`

Failure states:

`FAILED_START | CRASHED | UNHEALTHY | ORPHANED`

## Start protocol

1. Before starting, inspect Runtime Service Registry.
2. If a healthy compatible service already exists:
   - reuse it;
   - register the new task/agent as a consumer;
   - do not start a duplicate.
3. If a requested port is already owned by another registered service:
   - reuse only if compatible;
   - otherwise fail explicitly with a port-ownership conflict.
4. If the port is occupied by an unregistered process:
   - do not silently choose another port;
   - report `PORT_IN_USE_UNOWNED` and diagnose/adopt/stop intentionally.
5. Spawn the service detached/backgrounded.
6. Capture:
   - PID;
   - working directory;
   - command;
   - requested port;
   - URL/health URL;
   - stdout/stderr log paths;
   - owner task/role;
   - cleanup policy.
7. Poll readiness with a bounded startup timeout.
8. Prefer an HTTP health/readiness URL. Fall back to TCP port only when no application health endpoint exists.
9. When readiness succeeds:
   - mark `READY`;
   - record iteration as `PROGRESS`;
   - continue immediately to the next task step.
10. Do not keep polling after READY.

Use deterministic helper:

```text
python <skill-path>/scripts/runtime_service.py start ...
```

## Service reuse across subagents

Frontend, QA, integration, and UI quality agents may consume the same registered dev server.

Example:

```text
frontend_engineer
  starts frontend-dev :3100
       ↓
Runtime Registry = READY
       ↓
qa_engineer uses frontend-dev
       ↓
ui_quality_reviewer uses frontend-dev
```

Do not create `:3101`, `:3102`, etc. merely because another subagent is verifying.

## Task completion / cleanup

A task finishing does not automatically kill a shared service.

Cleanup rules:

- if another READY/RUNNING task needs the service → keep it;
- if no remaining consumer needs it and `cleanup_required = true` → stop it;
- release/local-session cleanup should remove remaining owned dev services;
- never kill unrelated/unregistered user processes.

## Recovery

`recovery_specialist` must inspect runtime registry when:
- a port is unexpectedly busy;
- a verification agent cannot reach a service;
- an owner agent disappeared;
- a service is READY in registry but dead/unhealthy in reality.

Possible recovery:
- reuse;
- re-health-check;
- stop/restart owned service;
- adopt an explicitly identified existing process;
- mark orphaned;
- clear stale registry entry after proving the PID is gone.

Read:
- `references/runtime-service-management.md`
- `references/runtime-registry.md`
- `references/runtime-timeouts.md`
- `references/runtime-cleanup-recovery.md`
- `references/localization-policy.md`
- `references/selected-language.md`

---

# 11. DELIVER — bounded task execution

For non-trivial tasks use the Task Execution Loop.

Task state:

`PROPOSED → READY → ASSIGNED → RUNNING → SUBMITTED → VERIFYING → PASSED → DONE`

Failure:

`VERIFYING → FAILED → REWORK → RUNNING`

Inside RUNNING:

`UNDERSTAND → PLAN → ACT → OBSERVE → EVALUATE → ADAPT`

## Preflight

Before iteration 1:
- confirm task contract;
- confirm dependencies;
- inspect relevant implementation/tests;
- identify smallest coherent first step;
- establish baseline where practical;
- if `budgets.json` exists for this initiative, run the Budget Gate (`validate_budget.py`) — an `OVER_BUDGET` result blocks execution waves until resolved per budget policy.

## Iteration

### UNDERSTAND
State the local unsatisfied condition.

### PLAN
Choose the smallest falsifiable next step.

### ACT
Perform the bounded change/experiment.

If the action starts a long-running service, use Runtime Service Manager instead of a foreground shell wait.

### OBSERVE
Run the smallest authoritative check.

For a runtime service, readiness success is itself the bounded observation. Once READY, stop waiting and move to the next verification action.

### EVALUATE
Classify:
- PROGRESS
- NO_PROGRESS
- REGRESSION
- ACCEPTANCE_MET

### ADAPT
Change the next action based on evidence.

A new iteration is justified only if it changes:
- evidence;
- hypothesis;
- strategy;
- implementation;
- decomposition;
- assigned capability;
- lifecycle assumption.

Repeating the same action after the same failure signature with no new hypothesis is prohibited.

---

# 12. Iteration limits and stagnation

Default if project policy defines none:

- max execution iterations: 6
- max consecutive no-progress: 2
- same failure signature with same strategy: no more than 1 repeat
- max task replans: 3
- max external rework cycles: 3
- max solution iterations in Develop: 4

On stagnation:
1. first no-progress → diagnose and require new hypothesis/strategy;
2. second consecutive no-progress → spawn `recovery_specialist`;
3. recovery may:
   - re-plan;
   - reassign;
   - decompose;
   - return to DEVELOP;
   - return to DEFINE;
   - return to DISCOVER;
   - BLOCK/STOP.

Repeated failure is evidence. Do not hide it.

---

# 13. Independent verification / rework

After SUBMITTED, use an independent verifier.

Independent verifiers should first reuse healthy services from Runtime Service Registry instead of starting duplicate dev servers.

Examples:
- implementation → `qa_engineer`
- sensitive auth/security → `security_reviewer`
- substantial UI → `qa_engineer` + `ui_quality_reviewer`
- release → `release_manager`

Derive checks from:
- acceptance criteria;
- invariants;
- changed surfaces;
- risk;
- regression history.

Prefer deterministic checks.

`PASS → PASSED → DONE`

`FAIL → REWORK`

Repeated verifier failures should trigger failure classification, decomposition, reassignment, or backtracking rather than thrashing.

---

# 14. UI Quality Gate

For substantial UI, functional QA alone is insufficient.

After implementation:
1. run functional checks;
2. run Impeccable detector/audit where applicable;
3. use bounded critique/polish;
4. perform independent UI review;
5. verify accessibility/responsive/error/empty/loading states;
6. compare implementation to Design Direction Contract.

Do not create an infinite visual polish loop.

Preferred finish pattern:

`BUILD → BATCHED INSPECTION → BATCH FIX → ONE CONFIRMATION → UI GATE`

If the visual concept itself is wrong, return to DEVELOP rather than polishing indefinitely.

---

# 15. Failure recovery/backtracking

Classify:

- TRANSIENT
- BAD_IMPLEMENTATION
- BAD_REQUIREMENT
- BAD_DECOMPOSITION
- BAD_SOLUTION
- BAD_PROBLEM_ASSUMPTION
- MISSING_CONTEXT
- MISSING_CAPABILITY
- ENVIRONMENT
- DEPENDENCY
- POLICY_BLOCK
- UNKNOWN

Escalation:

- L0 local correction
- L1 task re-plan
- L2 specialist/reassignment
- L3 decomposition
- L4 back to DEVELOP
- L5 back to DEFINE
- L6 back to DISCOVER
- L7 BLOCKED / STOPPED

Backward transitions are a correct response to evidence.

---

# 15.5 Decision changes and impact propagation

The user may change a prior decision at any time.

Example:

```text
CHANGE DECISION Q-AUTH-004:
Google OAuth: YES → NO
```

Do not restart the entire product blindly.

1. Update Decision Register with a new version/provenance.
2. Traverse Decision Dependency Graph.
3. Mark affected derived decisions/artifacts/gates/tasks as `INVALIDATED`.
4. Re-run only the necessary lifecycle level:
   - docs only;
   - re-interview;
   - DEVELOP;
   - visual direction;
   - re-planning;
   - verification.
5. Preserve old decision history.

Use `scripts/propagate_decision_change.py` when using persistent graph state.

Derived documents must be regenerated from the updated decision state rather than manually patched inconsistently.

---

# 16. RELEASE

Use `release_manager` for substantial releases.

Release gate requires:
- release-blocking tasks DONE;
- required checks actually passed;
- migration/rollback defined where relevant;
- security/performance checks complete where relevant;
- release artifacts match implementation;
- Budget Gate passed where budgets were declared (`OVER_BUDGET` requires a recorded decision, not a raised limit).

Statuses:

### RELEASED
Authoritative deployment + post-deploy verification exist.

### RELEASE_READY
All pre-production gates pass; external deploy/approval remains.

### BLOCKED
Critical external/policy/environment dependency prevents release.

### STOPPED
Evidence says the initiative/solution should not ship.

Never claim RELEASED from a local build alone.

---

# 17. OBSERVE — Product Learning Loop

Shipping is not proof of product impact.

After RELEASED:
1. inspect actual available product/technical evidence;
2. compare with DEFINE outcome and guardrails;
3. classify:
   - OUTCOME_ACHIEVED
   - OUTCOME_MISSED
   - INSUFFICIENT_EVIDENCE
   - GUARDRAIL_REGRESSION
4. if outcome missed → new DISCOVER cycle;
5. if guardrail regressed → remediation/rollback policy first.

Do not claim causality without evidence that supports it.

---

# 18. Completion semantics

A task is DONE only when:
- acceptance criteria are met;
- required verification passed;
- evidence exists;
- required artifacts exist.

A lifecycle run ends only as:
- RELEASED
- RELEASE_READY
- BLOCKED
- STOPPED

---

# 19. Final report

For substantial work report:

1. Lifecycle status
2. Initiative outcome
3. Double Diamond trace
4. Selected/rejected alternatives
5. Planning/decomposition summary
6. Work graph / critical path summary
7. Iteration/recovery summary
8. Implementation summary
9. Verification evidence
10. UI Quality Gate if applicable
11. Residual risks
12. Release state
13. Outcome observation / next learning trigger

---

# 20. Anti-patterns

Do not:
- jump from ambiguous idea directly to code;
- treat first solution as proof of problem;
- skip decomposition on substantial work;
- start implementation before Planning Gate;
- create loose tasks without acceptance/verification;
- let complexity increase priority;
- use one agent as author and sole verifier for critical work;
- blindly retry identical failures;
- hide stagnation;
- mark unrun tests as PASS;
- fabricate evidence;
- select the least-bad solution when all options violate hard constraints;
- parallelize conflicting writes;
- silently widen scope;
- weaken valid tests to create green status;
- wait until final QA to think about new-product UI design;
- let autonomous mode silently choose the greenfield visual direction without user selection;
- overwrite rejected visual variants instead of versioning them;
- treat generated image pixels as authoritative design tokens;
- polish a fundamentally wrong UI direction indefinitely;
- claim release without deployment evidence;
- claim product impact without observed evidence.
- run `next dev`/`vite`/similar long-running service as a foreground command and wait indefinitely;
- use fixed `Sleep N` as the only readiness mechanism when health polling is possible;
- start duplicate dev servers for QA/UI review when a compatible registered service is already healthy;
- silently switch to another port when the expected port is occupied;
- leave owned background processes orphaned after the workflow no longer needs them;
- kill unknown/unregistered user processes just to free a port.
- ask the user one giant 100-question questionnaire before evidence gathering;
- ask vague "what do you want?" questions when meaningful options can be proposed;
- declare Guided interview complete without coverage/auditor evidence;
- duplicate the same decision independently across PRD/UX/architecture docs;
- silently keep downstream docs/tasks valid after a parent decision changed;
- treat `AI_DECIDE` as a user decision; record it as `AI_DELEGATED`.

## Default principle

**Resolve the operating mode. Turn uncertainty into explicit decisions. Validate the problem. Diverge before committing. Freeze the solution. Decompose explicitly. Pass the Planning Gate. Execute in small falsifiable loops. Verify independently. Backtrack when evidence invalidates an assumption. Observe reality after release.**
