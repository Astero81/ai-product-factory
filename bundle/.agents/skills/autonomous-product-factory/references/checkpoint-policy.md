# Checkpoint Policy — Lifecycle Continuity Across Sessions

A lifecycle that dies with its Codex session is fragile. Checkpoints make
initiative state durable, verifiable, and resumable without trusting
stale or tampered evidence.

## What a checkpoint is

An immutable JSON envelope in:

```text
.product-factory/initiatives/<id>/checkpoints/CKPT-<seq>.json
```

Contents:

- `phase`, `status` (lifecycle position at save time);
- optional `gate` (gate awaiting resolution) and `note`;
- `artifact_hashes`: sha256 of every file in the initiative directory
  except the `checkpoints/` directory itself;
- `payload_hash`: sha256 over the canonical envelope content, so any
  post-hoc edit of the checkpoint itself is detectable.

Checkpoints are append-only. `CKPT-0007` never overwrites `CKPT-0006`.
Rollback = resume an older valid checkpoint, never rewrite history.

## When to create checkpoints

Mandatory:

1. immediately after every lifecycle phase transition;
2. immediately after every gate outcome (`PASS` / `FAIL` / `NEEDS_EVIDENCE`);
3. after Decision Register changes (including decision-change propagation);
4. after Planning Gate PASS, before the first execution wave;
5. after each completed execution wave (batch of tasks reaching DONE).

Optional: before risky operations (migrations, dependency upgrades,
destructive refactors) so recovery has a known-good floor.

## Commands

```text
python <skill-path>/scripts/checkpoint.py create \
  --initiative-dir .product-factory/initiatives/<id> \
  --phase DELIVER --status ACTIVE --note "wave 2 done"

python <skill-path>/scripts/checkpoint.py verify  <checkpoint-file>
python <skill-path>/scripts/checkpoint.py latest  <initiative-dir>
python <skill-path>/scripts/checkpoint.py list    <initiative-dir>
python <skill-path>/scripts/checkpoint.py resume-plan <checkpoint-file>
```

Exit codes: `0` valid; `2` integrity/manifest mismatch (tamper, artifact
modified/deleted); `1` malformed input.

## Resume protocol (new session)

When a session starts and `.product-factory/initiatives/<id>/checkpoints/`
exists for a non-terminal initiative:

1. `latest` → get newest checkpoint and its `verified` flag.
2. If `verified: false` → do **not** silently continue. Run `verify`,
   report mismatches, reconstruct truth from artifacts + validators.
   Only after reconstruction may work continue (and record how).
3. If verified → `resume-plan` lists artifacts to re-validate. Re-run the
   deterministic validators that own those artifacts (work graph, gates,
   decision register, execution trace) before continuing.
4. Recorded gate outcomes are hints, not evidence. A gate counts as passed
   only if its deterministic check passes again now.
5. Continue from `resume_phase`; create a fresh checkpoint at the next
   material state change.

Never trust a checkpoint whose artifacts changed underneath it — changed
artifacts mean reality moved on; re-derive state from reality.

## Relationship to other policies

- Execution trace remains the iteration-level history; checkpoints are
  phase-level anchors over it.
- Decision changes invalidate affected artifacts; after propagation, the
  affected checkpoints' manifests go stale by design. That staleness is
  signal: it tells you exactly which eras of history were invalidated.
- Runtime services are NOT part of checkpoints. After resume, re-declare
  and re-start services via the Runtime Service Manager.

## Anti-patterns

- Editing or deleting existing checkpoint files.
- Creating a checkpoint whose manifest already mismatches disk ("fix it later").
- Resuming from `latest` without the verify step because "nothing changed".
- Treating checkpoint status fields as proof instead of re-running validators.
