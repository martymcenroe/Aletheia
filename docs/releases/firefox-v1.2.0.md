# Firefox AMO — v1.2.0

**Previous store version:** 1.1.1
**Submission date:** not yet submitted

---

## Public-Facing Notes (for "Release notes")

### What's New in v1.2.0

- **Service restored** — Aletheia's API has moved to `aletheia-api.thrivetech.ai`. The previous address stopped working on 2026-11-13, so earlier versions can no longer reach the service. Update to keep using Aletheia.
- **Stays signed in** — your sign-in now survives browser restarts, and Aletheia renews your session quietly instead of asking you to sign in again. Fixes the popup showing you as signed in while every analysis returned "Sign In Required".
- **Coupon redemption** — redeem subscription upgrade codes directly from the extension popup
- **Context-aware word disambiguation** — the AI now uses surrounding text to resolve ambiguous words (e.g., "bank" near "river" vs. "bank" near "finance")
- **Focused context window** — sends ~2000 characters around your selection instead of the entire page, improving analysis accuracy and reducing latency

---

## Reviewer Notes (for "Notes to reviewer")

Update from v1.1.1. Versions 1.1.2 and 1.1.3 were never submitted, so this release carries their changes too.

1. **API host** (`manifest.json`, `auth.js`, `popup.js`, `service-worker.js`) — the API moved from `api.aletheia.study` to `aletheia-api.thrivetech.ai`, a subdomain of the publisher's own domain. It is the same backend behind the same CloudFlare Worker; only the hostname changed. The base URL is now defined once per execution context (`auth.js` for the popup, `service-worker.js` for the background) and every request derives from it.

2. **Session persistence** (`auth.js`, `service-worker.js`) — the refresh token is kept in `browser.storage.local` so a browser restart no longer ends the session; the short-lived JWT stays in session storage and is renewed silently through `POST /auth/refresh`.

3. **Coupon redemption UI** (`popup.js`, `popup.html`) — authenticated users can enter coupon codes to upgrade their subscription tier. Calls `POST /redeem-coupon` on our API.

4. **Context-aware disambiguation** (`service-worker.js`) — instead of sending the entire page DOM to the API, the extension extracts a ~2000 character window around the user's selection.

5. **Version bump** (`manifest.json`) — 1.1.1 → 1.2.0.

**Permission changes from v1.1.1:**
- `host_permissions` changes from `https://api.aletheia.study/*` to `https://aletheia-api.thrivetech.ai/*`. Still a single host, our own API, and nothing else.
- No other permission changes. The add-on ID stays `extension@aletheia.study`; it is an identifier, not a host the extension contacts.

No minified code — all source is readable JavaScript. GitHub repo: https://github.com/martymcenroe/Aletheia

**To test:**
1. Right-click any selected text → "Explain with AI" → overlay appears
2. Click extension icon → log in → enter coupon code (if you have one)
