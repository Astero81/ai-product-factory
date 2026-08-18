# Runtime Service Registry

Canonical path:

`.product-factory/runtime/services.json`

Example:

```json
{
  "schema_version": "2.6",
  "services": [
    {
      "id": "frontend-dev",
      "status": "READY",
      "pid": 2584,
      "port": 3100,
      "url": "http://127.0.0.1:3100/",
      "health_url": "http://127.0.0.1:3100/",
      "cwd": "D:/Projects/product/app",
      "command": ["npx.cmd", "next", "dev", "-p", "3100"],
      "owner_task": "TASK-UI-014",
      "owner_role": "frontend_engineer",
      "shareable": true,
      "cleanup_required": true,
      "consumers": [
        "TASK-UI-014",
        "TASK-QA-020"
      ],
      "stdout_log": ".product-factory/runtime/logs/frontend-dev.out.log",
      "stderr_log": ".product-factory/runtime/logs/frontend-dev.err.log"
    }
  ]
}
```

## Stable service IDs

Use semantic IDs:
- frontend-dev
- backend-dev
- postgres-local
- mock-payments
- worker-email

Do not create IDs based only on PID.

## Reuse

If a service ID is registered and healthy:
- reuse it;
- add consumer;
- do not relaunch.

## Port ownership

A registered service owns its declared port while active.

If a port is open but not registered:
- treat it as unowned;
- do not kill it automatically;
- investigate or explicitly adopt it.

## Registry drift

Registry state is not trusted blindly.

Before reuse:
- verify PID/process is alive;
- verify health;
- mark stale entries `CRASHED`/`ORPHANED` when reality differs.
