# KQ benchmarks

[Back to README](../README.md) · [Results and experiment record](results/README.md)

## What is actually tested?

The runner supplies identical small coding tasks to fresh agents, prepares clean project copies, grades existing smoke tests plus separate evaluators, checks changed-file scope, records reported usage and generates comparisons. Seven cases cover Python and JavaScript. They are small controlled exercises, not a substitute for real-world repository benchmarks.

**Isolation**. Use a disposable VM, container, or restricted account for agents and generated code. Keep evaluator and reference files outside the agent's accessible filesystem. Transfer the completed workspace for grading and run `score` without provider credentials. The grading process executes the agent's code in a fresh copy without bytecode, test cache, or Git metadata. External model runs may cost money.

## 1. Check the fixtures

Requirements: Python 3.10+, Node.js 20+ on PATH, and a filesystem where the runner can create symlinks. No Python or npm dependencies. On Windows, enable symlink creation in the disposable environment or use WSL/Linux. A skipped symlink check makes that fixture incomplete. Repeat `--case <id>` on `selftest` to check a subset and report the excluded fixture explicitly.

```bash
python benchmarks/bench.py list
python benchmarks/bench.py selftest
```

The self-test checks that each starter fails its hidden evaluator, the known-correct reference passes all checks, and extra unrelated files are flagged. The included reference implementations are not model outputs. Never expose them to the agent during a scored run.

## 2. Prepare a clean comparison

Run the benchmark commands from the repo root. Choose an output directory outside any project or parent directory with agent instructions. The examples use `../kq-runs`. Replace `provider/model-id` with the exact enabled model ID and `p1` with the profile identifier from your experiment record.

```bash
python benchmarks/bench.py prepare --case 01-local-fix --condition baseline --model provider/model-id --profile p1 --trial 1 --out ../kq-runs/baseline-01-1
python benchmarks/bench.py prepare --case 01-local-fix --condition economy --model provider/model-id --profile p1 --trial 1 --out ../kq-runs/economy-01-1
```

Available conditions: `baseline`, `v1`, `balance`, `deep`, `economy`, `fast`, `ponytail`, `caveman`. The last two require `--skill-file /path/to/pinned/SKILL.md`. Record the original commit, license and selected mode, and do not bundle third-party text publicly without permission. The runner records SHA-256 hashes of the instructions, prompt and fixture. A run directory cannot be reused accidentally.

Each output contains `workspace/` (starter project), `prompt.md`, `manifest.json`, and, for skill conditions, `instructions.md` (exact input file). Skill conditions add the skill body to the user message. The no-skill baseline receives the same task and shared task instructions. This measures the effect of providing skill text through the same channel across conditions. The evaluator runs later, outside the agent workspace. Native activation and plugin hooks require separate experiments.

## 3. Run the agent

**Manual (any harness):** open only the run's `workspace/` as the project in a new agent session. Copy the contents of `prompt.md` into the chat, run the task, and let the agent finish. Use the same permissions, tools, model, effort and limits across conditions. Disable other skills/plugins or instruction layers that might affect one condition more than another, including global auto-loaded KQ. Set `--harness` on prepare if not using OpenCode.

**OpenCode CLI helper**. Use OpenCode v2 with an authenticated provider in a clean profile. Verify your version with `opencode --version` and the supported options with `opencode run --help`.

```bash
python benchmarks/bench.py run-opencode ../kq-runs/baseline-01-1
python benchmarks/bench.py run-opencode ../kq-runs/economy-01-1
```

The helper starts a private OpenCode server with `--standalone`, sends the prompt over standard input, and captures raw `agent.jsonl`, stderr, exit status, and wall time. The helper disables project config and Claude skill discovery through the OpenCode environment. Skills from other sources can still load when present in the profile. Use a separate home and XDG config, data, cache, and state directories to keep global instructions, skills, plugins, and existing sessions out of the experiment. Configure the same permissions in the isolated profile for every run. See [OpenCode CLI commands](https://opencode.ai/docs/cli/commands) and [OpenCode permissions](https://opencode.ai/docs/permissions/).

Set the same `--agent` and `--timeout` for every run. On Windows, pass `--executable C:/path/to/opencode.exe` when `opencode` resolves to a batch wrapper. Keep timed-out and failed runs in the experiment. Check for residual processes before further runs. Run sequentially when measuring unshared latency.

For manual runs, time the same interval for each condition (from submitting the prompt until final response, including tool calls). For the CLI helper, the recorded time includes CLI startup. Do not mix manual and CLI timings under the same profile.

## 4. Record usage and score

For OpenCode v2 runs, `score` reads the captured duration and extracts usage from a successful stream with paired steps, a terminal stop, and no retry events. Token totals add the five disjoint [OpenCode token categories](https://github.com/anomalyco/opencode/blob/v2.3.0/packages/schema/src/token-usage.ts). The input field excludes cached input and the output field excludes reasoning. Dollar amounts are client estimates. An unavailable or ambiguous estimate stays empty. Streams may omit the final step on some OpenCode versions. See [OpenCode issue #53207](https://github.com/anomalyco/opencode/issues/53207).

For other harnesses or verified provider billing, supply a JSON file using `metrics.example.json`. An explicit metrics file replaces automatic usage and can override elapsed time. The result labels the data as supplied JSON and records the file's SHA-256. Document how the source counts tokens and cost, and leave fields null when unavailable. Apply the same accounting policy to every run in the profile.

```bash
python benchmarks/bench.py score ../kq-runs/baseline-01-1
python benchmarks/bench.py score ../kq-runs/economy-01-1
```

Omit `--metrics` for automatic OpenCode usage or when manual usage is unavailable. The score writes `result.json`, `smoke.log` and `hidden.log` where applicable. A nonzero score exit is a recorded fail or incomplete run, not a reason to discard it. Existing smoke tests are immutable; unrelated files or symlinks fail scope checks, and new root-level test files are allowed. Line counts are descriptive, not a quality score. The complexity and refactor tests use proxies rather than a formal complexity proof or a complete semantic refactor analysis. Inspect those diffs before making claims.

## 5. Generate a report

```bash
python benchmarks/bench.py report ../kq-runs --out benchmarks/results/report.md
```

The report groups by model, harness, profile and injection method. It shows pass counts for all recorded attempts and medians for passed runs with known metrics. Paired comparisons use matching case/trial and identical evaluator/starter hashes; ratios compare only pairs where both passed. Token and dollar ratios also require matching usage provenance. Missing measurements stay missing. A ratio below 1 means lower measured usage/time, not necessarily better quality. The report includes instruction hashes; do not mix revisions in one profile.

## 6. Run the full experiment

Start with a cheap smoke comparison: one case × baseline and the four KQ editions. Then run all seven cases for each condition. For publication, aim for at least 3–5 trials per task/condition across at least two model capability tiers, with a randomized/interleaved condition order. Keep the same experiment design across trials. You can start with one budget model and later repeat with a stronger model. Track failures, refusals, timeouts, missing metrics and rework. Do not stop or exclude a condition because the early results are unfavorable. Record cache state; if you cannot control caching, report it and avoid attributing differences solely to the skill.

Use the same model/provider snapshot, client version, system prompts, agent mode, tools, max steps, context limits, effort, sampling parameters (where exposed), workspace contents, environment and verification timeouts. Avoid putting the repository or benchmark instructions in an agent's ancestor discovery directories. Compare pinned Ponytail/Caveman skill bodies using the same injection mechanism; this is not a test of their full plugin/hooks. For a full native-plugin comparison, preregister a separate experiment and keep installation mechanics consistent with the product being tested.

## Manual quality review

Automated tests do not establish that a model followed every KQ rule. Review a blinded sample of final diffs and transcripts (hide condition identity where practical), ideally with two reviewers. Use a consistent rubric: 0 = violated, 1 = partially met, 2 = met, N/A = not applicable. Record concrete evidence instead of guessing internal reasoning.

| Dimension | Evidence to review |
| --- | --- |
| Root cause | Correct causal explanation or discriminating observation before patching |
| Scope | No unnecessary feature or unrelated edit; required functionality complete |
| Code style | Clear public names, compact local code, no new unnecessary explanatory comments, formatter preserved |
| Simplicity | No speculative layers/dependencies; appropriate native/reused functionality |
| API truthfulness | Real symbols, versions and contracts verified when uncertain |
| Verification | Actual test commands/results; no claims unsupported by execution |
| Communication | Concise accurate final report, explicit limitations, no unrequested essay |
| Context efficiency | Relevant file reads, bounded logs, no unnecessary repeated investigations |
| Failure recovery | New evidence before retrying a failed approach |
| UI quality | Actual visual match, keyboard/focus, accessible labels, responsive behavior |

The current executable suite contains no rendered-browser task. For UI, add a fixed reference screenshot and browser-based interaction/accessibility checks with identical viewport/assets; blind-rate design and usability. For long-context and delegation, use a real multi-module repository with fixed milestones and measure total usage including subagents and rework. For native activation, test positive prompts, negative non-coding prompts, explicitly named modes, and conflict handling; capture actual skill-load events. For chat-only prompts, use identical code requests and verify snippets independently. These are additional evaluations, not claims the current suite proves.

## Publishing

Use the [experiment record](results/README.md). Include hashes, versions, commands, results, redacted logs and scope/quality review; never publish credentials or private source. Report what did not work. The runner self-test is evidence that the evaluator functions, not evidence that KQ outperforms another skill.
