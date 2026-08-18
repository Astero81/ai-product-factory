# Iteration policy

Default:
- max_execution_iterations: 6
- max_consecutive_no_progress: 2
- max_same_failure_signature_without_strategy_change: 1
- max_task_replans: 3
- max_external_rework_cycles: 3
- max_solution_iterations: 4

After one NO_PROGRESS:
- diagnose;
- require a new hypothesis/strategy.

After two consecutive NO_PROGRESS:
- spawn recovery specialist;
- re-plan, reassign, decompose, or backtrack.

Never invent cost/time/token measurements the runtime does not expose.
