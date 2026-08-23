# Budget Policy — Machine-Checkable Resource Gates

Autonomy without a resource ceiling produces expensive stagnation loops.
Budgets turn "stop spending" into a deterministic gate instead of a feeling.

## Units

Primary unit: **tokens** (`tokens_in + tokens_out`). Optional secondary:
`cost_usd` when pricing data is available. Time-based limits stay governed
by `run_with_timeout.py` / iteration policy; this document covers volume.

## Artifacts

Per initiative:

```text
.product-factory/initiatives/<id>/budgets.json      # declared limits
.product-factory/initiatives/<id>/usage-ledger.jsonl # append-only events
```

`budgets.json`:

```json
{
  "unit": "tokens",
  "initiative_limit": 2000000,
  "task_default_limit": 150000,
  "task_limits": { "T7": 400000 },
  "cost_usd_limit": 40.0
}
```

Ledger line shape: `schemas/usage-ledger.schema.json`. One line per
subagent call or orchestrator work block:

```json
{"ts":"2026-08-23T10:00:00Z","initiative_id":"APF-028","task_id":"T7",
 "role":"backend-engineer","model":"gpt-5.6-terra","tokens_in":1234,"tokens_out":567}
```

The ledger is append-only. Corrections are new negative-free events plus a
note event, never edits.

## Recording discipline

The orchestrator records usage after each bounded unit of work (subagent
completion, iteration step). If the host environment exposes exact token
counts, record them; otherwise record best-effort estimates and mark them
(`"estimated": true`). Never fabricate precision you do not have.

## Budget Gate

Run before starting DELIVER execution waves, again at RELEASE, and any
time spending feels anomalous:

```text
python <skill-path>/scripts/validate_budget.py <ledger.jsonl> budgets.json
```

Exit codes: `0` within budget (`VALID BUDGET:`), `2` exceeded
(`OVER_BUDGET:` lines), `1` malformed input. `--task T7` checks one task.

## Outcomes

- `VALID BUDGET` → proceed; record gate outcome via telemetry.
- `OVER_BUDGET` on a task → recovery_specialist decides: decompose,
  reassign, reduce scope, or return to DEVELOP. Repeating the same spend
  pattern after OVER_BUDGET is a same-signature retry and is prohibited.
- `OVER_BUDGET` on initiative → STOP or explicit user approval.
- Approval to exceed is a **decision**, recorded in the Decision Register
  with provenance; it must never be implemented by silently raising the
  limit in `budgets.json`.

## Defaults when no budgets.json exists

Substantial initiatives SHOULD declare budgets at Delivery Planning.
If none exist, Budget Gate is skipped and that fact is reported in the
final report rather than hidden.

## Anti-patterns

- Raising limits to make a failing check pass.
- Writing estimates as if they were exact counts.
- Checking budgets only after money is spent.
- Treating task-level headroom as license for scope growth.
