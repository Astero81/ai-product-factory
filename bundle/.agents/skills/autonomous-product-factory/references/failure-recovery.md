# Failure recovery

Classes:
- TRANSIENT
- BAD_IMPLEMENTATION
- BAD_REQUIREMENT
- BAD_DECOMPOSITION
- BAD_SOLUTION
- BAD_PROBLEM_ASSUMPTION
- MISSING_CONTEXT
- MISSING_CAPABILITY
- ENVIRONMENT
- DEPENDENCY
- POLICY_BLOCK
- UNKNOWN

Escalation:
- L0 local correction
- L1 re-plan task
- L2 specialist/reassignment
- L3 decompose
- L4 back to DEVELOP
- L5 back to DEFINE
- L6 back to DISCOVER
- L7 BLOCKED / STOPPED

A blind retry is acceptable only for a clearly transient failure.
