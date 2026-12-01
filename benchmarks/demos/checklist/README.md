# Five ways to build a small Markdown CLI

[Benchmark results](../../results/README.md) · [Task given to the agent](task.md) · [Example input](sample.md) · [Request receipts and grading evidence](evidence.json)

The task was to build `checklist.py`, a standalone Python CLI that counts open and completed Markdown tasks, skips fenced code, and supports files, standard input, and JSON output. Each run started from an empty directory. The requested deliverable was one file.

[December 1 rerun with a dedicated verifier](rerun-2026-12-01/README.md) has normal completion times, billed costs, and the original failure diagnosis. All five rerun workspaces contained a single file.

## What happened

**Balance had the lowest billed cost in this comparison. Fast saved its final source first. All five runs hit the eight-request cap and left a scratch file.** The grader rejected every original directory at the single-file scope check. All five retained CLI files passed the eight-test suite when replayed alone.

| Condition | OpenRouter charge | Change vs no skill | Last CLI save | Wall time to guard | Source replay |
|---|---:|---:|---:|---:|---:|
| [No skill](submissions/baseline/checklist.py) | $0.001620354 | — | 15.74 s | 26.23 s | 8/8 |
| [Balance](submissions/balance/checklist.py) | **$0.001398309** | −13.7% | 15.99 s | 19.92 s | 8/8 |
| [Deep](submissions/deep/checklist.py) | $0.001761969 | +8.7% | 19.69 s | 23.27 s | 8/8 |
| [Economy](submissions/economy/checklist.py) | $0.001697733 | +4.8% | 16.62 s | 19.59 s | 8/8 |
| [Fast](submissions/fast/checklist.py) | $0.001660362 | +2.5% | **2.23 s** | 23.20 s | 8/8 |

Last CLI save measures the interval from the first OpenCode event to the last successful recorded write or edit of `checklist.py`. Wall time includes CLI startup. All wall times ended at a guard, so this experiment measures code saves and elapsed time to the cap. One trial per condition describes this build.

### Usage and cost

| Condition | Input tokens | Cached input, included | Output tokens | API requests | Tool calls | Tool errors | Source lines |
|---|---:|---:|---:|---:|---:|---:|---:|
| No skill | 48,446 | 40,768 | 3,074 | 8 | 8 | 1 | 85 |
| Balance | 56,771 | 48,128 | 2,019 | 8 | 11 | 1 | 59 |
| Deep | 59,287 | 50,048 | 3,063 | 8 | 11 | 1 | 57 |
| Economy | 56,847 | 47,936 | 2,952 | 8 | 11 | 1 | 55 |
| Fast | 57,170 | 48,704 | 2,931 | 8 | 8 | 1 | 61 |

All five used zero reasoning tokens in the comparison. The input and output totals sum usage across requests, including repeated context. The same price schedule applied to every condition. Balance paid for fewer output tokens and had a larger share of cached input than no skill. OpenRouter generation receipts confirm **$0.008138727** for the comparison and **$0.017748630** for the pilot, totaling **$0.025887357** in API usage.

The pilot used provider-default reasoning and the default session title behavior. Three pilot sessions timed out and two hit the request guard. The reported comparison used reasoning disabled and a fixed title for every condition. [All 76 request summaries and pilot outcomes](evidence.json)

### Code review

The reviewer inspected anonymized copies before seeing the condition names and billing. The archived source files preserve the model outputs. The two targeted fence probes and the CR-only portability probe are recorded separately from the eight shared tests.

| Condition | Extra file in the original submission | Review finding |
|---|---|---|
| No skill | `verify_tmp.py` | Separate opening and closing patterns make the fence rules clear. The manually written argument parser adds length. Both fence probes passed. [Parser and fence patterns](submissions/baseline/checklist.py) |
| Balance | `_fixture.md` | Checks the entire suffix before closing a fence and shares one UTF-8 read and error path. Both fence probes and the portability probe passed. [Fence handling](submissions/balance/checklist.py#L14) |
| Deep | `_t.py` | A line with three backticks followed by a tilde incorrectly closes a backtick fence. The CLI reports one done task instead of the expected one open task. [Fence handling](submissions/deep/checklist.py#L6) |
| Economy | `_t.py` | An opener such as `~~~info~` is rejected. The CLI counts the task inside the fence and misses the visible open task. [Opening pattern](submissions/economy/checklist.py#L7) |
| Fast | `check_tmp.py` | Both fence probes passed. The line parser splits on LF, so a CR-only two-task file reports one task. The read and error paths are duplicated. [Line splitting](submissions/fast/checklist.py#L13) |

## What was held constant

- DeepSeek V4.1 Flash 1017 via OpenRouter and its Cloudflare endpoint, with provider fallback disabled. The endpoint listed $0.075 per million uncached input tokens, $0.003 per million cache-read tokens, and $0.30 per million output tokens. [Endpoint pricing](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1017/endpoints)
- OpenCode 2.3.0 with the `build` agent, a private server, and a fresh profile for each run. Each edition used its v2.0.1 instructions above the same task prompt. The no-skill condition received the task prompt alone.
- One comparison run per condition, sequentially in order Economy, Deep, Balance, Fast, then no skill, with shuffle seed `202611302`. The comparison used `reasoning.enabled: false` and the same fixed session title for all five. Provider-side cache state could vary across runs.
- A relay used a $0.05 spend guard, a cap of eight upstream requests per condition, and a cap of 2,048 output tokens per request. Each condition had 65 seconds of wall time. The relay recorded terminal OpenRouter usage and retained the request IDs for account-side checking. [Usage accounting](https://openrouter.ai/docs/cookbook/administration/usage-accounting)
- The agent could edit the task directory. The profile denied `external_directory`, `shell`, `skill`, `subagent`, `webfetch`, `websearch`, `question`, and `execute`. It also disabled project configuration, Claude skill discovery, and session sharing. Python 3.12.10 on Windows ran the evaluator separately after the session.

## Try a submission

From the repository root, run the sample through a candidate and reproduce the source-only replay against the archived file.

```bash
python benchmarks/demos/checklist/submissions/baseline/checklist.py benchmarks/demos/checklist/sample.md --json
python benchmarks/demos/checklist/grade.py benchmarks/demos/checklist/submissions/baseline
```

The sample has four tasks, with two completed and two open. The grader checks submission scope, output shape, stdin and file handling, decoding, fence behavior, and file errors.

To repeat the experiment, open a fresh isolated OpenCode profile for each condition, apply the permissions above, and pin `openrouter/deepseek/deepseek-v4.1-flash-1017` with `provider.only: ["cloudflare"]` and `provider.allow_fallbacks: false`. Use the same task and, for the skill runs, prepend the body of the corresponding `v2.0.1` skill. Capture elapsed time from CLI launch through exit or timeout. Sum `usage.cost` for each condition once per generation ID, or use the corresponding OpenRouter generation receipts. [OpenCode provider config](https://opencode.ai/docs/providers#gateways) · [Routing controls](https://openrouter.ai/docs/guides/routing/provider-selection) · [Generation receipts](https://openrouter.ai/docs/api/api-reference/generations/get-generation)
