# Gate protocol

Decision vocabulary:

- PASS
- FAIL
- NEEDS_EVIDENCE

Generic gate artifact:

```json
{
  "gate": "DEFINE_GATE",
  "decision": "PASS",
  "evaluated_by": "product_critic",
  "evidence": ["artifact/path"],
  "criteria": [
    {
      "name": "Outcome is measurable",
      "result": "PASS",
      "evidence": "Target is explicit."
    }
  ],
  "blockers": [],
  "residual_risks": [],
  "confidence": "High"
}
```

A PASS:
- needs explicit criteria;
- needs evidence;
- cannot contain blockers;
- cannot contain non-PASS required criteria.

Confidence is not evidence.
