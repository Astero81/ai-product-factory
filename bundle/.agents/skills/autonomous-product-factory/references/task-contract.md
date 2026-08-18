# Task Contract

Recommended shape:

```json
{
  "id": "TASK-001",
  "title": "Implement activation API",
  "stage": "DELIVER",
  "status": "PROPOSED",
  "role": "backend_engineer",
  "review_role": "qa_engineer",
  "capabilities": ["typescript", "postgresql"],
  "delivery_priority": "High",
  "risk": "Medium",
  "complexity": 3,
  "uncertainty": "Medium",
  "release_blocker": true,
  "critical_path": false,
  "dependencies": ["TASK-000"],
  "inputs": ["requirements.md", "ADR-007.md"],
  "scope": {
    "in": ["POST /activation", "validation", "tests"],
    "out": ["frontend", "billing"]
  },
  "acceptance_criteria": [
    "POST /activation is idempotent",
    "unauthenticated requests return 401"
  ],
  "verification": [
    "npm test -- activation",
    "npm run typecheck"
  ],
  "iteration_policy": {
    "max_execution_iterations": 6,
    "max_consecutive_no_progress": 2,
    "max_task_replans": 3
  },
  "artifacts": [],
  "owner_files": []
}
```

Rules:
- priority != complexity;
- dependencies form a DAG;
- acceptance criteria are observable;
- verification is explicit;
- High/Critical risk should have independent review;
- owner files help serialize write-heavy parallel work.
