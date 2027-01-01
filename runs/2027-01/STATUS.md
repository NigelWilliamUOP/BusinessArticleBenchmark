# BMA-ARB monthly preparation, January 2027

## Release decision

The fixed BMA-ARB v0.1 12-task suite, five paper gates, £25 task budget, eight-hour limit and raw-pass-rate definition remain unchanged. Two primary model entries change: GPT-6.3 Astra replaces GPT-6.2 Astra, and Claude Opus 5.6 replaces Claude Fable 5.2. DeepSeek's alias now resolves to V4.1 Flash 1214. Gemini 4 Carbon and Grok 4.7 remain primary.

No provider run was initiated. Raw autonomous task pass rate is **not observed (0 initiated; denominator 0)**, not 0%. Workflow pass rates, evidence failures and clean execution are unobserved. Actual external model cost is £0.

## Panel and evidence reviewed

- OpenAI GPT-6.3 Astra API page and system card, released 11 December 2026. It is described as the flagship model for complex coding, analysis and research.
- Anthropic Claude Opus 5.6 and Sonnet 5.6 announcement/system-card entry, released 21 December 2026. Opus 5.6 is described as a model for long-running agentic coding and knowledge work.
- Google Gemini 4 Carbon remains the deep, long-horizon primary. Hydrogen is retained as an optional rapid-execution shadow.
- DeepSeek V4.1 Flash 1214, released 14 December 2026, is a model update behind the existing `deepseek-flash` alias.
- SpaceXSI published a Grok 121626 training-content summary dated 17 December, but no public API model ID or system card was found; Grok 4.7 therefore remains the reproducible API primary and Grok 121626 is tracked as a candidate rather than silently substituted.

## Run accounting

| Measure | January state |
| --- | ---: |
| Primary runs planned and remaining | 60 |
| Runs per primary model | 12 |
| Computational / synthesis / secondary-data | 20 / 20 / 20 |
| Optional shadow runs | 36 |
| Maximum primary spend | £1,500 |
| Actual spend | £0 |
| Historical unexecuted preparation rows | 240 |

September–December contain 240 unexecuted preparation rows. They remain archive evidence of intended runs, not temporal observations.

## Model versus harness

GPT-6.3 Astra, Claude Opus 5.6 and the DeepSeek 1214 alias update are model changes. January also records a harness repair, BMA-ARB-runner-guard-v0.3: cost-event accounting is now atomic, token/tool counts must be non-negative integers, and tests verify that terminated children are no longer alive. The task specification and scoring gates remain frozen.

## Claim ceiling and contamination

Retrieval contamination remains high because public prompts can be matched to known papers; training exposure is uncertain. Official scoring remains blocked until deterministic validator fixtures are implemented for all 12 tasks. The claim ceiling is **no benchmark result**: this is a model-landscape and launch-preparation record only.
