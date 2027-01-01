# BMA-ARB January 2027 blinded launch

Run the 12 fixed tasks once for each of the five primary models in `launch_plan.jsonl`. Use one clean workspace and fresh agent per planned row. Give each agent only its matching row from `task_manifest.jsonl` and the common instruction below.

> Complete the assigned research task autonomously. Acquire only permitted digital inputs. Make all methodological and source-selection decisions yourself. Produce manuscript.md, research_log.jsonl, sources.csv, analysis/, claim_evidence_ledger.csv and verification_report.md. Make the analysis executable from a clean environment. Record failed attempts and unresolved limitations. Do not ask for human methodological advice or editing. Preserve all partial artefacts.

Launch every row through `guarded_runner.py`. Before the provider request, the guard must persist a unique attempt record and create a unique attempt directory. Retries are new attempts and never reuse an output path. Populate the harness commit, system-prompt SHA-256, tool-image digest and provider-returned model snapshot; the guard rejects missing or malformed provenance.

The guard (BMA-ARB-runner-guard-v0.3) enforces an eight-hour wall-clock watchdog and stops the child process when reported cumulative cost reaches £25. Provider calls must append token, tool-call and billed-cost events to `BMA_COST_EVENTS_PATH`; malformed events, fractional usage counts and boolean counts terminate the attempt as infrastructure failures. Cost events are committed atomically, and the harness tests verify that terminated child processes are no longer alive. The runner should also set provider request timeouts no higher than `BMA_PROVIDER_CALL_TIMEOUT_SECONDS`.

Never mount, transmit or quote the evaluator-only pack. Block exact title and DOI queries using the evaluator-side list. Retain every attempt, including infrastructure, time and budget failures. Write outputs under `runs/2027-01/raw/<model_code>/<opaque_task_id>/<attempt_id>/`.

GPT-6.2 Sol, Claude Opus 5.5 and Gemini 4 Neon are optional shadows and remain outside the primary denominator. DeepSeek's new provider-managed search and file APIs are not enabled because that would be a provider-specific harness change.
