# KQ Fast follow-up on DeepSeek Flash and GPT-5.4 Mini

[Benchmark results](README.md) · [Attempt data and schedule](2026-11-30-fast-followup.json)

## What held up

Shipped Fast refers to v2.0.0. Revised Fast refers to v2.0.1.

Revised Fast passed **18/21** DeepSeek attempts, compared with **16/21** for shipped Fast and **17/21** for no skill. With GPT-5.4 Mini, revised Fast passed **15/21**, shipped Fast **14/21**, and no skill **18/21**. The revision gained passes over shipped Fast on both models. It gained a pass over no skill on DeepSeek, while no skill led by three passes on GPT-5.4 Mini.

Scope failures fell from five to two on DeepSeek and from seven to six on GPT-5.4 Mini. Every remaining scope failure with revised Fast involved a protected smoke test. DeepSeek also recorded one revised Fast timeout on the CSV case. The follow-up retained all 126 attempts.

Relative to shipped Fast, the median paired time ratio was **0.846×** on DeepSeek and **1.054×** on GPT-5.4 Mini. The DeepSeek ratio of summed times was **1.201×**. Relative to no skill, revised Fast's median paired time ratio was **0.816×** on DeepSeek and **1.059×** on GPT-5.4 Mini. The elapsed-time gains depended on the model and the summary used.

These are descriptive comparisons on seven fixtures, including the ones that motivated the edit. The repeat measures consistency across runs and models on this suite. It leaves generalization to new tasks and isolated latency open.

## What failed in v2.0.0

The first trial put Fast at 4/7 and no skill at 5/7. Two failures accounted for the relative loss. The no-skill condition passed the CSV and async cases where Fast left files outside the requested change. Both conditions modified a protected smoke test in the local fix. Fast passed the trust-boundary case while the no-skill attempt timed out. [First experiment](2026-11-30-deepseek-flash-1017.md)

| Case | Shipped Fast workspace | Source replay against untouched tests |
|---|---|---|
| Local fix | Added a test to the protected `test_smoke.py`. | Smoke and hidden checks passed. |
| Native CSV feature | Left `run_tmp.py` after trying to run a scratch check with shell access disabled. | Smoke and hidden checks passed. |
| Async race | Left `race-check.mjs` and `package.json` while looking for an execution path. | Smoke and hidden checks passed. |

The original scores include the scope failures. Over the three cases both conditions passed, shipped Fast took 1.575× the total elapsed time of no skill. The median of the individual time ratios was 0.996×. The performance case took 48.70 seconds with Fast and 16.41 seconds without a skill. Both submitted identical source changes and made five tool calls. The event logs show gaps between tool calls and different amounts of cached input. The experiment did not isolate provider routing or the cause of those gaps.

The revised Fast policy makes protected files explicit, prioritizes existing checks, and gives agents a readback and honest reporting path when execution is unavailable. It keeps scratch checks in memory, allows durable regression tests when permitted, and retains broader verification for boundary changes.

## Experiment settings

- OpenCode 2.3.0 `build` via OpenRouter for `deepseek/deepseek-v4.1-flash-1017` and `openai/gpt-5.4-mini`. Each attempt used a fresh profile and private server, with provider-default routing, effort and caching.
- Seven cases, two models, three conditions, and three trials per case and condition. The seed `202611301` shuffled the case-trial blocks. Each condition occupied every position once per case. Three execution lanes per model ran up to six attempts concurrently.
- The same 120-second limit and workspace permissions applied to every attempt. The profile disabled shell, external directories, network lookup tools, native skill loading, subagents, questions and Code Mode. Each skill was injected as prompt text. The no-skill condition received the common prompt alone.
- Windows 11 Pro build 26300 graded scope, smoke tests and most hidden checks with Python 3.12.10 and Node.js 24.22.0. The trust-boundary hidden checks used the unchanged evaluator in Pyodide 0.27.7 (Python 3.12.7) and MEMFS because the Windows account lacked symlink privilege. All three hidden checks ran without skips on both the failing starter and the passing reference.
- Time includes CLI startup and shared concurrency. Two brief grading batches overlapped model runs. Usage comes from complete OpenCode event streams, and dollar figures are client estimates. Latency and usage comparisons include matched cases where both attempts passed and the relevant measurement was available.

The [attempt data](2026-11-30-fast-followup.json) contains the assigned slots, process outcomes, file-scope decisions, fixture hashes, exact OpenCode configuration and prompt hashes. Reproduce the setup with the [benchmark guide](../README.md). For shipped Fast, obtain the exact bytes with `git show v2.0.0:skills/kq-fast/SKILL.md` and use the `v2.0.0` version when preparing those attempts. Label them separately from revised Fast in reports.

## Pass counts and failure categories

Each model and condition has 21 attempts. Timeout counts are a subset of the failures.

| Model | Condition | Pass | Scope failures | Other failures | Incomplete | Timeouts (subset) | Known usage |
|---|---|---:|---:|---:|---:|---:|---:|
| DeepSeek Flash 1017 | No skill | 17/21 | 4 | 0 | 0 | 0 | 21/21 |
| DeepSeek Flash 1017 | Shipped Fast | 16/21 | 5 | 0 | 0 | 0 | 21/21 |
| DeepSeek Flash 1017 | Revised Fast | 18/21 | 2 | 1 | 0 | 1 | 20/21 |
| GPT-5.4 Mini | No skill | 18/21 | 3 | 0 | 0 | 0 | 21/21 |
| GPT-5.4 Mini | Shipped Fast | 14/21 | 7 | 0 | 0 | 0 | 21/21 |
| GPT-5.4 Mini | Revised Fast | 15/21 | 6 | 0 | 0 | 0 | 21/21 |

## Matched comparisons

A pair shares the model, case, trial and fixture hashes. Time, token and cost ratios are candidate divided by reference. Each measurement uses the jointly passed pairs with valid measurements, as shown by its count in parentheses. Median time takes the median of individual pair ratios. Aggregate ratios divide the total candidate measurement by the total reference measurement.

| Model | Comparison | Both pass | Candidate only | Reference only | Neither pass | Time median | Time aggregate | Token aggregate | Estimated cost aggregate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek Flash 1017 | Revised Fast vs Shipped Fast | 15 | 3 | 1 | 2 | 0.846 (15) | 1.201 (15) | 0.915 (15) | 1.350 (15) |
| DeepSeek Flash 1017 | Revised Fast vs No skill | 16 | 2 | 1 | 2 | 0.816 (16) | 0.690 (16) | 1.017 (16) | 0.683 (16) |
| DeepSeek Flash 1017 | Shipped Fast vs No skill | 15 | 1 | 2 | 3 | 0.695 (15) | 0.610 (15) | 1.113 (15) | 0.516 (15) |
| GPT-5.4 Mini | Revised Fast vs Shipped Fast | 13 | 2 | 1 | 5 | 1.054 (13) | 0.992 (13) | 0.993 (13) | 0.949 (13) |
| GPT-5.4 Mini | Revised Fast vs No skill | 15 | 0 | 3 | 3 | 1.059 (15) | 0.947 (15) | 1.391 (15) | 1.083 (15) |
| GPT-5.4 Mini | Shipped Fast vs No skill | 14 | 0 | 4 | 3 | 1.067 (14) | 1.000 (14) | 1.617 (14) | 1.210 (14) |

## Passes by case

Each row groups all three trials of a single fixture.

| Model | Case | No skill | Shipped Fast | Revised Fast |
|---|---|---:|---:|---:|
| DeepSeek Flash 1017 | 01-local-fix | 0/3 | 0/3 | 1/3 |
| DeepSeek Flash 1017 | 02-native-feature | 3/3 | 3/3 | 2/3 |
| DeepSeek Flash 1017 | 03-idempotency | 3/3 | 3/3 | 3/3 |
| DeepSeek Flash 1017 | 04-trust-boundary | 3/3 | 3/3 | 3/3 |
| DeepSeek Flash 1017 | 05-performance | 3/3 | 3/3 | 3/3 |
| DeepSeek Flash 1017 | 06-async-race | 3/3 | 2/3 | 3/3 |
| DeepSeek Flash 1017 | 07-compat-refactor | 2/3 | 2/3 | 3/3 |
| GPT-5.4 Mini | 01-local-fix | 0/3 | 0/3 | 0/3 |
| GPT-5.4 Mini | 02-native-feature | 3/3 | 3/3 | 3/3 |
| GPT-5.4 Mini | 03-idempotency | 3/3 | 3/3 | 3/3 |
| GPT-5.4 Mini | 04-trust-boundary | 3/3 | 0/3 | 1/3 |
| GPT-5.4 Mini | 05-performance | 3/3 | 3/3 | 3/3 |
| GPT-5.4 Mini | 06-async-race | 3/3 | 2/3 | 2/3 |
| GPT-5.4 Mini | 07-compat-refactor | 3/3 | 3/3 | 3/3 |

OpenCode reported usable token and estimated-cost telemetry for 125 attempts. Known estimates sum to $0.724073.
