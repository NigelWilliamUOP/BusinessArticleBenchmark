# December 2026 pack validation

- Fixed task specification: BMA-ARB v0.1; 12 tasks.
- Primary launch rows: 60 unique planned runs; 12 per primary model.
- Workflow profile: 20 computational, 20 synthesis and 20 secondary-data model-task runs.
- Runner/evaluator separation: runner files contain no canonical task IDs, target titles, target DOIs or validator-family labels from the gold manifest.
- Metrics: pass rate, workflow pass rates, evidence failures and clean execution remain null because no run was initiated.
- Cost: £0 actual; £1,500 maximum for the 60 primary runs.
- Harness: BMA-ARB-runner-guard-v0.2 passed four tests covering unique attempts, pre-submit provenance rejection, wall-clock termination and reported-cost termination.
- Provenance: completed attempts require a harness commit, system-prompt SHA-256, tool-image digest and provider-resolved model snapshot.
- Official scoring: blocked until the 12 deterministic validator fixtures are implemented and tested.
- Contamination: high retrieval risk; training exposure uncertain.
