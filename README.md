<p align="center">
  <img src="https://img.shields.io/npm/v/autonomous-product-factory-codex-installer?style=flat-square&label=npm&color=4E9AFF" alt="npm version">
  <img src="https://img.shields.io/npm/dm/autonomous-product-factory-codex-installer?style=flat-square&label=downloads&color=2EA043" alt="npm downloads">
  <img src="https://img.shields.io/github/license/Astero81/ai-product-factory?style=flat-square&color=8A63D2" alt="MIT license">
  <img src="https://img.shields.io/badge/node-%3E%3D20-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js >= 20">
  <img src="https://img.shields.io/badge/Codex-ready-1F8CFF?style=flat-square&logo=openai&logoColor=white" alt="Codex ready">
  <img src="https://github.com/Astero81/ai-product-factory/actions/workflows/ci.yml/badge.svg" alt="CI">
</p>

<h1 align="center">Autonomous Product Factory for Codex</h1>

<p align="center">
  <b>Run a full AI product organization inside OpenAI Codex.</b><br>
  Double Diamond lifecycle · specialized subagents · decision-driven adaptive interviews ·
  Design-Native UI · runtime-managed services · evidence-gated releases
</p>

<p align="center">
  <a href="#readme">English</a> · <a href="README.ru.md">Русский</a>
</p>

---

## What is it?

**Autonomous Product Factory (APF)** is an installable skill + 22 custom Codex subagents that transform a single Codex session into a **specialized product organization**: product management, research, design, architecture, engineering, QA, security review, and release — orchestrated by one parent thread with explicit gates, evidence-based verification, and bounded execution loops.

It ships as an interactive npm installer (`apf-codex`) with a wizard that configures models, reasoning effort, concurrency, language, and Impeccable — and installs everything into your project in one command.

> **Why not a single universal agent?** Because one agent that researches, decides, designs, codes, reviews itself, and declares success is exactly how scope creeps, bugs ship, and "done" means "I stopped working on it." APF separates author from verifier, machine-checkable evidence from model judgment, and `SUBMITTED` from `DONE`.

## Highlights

- **Double Diamond lifecycle** — `EXECUTION MODE → ADAPTIVE INTAKE → DISCOVER → DEFINE → DEVELOP → VISUAL DIRECTION → DELIVERY PLANNING → DELIVER → RELEASE → OBSERVE`
- **Execution Mode Gate** — `AUTONOMOUS` or `GUIDED_FULL_INTERVIEW` for every initiative; never silently inferred
- **Decision-driven adaptive interview** — stage-aware questions with options, tradeoffs, AI recommendations, `AI_DECIDE`, and a Decision Register with full provenance (`USER` / `AI_AUTONOMOUS` / `AI_DELEGATED`)
- **Formal Delivery Planning** — WBS, Task Contracts, dependency DAG, critical path, and a **Planning Gate** that blocks implementation until decomposition is validated
- **Bounded execution** — small falsifiable loops, iteration limits, stagnation detection, and failure classification with recovery levels (L0–L7) instead of blind retries
- **Independent verification** — author ≠ verifier; deterministic checks over model judgment; `PASS`/`DONE`/`RELEASED` require evidence
- **Design-Native UI track** — Impeccable participates in new-design creation, `$imagegen` produces 3 material visual directions by default, Human Visual Direction Gate (`SELECT` / `REGENERATE` / `HYBRID` / `RESTART`), immutable visual rounds
- **Runtime Service Manager** — dev servers are managed resources with PID/port/health registries, cross-subagent reuse, bounded readiness polling, and orphan recovery; never an indefinite foreground wait
- **Release & learning** — release gate with deployment evidence, post-release Product Learning Loop (`OUTCOME_ACHIEVED` / `OUTCOME_MISSED` / `INSUFFICIENT_EVIDENCE`)
- **Localization** — full English or Russian user-facing layer (interviews, docs, gate messages, subagent summaries); code and machine identifiers stay canonical

## Quick start

**Step 1 — install from npm** (one-time, gives you the `apf-codex` CLI everywhere):

```bash
npm install -g autonomous-product-factory-codex-installer
```

Requires Node.js ≥ 20. The package is published on the npm registry as [`autonomous-product-factory-codex-installer`](https://www.npmjs.com/package/autonomous-product-factory-codex-installer).

**Step 2 — run the installer in your project directory:**

```bash
apf-codex install
```

No global install wanted? Run the same wizard straight from the registry with `npx`:

```bash
npx autonomous-product-factory-codex-installer@latest install
```

The wizard will ask you for:

| Setting | Default | Notes |
|---|---|---|
| Language | — | English or Russian |
| Reasoning model | `gpt-5.6-sol` | orchestrator/complex work |
| Worker model | `gpt-5.6-terra` | execution workhorse |
| Reasoning / worker effort | `high` / `medium` | `minimal`–`xhigh` |
| Max concurrent subagents | `8` | Codex `max_concurrent_threads_per_session` |
| Impeccable | yes | design/UI toolkit, installed as project skill |

Then restart Codex if it is already running, open `/hooks` and approve the Impeccable project hook, and start the factory:

```text
Use $autonomous-product-factory.

Goal: Build [product/feature].

Run the full lifecycle. Use specialized subagents.
Do not implement before Planning Gate PASS.
For material UI, use Impeccable during DEVELOP before frontend implementation.
```

Or skip the wizard entirely with flags:

```bash
apf-codex install \
  --lang=ru --reasoning-model=gpt-5.6-sol --worker-model=gpt-5.6-terra \
  --reasoning-effort=high --worker-effort=medium --threads=8 --skip-impeccable
```

## CLI commands

| Command | Description |
|---|---|
| `apf-codex install` | Interactive installation wizard (default); `--from=<settings.json>` re-installs headlessly from saved settings (CI-friendly) |
| `apf-codex configure` | Re-run the wizard and refresh files/models/language |
| `apf-codex update` | Refresh skill + agents, preserving your saved settings |
| `apf-codex doctor` | Verify the installation; JSON diagnostics incl. drift vs bundle, exits non-zero on errors |
| `apf-codex status` | JSON summary: versions, settings, drift counters |
| `apf-codex uninstall` | Remove APF-managed artifacts; your own content survives (`--remove-impeccable` also removes Impeccable) |

Local install from source:

```bash
npm exec --yes --package=./autonomous-product-factory-codex-installer-2.8.0.tgz -- apf-codex install
```

## What gets installed

```text
.agents/skills/autonomous-product-factory/   # SKILL.md + 44 references + 27 deterministic scripts
.codex/agents/                              # 22 specialized Codex subagents (model/effort injected)
.codex/config.toml                          # agents enabled, concurrency (backed up if existed)
AGENTS.md                                   # managed APF settings block (preserves your content)
.product-factory/settings.json              # saved wizard configuration (used by update/doctor)
.product-factory/LANGUAGE.md                # selected language policy
.agents/skills/impeccable/                  # optional, installed via npm
```

## How it works

```text
                     ┌─────────────────────────────────────────────────────────┐
                     │                    EXECUTION MODE GATE                  │
                     │        AUTONOMOUS  |  GUIDED_FULL_INTERVIEW             │
                     └───────────────────────────┬─────────────────────────────┘
                                                 ▼
        ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
        │   DISCOVER   │────▶│    DEFINE    │────▶│   DEVELOP    │
        │ validate the │gate │ freeze the   │gate │ diverge in   │
        │  problem     │     │  contract    │     │ solution space│
        └──────────────┘     └──────────────┘     └──────┬───────┘
                                                         │ gate
        ┌──────────────┐     ┌──────────────┐     ┌──────▼───────┐
        │    RELEASE   │────▶│    DELIVER   │────▶│   DELIVERY   │
        │ deploy +     │gate │ bounded task │gate │   PLANNING   │
        │ verify       │     │  execution   │     │ WBS + DAG    │
        └──────┬───────┘     └──────────────┘     └──────────────┘
               ▼
        ┌──────────────┐
        │   OBSERVE    │   Product Learning Loop — shipping is not proof of impact
        └──────────────┘
```

Key mechanics:

- **Gates are evidence-gated** — `PASS`, `DONE`, `RELEASED` and "fixed" require machine-checkable evidence (`SUBMITTED != DONE`).
- **Planning Gate blocks coding** — the Orchestrator cannot casually emit a task list and start implementing.
- **Bounded loops** — max 6 execution iterations, max 2 consecutive no-progress, 1 repeat per failure signature; on stagnation a `recovery_specialist` re-plans, reassigns, or backtracks.
- **Decision changes propagate** — change one decision (e.g. `Q-AUTH-004: Google OAuth: YES → NO`) and only affected downstream artifacts/gates/tasks are invalidated and re-run.
- **Services are shared, not duplicated** — frontend/QA/UI agents reuse the same registered dev server instead of spawning `:3101`, `:3102`, …

## Repository layout

```text
bin/                 # CLI entry points (apf-codex)
lib/                 # installer engine, i18n, TOML editing, prompts
bundle/              # what gets installed into the target project
  .agents/skills/autonomous-product-factory/
    SKILL.md         # the factory playbook
    references/      # 44 policy documents
    scripts/         # 27 deterministic validation helpers
    assets/          # gate/task/decision templates
    schemas/         # JSON schemas for contracts
  .codex/agents/     # 22 subagent definitions
  evals/             # evaluation scenarios
models.json          # recommended model presets for the wizard
role-groups.json     # reasoning vs worker role mapping
```

## Requirements

- **Node.js ≥ 20** (CLI only; the installed skill is model-agnostic)
- **npm** — the installer is distributed via the npm registry (`npm install -g autonomous-product-factory-codex-installer`)
- **OpenAI Codex** with custom agents support
- Python 3.9+ for the deterministic validation scripts (bundled, called by agents at runtime)
- Optional: Impeccable (installed automatically unless `--skip-impeccable`)

## Documentation

Full policy documentation lives inside the skill and is loaded on demand by the orchestrator:

| Area | References |
|---|---|
| Lifecycle & gates | `state-machine.md`, `gates.md`, `planning-gate.md`, `verification-policy.md` |
| Execution | `execution-loop.md`, `iteration-policy.md`, `progress-model.md`, `failure-recovery.md`, `priority-model.md` |
| Decisions & interview | `adaptive-interview-engine.md`, `decision-register.md`, `decision-coverage.md`, `decision-dependency-graph.md`, `interview-gate.md` |
| UI & design | `design-native-ui-lifecycle.md`, `visual-direction-workflow.md`, `visual-direction-gate.md`, `ui-design-contract.md`, `ui-quality-gate.md`, `impeccable-integration.md` |
| Runtime | `runtime-service-management.md`, `runtime-registry.md`, `runtime-timeouts.md`, `runtime-cleanup-recovery.md` |
| Release & learning | `release-policy.md`, `product-learning-loop.md` |
| Roles | `roles.md`, `role-loops.md` |

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). All skill/agent changes must pass `bundle/.agents/skills/autonomous-product-factory/scripts/validate_bundle.py`.

## License

[MIT](LICENSE) © 2026 Astero81

## Security

Found a vulnerability? See [SECURITY.md](SECURITY.md) — please do **not** open a public issue.
