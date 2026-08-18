# State machines

## Initiative

`IDEA → DISCOVER → DEFINE → DEVELOP → DELIVERY_PLANNING → DELIVER → RELEASE_GATE → RELEASED → OBSERVE`

Backtracks:
- DISCOVER → STOPPED
- DEFINE → DISCOVER
- DEVELOP → DEFINE
- DELIVERY_PLANNING → DEVELOP
- DELIVER → DELIVERY_PLANNING or DEVELOP
- RELEASE_GATE → DELIVER
- OBSERVE → DISCOVER

Record what assumption was invalidated on every backtrack.

## Task

`PROPOSED → READY → ASSIGNED → RUNNING → SUBMITTED → VERIFYING → PASSED → DONE`

Failure:
`VERIFYING → FAILED → REWORK → RUNNING`

Blocked:
Any non-terminal state may become BLOCKED with a concrete cause.

## RUNNING internal loop

`UNDERSTAND → PLAN → ACT → OBSERVE → EVALUATE → ADAPT`

The loop is bounded by iteration policy.

## Invariants

- READY requires dependencies DONE.
- SUBMITTED does not satisfy dependencies.
- DONE requires verification evidence.
- repeated no-progress triggers recovery.
- release blockers must be DONE before Release Gate.
