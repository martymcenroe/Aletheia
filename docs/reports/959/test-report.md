# Test Report: #959

| Test | Check | Result |
|---|---|---|
| T1 | `poetry run pytest -q` in the worktree, 2026-11-28 after merging `origin/main` | 979 passed, 3 skipped, 4 deselected (the opt-in `live` tests). The 18 new tests in `tests/unit/test_extension_hosts.py` are among the passes. Same counts as the first run on 2026-11-13 |
| T2 | `npx vitest run` in the worktree, 2026-11-28 11:03 AM Central, after merging `origin/main` | **Pass.** 16 of 16 test files: 379 passed, 4 skipped, 0 failed. `tests/unit/firefox/auth.test.js` run alone first at 10:49 AM Central: 18 passed. The 2026-11-13 runs on the Windows drive had failed to start their workers under load (15 of 16 files, then none); on Ubuntu's disk the whole suite took 6.21 s |
| T3 | Old host put back by hand, one file at a time, then restored | See below |
| T4 | `git grep -n 'aletheia\.study' -- extensions src static provision.sh` | One line: `extensions/firefox/manifest.json:21`, the gecko ID. The issue expected "two Firefox gecko ID lines", but the ID appears on one line only |
| Lint | `npm run lint` (`eslint extensions/ --max-warnings 0`); `poetry run ruff check src/ tests/` (CI's scope), 2026-11-28 | Both clean. `ruff check .` reports 10 findings in `tools/`, the same as on `main` and outside this change: see #981 |

## T3: each R5 test fails when an old host returns

1. `extensions/chrome/service-worker.js:10` set to `const API_ENDPOINT = "https://api.aletheia.study/";`. Result: 1 failed, 17 passed. `test_no_file_names_the_lapsed_domain_except_the_gecko_id` failed and named `extensions/chrome/service-worker.js:10`.
2. `extensions/firefox/manifest.json:14` host permission set to `"https://api.aletheia.study/*"`. Result: 3 failed, 15 passed: `test_no_file_names_the_lapsed_domain_except_the_gecko_id`, `test_manifest_host_permission_is_the_api_base[firefox]` and `test_api_host_is_written_only_in_its_definitions[firefox]`.

Both files were restored. Afterwards `git diff` was empty against the staged change, and `tests/unit/test_extension_hosts.py` gave 18 passed.

## Vitest files touched by this change

| File | Ran in T2 |
|---|---|
| `tests/unit/chrome/auth.test.js` | Yes, passed |
| `tests/unit/chrome/popup.test.js` | Yes, passed |
| `tests/unit/firefox/popup.test.js` | Yes, passed |
| `tests/unit/firefox/service-worker.test.js` | Yes, passed |
| `tests/unit/firefox/auth.test.js` | Yes, passed (2026-11-28; its worker never started on 2026-11-13) |
