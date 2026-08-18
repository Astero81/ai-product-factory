# Runtime and Command Timeouts

Timeouts prevent agent loops from hanging indefinitely.

Default policy:

```json
{
  "foreground_command_timeout_seconds": 120,
  "service_start_timeout_seconds": 60,
  "health_poll_interval_seconds": 1,
  "browser_navigation_timeout_seconds": 30,
  "focused_test_timeout_seconds": 180,
  "integration_test_timeout_seconds": 600
}
```

Projects may override these.

## Foreground commands

Use bounded execution for:
- builds;
- lint;
- typecheck;
- focused tests;
- migrations/dry-runs;
- one-shot scripts.

A timeout means:
- terminate the owned process tree;
- record TIMEOUT;
- classify the failure;
- do not continue waiting.

## Long-running services

Do not apply a "wait for process exit" timeout.

Apply:
- bounded startup/readiness timeout;
- health checks;
- explicit stop/cleanup later.

## Test suites

Use a realistic timeout for the repository.
Do not set tiny timeouts that create false failures.
Do not set infinite timeouts to avoid diagnosis.
