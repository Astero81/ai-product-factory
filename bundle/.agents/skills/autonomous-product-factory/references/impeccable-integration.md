# Impeccable integration — Codex

Impeccable participates in:
- greenfield UI direction creation;
- shaping/prototyping;
- design critique;
- design-system extraction/formalization;
- implementation guidance;
- deterministic detection/audit;
- final bounded polish.

Do not invoke every command mechanically.
Use the command that matches the uncertainty or gate.

Typical:
- init: establish product/design context
- shape/craft: create new surfaces
- critique: design review
- document: derive design context from an existing app
- extract: reusable system
- harden: error/overflow/edge states
- adapt: responsive/device adaptation
- audit: technical UI quality
- polish: final shipping pass

Codex integration:
- skill is installed under `.agents/skills/impeccable/`
- Codex hook lives in `.codex/hooks.json`
- after install/update, user must approve the project hook through `/hooks`

The Impeccable asset-producer subagent may ship inside the Impeccable skill's own `agents/` folder and is auto-discovered by Codex.

Product Factory's Product Designer owns product/UX direction.
Impeccable supports and critiques that direction; it does not override approved requirements.
