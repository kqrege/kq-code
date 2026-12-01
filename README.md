<div align="center">
  <img src="docs/original-icon.svg" width="64" height="64" alt="KQ Code logo">
  <h1>KQ Code</h1>
  <p><strong>The Code Unslopper.</strong></p>
  <p>An all-in-one coding skill for AI agents, in four standalone editions.</p>
  <p><a href="#quick-start">Quick start</a> · <a href="#editions">Editions</a> · <a href="#benchmarks">Benchmarks</a> · <a href="docs/design.md">Design</a> · <a href="CONTRIBUTING.md">Contribute</a></p>
</div>

KQ Code gives your coding agent one workflow for features, bug fixes, refactors, code reviews, performance work, UI and coding chat. It guides the whole task from finding the relevant code and tracing the root cause to choosing a lean implementation, testing it, and reporting what actually ran.

It grew out of the [original KQ Code skill](benchmarks/baselines/kq-v1.md). Each edition contains the full workflow and applies it with a different priority. Install one edition to get started.

## Editions

| Edition | Optimize for | Choose it when… |
| --- | --- | --- |
| [**Balance**](skills/kq-balance/SKILL.md) | Overall trade-off | You want a default for everyday development. |
| [**Deep**](skills/kq-deep/SKILL.md) | Confidence | You have a difficult bug, architecture decision or risky change. |
| [**Economy**](skills/kq-economy/SKILL.md) | Total billed usage | You use paid APIs, budget models or very long sessions. |
| [**Fast**](skills/kq-fast/SKILL.md) | Wall-clock time | You need a quick fix or fast iteration. |

**Start with Balance.** Use one edition per task. Fast can spend more tokens to finish sooner. Economy can take longer to reduce avoidable usage. Every edition keeps the same correctness, security and verification rules.

## Quick start

### Install with your coding agent

Clone or extract this repository and open it in your agent. Paste this request:

> Install KQ Balance globally for my current coding agent and configure it as the default for coding tasks. Preserve my existing configuration. Follow this repository's AGENTS.md and installation guide, then verify the setup.

### Install from the terminal

Clone the repository and install Balance for OpenCode (Python 3.10+).

```bash
git clone https://github.com/kqrege/kq-code.git
cd kq-code
python scripts/setup.py install --agent opencode
```

Replace `opencode` with `codex` or `claude-code` for those clients. Use `--edition deep`, `--edition economy` or `--edition fast` to choose another edition. Opt in to a default for coding tasks with `--always-on`. The setup script runs offline and needs only Python.

Open a fresh session and invoke the skill.

| Client | Example |
| --- | --- |
| OpenCode 2.x | `@kq-balance Fix this bug and run the regression check.` |
| OpenCode 1.x | `Load the kq-balance skill, then fix this bug.` |
| Codex | `$kq-balance Fix this bug and run the regression check.` |
| Claude Code | `/kq-balance Fix this bug and run the regression check.` |

### Install with the Skills CLI (optional)

The [Vercel Skills CLI](https://github.com/vercel-labs/skills) can install directly from GitHub.

```bash
npx skills add kqrege/kq-code --skill kq-balance -g -a opencode
```

This makes the skill available for explicit invocation. The Python installer offers optional default activation.

[Full installation, manual setup, verification, switching and removal guide](docs/install.md) · [Agent setup instructions](AGENTS.md)

## What KQ changes

| Common failure | KQ instruction |
| --- | --- |
| Invented API or symbol | Verify local definitions or primary docs. |
| Symptom-only patches | Trace the first incorrect state and revise disproven hypotheses. |
| Overengineered code | Use a reuse-first decision ladder; choose the smallest sufficient solution. |
| Context bloat | Retrieve only relevant evidence; bound logs and avoid duplicate reads. |
| Unrelated rewrites | Preserve existing interfaces, work and unrelated code. |
| False completion | Require meaningful checks; distinguish untested work from verified work. |
| Generic AI UI | Follow the actual design, interaction, accessibility and responsive requirements. |
| Long, repetitive explanations | Short natural replies by default; explain fully when asked. |

### The KQ coding style

Compact, readable functions, short conventional local names, no newly authored explanatory source comments by default, no unnecessary blank lines within ordinary function bodies. Existing contracts, enforced formatters, required documentation and readability come first.

For example, the following performs a single lookup without extra variables or narration:

```ts
function findPlayer(id: string, plrs: Player[]) {
  return plrs.find(plr => plr.id === id);
}
```

The objective is smaller *complete* implementations, not code golf. KQ avoids removing validation or weakening tests simply to save lines.

## Benchmarks

### Checklist rerun with a dedicated verifier

The same DeepSeek V4.1 Flash 1017 checklist task ran with writes limited to `checklist.py` and a shared smoke verifier. **All five sessions finished normally in 3–4 model requests and left no scratch files.** Economy passed **5/8** final tests because it mishandled CRLF fence closures. The other four passed **8/8**.

| Condition | Actual completion time | Billed OpenRouter USD | Final tests |
|---|---:|---:|---:|
| No skill | 12.891 s | **$0.000427701** | 8/8 |
| Balance | **10.000 s** | $0.000513981 | 8/8 |
| Deep | 13.734 s | $0.000514248 | 8/8 |
| Economy | 13.235 s | $0.000510396 | 5/8 |
| Fast | 12.281 s | $0.000577113 | 8/8 |

Completion time includes OpenCode startup, verification, and the final reply through normal CLI exit. The five reruns cost **$0.002543439 total**, about a quarter of a cent. [Rerun report and source files](benchmarks/demos/checklist/rerun-2026-12-01/README.md) · [Billing and grading evidence](benchmarks/demos/checklist/rerun-2026-12-01/evidence.json)

### Small-build case study

In the original capped comparison, DeepSeek V4.1 Flash 1017 built the Markdown checklist CLI with no skill and each KQ edition. **All five runs hit the eight-request cap and left a scratch file. Every submission failed the single-file scope check.**

| Condition | Actual OpenRouter charge | Last code save | Wall time to cap |
|---|---:|---:|---:|
| No skill | $0.001620354 | 15.74 s | 26.23 s |
| Balance | **$0.001398309** | 15.99 s | 19.92 s |
| Deep | $0.001761969 | 19.69 s | 23.27 s |
| Economy | $0.001697733 | 16.62 s | 19.59 s |
| Fast | $0.001660362 | **2.23 s** | 23.20 s |

Last code save measures time from the first OpenCode event. Each archived CLI passed eight shared tests in isolation. Blind review found fence-handling bugs in Deep and Economy and a CR-only line-ending issue in Fast. Total API usage was **2.59¢ including the pilot**. [Full comparison, source files, and code review](benchmarks/demos/checklist/README.md) · [Billing and grading evidence](benchmarks/demos/checklist/evidence.json)

### Fixture benchmarks

Fast v2.0.1 improved over v2.0.0 on both models in a **126-attempt follow-up**. On DeepSeek V4.1 Flash 1017 it passed **18/21**, up from **16/21** and ahead of no skill at **17/21**. On GPT-5.4 Mini it passed **15/21**, up from **14/21**, while no skill passed **18/21**. [Follow-up results and settings](benchmarks/results/2026-11-30-fast-followup.md)

The v2.0.0 comparison ran **56 attempts** in OpenCode 2.3.0 using DeepSeek V4.1 Flash 1017. Deep passed **6 of 7** cases. Balance, Economy, original KQ, Caveman and no skill each passed **5**. Fast passed **4** and Ponytail passed **2**. This was one trial per case and condition. [Original results, usage and exact settings](benchmarks/results/README.md)

| Test | Measures |
| --- | --- |
| Local fix | Exact scope, regression behavior |
| Native feature | Standard library, input validation, arithmetic |
| Idempotency | Correct state and failure recovery |
| Trust boundary | Path containment and symlink handling |
| Performance | Complexity proxy and semantic preservation |
| Async race | State ordering, errors, compatibility |
| Compatibility refactor | Stable public API, duplicated logic proxy |

Run the fixture self-check (Python 3.10+ and Node.js 20+; no package installation):

```bash
python benchmarks/bench.py selftest
```

The [benchmark guide](benchmarks/README.md) covers clean workspaces, fresh sessions, scoring, usage collection and report generation. The suite exercises small Python and JavaScript tasks. Broader claims need evidence from more models, repositories and repetitions.

[Benchmark results](benchmarks/results/README.md) · [Manual quality checks](benchmarks/README.md#manual-quality-review)

## Repository map

```text
skills/               Four complete installable editions
benchmarks/           Reproducible tests, runner and original KQ baseline
benchmarks/results/   Reports and experiment records
authoring/            Shared core and edition-specific source
scripts/              Skill generation, optional local setup and tests
docs/                 Install, design and release guidance
```

Edit shared rules in `authoring/core.md`, mode behavior in `authoring/<edition>.md`, then regenerate with `python scripts/build_skills.py`. The generated skills carry all their instructions, so installation does not require the authoring files. The full repository ZIP is not a single-skill upload; import one standalone edition in hosts that require individual skill packages.

## Credits and license

KQ's concise communication draws inspiration from Julius Brussee's Caveman. Dietrich Gebert's Ponytail is a related project with its own approach to the smallest complete change. KQ combines those interests with a shared engineering workflow and four operating priorities. See [design and credits](docs/design.md#references-and-comparisons).

KQ Code is available under the [MIT License](LICENSE).
