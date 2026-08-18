# Autonomous Product Factory v2.6 — Codex Edition

AI-native product-development workflow for Codex.

## Includes

- Double Diamond: Discover → Define → Develop → Deliver
- formal Delivery Planning subphase
- dedicated `work_planner` subagent
- Planning Gate before implementation
- Task Contracts + dependency DAG + critical path
- specialized Codex subagents
- bounded task execution/rework loops
- recovery/backtracking
- independent QA/security/UI verification
- Design-Native UI workflow
- Impeccable integrated during new UI design, implementation, and UI Quality Gate
- Codex `$imagegen` visual-direction generation before frontend planning
- 3 greenfield Style Guide + UI Kit + Key Screens directions by default
- Human Visual Direction Gate with SELECT / REGENERATE / HYBRID / RESTART
- release gate
- post-release Product Learning Loop

## Native Codex layout

```text
.agents/
  skills/
    autonomous-product-factory/
      SKILL.md
      references/
      scripts/
      assets/
      schemas/

.codex/
  agents/
    work-planner.toml
    product-designer.toml
    solution-architect.toml
    ...
  config.toml
```

## Windows

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\install-codex.ps1 -Target "D:\Projects\YOUR-PROJECT"
```

## macOS/Linux

```bash
./install-codex.sh /path/to/YOUR-PROJECT
```

## After installation

Restart Codex if it is already running.

Because Impeccable installs a Codex project hook, open Codex and run:

```text
/hooks
```

Approve the Impeccable project hook.

Then invoke the factory with:

```text
/skills
```

or:

```text
$autonomous-product-factory
```

Example:

```text
Use $autonomous-product-factory.

Goal:
Build [product/feature].

Run the full lifecycle autonomously.

Use specialized subagents.
After the solution is selected, use work_planner for explicit decomposition.
Do not implement before Planning Gate PASS.
For material UI, use Impeccable during DEVELOP before frontend implementation.
Use bounded progress-aware execution loops.
Use independent verification before DONE.
Backtrack when evidence invalidates the problem, requirement, solution, or decomposition.
```


## New in v2.6 — Human Visual Direction Loop

For a new product with material UI, Codex now stops before implementation and generates multiple human-comparable visual directions using `$imagegen`.

Default output per direction:

```text
style-guide.png
ui-kit.png
key-screens.png
direction.json
prompt.md
```

The user chooses:

```text
SELECT B
REGENERATE B + comments
HYBRID A + C + trait mapping
RESTART + new direction
```

Frontend decomposition does not begin until `VISUAL_DIRECTION_GATE = PASS`.

If built-in ImageGen is unavailable, the factory must not silently switch to an API-billed fallback. It asks the user whether to enable ImageGen, explicitly use the API fallback, or continue code-first.


## New in v2.6 — Decision-Driven Product Factory

Every new Initiative/Feature starts with:

```text
1. AUTONOMOUS
2. GUIDED FULL INTERVIEW
```

### AUTONOMOUS
AI resolves and documents product/design/architecture/planning decisions itself.

### GUIDED FULL INTERVIEW
Codex runs an adaptive stage-by-stage interview. It does not ask one giant questionnaire.

Each substantial decision includes:
- question;
- why it matters;
- 2–5 substantive options;
- tradeoffs;
- AI recommendation;
- AI_DECIDE;
- CUSTOM.

The interview continues until Decision Coverage and Requirements Auditor allow Interview Gate PASS.

Decision state is stored separately from derived documentation. Product Brief/PRD/UX/architecture/security/release docs are generated from authoritative evidence and Decision Register.

If a decision changes, Product Factory propagates invalidation only to affected downstream artifacts/gates/tasks.


## New in v2.6 — Runtime Service Manager

Live testing showed an important autonomous-execution failure mode: a frontend agent can successfully start `next dev`, observe `Ready`, and then remain stuck because the long-running process never exits.

v2.6 separates task execution from runtime resource lifecycle.

```text
start service
→ bounded readiness polling
→ READY
→ return control immediately
→ browser/tests/UI verification
→ shared reuse by QA/UI reviewers
→ cleanup when no consumers remain
```

Canonical registry:

```text
.product-factory/runtime/services.json
```

Helpers:

```text
runtime_service.py
run_with_timeout.py
validate_runtime_registry.py
```

The system now forbids:
- indefinite foreground waits on dev servers;
- fixed sleep as the sole readiness mechanism;
- duplicate verification servers when a healthy service exists;
- silent port fallback;
- automatic killing of unknown user processes.
