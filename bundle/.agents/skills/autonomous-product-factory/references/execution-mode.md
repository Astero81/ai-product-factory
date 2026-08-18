# Execution Mode

Every new Initiative or substantial Feature must have exactly one mode.

## AUTONOMOUS

AI resolves material decisions itself.

Decision provenance:
`AI_AUTONOMOUS`

The AI must still:
- generate alternatives where appropriate;
- record rationale;
- record confidence;
- record evidence;
- record downstream effects;
- use independent critique/gates.

Do not interrupt the user for routine decisions.

External approval boundaries still apply:
- irreversible/destructive operations;
- missing credentials;
- production authorization;
- legal/security/business decisions explicitly reserved to humans.

For greenfield material UI:
- generate visual directions;
- critique/compare;
- AI selects the best-supported direction;
- record visual decision as `AI_AUTONOMOUS`.

## GUIDED_FULL_INTERVIEW

User is systematically involved in all applicable Critical and Important product decisions.

The interviewer:
- identifies unresolved decisions;
- proposes options;
- explains consequences;
- recommends;
- records user selection;
- supports `AI_DECIDE`;
- supports `CUSTOM`.

Decision provenance:
- direct selection → `USER`
- custom answer → `USER`
- AI_DECIDE → `AI_DELEGATED`
- mechanically implied by prior decisions → `INFERRED`

The interview is stage-adaptive, not one giant upfront questionnaire.

## Mode change

A mode may change later, but record the change as a decision.

Example:
`GUIDED_FULL_INTERVIEW → AUTONOMOUS`

Do not rewrite historical provenance of already-resolved decisions.
