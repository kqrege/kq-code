# Changelog

## 2.0.1 — 2026-11-30

- Fast now calls out protected files and gives agents a way to verify an edit when command execution is unavailable. It keeps scratch checks in memory and retains broader verification for boundary changes.
- Across 126 benchmark attempts, Fast v2.0.1 improved over v2.0.0 on DeepSeek V4.1 Flash 1017 and GPT-5.4 Mini. It beat no skill only on DeepSeek. [Follow-up report and attempt data](benchmarks/results/2026-11-30-fast-followup.md)

## 2.0.0 — 2026-11-30

- Four independently installable editions: Balance, Deep, Economy, Fast.
- Shared original KQ style and engineering principles, consolidated into a short execution loop.
- Explicit simplicity ladder, risk escalation, context checkpoints and failure-loop prevention.
- Reproducible fixture benchmark suite with original KQ baseline, scoped evaluation, optional OpenCode runner and report generator.
- Install, design, contribution and release documentation.
- Optional global setup for OpenCode, Codex and Claude Code, with a reversible default-activation rule, backups, dry run and filesystem tests.
- The Code Unslopper branding and documented Skills CLI installation.

- Live DeepSeek Flash comparison with the four editions, original KQ, no skill and pinned upstream skill bodies. See the [benchmark results](benchmarks/results/README.md) for measured outcomes and limitations.
- MIT license.
