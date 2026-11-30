# Benchmark report

Generated from recorded runs. Pass = evaluator + scope checks + successful CLI exit when captured. Incomplete runs are not passes. Medians use only passed runs with the metric available. Comparisons use matching case/trial and identical case hashes; efficiency ratios use only pairs that both passed.

## openrouter/deepseek/deepseek-v4.1-flash-1017 / opencode / opencode-2.3.0-windows-prompt

Activation: prompt-body. Review raw logs, skill hashes and the documented experimental settings before publishing.

Usage provenance: opencode-v2.

| Condition | Pass / attempted | Incomplete | Median tokens (n) | Median USD (n) | Median seconds (n) |
|---|---:|---:|---:|---:|---:|
| balance | 5/7 | 0 | 30260 (5) | 0.0043393 (5) | 20.937 (5) |
| baseline | 5/7 | 0 | 22982 (5) | 0.0014663 (5) | 16.407 (5) |
| caveman | 5/7 | 0 | 24064 (5) | 0.000902266 (5) | 12.109 (5) |
| deep | 6/7 | 0 | 35252 (6) | 0.00243749 (6) | 24.219 (6) |
| economy | 5/7 | 0 | 35426 (5) | 0.00125616 (5) | 16.594 (5) |
| fast | 4/7 | 0 | 29865 (4) | 0.00127781 (4) | 18.109 (4) |
| ponytail | 2/7 | 0 | 26266 (2) | 0.0019279 (2) | 16.4295 (2) |
| v1 | 5/7 | 0 | 46268 (5) | 0.00172402 (5) | 18.594 (5) |

### Paired comparisons vs no-skill baseline

| Condition | Matched pairs | Both pass | KQ/condition only pass | Baseline only pass | Tokens ratio (n) | Cost ratio (n) | Time ratio (n) |
|---|---:|---:|---:|---:|---:|---:|---:|
| balance | 7 | 4 | 1 | 1 | 1.389 (4) | 1.755 (4) | 1.176 (4) |
| caveman | 7 | 4 | 1 | 1 | 1.595 (4) | 1.067 (4) | 0.867 (4) |
| deep | 7 | 5 | 1 | 0 | 1.377 (5) | 1.182 (5) | 1.603 (5) |
| economy | 7 | 4 | 1 | 1 | 1.491 (4) | 0.881 (4) | 1.470 (4) |
| fast | 7 | 3 | 1 | 2 | 1.395 (3) | 1.450 (3) | 1.575 (3) |
| ponytail | 7 | 2 | 0 | 3 | 1.143 (2) | 1.919 (2) | 1.147 (2) |
| v1 | 7 | 4 | 1 | 1 | 2.026 (4) | 0.979 (4) | 1.403 (4) |

Ratios below 1 indicate lower measured usage/time on the eligible pairs; they do not establish superiority on failed or unmatched tasks. Review semantic quality and style separately.

### Skill hashes

- balance: `800bbdf2649358fc71bd2bd01a65480f6456775fdbdb772e51866a773dafafe2`
- baseline: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- caveman: `415d43518f2b1a9498c15a445d4657117b129ee5e81b19454ce348439cc6672b`
- deep: `cdfe9acce126d544e6a3c2b28b98f959b1fd1db2e581812d586721b90c05206d`
- economy: `77993a52460458af67fc47fd4d2923006e1c052197d06caad753e644ffd0134d`
- fast: `bef1e840b46f174ff3c668ca73d0b5f55d55ba3b646ed23e7c18b72a5229357b`
- ponytail: `9badd22a32e19cb884e46dfa8d3aae82bb81dfa5484105b8b4f0262df823a509`
- v1: `f8a565ac8d9d22e0c4170ba0e79aa9722ad8fd7a9f6694a23d44f7b3bc020b3a`
