# Decision Register

The Decision Register is the authoritative record of product decisions.

Recommended path:

`.product-factory/decisions/decision-register.json`

## Decision provenance

Allowed owners:

- `USER`
- `AI_AUTONOMOUS`
- `AI_DELEGATED`
- `INFERRED`

Do not collapse these.

## Decision record

```json
{
  "id": "Q-FUNC-007",
  "version": 1,
  "stage": "DEFINE",
  "domain": "FUNCTIONAL",
  "question": "How should a project be created?",
  "selected": "TEMPLATE_FIRST",
  "decision_owner": "USER",
  "status": "RESOLVED",
  "reason": null,
  "confidence": "explicit",
  "evidence": [],
  "affects": [
    "PRD",
    "UX_SPEC",
    "DESIGN_DIRECTION",
    "WORK_GRAPH"
  ]
}
```

## Decision changes

Never overwrite history.

A changed decision:
- increments version;
- records previous selection;
- records who changed it;
- triggers impact propagation.

## Derived documents

PRD/UX/architecture/etc are derived from the register + evidence.

Do not treat a copied sentence inside PRD as an independent decision source.
