# Runtime Service Management

## Problem

Dev servers and workers are long-lived resources. They are not ordinary commands.

A command such as:

`next dev -p 3100`

is successful when the service becomes ready. The agent must then continue to browser/tests/UI verification instead of waiting for process exit.

## Service lifecycle

`DECLARED → STARTING → READY → IN_USE → STOPPING → STOPPED`

Failure:
- `FAILED_START`
- `CRASHED`
- `UNHEALTHY`
- `ORPHANED`

## Start contract

A service declaration should include:

- stable service ID;
- command;
- cwd;
- owner task;
- owner role;
- port if relevant;
- URL;
- health URL if available;
- startup timeout;
- cleanup_required;
- shareable;
- expected consumers.

## Readiness

Preferred order:
1. explicit health/readiness endpoint;
2. HTTP root URL if suitable;
3. TCP port open;
4. process alive only as a last resort.

A process being alive is not proof the app is ready.

## Example

For Next.js:

```text
service id: frontend-dev
command: ["npx.cmd", "next", "dev", "-p", "3100"]
cwd: D:\Projects\product\app
port: 3100
health URL: http://127.0.0.1:3100/
startup timeout: 60s
```

When HTTP becomes ready:
- mark READY;
- return control;
- continue task.

## No arbitrary sleeping

A short poll interval is fine.
A fixed `Start-Sleep -Seconds 12` is not a readiness contract.

Use timeout + polling.
