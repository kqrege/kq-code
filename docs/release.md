# Release checklist

[Back to README](../README.md)

1. Update the changelog and regenerate the four editions with `python scripts/build_skills.py`.
2. Run the generated-file check, unit tests and benchmark fixture self-test. Use a host that can create symlinks for the full fixture suite.

```bash
python scripts/build_skills.py --check
python -m unittest discover -s scripts -p test_setup.py
python -m unittest discover -s benchmarks -p test_runner.py
python benchmarks/bench.py selftest
```

3. If the release includes model comparisons, publish the exact model and client versions, pinned skill hashes, settings, all scored attempts and a reproduction command in [Benchmark results](../benchmarks/results/README.md). Review public evidence for private paths, configuration and secrets.
4. Verify the GitHub checks on the release commit. Tag the release with its version, such as `v2.0.0`.
5. If attaching skill ZIPs, put one edition directory and a copy of the MIT license in each ZIP. Check that the top-level directory matches the skill name and contains `SKILL.md`. The GitHub source archive contains all four editions and the benchmark repository.
