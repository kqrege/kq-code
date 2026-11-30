# Working with KQ Code

## User-requested installation

This repository provides four standalone skills. Reading or cloning it does not authorize installation. If the user asks to install KQ globally on this machine:

1. Identify the user's target coding agent and actual configuration paths. Use Balance unless the user names another edition. If the target cannot be inferred, ask which client to configure. Do not install into every detected client without being asked.
2. Read [docs/install.md](docs/install.md). For OpenCode, Codex or Claude Code, run `python scripts/setup.py install --agent <client> --edition <mode>`. Replace placeholders with actual choices (`opencode`, `codex`, `claude-code`; `balance`, `deep`, `economy`, `fast`). Use `python3` if needed. If the user asks for automatic/default use across sessions, add `--always-on`; otherwise keep installation discovery-only. Preview with `--dry-run` when useful. Never replace a different installed copy without reviewing it and obtaining permission to use `--replace`.
3. Run `python scripts/setup.py status --agent <client>` using the same profile paths. Check the installed file and any requested default-activation rule; report its exact location. If running in a cloud sandbox or remote environment rather than the user's machine, say so and provide the local command instead of claiming a local installation. Never alter provider credentials, model selection, permissions, unrelated skills or project files.
4. Open a fresh agent session and inspect a real skill-load event or file read when possible. If you cannot start a client or inspect its events, report that activation has not been tested. Global discovery or a persistent instruction is not proof of actual model adherence. Do not load multiple editions into one task.

## Maintaining this repository

Edit the shared rules in `authoring/core.md` and mode-specific policies in `authoring/<mode>.md`, then run `python scripts/build_skills.py`. Run the generated-file check, benchmark selftest, and relevant unit tests. Do not invent benchmark results or claim the install script was tested in a live client when only filesystem tests were run. Do not publish, commit or push without authorization.
