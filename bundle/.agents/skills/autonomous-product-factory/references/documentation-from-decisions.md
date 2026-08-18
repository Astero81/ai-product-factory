# Documentation from Decisions

Documentation is generated from:
- validated evidence;
- Decision Register;
- approved Design Direction;
- architecture decisions;
- Planning artifacts.

Do not maintain independent contradictory copies of the same decision.

## Common derived documents

Generate only what the product needs:

- Product Brief
- PRD
- Functional Specification
- UX Specification
- Domain Model
- Roles/Permissions Matrix
- Design Direction Contract
- Design System Specification
- Architecture Specification
- ADRs
- Security Requirements
- Analytics Plan
- NFR Specification
- Release/Rollout Plan

## Traceability

Where practical, include Decision IDs.

Example:

`Primary navigation uses a persistent sidebar. [Q-UX-004]`

## Unknowns

Do not fill unknowns with plausible prose.

Mark:
- UNKNOWN
- EVIDENCE_GAP
- NOT_APPLICABLE

## Regeneration

When a source decision changes:
- invalidate affected document sections/artifacts;
- regenerate from authoritative state;
- avoid manual drift.

## Documentation Builder

The `documentation_builder` agent:
- does not invent decisions;
- does not reinterpret user choices silently;
- resolves terminology consistently;
- produces concise, implementation-usable documents;
- marks provenance/decision IDs where useful.
