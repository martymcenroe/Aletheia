# Implementation Report: #959

Point both extensions and the backend at the `thrivetech.ai` hosts, with each host named in one place, and release the extensions as 1.2.0. Parent: #954.

| Use | Old | New |
|---|---|---|
| API | `https://api.aletheia.study` | `https://aletheia-api.thrivetech.ai` |
| Site | `https://aletheia.study` | `https://aletheia.thrivetech.ai` |

## Design: one definition per execution context

An extension has two execution contexts that share no globals: the popup page and the background (Chrome's service worker, Firefox's background script). The API base URL is therefore defined once in each context, as `const ALETHEIA_API_BASE`, and every call site derives its URL from the definition in its own context.

- **Popup context:** `auth.js` defines it. `popup.html` loads `auth.js` before `popup.js`, so `popup.js` reads it as a global (declared to ESLint with `/* global ALETHEIA_API_BASE */`).
- **Background context:** `service-worker.js` defines it. The background cannot load `auth.js`, which uses `window`.

Each extension therefore carries two JS copies of the base URL plus the manifest's `host_permissions`. The R5 tests in `tests/unit/test_extension_hosts.py` keep them in agreement: they fail if the copies differ, if a manifest's host permission is not `<base>/*`, if the host is written on any other line of the extension, or if `popup.html` stops loading `auth.js` before `popup.js`.

Script loading is unchanged on purpose. A shared `config.js` would add an eleventh source file, while runbook 10907 §4 verifies exactly ten in the AMO ZIP. It would also break the vitest harnesses, which evaluate each script alone. The next host change is still one line per context, and a test names any line that drifts.

## Changes

### Extensions (R1, R2, R3, R6)

| File | Line | Change |
|---|---|---|
| `extensions/chrome/auth.js` | 14 | Defines `ALETHEIA_API_BASE` (popup context) |
| `extensions/chrome/auth.js` | 24 | `LAMBDA_AUTH_URL: ALETHEIA_API_BASE` |
| `extensions/chrome/popup.js` | 2 | `/* global ALETHEIA_API_BASE */` |
| `extensions/chrome/popup.js` | 470, 651, 766, 767 | `API_ENDPOINT`, `AUTH_API_ENDPOINT`, `SUBSCRIPTION_STATUS_URL`, `CHECKOUT_URL` derive from the base |
| `extensions/chrome/service-worker.js` | 9 | Defines `ALETHEIA_API_BASE` (background context) |
| `extensions/chrome/service-worker.js` | 10, 40 | `API_ENDPOINT` and the `/auth/refresh` fetch derive from the base |
| `extensions/chrome/manifest.json` | 4, 17 | Version `1.2.0`; `host_permissions` `["https://aletheia-api.thrivetech.ai/*"]` |
| `extensions/firefox/auth.js` | 25 | Defines `ALETHEIA_API_BASE` (popup context) |
| `extensions/firefox/auth.js` | 35 | `LAMBDA_AUTH_URL: ALETHEIA_API_BASE` |
| `extensions/firefox/popup.js` | 2 | `/* global ALETHEIA_API_BASE */` |
| `extensions/firefox/popup.js` | 396, 575 | `API_ENDPOINT`, `AUTH_API_ENDPOINT` derive from the base |
| `extensions/firefox/service-worker.js` | 10 | Defines `ALETHEIA_API_BASE` (background context) |
| `extensions/firefox/service-worker.js` | 11, 41 | `API_ENDPOINT` and the `/auth/refresh` fetch derive from the base |
| `extensions/firefox/manifest.json` | 4, 14 | Version `1.2.0`; `host_permissions` `["https://aletheia-api.thrivetech.ai/*"]` |
| `extensions/firefox/manifest.json` | 21 | Gecko ID `extension@aletheia.study`, unchanged (R3) |

### Backend (R4)

| File | Line | Change |
|---|---|---|
| `src/auth/github_oauth.py` | 40 | `_API_BASE = "https://aletheia-api.thrivetech.ai"` |
| `src/auth/github_oauth.py` | 43, 46 | `DASHBOARD_URL` and `CALLBACK_URL` derive from `_API_BASE` |
| `src/auth/auth_middleware.py` | 165 | `_UPGRADE_URL` on the site host |
| `src/auth/metrics_handler.py` | 330 | CORS origin `https://aletheia.thrivetech.ai` (see the note below) |
| `src/auth/stripe_handler.py` | 49 | `_SITE_BASE = "https://aletheia.thrivetech.ai"` |
| `src/auth/stripe_handler.py` | 51, 54 | `STRIPE_SUCCESS_URL` and `STRIPE_CANCEL_URL` defaults derive from `_SITE_BASE` |
| `static/admin/metrics.js` | 10 | `API_BASE = 'https://aletheia-api.thrivetech.ai'` |
| `provision.sh` | 41 | `API_ORIGIN="https://aletheia-api.thrivetech.ai"`, named once |
| `provision.sh` | 619, 623, 644, 648 | The four Lambda Function URL `--cors` lines use `${API_ORIGIN}` |

**Metrics CORS origin.** The old value was the site, `https://aletheia.study`, and it was mapped mechanically to the new site, `https://aletheia.thrivetech.ai`. The admin dashboard is served from the API host (`DASHBOARD_URL` is `https://aletheia-api.thrivetech.ai/admin/metrics.html`), so its requests to `/metrics` are same-origin and do not depend on this header.

### Release notes (R6)

- `docs/releases/chrome-v1.2.0.md` and `docs/releases/firefox-v1.2.0.md`, per runbook 10907 §13. Both record the host permission change and that the Firefox add-on ID is unchanged.

### Tests (R5, R7)

- `tests/unit/test_extension_hosts.py` (new, 18 tests): the lapsed-domain scan over `extensions/`, `src/`, `static/` and `provision.sh`; the gecko ID; one definition per context; the copies agree and are a bare HTTPS origin; each manifest's host permission is the base; the host is written nowhere else in an extension; both extensions call the same API; `popup.html` load order; the background script; the backend and admin dashboard name the extensions' API host; the backend's site links name one site host, distinct from the API host.
- Updated to the new hosts: `tests/unit/test_auth_middleware.py`, `tests/unit/test_github_oauth.py`, `tests/unit/test_metrics_handler.py`, `tests/fixtures/rate_limit_429_response.json`, `tests/unit/chrome/auth.test.js`, `tests/unit/firefox/auth.test.js`, `tests/unit/firefox/service-worker.test.js`, `tests/e2e/auth-flow.spec.js`, `tests/e2e/waf-integration.spec.js`. Assertions that checked for a substring now check the exact URL.
- `tests/unit/chrome/popup.test.js` and `tests/unit/firefox/popup.test.js` set `window.ALETHEIA_API_BASE` before evaluating `popup.js`, standing in for `auth.js`, which the harness does not load.

## Out of scope

The site's hosting at `aletheia.thrivetech.ai` and `docs/CNAME`, the published pages, the Lambda deploy of R4, the LinkedIn app's redirect URL, and store submission are separate work under #954. Nothing was deployed.
