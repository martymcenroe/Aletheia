# Test Report: #987 rewrite old roots to the new place

## Python suite (tools/generate_onboard_digest.py is code, so the change is not data-only)

Interpreter: the existing poetry environment for Aletheia (`aletheia-wOOOQszB-py3.14`, from `poetry env info --path`); no install was run.
Paths: tests/unit, tests/compliance, tests/tools, tests/benchmark (the `testpaths` of pyproject.toml), run against this worktree.
Result: exit code 0; `979 passed, 3 skipped, 4 deselected, 13 warnings`.

## Ruff

`ruff check tools/generate_onboard_digest.py`: 5 errors in this worktree, 5 errors on the unmodified primary. No new finding.

## Not run

The Node gates (`npm test`, vitest and playwright) need `node_modules`, which a worktree lacks; they were not run. No JavaScript changed.

## Other checks

- `.claude/project.json` parses (`python3 -m json.tool`).
- agy copy: `agy_repo_rules.py --check` reports ok.
- Rewrite dry run after the change: `0 lines in 0 files would change; 59 lines kept; 0 CLAUDE.md lines; 6 held for a person`.
