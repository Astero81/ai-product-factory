# Telemetry Policy — Lifecycle Event Ledger

Decisions and gates capture what was decided; telemetry captures what
actually happened, when, and with what classification. The OBSERVE phase
and post-release learning loops read this ledger instead of relying on
memory.

## Artifact

One append-only JSONL file per initiative:

```text
.product-factory/initiatives/<id>/events.jsonl
```

## Recording

```text
python <skill-path>/scripts/record_metric.py append \
  --file .product-factory/initiatives/<id>/events.jsonl \
  --type GATE_OUTCOME --field gate=PLANNING_GATE --field outcome=PASS

python <skill-path>/scripts/record_metric.py validate events.jsonl
```

Every event carries `ts` (UTC ISO) and `type`. Additional flat fields via
repeated `--field KEY=VALUE` (auto-coerced int/float/bool/null), nested
payloads via `--data '{"...": ...}'`.

## Recommended event types

| type | when | useful fields |
|---|---|---|
| PHASE_ENTER | lifecycle phase transition | phase |
| GATE_OUTCOME | any gate resolved | gate, outcome |
| ITERATION_CLASSIFIED | per iteration EVALUATE | task_id, classification |
| FAILURE_SIGNATURE | repeated failure recorded | signature, strategy |
| RECOVERY_LEVEL | escalation applied | level, reason |
| BUDGET_CHECK | Budget Gate ran | result, used, limit |
| DECISION_CHANGED | decision revision propagated | decision_id |
| CHECKPOINT_CREATED | checkpoint anchor | checkpoint_id |
| SERVICE_EVENT | runtime service lifecycle | service_id, event |

Custom types are allowed; keep them stable within an initiative.

## Rules

- Append-only. No edits, no deletions, no rewrites.
- Machine identifiers stay canonical; human notes belong in dedicated
  fields, localized per selected language policy.
- Privacy: no secrets, credentials, tokens, user PII, or large code
  snippets inside events. Reference files by path, do not inline them.
- One fact per event; do not bundle unrelated facts into one line.
- Validate the ledger (`validate`) before using it as evidence in OBSERVE
  or in a post-mortem; an invalid ledger is not evidence.

## Consumers

- OBSERVE / product learning loop: outcome classification context.
- failure-recovery: same-signature detection across iterations.
- budget-policy: spending anomalies correlate with event bursts.
- Final report section 7 (iteration/recovery summary): raw material.

## Anti-patterns

- Backfilling events after the fact to "clean up" history.
- Duplicating information that already lives in authoritative artifacts.
- Using the ledger as a debug log for noisy stdout dumps.
