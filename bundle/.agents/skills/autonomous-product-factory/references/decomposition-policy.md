# Decomposition policy

Decomposition is a first-class product-engineering activity.

## Inputs to Work Planner

- Define contract
- selected Develop solution
- architecture/interfaces
- design direction contract
- current repository structure
- constraints
- known migration/rollout requirements

## Output hierarchy

Business Goal
→ Initiative
→ Work Package / Feature
→ Task Contract
→ Execution Iterations

## Work Planner outputs

- WBS
- task contracts
- dependency DAG
- critical path
- parallelization boundaries
- expected ownership
- role assignment
- verification topology
- migration/rollback tasks
- release-blocking classification
- unresolved risks requiring spikes

## Task sizing

Too large:
- mixes multiple independent outcomes;
- crosses unrelated ownership;
- has multiple unrelated failure domains;
- cannot be independently verified;
- hides architecture uncertainty.

Too small:
- handoff and verification cost exceed implementation value;
- cannot produce independently useful evidence.

## Re-decomposition

Repeated no-progress or verifier failures may classify as BAD_DECOMPOSITION.

Then:
1. pause task;
2. preserve iteration evidence;
3. split contract;
4. rebuild affected DAG;
5. re-run Planning Gate for affected subgraph.
