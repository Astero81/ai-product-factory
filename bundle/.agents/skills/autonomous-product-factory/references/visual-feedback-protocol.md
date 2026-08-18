# Visual Feedback Protocol

Visual feedback must be structured so regeneration preserves intent.

## SELECT

```text
SELECT B
```

Result:
- B becomes selected;
- Visual Direction Gate may pass after contract normalization.

## REGENERATE

```text
REGENERATE B

KEEP:
- typography character
- sidebar structure
- information density

CHANGE:
- reduce rounded cards
- remove decorative gradients
- make tables more serious
- decrease shadow usage
```

Result:
- create B.2;
- preserve B.1;
- save feedback record;
- regenerate all affected boards only;
- return to Human Visual Direction Gate.

## HYBRID

```text
HYBRID A + C

TAKE FROM A:
- typography
- restrained color system
- table density

TAKE FROM C:
- navigation
- command palette
- metric-card composition
```

Result:
- create new direction, e.g. D.1;
- record parent directions and inherited traits;
- generate full comparison artifacts;
- return to the gate.

## RESTART

```text
RESTART

Avoid:
- generic SaaS dashboard look
- oversized cards
- excessive pill UI

Seek:
- serious scientific software
- high information density
- precise visual hierarchy
```

Result:
- new round;
- old directions remain immutable history;
- rejected traits inform the new prompts.

## Rules

- Every feedback record is immutable and timestamped/versioned by round.
- Never silently discard KEEP traits.
- Never overwrite prior images.
- If comments conflict with product/accessibility constraints, Product Designer must flag the conflict before regeneration.
