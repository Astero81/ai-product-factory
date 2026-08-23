# Changelog

All notable changes to **Autonomous Product Factory** are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.8.1] — 2026-08-23

### Fixed

- CI on Linux runners (regressions surfaced by the 2.8.0 push, all latent cross-platform bugs):
  - `npm test` used quoted glob arguments that Node 20's `--test` does not expand (`Could not find 'tests/unit/*.test.mjs'`); switched to directory discovery, which works identically on Node 20 and 22;
  - `runtime_service.py start`: liveness-only readiness declared READY before an immediately-crashing child could exit (race lost on fast Linux hosts); readiness now waits one poll interval and requires the process to still be alive;
  - `new_initiative.py`: slug kept uppercase (`My-Idea`), which broke idempotent directory checks on case-sensitive filesystems; slugs are now lowercased deterministically.

## [2.8.0] — 2026-08-23

### Added

- Lifecycle continuity pack (skill v2.8):
  - `checkpoint.py` + `references/checkpoint-policy.md` + `schemas/checkpoint.schema.json` — immutable sha256-verified checkpoints per initiative (`create/verify/latest/list/resume-plan`); SKILL.md startup protocol now resumes verified state instead of restarting;
  - `validate_budget.py` + `references/budget-policy.md` + `schemas/usage-ledger.schema.json` — deterministic token/cost Budget Gate from an append-only usage ledger (exit 0 within / 2 over / 1 malformed); wired into DELIVER preflight and the RELEASE gate;
  - `record_metric.py` + `references/telemetry-policy.md` — append-only lifecycle event ledger (`events.jsonl`) with `append`/`validate` modes;
  - `export_issues.py` + `references/external-tracker-sync.md` — one-way work graph → GitHub Issues NDJSON export with reconciliation footer.
- Installer CLI:
  - `apf-codex status` — JSON summary of installation, versions, settings, drift counters;
  - `apf-codex uninstall` — removes only APF-managed artifacts (agent whitelist, managed config keys, managed AGENTS.md block) with backups; user content, initiative data, foreign agents and Impeccable survive unless `--remove-impeccable`;
  - `install --from=<settings.json>` — headless re-install from saved settings, CLI flags override (CI-friendly);
  - `doctor` drift detection: missing installed files → errors, modified/extra → warnings (agents compared after re-patching templates with current settings).

### Fixed

- README structure counts corrected to actual bundle contents (44 references / 27 scripts).

## [2.7.3] — 2026-08-18

### Fixed

- Wizard crashed right after showing a selection prompt ("Detected unsettled top-level await") when the prompt followed a text question: `choose()` now resumes stdin, keeping the process alive while waiting for input. Verified end-to-end through a real PTY (ConPTY): full interactive install with arrow navigation, including the Impeccable hook prompt.

## [2.7.2] — 2026-08-18

### Fixed

- Interactive wizard now supports real arrow-key navigation (Up/Down move the selection, Enter confirms, digits jump to an item); previously the prompt only accepted numbers.
- `apf-codex install` failed on Windows with "Failed to install/update Impeccable": `npm.cmd` cannot be spawned directly (`EINVAL`), so the installer now runs it through the shell on Windows. Verified from cmd, PowerShell, and Git Bash, for both install and update paths.

### Added

- Unit tests for the interactive `choose()` prompt (arrow navigation, clamping, digit jumps, non-TTY fallback).

## [2.7.1] — 2026-08-18

### Added

- Comprehensive test suite:
  - Node (`node --test`): TOML patching, fs-utils, i18n, installer parseArgs/doctor, CLI end-to-end (install EN/RU, configure, update, doctor, config backups);
  - Python (`unittest`): all 23 bundled scripts — validators, workflow scripts, runtime service manager, timeout helper;
  - CI runs both suites (`npm test`, `python3 -m unittest`).

### Fixed

- `apf-codex doctor` now verifies presence of all 22 expected subagents (previously only reported on files that exist).
- Corrected Russian localization of reasoning/worker effort labels.
- `validate_execution_trace.py`: same-signature-without-strategy-change rule was unreachable (no-progress budget fired first); check order fixed.
- Prompting without a TTY falls back to defaults instead of failing.

## [2.7.0] — 2026-08-18

### Added

- Interactive npm installer (`apf-codex`) with English/Russian wizard:
  - language, reasoning/worker models, reasoning effort, concurrency, Impeccable choice;
  - non-interactive flags for every wizard step.
- `apf-codex configure` — re-run the wizard and refresh files, models, and language.
- `apf-codex update` — refresh the bundled skill/agents while preserving saved settings.
- `apf-codex doctor` — JSON diagnostics of the installation; exits non-zero on errors.
- Full localization layer for the Product Factory:
  - `locale-en.md` / `locale-ru.md` standard UI phrases;
  - `localization-policy.md` and `selected-language.md`;
  - language instruction injected into every subagent.
- Recommended Codex model presets in the wizard (`gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`) with custom model support.
- Managed `AGENTS.md` settings block (`<!-- APF_CODEX:BEGIN/END -->`) preserving user content.
- Backups of existing `.codex/config.toml` before modification.

### Changed

- Installer versioning tied to the bundled skill version (`2.7`).

## [2.6] — Runtime-Managed Autonomous Execution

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

## [2.5] — Decision-Driven Adaptive Interview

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

## [2.4] — ImageGen Visual Direction Gate

- Added `visual_direction_designer` Codex subagent.
- Added Codex `$imagegen` visual divergence before frontend decomposition.
- Greenfield material UI now generates 3 visual directions by default.
- Each direction includes Style Guide, UI Kit, Key Screens, direction metadata, and reusable prompts.
- Added human Visual Direction Gate: SELECT / REGENERATE / HYBRID / RESTART.
- Added immutable visual rounds and structured feedback protocol.
- Added `new_visual_round.py`, `record_visual_feedback.py`, and `validate_visual_direction_gate.py`.
- Added explicit ImageGen built-in vs API fallback policy.
- Work Planner refuses greenfield frontend decomposition until visual selection is approved.

## [2.3] — Codex Edition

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

[2.7.1]: https://github.com/Astero81/ai-product-factory/releases/tag/v2.7.1
[2.7.0]: https://github.com/Astero81/ai-product-factory/releases/tag/v2.7.0
