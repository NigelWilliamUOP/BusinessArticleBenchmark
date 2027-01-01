# January 2027 pack validation

- Fixed specification: BMA-ARB v0.1, 12 tasks; 60 unique primary rows; 12 per model.
- Workflow balance: 20 computational, 20 synthesis, 20 secondary-data runs.
- Runner/evaluator separation verified; no gold identifiers in runner files.
- Metrics remain null: no external provider execution.
- Cost is £0 actual; £1,500 maximum primary budget.
- Harness guard v0.3 adds atomic cost-event accounting and strict integer usage validation; five local tests pass, including verified child termination.
- Official scoring remains blocked until 12 deterministic validator fixtures are built.
- Contamination: high retrieval risk; training exposure uncertain.
