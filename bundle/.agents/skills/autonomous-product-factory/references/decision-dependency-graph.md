# Decision Dependency Graph

Purpose: know what becomes stale when a decision changes.

Recommended path:

`.product-factory/decisions/decision-graph.json`

## Node types

- DECISION
- DOCUMENT
- DESIGN_CONTRACT
- ARCHITECTURE_DECISION
- TASK
- GATE
- RELEASE_ARTIFACT

## Edge

`A → B` means B depends on A.

Example:

`Q-AUTH-001 organizations?`
→ permissions model
→ invitation UX
→ DB schema
→ billing ownership
→ admin UI

## Invalidation

When a resolved decision changes:
1. mark downstream derived nodes INVALIDATED;
2. do not delete historical artifacts;
3. re-evaluate only affected lifecycle surfaces;
4. regenerate derived documentation;
5. re-run affected gates.

Dependency edges should be acyclic.

Use deterministic validation/propagation scripts where persistent state exists.
