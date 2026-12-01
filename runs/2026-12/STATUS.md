# BMA-ARB monthly preparation, December 2026

## Release decision

The fixed BMA-ARB v0.1 12-task suite, five paper gates, £25 task budget and eight-hour limit remain unchanged. Three primary models change: GPT-6.2 Astra replaces GPT-6 Astra; Claude Fable 5.2 replaces Fable 5.1; and Gemini 4 Carbon replaces Gemini 4 Argon. Grok 4.7 and DeepSeek V4.1 Flash 1017 remain primary.

No provider run was initiated. Raw autonomous task pass rate is **not observed (0 initiated; denominator 0)**, not 0%. Workflow pass rates, evidence failures and clean execution are unobserved. Actual external model cost is £0.

## December primary panel

| Provider | December primary model | Setting | Change from November |
| --- | --- | --- | --- |
| OpenAI | GPT-6.2 Astra | max | Replaces GPT-6 Astra. |
| Anthropic | Claude Fable 5.2 | max | Replaces Claude Fable 5.1. |
| Google | Gemini 4 Carbon | high | Replaces Gemini 4 Argon. |
| SpaceXAI | Grok 4.7 | xhigh | No primary text-model change. |
| DeepSeek | V4.1 Flash 1017 | max | No model-weight change. |

GPT-6.2 Sol, Claude Opus 5.5 and Gemini 4 Neon are optional shadows. DeepSeek's 13 November search, file and URL APIs are treated as provider-specific harness/tool changes, not as a new model, and are excluded from the fixed cross-provider execution environment.

## Run accounting

| Measure | December state |
| --- | ---: |
| Primary runs planned and remaining | 60 |
| Runs per primary model | 12 |
| Computational / synthesis / secondary-data runs | 20 / 20 / 20 |
| Optional shadow runs | 36 |
| Maximum December primary spend | £1,500 |
| Actual spend | £0 |

September through November contain 180 further unexecuted preparation rows. They cannot be relabelled as historical observations because their harnesses and provider-resolved snapshots were not frozen. They remain an archive of intended runs.

## Model versus harness change

The OpenAI, Anthropic and Google replacements are model changes. December also introduces a declared harness change, BMA-ARB-runner-guard-v0.2, in response to the November review. It adds a durable pre-submit attempt ledger, unique attempt IDs and directories, a wall-clock watchdog, a reported-cost stop and a stricter completed-run provenance schema. These controls do not change the tasks or scoring gates, but any future comparison must record the harness version.

## Contamination and claim ceiling

Retrieval contamination remains high because public prompts are semantically close to identifiable papers. Title and DOI blocking cannot prevent paraphrase-based discovery. Training exposure remains uncertain. Official scoring is blocked because all 12 deterministic validator fixtures remain unbuilt.

The claim ceiling is **no benchmark result**. This release is a model-landscape, harness and run-preparation record only. It does not estimate model capability, AI authorship, publication acceptance or the autonomous share of business and management research.

## Official sources reviewed

- OpenAI API changelog and GPT-6.2 system card, 17 November 2026.
- Anthropic Fable 5.2 announcement, model documentation and system-card index, 9 November 2026.
- Google DeepMind Gemini 4 Carbon and Neon model cards, 10 and 18 November 2026.
- SpaceXAI release notes through 19 November 2026: no new general text model after Grok 4.7.
- DeepSeek change log, 13 November 2026: provider-managed application APIs added without a model-weight release.
