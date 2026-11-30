# Design and engineering decisions

[Back to README](../README.md)

KQ's original principles are preserved in a shared core: correct and secure behavior, exact scope, root cause, compact code and naming, no new explanatory comments by default, selective tests, autonomy, Git hygiene, efficient tools and natural replies. The original source is [archived for comparison](../benchmarks/baselines/kq-v1.md).

The new edition policies are optimization objectives, not personalities or fixed reasoning settings. Every edition shares the same safety and completion rules; none has permission to skip essential verification. Balance adapts to risk, Deep spends additional effort when it materially improves confidence, Economy reduces total avoidable billed work, and Fast reduces latency with safe parallelism. Small tasks remain small in Deep, high-risk tasks escalate in Fast and Economy.

## Why a shared source, four complete outputs?

A weak model should not have to discover and load several references before it can obey the fundamentals. The authoring core is shared for maintenance; each generated skill embeds the core and its own policy. No runtime composition, dependencies, mandatory scripts, subagents or external services are required. The four modes have intentionally overlapping fundamentals and distinct activation descriptions. Do not stack them. Use a fresh session when switching.

## Differences from the original

- Consolidate repeated guidance into a four-step execution loop and shared invariants.
- Introduce a concrete reuse-first solution ladder, explicit risk escalation and verification of real APIs/symbols.
- Manage long-session context with compact checkpoints, bounded output and conditional delegation. Parallel work is not a requirement.
- Preserve the no-comment and compact-function preferences, with exceptions for explicit user/repository requirements, required directives and readability. Existing comments are not stripped to satisfy a style preference.
- Explicitly include accessibility, responsive behavior, state boundaries and failure handling when relevant.

## Measuring the design

Source byte size and word count are static measurements, not token counts. A skill can cost more on tiny tasks where it provides little benefit; cache policy, tokenization, model behavior and tool output affect real usage. Compare passed tasks and failures together rather than rewarding incomplete outputs for being cheap. The benchmark suite is intentionally small and cannot establish general model superiority. Add real repositories and languages over time; avoid training the skill around only its own tests.

## References and comparisons

- [Original KQ Code](../benchmarks/baselines/kq-v1.md) — primary source for KQ's style and engineering priorities.
- Julius Brussee's Caveman inspired KQ's interest in concise technical communication. The core Caveman skill focuses on shortening replies while preserving technical payloads. [Caveman v5.1.0](https://github.com/JuliusBrussee/caveman/blob/v5.1.0/skills/caveman/SKILL.md)
- Dietrich Gebert's Ponytail is a related project. It also prioritizes the smallest complete change, diagnosis and verification. KQ packages its workflow as four standalone editions with different objectives. [Ponytail v5.3.3](https://github.com/DietrichGebert/ponytail/blob/v5.3.3/skills/ponytail/SKILL.md)
- [Agent Skills standard](https://agentskills.io/specification) — packaging conventions.
- [OpenAI: Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills) — methodology inspiration for testing activation and effectiveness separately.

The comparison uses the pinned upstream skill bodies. Upstream projects distribute their own skill files and any companion tools under their respective terms.
