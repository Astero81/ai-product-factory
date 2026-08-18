# Verification policy

Baseline:
1. compile/typecheck/schema validation;
2. lint/static analysis;
3. focused unit tests;
4. affected integration tests;
5. diff review.

Medium risk:
- contract tests;
- edge/error states;
- migration rehearsal;
- observability;
- independent review.

High/Critical:
- independent security/domain review;
- rollback proof where possible;
- permission/auth boundary tests;
- concurrency/performance checks where relevant;
- broader regression.

Evidence must state:
- command/check;
- whether it actually ran;
- result;
- caveat.

Never turn NOT RUN into PASS.
