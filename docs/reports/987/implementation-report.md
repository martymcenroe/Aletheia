# Implementation Report: #987 rewrite old roots to the new place

## What changed

The repository moved from the Windows side to `/home/mcwiz/Projects/Aletheia`. A rewrite tool changed 8 lines in 5 files; the agy copy was regenerated.

| File | Lines | Change |
|------|-------|--------|
| `.claude/project.json` | 3, 6, 10 | old roots became plain Ubuntu paths (`/home/mcwiz/Projects/...`); the file parses (`json.tool`) |
| `CLAUDE.md` | 3 | the AssemblyZero path became its Windows share spelling |
| `docs/runbooks/10906-runbook-cws-image-pad.md` | 75 | Windows file link became the share spelling |
| `docs/runbooks/10907-runbook-amo-publish.md` | 387, 396 | Windows paths became the share spelling |
| `tools/generate_onboard_digest.py` | 275 | a documentation string emitted into the digest now names `/home/mcwiz/Projects/Aletheia/` |
| `.agents/rules/repo-claude-md.md` | generated | regenerated from CLAUDE.md; check mode reports ok |

`.claude/settings.json` was not touched.

## Kept

59 lines were kept as records (history, audits, earlier reports). 6 lines are held for a person; they were not changed.

## Restored

None. No changed line names a private repository or deliberately names the Windows side.

## Verification

The dry run after the rewrite: `DRY RUN: 0 lines in 0 files would change; 59 lines kept; 0 CLAUDE.md lines; 6 held for a person`.
