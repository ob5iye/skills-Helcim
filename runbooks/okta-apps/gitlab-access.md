# GitLab Access (gitlab.helcim.com) — Okta assignment procedure

Learned 2026-12-10 from rluong@helcim.com access fix (ITS-961). Instance is
self-hosted `gitlab.helcim.com`, auth is SSO-only via Okta (no local GitLab
passwords).

## Symptoms → cause

- Okta error page (Helcim logo): **"User is not assigned to this application."**
  = Okta-layer block — user has no effective assignment to the GitLab app.
  Precedent: ITS-439 (cmatcham, 2026-02-10, same screenshot). Marketing/Website
  users hit this because GitLab is only in the Engineering onboarding section —
  no group/department rule covers them.
- GitLab page after successful sign-in ("account blocked" / deactivated, or a
  fresh empty profile) = GitLab-layer problem, NOT Okta. Note: Okta removals do
  NOT deprovision GitLab accounts (see zero-touch working notes), so re-adding
  the Okta assignment never unblocks an account — a GitLab admin must
  reactivate (Admin area → Users).

## Fix (Okta admin)

Two separate Okta apps exist; assign the user to BOTH (individual assignment
works for one-offs like a Marketing user):

1. **GitLab** — the SSO app (app username shown as `user@helcim.com`)
2. **GitLab SCIM** — provisioning (app username shown as short `user`)

Then have the user fully sign out of Okta / use incognito and retry
gitlab.helcim.com. Verified working 2026-12-10 for rluong after individual
assignment to both.

## Notes

- If SSO passes but the account doesn't link (empty profile / duplicate), the
  GitLab SCIM app username (`rluong` short form) must match the existing GitLab
  username, and the SSO app's NameID must match the account's externally linked
  identity.
- Diagnosis without console access: JSM ProForma form answers are NOT readable
  via REST (`proforma.forms` property is restricted; `/rest/proforma/api/vN/...`
  404s with the standard API token). Approvals ARE readable via
  `/rest/servicedeskapi/request/<id>/approval`. Okta troubleshooting needs the
  SSWS token (`op://Employee/okta-psso-token` or Keychain service
  `okta-psso-onboarding` via `tools/psso-setpass.sh --set-token`).
