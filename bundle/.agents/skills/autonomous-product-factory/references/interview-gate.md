# Interview Gate

Used in `GUIDED_FULL_INTERVIEW`.

A stage cannot pass its interview readiness check merely because the interviewer believes it is done.

## Criteria

- applicable CRITICAL decisions resolved/not-applicable;
- applicable IMPORTANT decisions resolved/not-applicable;
- blocking unknowns = 0;
- no unresolved contradictions;
- `AI_DECIDE` selections have AI-generated decisions recorded as `AI_DELEGATED`;
- custom answers have been normalized into structured decision values;
- Decision Register is updated;
- Requirements Auditor = PASS;
- dependency graph updated for material decisions.

## Decisions

- PASS
- NEEDS_QUESTIONS
- CONTRADICTION
- BLOCKED

## Autonomous mode

Do not run a human Interview Gate.

Instead:
- AI resolves decisions;
- Requirements Auditor may still audit completeness;
- lifecycle gate uses normal evidence criteria.
