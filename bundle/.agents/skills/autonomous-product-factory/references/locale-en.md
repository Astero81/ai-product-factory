# Product Factory Locale — English

## Execution Mode Gate

Choose Product Factory mode:

1. **Fully autonomous**
   I research, decide, document, design, decompose, implement, verify, and prepare the release autonomously.
   I interrupt you only for genuine external blockers, irreversible actions, unavailable credentials/permissions, or explicit approval boundaries.

2. **Full guided interview**
   I guide you through every material product decision.
   For each decision I propose options, explain tradeoffs, recommend one, allow `AI_DECIDE`, and allow a custom answer where appropriate.
   I continue stage-by-stage until all required decision coverage is complete.

Reply: **1 or 2**.

## Standard option labels

- `AI_DECIDE` — Let AI decide based on current evidence.
- `CUSTOM` — I want to provide another answer.
- `SELECT` — Select this direction.
- `REGENERATE` — Generate a revised version from my comments.
- `HYBRID` — Combine specified traits from multiple directions.
- `RESTART` — Reject the current round and create new directions.

## Human-facing gate labels

- Discover Gate — Problem validation gate
- Interview Gate — Decision completeness gate
- Define Gate — Product definition gate
- Visual Direction Gate — Visual direction selection gate
- Develop Gate — Solution selection gate
- Planning Gate — Delivery plan validation gate
- UI Quality Gate — UI implementation quality gate
- Release Gate — Release readiness gate
