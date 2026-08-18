# Decision Coverage

Interview completeness must be measurable.

## Levels

- CRITICAL
- IMPORTANT
- OPTIONAL

## Applicable states

A decision contributes to coverage if:
- it is applicable;
- it belongs to the current or earlier required stage.

`NOT_APPLICABLE` counts as dispositioned, not unresolved.

## Pass requirements for GUIDED_FULL_INTERVIEW

- CRITICAL resolved/not-applicable: 100%
- IMPORTANT resolved/not-applicable: 100%
- blocking unknowns: 0
- Requirements Auditor: PASS

OPTIONAL may remain unresolved.

## Coverage report

Example:

```text
Domain                 Critical    Important    Optional
PRODUCT                5/5         4/4          1/3
FUNCTIONAL             8/8         9/9          2/5
UX                     4/4         8/8          2/6
SECURITY               4/4         3/3          0/2
...
```

## Domain universe

Possible domains:
- BUSINESS_PRODUCT
- TARGET_USERS
- SCOPE_MVP
- FUNCTIONAL
- ROLES_PERMISSIONS
- UX
- VISUAL_DESIGN
- CONTENT
- DATA
- IDENTITY_AUTH
- BILLING
- INTEGRATIONS
- ADMIN_OPERATIONS
- ANALYTICS
- SECURITY
- PRIVACY_COMPLIANCE
- NFR
- LOCALIZATION
- ARCHITECTURE
- DELIVERY_OPERATIONS
- AI_SYSTEM

Activate domains only when applicable.
