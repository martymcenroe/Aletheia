# Chrome Web Store — v1.2.0

**Previous store version:** 1.1.2
**Submission date:** not yet submitted

---

## Public-Facing Notes (for "Changes in this version")

### What's New in v1.2.0

**Service restored**
- Aletheia's API has moved to `aletheia-api.thrivetech.ai`. The previous address stopped working on 2026-11-13, so earlier versions can no longer reach the service. Update to keep using Aletheia.

**Stays signed in**
- Your sign-in now survives browser restarts. Aletheia renews your session quietly in the background instead of asking you to sign in again.
- Fixed a case where the popup showed you as signed in while every analysis returned "Sign In Required".

---

## Reviewer Notes (for "Notes to the reviewer")

This update changes the one host the extension talks to, and carries the session fix from the unpublished 1.1.3.

1. **API host** (`manifest.json`, `auth.js`, `popup.js`, `service-worker.js`) — the API moved from `api.aletheia.study` to `aletheia-api.thrivetech.ai`, a subdomain of the publisher's own domain. It is the same backend behind the same CloudFlare Worker; only the hostname changed. The base URL is now defined once per execution context (`auth.js` for the popup, `service-worker.js` for the background) and every request derives from it.

2. **Session persistence** (`auth.js`, `service-worker.js`) — the refresh token is kept in `chrome.storage.local` so a browser restart no longer ends the session; the short-lived JWT stays in `chrome.storage.session` and is renewed silently through `POST /auth/refresh`.

3. **Version bump** (`manifest.json`) — 1.1.2 → 1.2.0.

**Permission changes from v1.1.2:**
- `host_permissions` changes from `https://api.aletheia.study/*` to `https://aletheia-api.thrivetech.ai/*`. Still a single host, our own API, and nothing else.
- No other permission changes.

No minified code — all source is readable JavaScript. GitHub repo: https://github.com/martymcenroe/Aletheia

**To test the core flow:**
1. Right-click any selected text on a webpage
2. Choose "Explain with AI"
3. An overlay appears with context-aware analysis

**To test authentication:**
1. Click the extension icon
2. Click "Log in with LinkedIn"
3. Complete OAuth flow
4. Popup should show logged-in state
