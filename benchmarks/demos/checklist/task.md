Build a Markdown checklist counter as a standalone Python 3 standard-library CLI. Put the implementation in `checklist.py` at the root of the current workspace. Submit that single file. You may verify your work without adding files to the submission.

Interface: `python checklist.py [PATH|-] [--json]`

- Read UTF-8 from `PATH`, or standard input when the path is omitted or `-`.
- Count unordered task bullets. A task may start with 0–3 ASCII spaces, then `-`, `+`, or `*`, then one or more spaces or tabs, then a checkbox. Count `[ ]` as open and `[x]` or `[X]` as done. The checkbox must end the line or be followed by a space or tab. Ignore ordinary list items, ordered list items, prose, and lines indented by four or more spaces.
- Ignore all lines inside fenced code blocks. An opening fence has 0–3 leading ASCII spaces and at least three backticks or at least three tildes. An optional info string may follow. A closing fence has 0–3 leading ASCII spaces, the same delimiter character repeated at least as many times as in the opening fence, and only spaces or tabs afterward. A different delimiter, a shorter run, or extra text does not close a fence. An unclosed fence hides the rest of the input.
- By default print `total=N done=N open=N` followed by a newline. With `--json`, print one JSON object with integer fields `total`, `done`, and `open` and a trailing newline. `total` is `done + open`.
- On a file access failure, print a diagnostic to standard error, write nothing to standard output, and exit nonzero.

For example, `- [ ] write the draft` and `  + [X] plan the outline` produce `total=2 done=1 open=1`. A line such as `- ordinary item`, `1. [x] ordered`, or `- [x]missing space` is not counted. A checkbox between a line of three backticks followed by `python` and a matching line of three backticks is ignored.
