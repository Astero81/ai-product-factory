# External Tracker Sync — One-Way Export Discipline

The work graph is the single source of truth for decomposition. External
trackers (GitHub Issues, Jira, ...) are **views**, synchronized outward
only. Two-way automatic sync creates split-brain state machines, which is
exactly what APF exists to prevent.

## Direction of truth

```text
work-graph.json  ──export──▶  tracker issues
       ▲                          │
       └──── human reconciliation ┘
```

- Status changes made directly in the tracker are NOT authoritative.
- Reconciliation happens deliberately: a human/orchestrator compares the
  tracker view against the work graph, then updates the work graph and
  records evidence for accepted changes.

## Export

```text
python <skill-path>/scripts/export_issues.py work-graph.json \
  --out issues.ndjson [--only-release-blockers] [--label-prefix apf]
```

Output: NDJSON objects `{title, body, labels}`. Each body embeds
`<!-- apf-task: <task-id> -->` for deterministic reconciliation mapping.

The script performs no network I/O. Publishing is an orchestrator action
with explicit timeouts, e.g. one `gh issue create` call per line using
`--title`/`--body-file` from a temp file, respecting host command timeout
policy.

## Label conventions

- `<prefix>` (default `apf`) marks APF-managed issues;
- `<prefix>:priority-<level>` from `delivery_priority`;
- `<prefix>:role-<role>` from task role;
- `<prefix>:release-blocker` when `release_blocker: true`.

## When to export

1. After Planning Gate PASS — initial publication of the wave.
2. On decomposition change — export only newly added contracts.
3. Never export tasks still in PROPOSED with unresolved dependencies as
   if they were actionable; filters are the exporter's caller's duty.

## Reconciliation procedure

1. List tracker issues carrying the APF marker footer.
2. For each, find the task id in the current work graph:
   - task DONE, issue open → close with evidence link;
   - task absent → issue is stale; comment and close, do not delete;
   - issue closed but task not DONE → investigate; either reopen or fix
     the work graph status; whichever direction, record why.
3. Record the reconciliation summary as a telemetry event.

## Anti-patterns

- Importing tracker state automatically back into lifecycle state.
- Editing exported NDJSON by hand instead of re-running the exporter.
- Letting the tracker become a second backlog that outlives the initiative.
- Deleting tracker issues (history belongs in the tracker, closed).
