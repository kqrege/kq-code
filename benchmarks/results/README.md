# Benchmark results

[Back to KQ Code](../../README.md) · [Benchmark guide](../README.md)

## Checklist rerun · December 1, 2026

All five DeepSeek sessions finished normally and left no scratch files after the setup added a shared verifier. Four passed all eight final checks and Economy passed five. The rerun cost $0.002543439 in OpenRouter usage. [Completion times, source files, and failure analysis](../demos/checklist/rerun-2026-12-01/README.md)

## Small-build case study · November 30, 2026

DeepSeek V4.1 Flash 1017 built the same small Markdown CLI with no skill and each KQ edition. The case study includes source snapshots, blinded code review, scope outcomes, timings, tokens, and OpenRouter receipts. Total API usage was 2.59¢ including calibration. [Checklist CLI comparison](../demos/checklist/README.md)

## Fast v2.0.1 follow-up · November 30, 2026

The follow-up compares Fast v2.0.0, Fast v2.0.1, and no skill in 126 attempts across DeepSeek Flash 1017 and GPT-5.4 Mini. Fast v2.0.1 passed more attempts than v2.0.0 on both models. It beat no skill only on DeepSeek. [Diagnosis and matched comparisons](2026-11-30-fast-followup.md) · [Attempt data](2026-11-30-fast-followup.json)

## DeepSeek V4.1 Flash 1017 · November 30, 2026

OpenCode ran seven coding tasks in eight conditions, with one attempt per task per condition. See the [full report](2026-11-30-deepseek-flash-1017.md) and [all 56 attempt records](2026-11-30-deepseek-flash-1017.json).

| Condition | Passed | Failed |
|---|---:|---:|
| KQ Deep | 6 | 1 |
| KQ Balance | 5 | 2 |
| KQ Economy | 5 | 2 |
| KQ Fast | 4 | 3 |
| Original KQ | 5 | 2 |
| No skill | 5 | 2 |
| Caveman v5.1.0 | 5 | 2 |
| Ponytail v5.3.3 | 2 | 5 |

Deep passed one more case than the no-skill condition. That difference came from the trust-boundary task, where the no-skill attempt timed out. On four cases that both Economy and no skill passed, the ratio of summed estimated costs was 0.881 and the ratio of summed tokens was 1.491. Sixteen attempts failed the file-scope gate. The suite has one model and one trial per cell, so these numbers describe this run.

### Experiment settings

| Setting | Value |
|---|---|
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, OpenRouter default routing |
| Agent | OpenCode 2.3.0, `build`, private server and a fresh isolated profile for each attempt |
| Model settings | Client and provider defaults for effort, sampling, context and caching |
| Runtime | Windows 11 Pro build 26300, Python 3.12.10, Node.js 24.22.0 |
| Grading | Six fixtures on Windows. The eight saved trust-boundary workspaces were graded on Ubuntu 24.04 with Python 3.12.16 for symlink support. |
| Conditions | Skill bodies injected above each identical task prompt. No skill is the common task prompt alone. |
| Schedule | One trial per cell, shuffle seed `20261130`, four concurrent OpenCode workers, 90-second cap per attempt |
| Tools | Empty user profiles. Local workspace tools available. External directories, shell, native skill loading, subagents, questions, web search, web fetch and Code Mode disabled in the benchmark profile. |
| Usage | OpenCode step telemetry available for 54 attempts. Known costs sum to $0.134073 in client estimates. |

The reported duration includes CLI startup and shared concurrency. Use sequential runs to measure standalone latency. OpenRouter handled routing and caching. Dollar values are OpenCode estimates. The successful-attempt medians and paired ratios describe different subsets, as indicated by their denominators. Checks grade behavior and file scope on small fixtures. End-to-end UI quality, long-session behavior and native competitor plugins need separate tests.

The JSON records preserve execution order, fixture and skill hashes, evaluator return codes, tool usage, exit status, timeout and scope outcomes. The public dataset contains summarized evidence. The setup pilot and native activation checks are separate from the 56-attempt matrix.

### Reproduce this comparison

Use the [benchmark guide](../README.md) and the model ID above. Compare `baseline`, `v1`, `balance`, `deep`, `economy`, `fast`, `caveman` and `ponytail` for the seven cases from `python benchmarks/bench.py list`. Set `--trial 1`, `--agent build` and `--timeout 90`. Use the machine-readable attempt order and a clean profile per run. Keep the four-worker schedule to match this setup and use a symlink-capable grading environment.

Fetch the upstream skill files at these revisions and supply them with `prepare --skill-file`.

- Caveman v5.1.0, revision `35c0b3066f039a5e49f07faec2585270da15e37f`. [Pinned SKILL.md](https://github.com/JuliusBrussee/caveman/blob/35c0b3066f039a5e49f07faec2585270da15e37f/skills/caveman/SKILL.md)
- Ponytail v5.3.3, revision `7801d061243d7b753bad0e0b3c057cd250b11755`. [Pinned SKILL.md](https://github.com/DietrichGebert/ponytail/blob/7801d061243d7b753bad0e0b3c057cd250b11755/skills/ponytail/SKILL.md)

## Native activation checks

In seven separate OpenCode 2.3.0 sessions with the same model, the native `skill` event confirmed the intended edition in all four explicit requests, Balance in an unnamed coding request with the installed default, and Fast when explicitly selected with Balance as the default. The non-coding prompt produced no skill event. These probes used separately installed skills in temporary profiles.

Installer tests covered all 12 client-and-edition combinations on disk. A temporary Codex app-server profile discovered an installed edition using its configured skills path. Live model activation coverage is limited to OpenCode.
