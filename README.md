# Okta Credential Validator

A small SOC-style automation demo: given a batch of "leaked credential" alerts
(email + password pairs), it checks each one against a self-owned Okta
developer org using Okta's official Authentication API, and classifies the
result as a true positive (still valid — reset immediately) or a false
positive (no longer valid — safe to close).

## Why this design

Real breach-monitoring feeds (SpyCloud, Recorded Future, HaveIBeenPwned for
Business, etc.) surface alerts like "this email + password combo was seen in
a public breach dump." The useful question for a security team isn't
*"does this password work on the random site it leaked from?"* — that site
isn't yours to test against. The useful question is *"does this same
employee reuse that password on our own systems?"* This project answers
that second question, safely:

- Calls Okta's documented `/api/v1/authn` endpoint — a server-to-server API
  call, not a scripted browser login.
- Never creates a real session or touches a login page's UI.
- Never logs the plaintext password anywhere — only the resulting status.
- Rate-limits itself to avoid tripping account lockout policies.

## Setup

1. Clone this repo and `cd` into it.
2. `pip install -r requirements.txt`
3. Copy `config.example.yaml` to `config.yaml` and fill in your own Okta
   developer org domain and API token (`config.yaml` is gitignored — never
   commit real secrets).
4. Edit `sample_alerts.json` with a test user you created in your own Okta
   org (one correct password, one intentionally wrong, to see both outcomes).
5. Run:
