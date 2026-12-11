# skills-Helcim

Work AI skills + knowledge base for Helcim IT work (Devin CLI / Claude).

Split out of `ai-skills` on 2026-09-16 — personal/Sahan content lives in the
separate private repo **skills-sahan**. Keep employer material in this repo only.

## Layout

| Path | What it is | Loaded by Devin? |
|---|---|---|
| `skills/<name>/SKILL.md` | Runnable Devin skills (frontmatter + instructions) | Yes — symlinked into `~/.config/devin/skills/` |
| `hacks/<name>/` | Project memory packs (numbered markdown docs, inject `00-*` first) | No — attach to sessions as context |
| `runbooks/<topic>/` | Human-readable procedures, checklists, config plists | No — reference material |

## Current contents

**Skills**
- `helcim-context` — **router**: routes any Helcim task to the right skill/runbook; writes durable learnings back and pushes
- `jira-configuration` — Helcim Jira environment: projects, workflows, statuses, forms, automation flows, boards, service accounts
- `helcim-psso-playbook` — Okta Platform SSO / Desktop Password Sync on macOS via Jamf Pro
- `google-workspace` — Helcim Workspace admin via GAM7, Shared Drive access audits, nested groups, and safe permission cleanup
- `directmail-hubspot-integration` — Directmail.io QR-scan webhook → HubSpot via Google Apps Script receiver (no Ops Hub Pro / Zapier)
- `jsm-ticket-writer` — paste a raw issue, get an ITS (JSM) ticket: plain text (no colons/hyphens/semicolons), minimal wording, assigned to Abdi via MCP
- `twilio-extension-assign` — assign/remove a Twilio Flex phone extension for a named user and sync the extensions Google Sheet

**Hacks**
- `helcim-zero-touch` — 9-file Okta PSSO + Jamf + Netskope master archive (inject `00-PROJECT-MEMORY.md` first) + Swift tools

**Runbooks**
- `zero-touch/` — PSSO handoffs, deployment procedure, checklists, Okta Verify plists
- `okta-apps/` — Lingo SAML SSO integration; `gitlab-access.md` (gitlab.helcim.com SSO: assign BOTH `GitLab` + `GitLab SCIM` Okta apps; "not assigned to this application" error; GitLab-account-blocked gotcha, 2026-12-10)
- `google-workspace/` — Google Workspace hacks, Gmail-Logs-to-BigQuery runbook (.docx), Department-Attribute-Cleanup list (dirty `department` values blocking `dg-*` dynamic groups, 2026-10-16)
- `laptop-compliance/` — Jira structure plan (5 epics/29 tasks, ITSP)
- `asset-tracking/` — Laptop asset registry in Jira Assets (serial-keyed + QR stickers); pilot schema live (HLCA), rollout tracked on ITSP-110
- `apple-id/` — Mobile test account migration, Apple-first plan (.docx)
- `chrome-extensions/` — Chrome Web Store publisher (`fuzz@helcim.com`), EDD Note Builder extensions + update procedure
- `microsoft-intune/` — Windows fleet in Intune: compliance-policy map, DeviceLock CSP single-owner rule, DeviceLock conflict case file (2026-10-07)
- `executive-mac-onboarding/` — Windows→Mac switcher runbook (CEO, 2026-11-12): IT pre-stage checklist, recommended app stack, handover session, plus `CRASH-COURSE.md` to hand to the user
- `twilio/` — Twilio Flex / TaskRouter: `list_workers.py` dumps every worker + phone extension via the API (creds in `.env`), duplicate-ext findings (2026-11-09)
- `confluence/` — Helcim Confluence: spaces (SKAI KB vs ISP projects), KB emoji title conventions, Atlassian MCP gotchas (no image upload, no cross-space page moves)
- `helcim-crm-roles/` — Internal Helcim CRM console role permission matrices; documented: Cybersecurity role (2026-11-27)

## Wiring skills into Devin (symlinks)

```bash
./install.sh   # symlinks every skills/<name>/ into ~/.config/devin/skills
```

Run once on machine setup, and **after every `git pull`** (it picks up new skills automatically — idempotent, safe to re-run anytime). Adding a new skill = new folder under `skills/` + `./install.sh`.

## House rules

- **No secrets, ever.** Tokens live in `.env` files (git-ignored) or 1Password. Reference them as `$VAR`/placeholders in docs.
- **No personal/Sahan content** — that lives in `skills-sahan`. This repo is employer-related material; keep it clean so it can be shared/handover-ready if ever needed.
- Skills get frontmatter `name` + `description` so Devin can auto-invoke them.
- Memory packs stay numbered `00- … 08-` with `00` as the inject-first index.
