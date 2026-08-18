# Visual Direction Workflow

## Purpose

Turn approved product/UX facts into several human-comparable visual directions before expensive frontend implementation.

## Greenfield default

Create 3 materially distinct directions: A, B, C.

Every direction must share:
- the same target users;
- the same information architecture;
- the same primary flows;
- the same product requirements;
- the same critical states.

Directions should differ materially in visual character and, where appropriate, interaction expression.

Bad divergence:
- A blue;
- B darker blue;
- C purple.

Good divergence:
- A: precision / enterprise / dense / restrained;
- B: calm / premium / editorial / airy;
- C: agentic / dynamic / command-center / high-information.

## Required artifacts per direction

```text
visual-rounds/round-01/
  direction-a/
    style-guide.png
    ui-kit.png
    key-screens.png
    direction.json
    prompt.md
```

### style-guide.png
Show a concise visual board for:
- character;
- typography direction;
- palette logic;
- spacing/density;
- radius/border/shadow language;
- iconography/illustration direction;
- data visualization language where relevant;
- motion character.

### ui-kit.png
Show representative:
- buttons;
- fields/select/search;
- checkboxes/radios/switches;
- navigation/tabs/breadcrumbs;
- cards;
- tables;
- modals/drawers/dropdowns/tooltips;
- badges/avatars/pagination;
- loading/empty/success/warning/error/disabled states.

### key-screens.png
Show the most important real product surfaces, not generic Dribbble screens.
For SaaS this often includes:
- dashboard/home;
- main workspace;
- detail surface;
- create/edit flow;
- empty state;
- settings/admin if materially important.

### direction.json
This is the structured machine-readable direction definition. It becomes the basis of the selected Design Direction Contract after human approval.

Images are human decision aids. `direction.json` + final Design Direction Contract are implementation authority.

## Comparison

Produce a comparison manifest or HTML/Markdown board containing:
- preview paths;
- direction names;
- one-sentence character;
- strengths;
- risks;
- implementation implications;
- Product Designer recommendation (non-binding).

Do not auto-select on behalf of the user in greenfield material UI.
