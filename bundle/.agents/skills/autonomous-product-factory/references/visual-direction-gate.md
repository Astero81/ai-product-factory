# Human Visual Direction Gate

This gate is mode-dependent for greenfield products with material UI.

## Gate inputs

- Define Gate PASS
- approved UX structure/flows
- at least 3 materially distinct visual directions unless the user explicitly requests fewer
- Style Guide board for each direction
- UI Kit board for each direction
- Key Screens board for each direction
- structured `direction.json` for each direction
- comparison manifest/board
- Impeccable critique/recommendation where applicable

## User actions

### SELECT A
Select a direction as the basis for implementation.

### REGENERATE B
User supplies comments.
The next version must preserve explicit KEEP items and change explicit CHANGE items.
Create B.2; never overwrite B.1.

### HYBRID A + C
User states which attributes to combine.
Create a new direction ID and return to this gate.

### RESTART
All current directions are rejected.
Create a new visual round and preserve rejection history.

## PASS conditions

The gate passes only when:
- the user explicitly selected one visual direction;
- unresolved visual feedback is empty;
- selected direction has structured metadata;
- selected images are saved in the project decision record;
- Product Designer/Design System Agent can translate it into a Design Direction Contract.

## Autonomous mode

The gate still exists, but it is AI-owned. Product Designer + Visual Direction Designer + Product Critic compare the directions and select the best-supported option. Record `decision_owner = AI_AUTONOMOUS`. Do not interrupt the user unless an external approval boundary exists.

## Guided mode

The gate is human-required. User selects SELECT / REGENERATE / HYBRID / RESTART. `AI_DECIDE` may be offered if the user wants to delegate visual selection, in which case record `AI_DELEGATED`.

## Existing product

Skip this gate for ordinary features that follow an established design system.
Use a feature-level human gate only when the feature introduces a materially new UI paradigm.
