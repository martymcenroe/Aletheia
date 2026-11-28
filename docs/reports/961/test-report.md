# Test Report: #961

| Test | Check | Result |
|---|---|---|
| T1 | `curl -s -o /dev/null -w '%{http_code}' https://aletheia.thrivetech.ai/privacy.html` is 200 and the body has the privacy policy's title | Runs after this merges and Pages rebuilds without `docs/CNAME`; recorded on #961. Before the merge, on 2026-11-28 10:49 AM Central, it answered 301 to `https://aletheia.study/privacy.html`, as expected while the custom domain is set |
| T2 | `curl -sI https://aletheia.thrivetech.ai/demos` gives a `Location` on `aletheia.thrivetech.ai` | Runs after the Pages rebuild; recorded on #961 |
| T3 | `curl -s -o /dev/null -w '%{http_code}' -X POST https://aletheia.thrivetech.ai/` | 405, 2026-11-28 10:49 AM Central (also 405 on 2026-11-13) |
| T4 | `npx eslint workers/aletheia-site/worker.js` in the worktree | Clean, 2026-11-28 |

## Full suite

Run on 2026-11-28 after merging `origin/main`, one suite at a time:

| Suite | Result |
|---|---|
| `npx vitest run`, 11:03 AM Central | 16 of 16 files: 379 passed, 4 skipped, 0 failed, 6.28 s |
| `poetry run pytest -q` | 961 passed, 3 skipped, 4 deselected (the opt-in `live` tests) |
| `npm run lint`; `poetry run ruff check src/ tests/` (CI's scope) | Both clean. `ruff check .` reports 10 findings in `tools/`, the same as on `main` and outside this change: see #981 |

The 2026-11-13 attempts on the Windows drive failed to start any vitest worker under load (16 timeouts, no tests). On Ubuntu's disk the suite runs in seconds.
