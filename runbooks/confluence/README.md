# Helcim Confluence

Site: https://helcim.atlassian.net/wiki
Cloud ID: `5b0727ab-0d7a-42ea-8f77-6d56032fab31` (hostname `helcim.atlassian.net` also works as cloudId in MCP calls)

## Spaces

| Key | Name | Use for |
|---|---|---|
| `SKAI` (id `8617988`, homepage `8618121`) | Systems KB Articles [Internal] | How-to guides, SOPs, troubleshooting — end-user and Systems-team knowledge base. Default home for procedures like token renewals. |
| `ISP` (id `51740679`, homepage `51740944`) | IT Services Projects | Project tracking: retrospectives, spike/design docs. Not for how-to articles. |
| `HSPEND` (id `352780440`, homepage `352780658`, created 2026-12-04) | Helcim Spend | Finance spend space. Admins: Lawrence Cabatuando, Jasmin Bains (granted full op set incl. `administer/space`). |

## SKAI title conventions (from the space homepage)

- How-to guide → title starts with 💻 (computer emoji), e.g. `💻 GitLab Personal Access Token Renewal`
- Process document → title starts with ⭐ (star emoji)

## Atlassian MCP gotchas (learned 2026-11-27)

- **No attachment/image upload tool exists.** Pages must be created with text placeholders, then images drag-dropped manually in the UI.
- **Cannot move published pages between spaces** via `updateConfluencePage` — API rejects with "Only DRAFT pages can be moved between spaces using the Update API". Cross-space moves happen in the UI: page → ••• menu → Move.
- No delete/archive tool either — plan placement before creating pages.
- Author page bodies with `getContentFormatGuide` first; use HTML (not Confluence storage XML).
- **No MCP tool for creating spaces or managing space permissions** — use the REST API directly (basic auth `aobsiye@helcim.com:$TOKEN`, token lives in `~/Documents/Devin/slite-confluence-migration/.env`, rotation still pending per SETUP.md):
  - Create space: `POST /wiki/api/v2/spaces` with `{"key","name","description"}`.
  - Grant perms: `POST /wiki/rest/api/space/{key}/permission` — one operation per call: `{"subject":{"type":"user","identifier":"<accountId>"},"operation":{"key":"administer","target":"space"}}`. Admin set = `read/space, administer/space, export/space, create+delete/{page,blogpost,attachment,comment}`. Granting `administer/space` auto-expands to the full admin set (`restrict_content`, `archive_space`, `manage_*` etc.).
  - Do NOT bother with `create_restrict` / `restrict` targets — both 400 ("Operation not supported for target").
  - Verify: `GET /wiki/api/v2/spaces/{id}/permissions?limit=250` (v2). The v1 `GET .../permission` and `.../permission/check` endpoints 405 on Cloud.

## Pages created via MCP

- **💻 GitLab Personal Access Token Renewal** (id `347177705`, SKAI, 2026-11-27) — PAT expiry walkthrough: create new token (365-day cap), find where it's used (app settings / Windows Credential Manager `git:https://gitlab.helcim.com` / CI/CD variables / script files), revoke old. Written plain-language for non-technical Windows users.
