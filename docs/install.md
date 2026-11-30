# Installation

[Back to README](../README.md)

Choose one KQ edition per task. Balance is the default recommendation. Each `skills/kq-*` directory is standalone; the full repository is not a single skill. Installation copies the selected edition into a location the client can discover. **Default activation is a separate, optional user-level instruction.** Neither guarantees that a model will follow the skill perfectly.

- [Install globally](#install-globally)
- [Switch, update or disable](#switch-update-or-disable)
- [Manual installation](#manual-installation)
- [Verify a real skill load](#verify-a-real-skill-load)
- [Troubleshooting](#troubleshooting)

## Install globally

Global means available across projects for your local user, not system-wide for every account. From the repository root, run one command for your client (Python 3.10+; use `python3` if needed):

| Client | Install and configure default coding activation |
| --- | --- |
| OpenCode | `python scripts/setup.py install --agent opencode --always-on` |
| Codex | `python scripts/setup.py install --agent codex --always-on` |
| Claude Code | `python scripts/setup.py install --agent claude-code --always-on` |

Windows CMD, PowerShell, Linux and macOS use the same commands if `python` resolves to Python 3.10+. Use `py -3` on Windows if that is how Python is installed. No administrator access, external packages or provider credentials are needed. The script runs only when explicitly invoked. It does not configure models, APIs, permissions, or other skills.

By default, the script installs Balance. Add `--edition deep`, `--edition economy`, or `--edition fast` to choose another edition. Omit `--always-on` for discovery-only installation. Append `--dry-run` to preview without writing anything. A different existing edition copy is not overwritten unless you approve `--replace`; changed files are backed up under the client's configuration directory in `kq-code-backups/`. Existing unrelated instructions are preserved. The managed default is a short instruction to load the selected skill, not a second copy of the full skill.

Alternatively, ask your agent: “Install KQ Balance globally for my current coding agent, set it up as the default for coding tasks, and verify it without replacing my existing configuration.” An agent with local file/terminal access can follow [AGENTS.md](../AGENTS.md). A cloud-only agent cannot configure your desktop simply because you upload the ZIP.

## Switch, update or disable

Examples for OpenCode; substitute your actual client:

```bash
python scripts/setup.py status --agent opencode
python scripts/setup.py install --agent opencode --edition economy --always-on
python scripts/setup.py install --agent opencode --edition economy --always-on --replace
python scripts/setup.py disable --agent opencode
```

`status` reports discovered file locations and the managed activation block on disk, not a live skill load. `install` with `--always-on` switches the managed default to the selected edition. Other installed editions remain available for explicit use. `--replace` is needed only for a different existing copy of the selected edition; review local changes before using it. `disable` removes only the marked KQ activation block, leaving installed skills and unrelated instructions intact. Restart in a fresh session after changing the default or editing a skill. To uninstall completely, disable activation first, then remove only the chosen `kq-*` skill directory (or use the installer that originally created it). Retain backups until you are satisfied with the setup.

## Manual installation

Copy the chosen edition directory (for example `skills/kq-balance`) into the matching skills directory. Do not copy the repository root or nest an edition twice. If a folder already exists, back it up and replace it deliberately instead of merging blindly.

| Client | Project skills directory | Global skills directory | Default instructions file (optional) |
| --- | --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/` | `~/.config/opencode/skills/` | `~/.config/opencode/AGENTS.md` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `~/.agents/skills/` | `~/.codex/AGENTS.md` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |

`~` refers to your home directory (typically `%USERPROFILE%` on Windows). OpenCode can also discover compatible `.agents/skills` and `.claude/skills` directories. Avoid duplicated IDs in overlapping discovery roots. Custom profile and enterprise settings can change discovery. The setup script accepts `--config-dir` (the global instructions directory) and `--skills-dir` (the discovery directory) for verified nonstandard paths; it also recognizes `XDG_CONFIG_HOME`, `CODEX_HOME` and `CLAUDE_CONFIG_DIR` where applicable. In Codex, a nonempty `AGENTS.override.md` takes precedence; the script uses the active global rules file. If you have unusual discovery settings, verify both paths in your installed client before writing. The script refuses to alter symlinked instruction files or replace symlinked skills; use the installer responsible for those links or edit the intended file manually.

Example project install for OpenCode on Windows PowerShell, from the repository root (replace the project path):

```powershell
$dest = Join-Path 'C:\path\to\project' '.opencode\skills'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item -Recurse .\skills\kq-balance $dest
```

Linux/macOS:

```bash
mkdir -p /path/to/project/.opencode/skills
cp -R skills/kq-balance /path/to/project/.opencode/skills/
```

For optional default activation without the setup script, append a short instruction to the client's documented global instructions file; preserve all existing content:

> For coding tasks, load the installed `kq-balance` skill before implementation. If I explicitly choose another installed KQ edition, load only that edition instead. Follow current task and repository requirements. Do not apply KQ to unrelated tasks or claim activation if the skill could not be loaded.

Official global-instruction references: [OpenCode](https://opencode.ai/docs/instructions/), [Codex](https://developers.openai.com/codex/guides/agents-md/), [Claude Code](https://code.claude.com/docs/en/memory).

### Skills CLI alternative

The third-party [Skills CLI](https://github.com/vercel-labs/skills) supports local repositories and GitHub URLs. Check its Node.js requirements before using it.

```bash
npx skills add kqrege/kq-code --skill kq-balance -g -a opencode
```

Use `.` from your local checkout if you want to install that revision. For other clients, consult the CLI's agent list. For project installation, omit `-g`. The CLI installs for discovery and can use symlinks or copies. Use its update and remove commands for files it manages.

### Other clients and chat

For hosts that accept Agent Skills, use their documented discovery or import mechanism and import one standalone `skills/kq-*` directory/package at a time. If the host has no skill mechanism, paste the selected `SKILL.md` body into your chat as an instruction profile. A chat-only model cannot edit your local files or execute tests without appropriate tools. Native support differs across clients; do not assume that a compatible file format ensures identical invocation behavior.

## Verify a real skill load

1. Start a new session after installation. Invoke `@kq-balance` in [OpenCode 2.x](https://opencode.ai/docs/skills/#loading), `$kq-balance` in [Codex](https://learn.chatgpt.com/docs/build-skills), or `/kq-balance` in [Claude Code](https://code.claude.com/docs/en/skills). In [OpenCode 1.x](https://opencode.ai/v1/docs/skills/), ask the agent to load the skill by its exact name. Substitute your installed edition and check its permissions.
2. Inspect the actual skill-load event or skill-file read if your client exposes it. Confirm the selected edition and path; a self-reported “KQ loaded” is not evidence by itself.
3. If you opted into automatic activation, start another new session in a different project and give a small coding task without naming KQ. Check whether the expected skill loads before implementation, then check the change and verification. If not, inspect the active global instruction file, skill permissions and discovery settings. In Claude Code, `/memory` or `/context all` can help confirm global instructions were loaded; in Codex, inspect active instruction sources/session logs.

For measuring coding behavior or usage rather than just discovery, see the [benchmark tutorial](../benchmarks/README.md).

## Troubleshooting

- **Not found:** verify the exact `SKILL.md` filename, edition folder, global discovery path, host version and skill permissions. Check for local or custom sources with the same ID.
- **Not loading automatically:** global discovery is not default activation. Check the managed instruction with `status`, any client overrides, permission restrictions and context limits. Try explicit invocation. A weak model can ignore instructions; activation is not a hook or enforced policy.
- **Wrong edition or duplicate:** use a fresh session, inspect actual source precedence, and remove redundant copies or manually conflicting global rules. KQ does not remove other skills or rewrite existing instructions outside its marked block. If an unrelated skill imposes a conflicting behavior policy, disable it separately with the user's approval.
- **Custom profiles or cloud:** specify actual local discovery paths or use the host's supported upload mechanism. Do not claim desktop installation from a remote environment.

The installer has filesystem tests for installation, switching, backups, dry runs, instruction overrides and removal of the managed block. See the [benchmark results](../benchmarks/results/README.md) for live activation evidence and client coverage. After installation, the client loads the standalone skill directly.
