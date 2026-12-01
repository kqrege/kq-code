# Checklist rerun with a dedicated verifier

[Original comparison](../README.md) · [Unchanged task and fixture](../task.md) · [Billing and grading evidence](evidence.json)

**All five sessions finished normally and submitted only `checklist.py`. Four passed the unchanged eight-test grader. The rerun cost $0.002543439 in OpenRouter usage, about a quarter of a cent.**

## Why the first runs stalled

Every original run saved a `checklist.py` before attempting a verification helper outside its workspace. OpenCode denied that write. Each agent then wrote a scratch file inside its workspace and made more tool calls until the eight-request guard stopped the session. Four also revised their implementation during those extra steps.

The original profile allowed writes throughout the workspace and disabled shell execution. That let the agent create verification artifacts without giving it a way to run them. The combination mattered across the no-skill condition and all four editions.

## What changed

The rerun allowed reads and edits only to `checklist.py`. A fixed local MCP tool, `checklist_verify`, ran three smoke checks in Pyodide's in-memory filesystem and returned the result. Each condition received the same instruction to use the verifier, fix the file and recheck if needed, and give its final reply once the check passed. The tool list was limited to `write`, `edit`, `read`, and `checklist_verify`. The user task and final grader stayed the same.

A zero-spend preflight drove the real OpenCode client with simulated responses. It verified that writing `checklist.py` worked, writing `scratch.py` was denied, the smoke tool ran successfully, and the session exited normally.

## Actual completion time and cost

| Condition | CLI wall time | Model requests | Billed OpenRouter USD | Final tests |
|---|---:|---:|---:|---:|
| [No skill](submissions/baseline/checklist.py) | 12.891 s | 3 | **$0.000427701** | 8/8 |
| [Balance](submissions/balance/checklist.py) | **10.000 s** | 3 | $0.000513981 | 8/8 |
| [Deep](submissions/deep/checklist.py) | 13.734 s | 3 | $0.000514248 | 8/8 |
| [Economy](submissions/economy/checklist.py) | 13.235 s | 3 | $0.000510396 | 5/8 |
| [Fast](submissions/fast/checklist.py) | 12.281 s | 4 | $0.000577113 | 8/8 |

Wall time runs from OpenCode launch through its final reply and process exit, including verification. Each session used three or four requests, below the original cap of eight. The final tests ran separately on each untouched submitted directory. OpenRouter generation receipts cover all 16 requests. The evidence includes individual charges, input, output and cached tokens, tool calls, and exit status.

**No skill was cheapest. Balance finished 22.4% sooner and cost 20.2% more than no skill.** These figures describe a single attempt per condition on this task. The first experiment's elapsed times ran to a cap. Use this table to compare normal completion times.

### Quality check

Economy passed the in-session smoke check and finished with a clean directory. Its parser splits on LF and retains the carriage return in CRLF input, so valid closing fences stay open and visible tasks can be skipped. The native grader surfaced this in three tests. The smoke check used LF fixtures. [Economy fence parser](submissions/economy/checklist.py#L13) · [Exact grader output](evidence.json)

## Repeat the setup

- Use OpenCode 2.3.0 with the `build` agent, a fresh isolated profile per condition, and the existing [task](../task.md) from an empty workspace. The four skill runs prepend the body of the corresponding `v2.0.1` skill. Apply the same [verification instruction](evidence.json) to every run.
- Pin `openrouter/deepseek/deepseek-v4.1-flash-1017` to Cloudflare with provider fallback disabled and `reasoning.enabled: false`. Use the same fixed session title. The relay enforced a 12-request limit per condition, a 2,048 output-token limit per request, a $0.02 spend guard, and a 65-second session timeout. The five runs were sequential in order Economy, Deep, Balance, Fast, then no skill.
- Register a local server named `checklist` under `mcp.servers`, using legacy stdio with `codemode: false`. Set its command to `node ABSOLUTE_VERIFY_CJS ABSOLUTE_PYODIDE_DIRECTORY ABSOLUTE_CHECKLIST_PY`. The helper uses Node.js 24 and Pyodide 0.27.7. The archived verifier formats the same smoke program as readable source. [Verifier](verify.cjs) · [OpenCode MCP setup](https://opencode.ai/docs/mcp-servers/#local)
- Deny all permissions by default, then allow `read` and `edit` for `checklist.py` and the `checklist_verify` action. Disable project and external skill discovery and filter the advertised tool list to the four tools above. Run the independent grader against the original workspace after exit. [OpenCode permissions](https://opencode.ai/docs/permissions/)

```bash
python benchmarks/demos/checklist/grade.py benchmarks/demos/checklist/rerun-2026-12-01/submissions/balance
```
