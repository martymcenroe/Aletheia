# Implementation Report — Issue #961

## What changed

- **`docs/CNAME` deleted.** GitHub Pages (legacy build from `main:/docs`) drops the custom domain `aletheia.study` and serves the site at `https://martymcenroe.github.io/Aletheia/`. Before this, that address answered 301 to `aletheia.study`.
- **New Worker `aletheia-site`** (`workers/aletheia-site/`), custom domain `aletheia.thrivetech.ai`, `workers_dev = false`. It passes GET and HEAD through to `https://martymcenroe.github.io/Aletheia` + path and query, rewrites a `Location` header pointing into that address back onto the visitor's host, and answers anything else with 405.

## Why a Worker instead of a Pages custom domain

A Pages custom domain needs a DNS record in the `thrivetech.ai` zone, and the agent's CloudFlare login can only read DNS. A Worker custom domain creates its own record. Site edits still publish on every push to `main`; the Worker never needs redeploying for content.

## Deployed

`wrangler deploy` in `workers/aletheia-site/`, 2026-11-13 2:57 PM Central (20:57 UTC), version `a68a9464-6f42-4252-859f-d75f22fdb8c4`, fleet account. Before this PR merges, GET answers Pages' 301 to `aletheia.study`; after the Pages rebuild it serves the site.

## Not in this change

The pages still name `aletheia.study` in their `og:url` tags and contact address, and the store listings still link the old privacy-policy URL. Both are part of #954.
