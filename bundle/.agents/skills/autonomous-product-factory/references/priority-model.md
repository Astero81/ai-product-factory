# Priority model

## Business Priority
Initiative importance.

## Delivery Priority
Task importance:
- Critical
- High
- Normal
- Low

## Execution Order
Only READY tasks are eligible.

Hard filters:
- dependency readiness;
- gate state;
- policy/safety;
- environment/tool availability.

Order eligible work by:
1. release blocker;
2. delivery priority;
3. critical path;
4. real deadline;
5. downstream unblock value;
6. risk/uncertainty reduction;
7. smaller reversible batch as tie-breaker.

Complexity affects decomposition, estimates, model/capability choice, and verification depth.
Complexity does not raise importance.
