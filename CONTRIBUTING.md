# Contributing to KQ Code

Keep proposed changes narrow, language-independent and evidence-based. KQ is not a collection of every possible programming rule. Preserve its compact, direct coding style and shared correctness floor.

Edit `authoring/core.md` for shared behavior or an edition file in `authoring/` for its policy. Run `python scripts/build_skills.py` and commit the regenerated editions together. Follow the [release checks](docs/release.md) before submitting. If changing setup, test a fresh session in the affected client when available.

For a proposed rule, explain the observed failure it fixes, give a concrete reproduction and compare results with the old version. Add benchmark cases only when the requirement and grading are objective. Separate manual quality ratings from pass/fail test results; do not tune only for the existing cases. Never publish secrets, private code or unredacted agent logs.
