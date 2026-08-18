# Runtime Cleanup and Recovery

## Cleanup ownership

Product Factory may stop only services it owns or that the user explicitly asked it to adopt.

Never kill unknown user processes just to free a port.

## Shared service cleanup

Before stop:
1. remove completed consumer;
2. inspect remaining READY/RUNNING consumers;
3. stop only when no consumer still needs it, unless explicit shutdown requested.

## Session/release cleanup

Before final report:
- identify Product Factory-owned local services;
- stop those no longer required;
- mark registry STOPPED;
- retain logs for audit.

## Orphan recovery

An orphan is a service with inconsistent ownership/state, e.g.:
- registry says READY but PID is gone;
- PID exists but health fails;
- owner task/thread disappeared;
- port belongs to a different process than recorded.

Recovery sequence:
1. verify process identity;
2. verify health/port;
3. classify;
4. restart only owned service if appropriate;
5. otherwise mark ORPHANED/UNHEALTHY and escalate.

## Port conflict

`PORT_IN_USE_UNOWNED` is not solved by silently using another port.

Options:
- user confirms existing service should be used/adopted;
- identify and stop an owned stale service;
- change expected port through an explicit task/config decision.
