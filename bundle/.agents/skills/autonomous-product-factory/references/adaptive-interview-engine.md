# Adaptive Interview Engine

## Goal

Convert uncertainty into a sequence of explicit, high-value product decisions.

The interviewer should not merely ask open-ended questions. It should propose a decision space.

## Question schema

```json
{
  "id": "Q-UX-004",
  "stage": "DEFINE",
  "domain": "UX",
  "required_level": "IMPORTANT",
  "question": "How should primary navigation work?",
  "why_it_matters": "Affects hierarchy, responsive behavior, and scalability.",
  "options": [
    {
      "code": "A",
      "value": "SIDEBAR",
      "label": "Left sidebar",
      "description": "Persistent hierarchical navigation.",
      "pros": ["Scales to many sections"],
      "cons": ["Consumes horizontal space"]
    }
  ],
  "recommendation": {
    "option": "A",
    "reason": "Current model has 8 primary sections."
  },
  "allow_ai_decide": true,
  "allow_custom": true,
  "depends_on": [],
  "affects": ["UX_SPEC", "DESIGN_DIRECTION", "WORK_GRAPH"],
  "status": "UNRESOLVED"
}
```

## Reserved choices

Use after substantive options:

- `AI_DECIDE`
- `CUSTOM`

Do not count these as substantive alternatives.

## Batch size

Default: 3–7 questions.

Single-question batches are acceptable when:
- the decision has very high impact;
- later questions depend on it;
- it is hard to explain compactly alongside others.

## Branching

A decision can activate/deactivate questions/domains.

Statuses:
- `UNRESOLVED`
- `RESOLVED`
- `NOT_APPLICABLE`
- `INVALIDATED`

Do not ask `NOT_APPLICABLE` questions.

## Question ranking

Prioritize decisions with high:
- impact;
- irreversibility;
- dependency count;
- uncertainty.

Ask "B2B or B2C?" before "4px or 8px radius?"

## Stage behavior

### Intake
Keep short.

### Discover
Ask only what cannot reasonably be researched and affects the research direction.

### Define
Resolve product structure, functionality, roles, workflows, data, permissions, billing/integrations, NFRs, security/privacy, analytics.

### Develop
Resolve solution choices, material UX choices, architecture choices with product consequences, visual direction.

### Planning
Resolve rollout/migration/flag/monitoring/rollback/operational decisions with user/business implications.

## Compact answers

The user may answer:

`1B 2A 3E 4C`

The agent must translate this into structured answer records before persistence.

## Interview stop condition

Do not stop because "we have enough conversation".

Stop only when:
- applicable CRITICAL coverage = 100%;
- applicable IMPORTANT coverage = 100%;
- blocking unknowns = 0;
- Requirements Auditor passes;
- Interview Gate passes.

OPTIONAL decisions may remain unresolved if they do not block downstream work.
