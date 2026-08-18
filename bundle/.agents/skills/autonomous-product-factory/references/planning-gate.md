# Planning Gate

Implementation starts only after Planning Gate PASS.

## Required criteria

- selected solution exists;
- every implementation task has a valid Task Contract;
- all dependencies reference existing tasks;
- graph is acyclic;
- READY tasks do not depend on unfinished tasks;
- every key product acceptance criterion maps to implementation/verification work;
- QA tasks exist;
- security review exists where risk requires it;
- UI Quality Gate work exists for substantial UI;
- role assignments are plausible;
- critical path is identified;
- parallel write conflicts are avoided or explicitly serialized;
- stable interfaces exist for planned parallel work;
- migration/rollback tasks exist where relevant;
- release blockers are explicit;
- decomposition does not silently widen scope.

## Decisions

PASS
- Deliver may begin.

NEEDS_REPLAN
- Work Planner revises decomposition.

BACKTRACK
- selected solution or requirements are not decomposable as written;
- return to DEVELOP or DEFINE.

## Independent review

Work Planner should not be the sole judge.
Use Product Critic for a planning review.
