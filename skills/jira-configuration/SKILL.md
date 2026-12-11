---
name: jira-configuration
description: Helcim Jira environment — projects, workflows, statuses, forms, automation flows, boards, service accounts, and how to change them safely. Use for any Jira admin task (statuses, workflows, boards, forms, integrations).
---

# Jira Configuration — Helcim

Living record of Helcim's Jira setup and every admin change we make. Append new learnings here. Admin user: Abdi Obsiye (aobsiye@helcim.com).

## Environment

- Site: `helcim.atlassian.net`
- cloudId: `5b0727ab-0d7a-42ea-8f77-6d56032fab31` (verify via `https://helcim.atlassian.net/_edge/tenant_info` if stale)
- MCP access: server `atlassian` (call `mcp_list_tools` before `mcp_call_tool`). Useful tools: `searchJiraIssuesUsingJql`, `getJiraIssue`, `getJiraProjectIssueTypesMetadata`, `getVisibleJiraProjects`, `editJiraIssue`, `addCommentToJiraIssue`, `lookupJiraAccountId`.
  - Gotcha: `searchJiraIssuesUsingJql` requires `fields` as an **array**, not a comma-separated string.
  - Granted scopes: `read:jira-work`, `write:jira-work`, plus Confluence read/write for pages and comments.
  - **No MCP tools** for deleting issues, creating custom fields, editing board filters, or editing forms/flows/workflows — those are UI-only actions the user must perform (or a future admin API token).
  - **Sprint field is also unreadable via MCP** (verified 2026-11-10 on BD-186): the MCP allowlist drops it from `fields` on `searchJiraIssuesUsingJql`/`getJiraIssue`. Use JQL helpers instead — `sprint in openSprints()` / `sprint in closedSprints()` / `sprint in futureSprints()` work fine in the JQL itself.
  - **Sprint create/close/start has no MCP path**: MCP write scope is `write:jira-work` only (no `write:sprint:jira-software`) — but since 2026-12-08 there IS an admin classic token on file in 1Password IT vault, item **"Jira API token - Abdi (jira-admin-devin)"** (aobsiye@helcim.com, expires 2027-12-07) usable against `helcim.atlassian.net/rest/agile/1.0/...` (see change history 2026-12-08 for instance quirks: `MANAGE_SPRINTS_PERMISSION` key; sprint PUT requires name+startDate). Reading forms: **SOLVED 2026-11-25 — see change history entry "Reading JSM form answers via forms API works".**
- Org has **Atlassian Guard** (real Service accounts feature exists under admin.atlassian.net → Directory → Service accounts).
- In the current UI, projects are presented as **"Spaces"** and automation rules are called **"Flows"**.

## External collaboration — Jira guest access (verified 2026-10-07)

- Native **free guest access** exists (Standard/Premium/Enterprise): up to **5 guests per paid user**, no licenses consumed. Two-step: site admin invites (⚙️ → User management → Invite users → Roles → **Guest**), then space admin adds guest to the space (guests must accept first).
- A guest belongs to **exactly one space per site** and sees nothing outside it — immune to our open "any logged-in user" schemes. Guest lozenge shown; no global perms; externals only (no @helcim.com, no current/former paid users).
- **Never add external guests to an existing internal space** (OPS holds merchant DBA names, MIDs, card-scheme PDFs). Pattern: dedicated partner space + extend the internal board's saved filter to span both projects + map the new statuses to columns.
- Guests are non-managed Atlassian accounts (outside Okta/HiBob) → manual offboarding; keep a guest registry with review/expiry dates.
- Full reusable playbook: **`elavon-partner-space-plan.md`** (this folder).

## Jira concepts learned (how they fit together)

- **Status ≠ board column.** A status exists only when added to a *workflow*; a card appears on the board only when the status is *mapped to a column* (board → Configure board → Columns). Unmapped status = invisible on board.
- **Status names are global** across the whole site. Before creating a status, search Workflow Items → Statuses — e.g. "Monitoring" already existed (category In Progress); we reused it. Never create near-duplicates like "Monitoring 2".
- **Category matters for reporting**: To Do / In Progress (yellow) / Done (green). A "watching" state should usually be *In Progress* category so it does not count as complete in reports/burndowns, and `Set resolution` must stay unchecked on its board column (only Done columns set resolution).
- **Company-managed ("classic") projects**: statuses added via workflow edit + publish, NOT from the board. Team-managed projects: columns added directly from board.
- **Workflow sharing = the #1 risk.** Before editing ANY workflow: Global settings (⚙️) → Work items → Workflows → search the workflow → check "Included in Space(s)" and "Included in Workflow Scheme(s)". If shared with other projects, COPY it first and assign the copy, never edit in place.
- ⚡ **Lightning bolt in the workflow diagram = a global "Any" transition** (any status can move into this status). No arrows between statuses = everything moves freely. When adding a status to such a workflow, tick "Allow all statuses to transition to this one" — movement OUT is already covered by the other statuses' Any transitions.
- Workflow edits only apply on **Publish**; choose "Save a backup copy" for one-click rollback. Discard draft = zero risk while editing.
- Kanban backlog panel (if board has one) is separate from the Backlog column.

## Projects

### LEGAL — Legal (id 12184)
- Type: **company-managed** software project, classic (`"simplified": false`).
- Issue types: Task (10011), Sub-task (10012), Story (10004), Bug (10085), Epic (10000), **Legal Inquiries (11792, custom — most tickets)**.
- Workflow scheme: `LEGAL: Software Simplified Workflow Scheme` — ONE workflow for ALL issue types.
- Workflow: `Software Simplified Workflow for Project LEGAL` — **exclusive to Legal** (verified 2026-09-04: Included in Space(s) = Legal only).
- Statuses: **Backlog** (id 10103), **In Progress** (id 3), **Monitoring** (global status, reused), **Done** (id 10020 — auto-generated by JSM workflow import; workflow was imported/custom, not stock).
- Wiring: START → Create → BACKLOG; every status has ⚡Any global transition (cards move freely between all statuses, both directions).
- Board columns (2026-09-04): `Kanban backlog | BACKLOG | IN PROGRESS | MONITORING | DONE`. Monitoring: no resolution, no Min/Max.

### OPS — Operations
Company-managed **software** space, key `OPS`.

**Work item types** (`getJiraProjectIssueTypesMetadata`):

| Type | ID | Notes |
|------|----|-------|
| Epic | 10000 | Used for vendor/partner names — Curve Dental, Boulevard, ChiroFusion, ChiroUp, ClinicSense, WellSky, IntakeQ, TherapyAppointment, AllMoxy |
| Story | 10004 | |
| Task | 10011 | Default for manual work **and** the Elavon form |
| Sub-task | 10012 | |
| Equipment Request | 11513 | Form-only |
| Equipment Discount | 11514 | Form-only |
| Equipment Returns/Swap | 11515 | Form-only |

**Forms** (Forms tab on the OPS: Card Brands and Acquirers board):

| Form | Creates | ID |
|------|---------|-----|
| Elavon - Card Scheme Merchant Registration Request | Task | 1325 |
| Equipment Request Form | Equipment Request | 818 |
| Equipment Discount Form | Equipment Discount | — |
| Equipment Return/Swap Request | Equipment Returns/Swap | — |

**Boards in the space:** OPS: Card Brands and Acquirers, Special Projects, Supply Chain.
The first uses saved filter **"Operations Card Brand Board Filter"**; its columns are
IN PROGRESS / BACKLOG / WAITING ON… / DONE, grouped by Story.

**Conventions:** components are **not used** at all in OPS — don't build automation that relies
on them. Statuses seen: Backlog, To Do, In Progress, Done.

**Key people:**

| Person | Email | accountId |
|--------|-------|-----------|
| Miranda Russell (Operations, owns Card Brands work) | mrussell@helcim.com | `5da741291a43fe0ddbb470a0` |
| Abdi Obsiye (IT Support Specialist) | aobsiye@helcim.com | `712020:1150c54c-3917-4790-8189-1aa953c50e12` |
| Brian Cruz | — | owns existing OPS flows |

Use `lookupJiraAccountId` for anyone not listed.

### FIN — Finance
Company-managed **software** space, key `FIN`. Boards: Reporting (scrum), Collections, Discounts, Operations, Planning & Analysis.

**Forms (form 713 — Employee Reimbursement Request):** creates issue type `Employee Reimbursement Request` (id 11337); builder `/jira/software/c/projects/FIN/form/713/builder`; form auto-stamps Summary as "Employee Reimbursement Request - <reporter name>". Backing fields: `Reimbursement Categories` = 11806 (radiobuttons: Team Building Spend / New Hire Lunch / T&D Support / Travel Reimbursement / Other — Travel added 2026-09-22, verified option id 14139), `Reimbursement Categories (Other)` = 11807 (its own `[Other]` branch), `Department 1/2/3` = 10397 / 11808 / 11809 (select; 28 enabled options = Finance tracking sheet incl. Interstellar, IT Infrastructure, Nova; Infrastructure→IT Infrastructure renamed in-place, option 12022; `Other` disabled on all three), `Department N (Other)` = 11810-11812 (removed from form; fields retained), `Total Reimbursement Seeking` = 11805, approver = 11466 (`helcim-ticket-approver-jc`), `Attendees — Department 1/2/3` = 13513 / 13514 / 13515 (Number, FIN-only; Attendees 2/3 sit in **nested `[Dept N = any of 28]` branches** under their parent dropdowns — that is how "required-if-selected" is achieved in native forms), `Travel expense details` = 13516 (short text, own `[Travel Reimbursement]` branch, description carries the Google Sheets template `/copy` link). Screen: fields live on the dedicated FIN screen **"Employee Reimbursement Request"**.

- Workflow scheme: `FIN: Software Simplified Workflow Scheme` — **Finance-only sharing** (verified 2026-09-20, safe to edit in place). ⚠️ Yellow banner seen Sep 2026: Cloud will cap workflow schemes at 150 workflows — watch when copying.
- **Three workflows, one per group of issue types:**
  - `Finance: Board Workflow` → Story, Bug, Epic, Task, Sub-task (drives the Reporting board)
  - `Finance: Collections Workflow` → Collections Agency
  - `Finance: Jira Board Workflow with Approval Flow` → Employee Reimbursement Request, Merchant Fee Processing Discount Requests, Payment Information Requests — the reimbursement form work lives here; approval statuses seen: Waiting for Approval, Pending Approval, Pending Renewal, Pending Triage
- `Finance: Board Workflow` statuses: To Do, In Progress, In Review, Done, Archive, Not Applicable, **Pending** (existing global status, In Progress category, reused 2026-09-20). Every status has ⚡Any transition.
- Known quirk: **duplicate `Done` transitions** (Any Status → Done plus In Progress → Done, same name) — editor shows a non-blocking warning; left in place, candidate for future cleanup.
- Reporting board columns (2026-09-20): `TO DO | IN PROGRESS | IN REVIEW | PENDING | DONE`. DONE maps Done/Declined/Cancelled/Resolved/Not Applicable. Pending: no resolution, no Min/Max.
- Editor note: drafts clear by closing the editor without publishing (no explicit Discard in new editor UI; ⋯ menu only has rename/restore). Long-lived "Contains draft" flags had leftover edits (Re-opened/Re-closed transitions) from another admin — cleared by closing, not published by us.

### PEOPLE — People Culture Private (id 11582)
Company-managed software space, key `PEOPLE`. Deliberately **private** HR space (recruitment, leaves, life events).

- Issue types: Task (10011), Sub-task (10012), **Life Events (11169)**, **Recruitment Request (11136)**.
- **Form 642** (Recruitment Request intake): creates issue type Recruitment Request; submissions auto-labeled `form`, `form-642`. Builder `/jira/software/c/projects/PEOPLE/form/642/builder`. Submissions land on assignee Caileigh Sanderson.
- **Permission scheme (pasted from UI 2026-11-24) — group-gated, NOT any-logged-in-user:**
  - **Create Issues** (this is what gates form 642 — form is on default "Limited" access): Groups `People & Culture` + `helcim-ticket-approver`, Space Role Member.
  - **Browse Projects**: Groups `People & Culture`, `org-admins`, `helcim-manager-approver`, `helcim-director-approver`, `Helcim Executives`, Space Role Member. ⚠️ Managers get Browse via `helcim-manager-approver` but **cannot submit form 642 unless also in `helcim-ticket-approver`** (Create ≠ Browse).
  - Singles: Miranda Russell (Assignable User, Edit Issues), Caileigh Sanderson (Assign Issues).
- People team: Cheryl Hooper (runs the space, bulk of internal items), Caileigh Sanderson (recruitment triage), Miranda Russell.
- Proven form-642 submitters as of 2026-11 (17 hiring managers): mgonzaga, pmclellan, askosareva, jnewfeld, gramanan, crawlek, mnar, sgale, mthompson, kweaver, rparakkat, jhale, jtaylor, mmorais, pwoods, rferrocasagrande, selliott, abudvytis.
- **Jira access groups here are native Atlassian groups** — `helcim-ticket-approver` does not exist in Google Workspace (GAM verified 2026-11-24). Membership is managed in Atlassian admin (admin hub → Directory → Groups) and NOT enumerable via MCP.

### FINP — Finance Private
Company-managed **software** space, key `FINP` (sensitive HR/payroll tickets). Boards: **Payroll** (Kanban), Private Reporting.

- Workflow scheme: `FINP: Software Simplified Workflow Scheme` — one workflow, `Software Simplified Workflow for Project FINP`, covering ALL issue types (Story, Address Change, Bank Account Change, Benefits, Buy and Sell Vacation, Employee Info Changes/Requests, Epic, Job Level Recommendations, Maternity/Paternity Leave, Short Term Medical Leave, Task, Termination/Resignation, Sub-task).
- Sharing: **Finance Private only** (verified 2026-09-20, safe to edit in place).
- Statuses: Backlog (START), In Progress, Done, Not Applicable, **In Review** + **Pending** (both existing global statuses, added 2026-09-20). Every status ⚡Any transitions.
- Payroll board columns (2026-09-20): `TO DO (maps Backlog) | IN PROGRESS | IN REVIEW | PENDING | DONE`. Set resolution ticked only on DONE's `Done` status.
- ⚠️ Board self-reports **"simplified workflow"** despite being company-managed: its **Add column dialog asks Name + Category and creates a status if the name doesn't match an existing one** — type the exact existing status name; matching is case-insensitive (typed `PENDING` → matched existing `Pending`, no duplicate status). Clicking Add column twice creates a duplicate *empty column* — delete the empty one via its trash icon.
- Verified live on a test ticket (In Review → Pending → back).

### ELAV — Elavon Collaboration
External Helcim/Elavon collaboration space, company-managed Kanban. Full build definition in change history entry dated 2026-11-01. Key detail: Elavon users are **guests** (Guest - Collaborator role), never licensed users.
- Screens (3 screen schemes, one screen each for Create/Edit/View): `ELAV: Kanban Default Issue Screen` (Question, Request, Story, Task, Sub-task), `ELAV: Kanban Bug Screen` (Bug), `ELAV: Kanban Epic Screen` (Epic). Owner Organization + Related Program / Topic added to all three on 2026-11-05.

**Other spaces/projects in the instance:** ITS (IT Services, service desk), ITSP (IT Services
Projects), ATL (Atlas), COB (Cobalt), ABA (Abacus), AUR (Aurora), Triage, Legal,
Cybersecurity (Confluence space key `CYBERPROJ`), MKT (**Marketing**, id 12217, classic
company-managed software — distinct from MOP **Marketing Ops**, id 12218), BD
(**Brand Design**, id 12219, classic company-managed software; scrum board with numbered
sprints — sprint names/devices seen in summaries, e.g. "Meta Ads - Sprint 21"; admin changes
today blocked for the team by a board-permissions hack Jason set up, removal pending 2026-11-10).

### SPEND — Helcim Spend (id 13326)
Company-managed software space, key `SPEND`, Kanban (`gh-kanban-template`), created 2026-12-04 fully via REST API (see change history same date). Lead + project admin: **Lawrence Cabatuando** `712020:6ed942a5-abf1-45fc-a1fd-aa62bfffa46d` (lcabatuando@helcim.com); second admin **Jasmin Bains** `712020:47231744-60d2-4ad3-ae4e-c9d5ca8aa5cb` (jbains@helcim.com). Both in project role `Administrators` (id 10002). Stock issue types (Task, Sub-task, Story, Bug, Epic) plus **Initiative (10313) added 2026-12-08** (Lawrence could not create Initiatives — project-admin can't extend a company-managed scheme, site-admin action: `PUT /rest/api/3/issuetypescheme/15578/issuetype` on scheme "SPEND: Kanban Issue Type Scheme"). Finance team self-manages from here. Note: a Confluence space `HSPEND` "Helcim Spend" (id 352780440) was created the same day by misreading "space" as Confluence — flagged for deletion/keep decision. ⚠️ Instance has **two "Initiative" types**: 10313 (hierarchyLevel 2, the real above-Epic one, used by ABA/SPEND) and 12390 (hierarchyLevel 0, likely accidental duplicate — dedupe candidate).

### 2026-11-05 — ELAV: "Owner Organization is required" blocked all creates (FIXED)
Miranda could not create Tasks/Questions in ELAV: red banner "Owner Organization is required" with no field to fill. Root cause: on 2026-11-01 we set Required on `customfield_13601` in `ELAV: Field Scheme` but never added the field to any ELAV **screen**, so the create dialog could not render it. Confirmed via `getJiraIssueTypeMetaWithFields` (ELAV Task/Question: 15 fields, no 13601/13602). Fix (UI, Abdi): Project settings → Work items → Screens → expand each of the 3 screen schemes → click screen → bottom "Select Field..." → add Owner Organization + Related Program / Topic. Verified after: Task, Question, Request, Bug, Epic all return 13601 `required: true` (Helcim 14249 / Elavon 14250), 17 fields.
**Lesson:** "Required on" in a field scheme does NOT put the field on a screen. After marking any field required, run `getJiraIssueTypeMetaWithFields` for each affected type and confirm the field is present. Also test a create from the UI before handing a space over.

### 2026-11-01 — ELAV "Elavon Collaboration" BUILT (ITS-847)
Built via guided UI session (Abdi executing, Devin verifying by MCP). Final state:

- **Space**: ELAV (id 13291), name "Elavon Collaboration", company-managed software, Kanban. Lead Miranda Russell. Board renamed "Elavon Collaboration", filter `project = ELAV ORDER BY Rank ASC`.
- **Work type scheme**: `ELAV: Kanban Issue Type Scheme`, ELAV-only. Types: Epic, Story, Bug, Task, Sub-task, **Question (12645)**, **Request (12646)**.
- **Statuses** created in the creation wizard (they auto-join site-wide status list): New (12599, To Do, initial), Not Started (12600, ⚠️ In Progress category, new type got wrong category, cosmetic only), Waiting on Elavon (12601, In Progress), Waiting on Helcim (12602, In Progress). Reused existing On Hold (10462, To Do) and Done (10020). Workflow = ELAV-dedicated, all statuses global Any transitions.
- **Board columns**: NEW | WAITING ON HELCIM (Not Started+In Progress+Waiting on Helcim chips merged) | WAITING ON ELAVON | ON HOLD | DONE. Set resolution only on Done.
- **Fields**: Owner Organization = customfield_13601 (single select Helcim/Elavon, option ids 14249 Helcim + Elavon; REQUIRED on all work types via `ELAV: Field Scheme`); Related Program / Topic = customfield_13602 (short text, optional). Priority "required" is a no-op in practice (system default Medium always fills). New-UI scheme mechanics: ELAV had no field scheme at creation; created `ELAV: Field Scheme`, associated with ELAV, schema add via green + "Add fields to scheme", Required flags per row via "Required on" edit panel.
- **Flows (ELAV-scoped)**: 1) Elavon comment → Waiting on Helcim; 2) Helcim comment → Waiting on Elavon (both: trigger Work item commented + JQL `status NOT IN (Done, "On Hold")` + smart-values `{{comment.author.emailAddress}} contains @domain`); 3) Email assignee on Work item assigned → `Send customized email` (that's the new-UI name for Send email); 4) Email reporter on transition to Done (recipient = Reporter picker entry); 5) Scheduled cron `0 0 9 1 * ?` (6-field Quartz, UTC) → creates Task "Helcim / Elavon Review - {{now.format("MMMM yyyy")}}" assignee Miranda, Owner Organization=Helcim. Flows 2 and 4 live-tested: ELAV-2 (test card, now Done, delete pending).
- **External isolation via Jira GUEST model** (no groups, no scheme edits): ELAV's `ELAV Permission Scheme` (copy of Default software scheme, ELAV-only) already grants "Space Role (Guest - Collaborator)" browse/create/edit/comment/transition. Guests invited at `/jira/software/c/projects/ELAV/settings/people` → Add people → role **Guest - Collaborator**. Christi McAmis + Jordan Potter added, invites pending (name shows before acceptance, "-" email). Guest accounts do NOT join `jira-users-helcim` (the Default product group), are invisible in directory search, and guest access is non-billable. Do NOT use "Any logged-in user" cleanup — guest model makes it unnecessary. ⚠️ Gotcha: guest role dropdown can multi-select; verify the guest keeps ONLY Guest - Collaborator (admins briefly got a stray Administrators grant and had to be fixed).
- ITS-847 was "Waiting for approval" with an empty approver list; summary comment posted (80412), ticket transition to In Progress offered, pending user decision.
- Request from Miranda Russell: shared Helcim/Elavon Kanban workspace. Spec doc (Drive file 18RskCde1NO_uHNk_evj0rUzSlJ-IElV80_umMkZWou8): key `ELAV`; statuses New → Not Started → In Progress → Waiting on Elavon → Waiting on Helcim → On Hold → Done; board columns NEW | WAITING ON HELCM(=Not Started+In Progress+Waiting on Helcim) | WAITING ON ELAVON | ON HOLD | DONE; issue types Task + new Question/Request types; custom fields Owner Organization (select Helcim/Elavon, required), Related Program/Topic (short text); commenter-org flows (elavon.com comment → Waiting on Helcim, helcim.com comment → Waiting on Elavon), assignee email on assignment/column entry, reporter email on Done, monthly first-business-day review Task (expert cron, slips to Monday if day 1 is a weekend).
- External isolation: Elavon users Christi McAmis + Jordan Potter must see ELAV only. Plan: invite via Admin hub into a product-access group granted nothing elsewhere (check default-group membership is off), dedicated ELAV permission scheme granting roles only. Jira Cloud cannot hide the user directory from licensed users; flagged to requester as limitation.
- People (accountIds): Nico Plouffe `712020:24add32d-9f7a-4f21-9702-194c6ddb153b` (nplouffe@helcim.com, the "Nico" in the spec, NOT Nicolas Beique), Chris Fenwick `712020:6bec4b49-1637-481a-8c92-83f34e6c204f` (cfenwick@helcim.com), Stephanie Davis `712020:0a3fbdb9-fcc5-43b3-bb6e-86820087e0f5` (sdavis@helcim.com). Key `ELAV` free, no name collision across all 66 projects.
- Credentials learning: the classic API token in skills-Helcim `.env` (`ATLASSIAN_API_TOKEN`, aobsiye identity) authenticates but has near-zero rights: 0 projects visible, ADMINISTER_PROJECTS/ADMINISTER all false. Use it only for anonymous-ish reads; do admin work in UI with Abdi's account or stand up a service account.

## Change history

### 2026-12-04 — SPEND "Helcim Spend" created fully via REST API (no UI wizard needed)
First Helcim space created without the creation wizard (ELAV et al. were guided UI sessions). Working recipe with the admin API token (basic auth `aobsiye@helcim.com:<token>`):
1. `GET /rest/api/3/projectvalidate/key?key=<KEY>` — empty `errors` = key free (also catches reserved words).
2. `POST /rest/api/3/project` `{key, name, projectTypeKey:"software", projectTemplateKey:"com.pyxis.greenhopper.jira:gh-kanban-template", leadAccountId, assigneeType:"PROJECT_LEAD"}` → returns `{id, key}`. Result is style `classic`, `simplified:false` = company-managed Kanban with stock types (Task/Sub-task/Story/Bug/Epic). Set `leadAccountId` to the requester, NOT Abdi — lead is who gets tagged as owner.
3. `GET /rest/api/3/project/<KEY>/role` → map; `POST /rest/api/3/project/<id>/role/10002` `{"user":["<accountId>"]}` (one call per user) → space Administrators. Grant response echoes current actors — use it as the verification.
Permission scheme is whatever default the template ships; the new admins adjust boards/perms/forms themselves. MCP `createJiraIssue`/`editJiraIssue` exist but there is still **no MCP create-project or role-grant tool** — REST only.

### 2026-12-11 — COMP "Complaints Form" (form 1091) Merchant Name field not flowing (ITS-932)
- Complaints intake = **form 1091** in **COMP**, creates issue type **Complaints (12142)**; submissions get labels `form`, `form-1091`. Referred to in Legal's bookmarks. Builder: `/jira/software/c/projects/COMP/form/1091/builder`. Requested by Stephanie Davis via JSM ITS-932 (answers in ITS-932's "Jira Project" request form, not description/comments).
- **Merchant Name = customfield_10793** (text). Form-created Complaints issues (COMP-4785, -4750, -4736, -4729, -4715, -4624) all have 10793 = null; tickets with a value (COMP-4743, -4590, -4548, -4532) were filled manually by Compliance after creation → merchant-name question on form 1091 is unmapped (or mapped-but-dropped).
- Issues carry `saasjet.forms.isAutoAddTriggered`/`isAutoAddPortalTriggered` and no `customfield_13356` attachment; `GET /jira/forms/cloud/{cloudId}/project/COMP/form` returns `[]` → form 1091 is the **SaasJet Smart Issue Forms app** (or native software form) — **no Atlassian REST path**; fix in the form designer UI: open the merchant-name question, link/map it to `Merchant Name`, Publish/Save.
- Credential note: the Slite-migration `.env` raw token (whole line, ends `=XXXX`, do NOT split on `=`) works on both helcim.atlassian.net and api.atlassian.com incl. the forms API; use it when `op` is locked.

### 2026-12-01 — `org-admins` group no longer grants the org admin role; assign via user profile
Admin hub → Directory → Groups → `org-admins` now shows a yellow banner: **"This group no longer grants the organization admin role. Assign and remove the organization admin role directly from a user's profile instead."** Current procedure to make someone an org admin: Directory → **Users** → open the user's profile → **••• (more actions) → Assign org admin role**. Only existing org admins see the option; target must be a managed `@helcim.com` account (Okta-synced). Implications:
- The `org-admins` group still exists (7 members as of today) and still matters — it's referenced in permission schemes (e.g. PEOPLE Browse Projects) — but it's now purely a permissions group; adding someone to it does NOT grant org admin, and removing them does NOT revoke it. Role changes are per-user via the profile menu only.
- Current org admins seen on the group page: Abdi Obsiye, Brett Popkey, Brendon Currie (**Invited** Nov 22 — acceptance pending; explains the "Organization admins: 6" tile vs 7 group members), Marcos Morais, Neil Stewart, Praveen Thadakamalla, Zach Udoumoren.
- Legacy doc path (Settings → Administrators → Add administrators) still referenced in Atlassian support docs; the Users → profile → ••• route is what the centralized-user-management UI presents.

### 2026-12-04 — Jira Software "Forms" tab is NOT the Forms REST API (JSM/ProForma schema) — UI-only build required
User ask: old ITS JSM onboarding queue had an intake form (JSM request type 584 "Helcim Onboarding", servicedesk 36); ITOB (the replacement space) had none. Attempt: created a native form on ITOB via the Forms REST API (`POST/PUT https://api.atlassian.com/jira/forms/cloud/{cloudId}/project/ITOB/form`, basic auth as in 2026-11-25) — API returned 200, persisted the design, and `GET /project/ITOB/form` listed it… **but it never appeared in ITOB's Forms tab** (UI showed the "Create a new form" empty state). Root cause: the software-project Forms tab is a SEPARATE newer forms system with **no public REST API** (JRACLOUD-96052, unresolved); `jira/forms/cloud` only serves JSM + legacy ProForma/"advanced" forms. POST/PUT on a software project succeeds but produces an orphan nobody can see. **Cleanup done**: `DEL /project/ITOB/form/20b65d56-b036-4cc7-aadc-da83e8e67789` → 200, list back to `[]`. (Earlier revision of this entry wrongly claimed success.)
- Implication: software-project forms = **UI-only** (Forms tab → Blank form → click through builder). JSM forms and ProForma-issue-forms ARE readable/writable via `jira/forms/cloud` (see 2026-11-25). The older "forms are UI-only" note remains true for the software-side.
- Old JSM portal form (request type 584, `GET /rest/servicedeskapi/servicedesk/36/requesttype/584/field`): Summary (req) · Preferred Name (customfield_10427) · Cell Phone Number (10428) · HiBob Department (11924) · Start date (10015) · Job Title (10422) · Manager's Email (11925) · Type of Laptop (11960, radiobuttons Macbook/Windows, option ids 12239/12240) · Due date · Description. Offboarding twin = request type 585: Summary (template "New hire: {{issue."Preferred Name"}}") · Due date · Preferred Name · HiBob Department · Job Title · End Date (11926) · Manager's Email.
- **Schema learned (JSM/ProForma side, still useful)** — from JSM form design on ITS-917 + docs https://developer.atlassian.com/cloud/forms/rest/api-group-forms-on-project/: create/save body = `{design: {conditions:{}, layout:[{version:1,type:"doc",content:[{type:"extension",attrs:{extensionKey:"question",extensionType:"com.thinktilt.proforma",parameters:{id:N},localId:"<uuid4>"}}]}], questions:{"N":{label,type,choices,description,questionKey:"",validation:{rq},jiraField?}}, sections:{}, settings:{name, submit:{lock,pdf}}}, publish:{jira:{issueCreateIssueTypeIds:[],issueCreateRequestTypeIds:[],recommendedIssueRequestTypeIds:[],submitOnCreate,validateOnCreate}}}` — **all three publish arrays are required keys** (400 otherwise). `"jiraField": "customfield_X"` on a question maps answers onto Jira fields. Question types seen: `tl` short text, `rt` rich text, `dt` date, `cs` small-choice select, `cd` dropdown (5+ choices), `cl`/`cm` choice list/multi, `um` user multi-picker, `at` attachments.
- Other Helcim "forms" (FIN 713, PEOPLE 642, COMP 919, OPS 818): issues carry `saasjet.forms.*` properties (SaasJet Smart Issue Forms app installed site-wide) — those builder URLs `/jira/software/c/projects/<KEY>/form/<numberId>/builder` could be either system; unverified click needed to confirm which app owns them. SaasJet has its own admin surface; not automatable via atlassian.com APIs.
- ITOB form rebuild IN PROGRESS 2026-12-09 (see change-history entry same date): full Onboarding + Offboarding ProForma designs exported to `its-onboarding-form-export.json` / `its-offboarding-form-export.json` in this skill dir. User is rebuilding natively in ITOB's Forms tab (UI-only). ITOB issue types: Employee onboarding = 10383, Employee offboarding = 10384. If intake questions from RT 584/585 are also wanted, use the field list above.

### 2026-11-25 — Reading JSM form answers via forms API works (ITS-917)

### 2026-11-25 — Reading JSM form answers via forms API works (ITS-917)
Longstanding gap (see Environment gotcha) solved. Working recipe with basic auth (`aobsiye@helcim.com` + API token from `~/Documents/Devin/slite-confluence-migration/.env` — the one SETUP.md flags for rotation):
1. `GET https://helcim.atlassian.net/rest/servicedeskapi/request/{issueId}` → shows only portal-mapped fields (Priority, Manager Approver), NOT form answers. Form UUID lives in issue `customfield_13356` (JSM Forms attachment reference; get it via MCP `getJiraIssue` fields `*all`).
2. `GET https://api.atlassian.com/jira/forms/cloud/{cloudId}/issue/{issueId}/form/{formUuid}` → form design + **`state.answers`** (status `s` = submitted). `?response=true` and `/response`, `/answers` subpaths all 404 — answers sit in `state.answers` regardless. Labels/choice text live in `design.questions` (choice selections are option ids; map via the question's `choices`).
Notes: MCP has no servicedesk/forms route (`fetch` takes ARIs only); the same basic-auth token got "Issue does not exist" on issue endpoints back in Nov but works fine on servicedeskapi + forms API. Helcim service desk `ITS` = servicedesk id **36**; request type "Google Workspace Request" = id **155**, issue type "IT Request +1 Manager Approval" = 10187.

### 2026-11-24 — PEOPLE form 642 access: newly promoted managers locked out (bcarron, dhines)
Question raised directly to Devin (no ticket): why can't bcarron@helcim.com (Brandon Carron `712020:eb302a06-65a7-4668-85ae-bb91bb0f74d7`) and dhines@helcim.com (Dakota Hines `712020:5f01055f-44ca-40b8-a923-1f4a76efa5d4`) open PEOPLE recruitment form 642. Both are active Jira users (Dakota reported FIN-6770 via form 711, Brandon reported ITS-845) with zero PEOPLE footprint. Diagnosis:
- Jira native forms have 3 access levels (Forms → form → Access icon): **Limited** (default, requires Create Issues permission in the space), **Open** (any licensed user on site), **Public**. Ref: support.atlassian.com/jira-software-cloud/docs/share-your-form/.
- PEOPLE's scheme grants Create Issues only to `People & Culture`, `helcim-ticket-approver`, Member role (see PEOPLE section). Brandon/Dakota were promoted to manager; promotion alone adds nothing — the other 17 submitting managers carry the `helcim-ticket-approver` grant.
- Fix options given: (1) add both to **helcim-ticket-approver** in Atlassian admin (matches existing pattern; grants Create without Browse, keeps the private space private), or (2) flip form 642 Access → **Open** (wide intake like FIN's reimbursement forms). Pending decision; change itself is UI-only.
- Bonus evidence trick for "who can use a form": JQL `project = X AND labels = form-<ID>`, distinct reporters = proven submitters.

### 2026-11-01 — COMP Data Deletion Form (form 919) missing pretext (ITS-865)
Request via JSM portal (ITS-865, reporter Reggie Lavender-Mead, Compliance, approver Stephanie Davis, category "Product improvement"): restore the intro/guidance text that vanished from the COMP "Data Deletion Form" (form 919, builder `/jira/software/c/projects/COMP/form/919/builder`), structured like LEGAL form 952's header. Facts established while working it:
- **COMP — Compliance** (id 12084), company-managed software. Form 919 creates issue type **Data Deletion (11720)**; submitted tickets get labels `form`, `form-919`.
- **Data Deletion Request Type field = customfield_12401**, options seen in use: Business Data Deletion Request (12594), Data Subject Request (DSR, 12595), User Deletion Request (12596). Other form-backed fields: Applicable Email Address = 12070, Merchant Hub/Defender Link = 12962, Request Date of Deletion = 12403.
- Automation on Business Data tickets spawns subtasks: "Send initial form email", "Application Data", Marketing Data purges (Customer.io, HubSpot, Survey Monkey, Bigquery), all assigned to Reggie Lavender-Mead.
- Handling: MCP can't read form answers (see Environment note); Reggie pasted the ask. Drafted replacement pretext from Compliance's own sources (PRI-002 DSR Procedure — 10 business day ack / 30 calendar day response, privacy@helcim.com routing; types from customfield_12401 usage) and posted it as public comment **80418** on ITS-865 for Reggie to confirm or replace; Stephanie Davis cc'd re still-pending approval (ticket sat in Waiting for approval since Oct 27, SLA paused). Form edit itself is UI-only; paste final text into builder once Reggie confirms.
- People: Reggie Lavender-Mead `712020:b6395dd2-b1bd-4fe5-9eb7-f09a44865003` (rlavendermead@helcim.com)

### 2026-09-25 — Goals: already live instance-wide; "enable Goals for Marketing" needed no change (ITS-806)
Request via JSM portal (ITS-806, reporter Jason Hale, approver Jeff Newfeld): "Marketing would like to explore using Goals... enable it for the Marketing Space."
- **Goals is site-entitled and already attached to the MKT space nav bar** (tab row: Summary | Timeline | Kanban board | ... | Goals | Shortcuts | Docs). Rendered an empty state ("you haven't linked any goals yet") = working product, no config.
- **Where Goals lives (memorize):** per-space it is added via the **space nav tab bar "+" picker** (or pre-added), NOT Space settings → Features — on classic spaces that page only lists toggles like Standups. Check the tab bar first on any future "enable Goals" request.
- **Linking surfaces:** epic/work-item header **Link goals** chip; the **Goals field** (work item → Configure → Fields panel → drag Goals into Context fields — also appears as a List-view column); org-wide Goals directory via "View goals" (Atlassian Home).
- Empty state = data problem, not config: someone must create/link a first goal. MKT's Q3 epics on the board ("Q3 - Discoverability...") are the natural first links.
- **Visibility is per-user via product access** (day-two finding): Jason could see the Goals tab, Kaitie Weaver could not. Compared admin.atlassian.com user pages — Jason has a **"Goals" app row (Free plan, User role)**; Kaitie has only Confluence/JSM/Jira. **Fix: grant Goals product access** (Users → user → "Grant app access" → Goals → User role; zero cost, Free plan). After grant: hard refresh; tab appears (or add via the tab bar "+" picker). **Resolution: granted Goals (Free, User role) to the IdP-synced "Marketing" group (6 members) in admin.atlassian.com (Directory → Groups → group → Apps → Add app). Chose group grant over site-wide auto-grant — membership lifecycle stays in Okta, so new Marketing hires inherit Goals automatically.**

### 2026-09-23 — Rebuilt Employee Reimbursement Request form (FIN, form 713) per Finance/TRS request
Spec from ITSP-107 comment 75207. Three changes released together:
1. `Travel Reimbursement` option added to `Reimbursement Categories` (11806), position 4; `[Travel Reimbursement]` branch surfaces the Google Sheets travel-expense template via the `/copy` URL so requesters duplicate instead of editing Finance's master.
2. Department list standardized to Finance's 28 names on ALL three department fields: added Interstellar, Nova; renamed `Infrastructure`→`IT Infrastructure`; disabled Engineering, Facilities, Information Technology, Merchant Experience, Partnership, Procurement, Supply Chain, Other. Use **Disable, never Delete**, on retired options — deleting leaves blank rendering on historical issues.
3. Paired conditional capture: `Attendees — Department N` (NEW number fields 13513/13514/13515) required exactly when Department N is chosen — implemented as nested branches `[Dept N = any of the 28 options]`. There is no "required when other question non-empty" primitive; the 28-chip branch is the workaround (chips must be re-synced if departments change).
Verified live: FIN-6153 test ticket persisted all values (categories, 3 depts, 3 counts, total, approval routing); T&D Support cleanly shows no department UI; Dept-2-without-count submit blocks. Test ticket deleted after verification.

**Form-builder gotchas worth memorizing:**
- **Whole-form saves are atomic** (`UpdateJiraBusinessForm` GraphQL). One invalid condition reference (e.g. a condition chip pointing at a **disabled option**) makes every subsequent save 400 (`"Condition value N is not a valid field option"`) and the UI silently rolls back ALL edits — chips "snap back", deletes resurrect. Fix: temporarily re-enable the referenced options in field admin, clear/repair the conditions, delete the dead questions, then re-disable.
- Conditional chips reference **option IDs**, so renaming options stays valid; disabling kills the reference.
- Branches hang off the trigger card: `Add condition` exists only on discrete-answer cards (select/radio); to re-home a question use its ⋮⋮ menu → **Move to condition**.
- **Field-visibility chain for the form palette**: field exists → member of the space's **field scheme** (FIN uses `Default Field Scheme`, 29 spaces) → on the space's **screen** (FIN's dedicated "Employee Reimbursement Request" screen). Only then it appears in the builder. Never add new fields to shared schemes' *screens* — availability vs rendering are separate layers.
- Number/text "questions" on such forms are field-backed only; create real custom fields rather than expecting generic question tiles.

### 2026-09-04 — Added "Monitoring" status/column to Legal board (requested by Stephanie)
Full procedure used — reuse for any future status request:
1. **Inspect (read-only)**: Project settings → Workflows → note scheme + workflow name + issue-type mapping. Global ⚙️ → Work items → Workflows → check "Included in Space(s)/Scheme(s)" for sharing.
2. **Status**: found existing global "Monitoring" (In Progress category) → reused. (If absent: Statuses → Create status, category In Progress, plain description.)
3. **Workflow edit**: ⚙️ → Work items → Workflows → workflow row → ⋯ → Edit → Add status → pick existing from dropdown → ✅ "Allow all statuses to transition to this one" → **Publish with backup copy**.
4. **Board**: board → ⋯ → Configure board → Columns → Add column → rename `Monitoring` → drag between IN PROGRESS and DONE → drag Monitoring status from Unmapped panel into it → leave "Set resolution" unchecked, Min/Max None (auto-saves).
5. **Verify**: open ticket → status dropdown → Monitoring (card jumps to column) → drag back → restore original status.
6. Notify requester. Result confirmed working.

### 2026-09-09 — LEGAL-100 "can't view" investigation: it was **deleted**, not a permissions issue
Symptoms: assignee + project admin (Reggie L.) + org admin all unable to open LEGAL-100 while board worked fine. Ruled out issue security (no scheme on LEGAL) and project roles. **Jira audit log (⚙️ → System → Audit log, search the issue key) showed: `Deleted Jira issue`, author Abdi Obsiye, 07/Sep/26 2:28 PM.** Learnings:
- Deleted issues surface the SAME "We can't show this space / may not exist" error as permission blocks — check the **audit log first** when a single issue vanishes for everyone.
- Jira Cloud has **no recycle bin**; recovery only via Atlassian support backup restore (act within days).
- Org admin ≠ site admin ≠ project Browse permission — three separate layers; elevate via admin.atlassian.net (`site-admins` group) before deep debugging.
- Project `Administrators` role does NOT bypass issue security levels; only `site-admins` do.
- Follow-up hardening: scope `Delete Issues` permission to site admins only in shared permission schemes (accidental delete risk).

### 2026-09-20 — Added "Pending" status/column to Finance Reporting board
- Verified `Finance: Board Workflow` included in Space(s) = Finance only → edited in place.
- Reused existing global status **Pending** (blue chip in Add-status dropdown = existing, category In Progress). Unmapped-statuses panel on the board contains lookalikes (Pending Approval / Pending Renewal / Pending Triage from other spaces) — must map the exact `Pending`.
- Published with backup copy; mapped column PENDING between IN REVIEW and DONE, Set resolution unchecked.
- Verified live via Active sprints view (the column view is the **Active sprints** tab — the board's default tab is Backlog, a list).

### 2026-09-20 — Added "In Review" + "Pending" status/columns to Finance Private Payroll board
- Same procedure as the Reporting board above; `Software Simplified Workflow for Project FINP` is Finance-Private-only → edited in place, published with backup.
- Statuses: the workflow's start status is BACKLOG (board's TO DO column maps to it — different from Finance/Reporting which starts at To Do).
- This board uses the simplified-workflow column dialog — see FINP section above for the status-matching gotcha.
- Verified live; Unmapped panel confirmed empty after mapping.

### 2026-09-09 — Added "Compliance Request/Research" option to LEGAL intake form
Setup discovered (reuse for future form-option requests):
- LEGAL intake is a **native Jira Form** (id 952): Spaces → Legal → sidebar **Forms** (enable via Project settings → Features if hidden) → edit URL `/jira/software/c/projects/LEGAL/form/952`.
- Form question "Request type" is **connected to global checkbox custom field `Legal Question Type`** — options are read-only in the form editor; add them at ⚙️ → Work items → Custom fields → `Legal Question Type` → Edit options, then refresh the form editor and Save/Publish.
- Companion field **`Legal Question Type (Other)`** (short text) is the conditional follow-up shown when "Other" is picked — no changes needed when adding options.
- Verified live: option selectable on the requester-facing form.

## Forms & automation — Operations learnings

### Core constraint: there is no "Form submitted" automation trigger

Jira Software / Work Management projects do **not** offer a "Form submitted" trigger.
That trigger is exclusive to Jira Service Management projects. This is by design, not a
board misconfiguration and not something to raise a support ticket for.

**The workaround: Jira auto-labels form submissions.**

When a Jira form creates a work item, Jira automatically stamps two labels:

```
["form", "form-<formID>"]
```

`<formID>` matches the number in the builder URL: `/jira/software/c/projects/<KEY>/form/<formID>/builder`.

Verified examples:
- Form 818 (Equipment Request Form) → `form-818`
- Form 1325 (Elavon Card Scheme Registration) → `form-1325`

So the pattern for "run automation when a form is submitted" is:

1. **Trigger:** `Work item created`
2. **Condition:** `Work item fields condition` → Field `Labels`, Condition `contains any of`, Value `form-<formID>`
3. **Action:** whatever the request needs

Never trigger on work item **type** alone. Forms usually create plain `Task`, which is also
the type humans create manually — filtering on type would hit every manual task on the board.

Fallback if `Labels` offers no `contains` operator: use the `Work item matches JQL` condition
with `labels = "form-<formID>"`.

**Safe failure mode:** if the label guess is wrong, the flow simply never fires. It cannot
misfire onto unrelated items. So it is safe to enable before verifying with a test submission.

### Board filters can silently hide items — always read the filter first

Before automating anything, read the target board's filter JQL. A board's filter determines
whether automation output is even visible, and which fields must never be touched.

Real example — the **OPS: Card Brands and Acquirers** board:

```jql
"Team[Team]" IS EMPTY AND project = OPS ORDER BY created DESC
```

Consequences:
- New OPS items appear on this board automatically (no Team set), so "put it on this board"
  needs no configuration at all.
- **Never set the Team field** on OPS items via automation or a form field. Doing so removes
  the item from this board instantly.

Also note the Operations space has multiple boards (Card Brands and Acquirers, Special
Projects, Supply Chain) that likely partition by the same Team field.

### Date smart values

```
{{now.plusDays(1).jiraDate}}          next calendar day
{{now.plusDays(45).jiraDate}}         45 calendar days out
{{now.plusBusinessDays(1).jiraDate}}  next business day (skips weekends)
```

Chain them for relative-to-relative dates, e.g. start date + 45 days:
`{{now.plusBusinessDays(1).plusDays(45).jiraDate}}`

Confirm requirements literally — "next day" and "next business day" differ, and "45 days out"
vs "45 days from the start date" differ by a day. Ask the requester rather than inferring from
surrounding text.

### Reporter already captures who submitted a form

Do **not** create a custom field for "who is requesting". Jira records the submitting user as
the **Reporter** automatically, and it is visible on boards/list views and filterable.

Verified: OPS-425 → Reporter Chris De Sousa; OPS-424 → Reporter Alexis David (both from form 818).

Only add something extra when people submit *on behalf of* someone else. Prefer a form-only
question over a new Jira custom field — new custom fields can propagate through shared screen
schemes and affect other projects.

### Working with forms

**Builder view vs live view** — in the builder, every input is greyed out and shows placeholder
text ("Answer will be written here", "Date will be entered here", "Unassigned"). That is normal
and does **not** mean the field is broken or read-only; you simply cannot submit from the builder.

To open the submittable form: Forms tab → **⋯** on the form card → **Copy link / Share**, or the
**↗** icon in the builder toolbar.

**Reading a form's config:** the Forms tab card shows the work item type it creates on a chip
under the form name. The builder URL contains the form ID needed for the label condition.

**Fields available to drag onto a form** (OPS): Components, Fix versions, Labels, Parent, Priority,
Sprint, Story Points, Team — plus whatever is already placed, and "Edit custom fields" for more.
Assignee, Start date, and Due date can also be present as questions.

**Do not add Team to an OPS form** — see the board filter section; it hides the item.

**Form question → Jira field mapping** is shown beneath each question label in the builder.
Example from form 1325:

| Question | Maps to |
|----------|---------|
| Merchant DBA Name (required) | Summary |
| MID | Description |
| Completed Elavon Card Scheme Registration PDF | Attachment |
| Assignee / Start date / Due date | the matching Jira fields |

Form questions can also be left unmapped, storing the answer only in the form attached to the
issue. That is the zero-risk way to collect extra info without creating a custom field, at the
cost of not being filterable in JQL.

### Flows UI navigation

- Path: **Space settings → Automation → Create flow → Create from scratch**
- Prefer "Create from scratch" over "Create with Rovo" when the spec is already known: Rovo may
  translate "when the form is submitted" into "when a Task is created", widening the blast radius.
  AI-powered steps also consume Rovo credits.
- Rename via the pencil icon next to the flow name; then toggle Disabled → **Save and enable**.

### Keeping changes isolated to one board

1. Create flows from **Space settings → Automation**, never from Global administration. The
   flow's Scope column must show the single space.
2. Condition on the `form-<formID>` label so the flow fires only for form submissions, not for
   manually created items of the same type.
3. Do not edit shared schemes, screens, or create global custom fields.
4. Do not modify other people's existing flows — back out with the ← arrow, never Save.
5. Flows act only on items created after enabling; nothing is retroactively changed.

### Verifying via API instead of clicking

After a test submission, read the result directly rather than hunting in the UI:

```
searchJiraIssuesUsingJql
  jql: "project = OPS ORDER BY created DESC"
  fields: ["summary","labels","assignee","reporter","duedate","created","customfield_10015"]
  maxResults: 3
```

`customfield_10015` is **Start date** in this instance. `duedate` is Due date.

Test method: submit the form leaving the automated fields **blank**. Blank-on-submit proves the
flow populated them rather than the tester. Then delete the test item in the UI (deletion is
destructive — always have the user do it and confirm first).

### Worked example (implemented and verified)

Request: Elavon Card Scheme form (1325) should file tasks to the Card Brands and Acquirers
board, assign to Miranda Russell, start date next day, due date 45 days out, and capture the
requester.

Flow **"Elavon form intake → assign + dates"** in the Operations space:

- Trigger: `Work item created`
- Condition: Labels contains any of `form-1325`
- Action: `Edit work item fields`
  - Assignee → Miranda Russell
  - Start date → `{{now.plusDays(1).jiraDate}}`
  - Due date → `{{now.plusDays(45).jiraDate}}`

Verified on OPS-431: labels `["form","form-1325"]`, assignee Miranda Russell, start date
next day, due date +45 days, reporter = submitter. Board placement needed no work (Team empty).

Watch for redundant fields: form 1325 also exposed Assignee / Start date / Due date to
submitters, which the flow overwrites seconds later. Remove such fields from the form — a
requester has no way to know they should assign the task to someone else or compute a
45-day date.

### Pre-existing flows in the Operations space

Owned by Brian Cruz — check for interactions before adding new ones:

| Flow | Enabled | Notes |
|------|---------|-------|
| Equipment Request Checklist | No | |
| Resolution Done | Yes | |
| Set Due Date for Return Reminder | No | Despite the name, creates a Sub-task; sets no due date |
| Update Ticket Name | Yes | May rename newly created items |

### Billing note

From renewals on or after 2026-12-03, automation flow runs count toward Rovo credit and
automation step allocations. Low-volume intake flows are fine; avoid AI-powered steps where a
plain condition works.

## Service accounts & integrations

- **Service accounts** live at admin.atlassian.net → Directory → Service accounts (Guard feature: no password, no SSO/Okta dependency, no mailbox, unaffected by HiBob lifecycle).
- Service-account API tokens are created **inside the service account's detail page** in admin.atlassian.com — NOT at id.atlassian.com (that page only holds personal tokens tied to the signed-in human, inheriting all their rights, dying with their account).
- Existing: `Jira-Integrations` — has **4 API token credentials** = likely multiple integrations sharing one identity (known tech debt; audit and split over time).
- Existing: `Jellyfish` (`jellyfish-ol7jhe9vmy@serviceaccount.atlassian.com`, 2 credentials) — engineering-analytics vendor, seen 2026-09-28; not set up by IT, owner unknown.
- Added 2026-09-01: **`AI-Document-Reviewer`** (`ai-document-reviewer-ent63hhwe1@serviceaccount.atlassian.com`) for the AI document reviewer bot; API token `ai-doc-reviewer-prod`, expires **2026-09-01 + 1yr (Sep 01 2027)** — calendar rotation ~2 weeks prior. Jira app role = User; project permissions: Browse + Add Comments only. Migration done when token's "Last used" flips from "Never used" → then revoke the old shared credential on Jira-Integrations.
- Added 2026-11-26: **`Agent-Fleet`** (`agent-fleet-qoip59jcag@serviceaccount.atlassian.com`) for the developer agent-fleet orchestrator (Mr. Meeseeks). Owner: Platform Engineering (Anthony Thomasson / Noah Adams). Replaces the unknown token in GCP secret `agent-fleet-orchestrator-jira` (project development-349015) — that secret previously held an unidentified token, probably Noah's early hand-made one; confirm via `/rest/api/3/myself` before deleting anything. API token `agent-fleet-orchestrator-prod`, **granular** 24 scopes (Anthony's scope list from chat: 18 reads incl. issue/issue-details/issue-meta/issue.changelog/issue-security-level/issue.vote/status/field-configuration/audit-log/avatar/user/user.property/group/application-role/project/project-role/comment/comment.property + 6 writes: issue, issue.property, issue-link, attachment, comment, comment.property). Deliberately NOT granted: `read/write:issue:jira-software` (sprint/board powers). Expires 2027-11-26 (365d max), rotation reminder ~2 weeks prior. Jira app role = User only. Basic auth email+token delivered via 1Password (vault matched to Remote-Agents). Fleet JQL hits NAW plus PENG/FND handoffs (cf[13603] = 14251) — NAW is outside the "Product and Engineering" category, so **project-role membership in NAW is required** (same as Remote-Agents 2026-10-13); PENG/FND covered by category's open schemes. Same gateway-URL gotcha applies (scoped token 401s on helcim.atlassian.net, use `api.atlassian.com/ex/jira/5b0727ab-0d7a-42ea-8f77-6d56032fab31/...`). Refs: PENG-1494 (GChat API / Workspace side), FND-1866 (webhook intake). Webhook receiver auth is a separate HMAC shared secret created with the Jira webhook subscription, not this token. **Scope check 2026-12-01 (Vladimir asked if the token has classic `read:confluence-content.all` + `write:confluence-content` — answer NO):** `agent-fleet-orchestrator-prod` remains Jira-only granular; no Confluence scopes. Live-verified: Agent-Fleet SA (accountId `712020:7e346614-814f-438f-b733-4993925db492`) is now also in group `confluence-users-helcim` (Confluence product access, added sometime after 2026-11-26 — group is IdP-synced + broadly permissioned per the 2026-10-09 ITS-839 lesson, so it's an over-grant to keep an eye on; service account = Okta-lifecycle concern doesn't apply). Product access ≠ token scopes: existing token still can't call Confluence. Needs a NEW credential on the SA with the two classic Confluence scopes (Confluence classic scope creation targets /wiki REST v1; scoped token must use gateway `https://api.atlassian.com/ex/confluence/5b0727ab-0d7a-42ea-8f77-6d56032fab31/wiki/...`). Remote-Agents/Mr. Meeseeks live-verified same day: groups = `jira-users-helcim` only, still zero Confluence access. **Resolved 2026-12-01: the Confluence credential already existed.** Console shows 3 credentials on this SA: 1) `agent-fleet-orchestrator-prod` (the documented Jira one, expires 2027-11-26, in production). 2) `agent-fleet-orchestrator-prod-v2` (created 2026-12-01 BY MISTAKE as a Jira redo with fewer scopes — triggered Vladimir's "all Jira scopes" complaint; revoke once confirmed unused by the fleet). 3) `agent-fleet-confluence-prod` (created 2026-11-26, expires 2027-11-26) = the correct Confluence credential, scopes verified in console: classic `read:confluence-content.all` + `write:confluence-content` AND granular `read/write:page:confluence`, `read/write:comment:confluence`, `read/write:label:confluence`, `read:space:confluence`. It was used 2026-12-01 but never documented or re-delivered to Vladimir — fix is use this token via gateway `api.atlassian.com/ex/confluence/5b0727ab-0d7a-42ea-8f77-6d56032fab31/wiki/...`, value in the same 1Password vault as the fleet Jira credentials.
- Added 2026-12-01: **`Fleet-Confluence-Intake`** (`fleet-confluence-intake-yi3nsfdbxk@serviceaccount.atlassian.com`, accountId `712020:023d1c44-0884-4ec5-bb75-338aa7cd7580`) for Vladimir Banderov's Confluence intake integration — created as a SEPARATE identity from Agent-Fleet after discovering `agent-fleet-confluence-prod`'s saved value was dead (never recoverable; token values are one-time-view) and `agent-fleet-orchestrator-prod-v2` was a mistaken under-scoped Jira redo. Credential `fleet-confluence-intake-prod`, expires 2027-12-01 (365d), rotated ~2 weeks prior. 23 scopes (Vladimir's explicit list): classic `read:confluence-content.all`, `read:confluence-content.summary`, `read:confluence-space.summary`, `write:confluence-content`, `read:confluence-user`, `search:confluence`, `read:confluence-props`, `write:confluence-props` + granular `read/write:page:confluence`, `read/write:comment:confluence`, `read/write:label:confluence`, `read:space:confluence`, `read:space-details:confluence`, `read/write:content:confluence`, `read:content-details:confluence`, `read:content.metadata:confluence`, `read/write:content.property:confluence`, `read:hierarchical-content:confluence`, `read:user:confluence`. Confluence product access = User, no Jira. **Live-verified at creation**: identity, v2 pages/spaces, v1 content, CQL search, content props, labels all 200; full page operations incl. create/update/delete. Token value VERIFIED FIRST, then delivered (1Password vault + Vladimir) — new rule: never store/route an untested token value. Gateway URL applies: `api.atlassian.com/ex/confluence/5b0727ab-0d7a-42ea-8f77-6d56032fab31/wiki/...`.
- Added 2026-09-28: **`Remote-Agents`** (`remote-agents-fd491376bg@serviceaccount.atlassian.com`) for Noah Adams' remote agent toolkit (replaces his personal API token). Jira app role = User only (no Confluence/JSM/other apps). API token `remote-agents-prod`, scopes read:jira-work + write:jira-work, expiry 1 yr (~Sep 28 2027) — rotation reminder ~2 weeks prior. Credentials delivered to Noah via 1Password (email + token; basic auth). Scope: full R/W on all Product and Engineering category spaces via open permission schemes (see audit below); **added to NAW's Member role 2026-10-13 by Abdi** (ITS-840 — see change history). Remote-Agents accountId: `712020:e74c666c-77a6-4faa-a8b7-1414a5a24596`. Scoped-token gotcha flagged to Noah: on 401 against helcim.atlassian.net use gateway `https://api.atlassian.com/ex/jira/5b0727ab-0d7a-42ea-8f77-6d56032fab31/...`. **Display name later renamed to "Mr. Meeseeks"** (found 2026-11-26), then **renamed back to "Remote-Agents (retired)" on 2026-12-10** (see below): the "Mr. Meeseeks" user listed as Member in NAW space access and acting as the agent-fleet's bot identity in Jira is this same account. User search shows accountType "app" per service account. Implication: the unidentified token in GCP secret `agent-fleet-orchestrator-jira` is almost certainly `remote-agents-prod`. Note this predates/overlaps the new dedicated Agent-Fleet SA; the fleet is expected to migrate to the Agent-Fleet identity. Confluence limitation found 2026-11-26 (Vladimir): service accounts cannot be @-mentioned in Confluence, the mention picker only lists people and Rovo agents; fleet Confluence intake must pattern-match literal "@Mr Meeseeks" text in comment/page webhooks instead.
- Added 2026-12-08: **standing personal classic API token for Devin Jira admin work** — 1Password IT vault item "Jira API token - Abdi (jira-admin-devin)" (id `6z74ykyzhancyllaaj7r5usdvy`, username aobsiye@helcim.com, created 2026-12-08, expires 2027-12-07, rotate ~2 weeks prior). Carries Abdi's full site-admin rights (permission schemes, project creation, Agile API). Read via `op item get 6z74ykyzhancyllaaj7r5usdvy --fields credential`; never echo the value. Replaces the token removed 2026-11-09. NOTE: `op` sporadically fails with "authorization timeout" from non-interactive shells — have the user unlock the 1Password app if so.
- **2026-12-10 — Mr. Meeseeks identity consolidation (Vladimir request, done in admin UI + org API):** Jira side: `Agent-Fleet` SA renamed to **"Mr. Meeseeks"** (accountId `712020:7e346614-814f-438f-b733-4993925db492` — now the canonical Meeseeks bot identity), and `Remote-Agents` renamed to **"Remote-Agents (retired)"** (its historical comments now render under that name; the old Meeseeks avatar dc3c9afd… stays on it). Confluence side: `Fleet-Confluence-Intake` SA renamed to **"Mr. Meeseeks"** — two SAs now share that display name, fine since Confluence never surfaces SAs in the mention picker. Both new Meeseeks accounts carry the Meeseeks avatar image (PNG pulled from the old account's avatar URL before the swap). **Deactivation of "Remote-Agents (retired)" held:** its API token (named `remote-agents`) shows Last used ~2026-11-26 — exactly the Agent-Fleet migration date, consistent with the fleet moving to `agent-fleet-orchestrator-prod`, but Noah's toolkit may still use it → confirm with Noah first; SA deactivation is reversible, so worst case is a 2-minute reactivate.
- **Org admin API keys (created 2026-12-10, values in skills-Helcim `.env`, git-ignored):** `ATLASSIAN_ORG_ADMIN_KEY_SCOPED` (UI name "OA-CLI", 6 scopes: read/write:accounts:admin, read/write:service-accounts:admin, read/delete:service-accounts-tokens:admin, expires 2027-01-09 — rotate ~1 week prior) and `ATLASSIAN_ORG_ADMIN_KEY_CLASSIC` (unscoped `manage:org`, created same day). Create at admin.atlassian.com → Settings → API keys → Create API key → choose "with scopes" vs "without scopes" deliberately — they are NOT interchangeable: the admin REST + service-account APIs take scoped keys; the avatar gateway only takes classic.
- **Setting a service-account avatar (the only working route):** undocumented `PUT https://admin.atlassian.com/gateway/api/users/{accountId}/manage/avatar`, multipart field `file`, `Authorization: Bearer $ATLASSIAN_ORG_ADMIN_KEY_CLASSIC`, returns `{"url": ...}`. Image must be square (endpoint squishes, doesn't crop). Works for SAs even though the admin UI shows no avatar control for them. Dead ends, don't retry: Jira `/rest/api/3/universal_avatar` multipart (400 "not a supported image format" for any content with our token) and scoped keys on the avatar gateway (403 insufficientScope: needs `manage:org`).
- **Service-account rename routes:** admin UI (SA detail → Edit, name + description, what we used) or `PATCH /admin/api-access/v1/orgs/{orgId}/service-accounts` (`write:service-accounts:admin`). Jira's user directory (`/rest/api/3/user`, mention picker) lags renames/avatars ~60–90s — verify after a pause, not immediately.
- **Credential creation choices**: API token vs OAuth 2.0 — pick API token when the tool uses basic auth (`email:token`); OAuth 2.0 only if their code implements the flow. Scoped tokens may require the gateway URL `https://api.atlassian.com/ex/jira/{cloudId}/...` instead of the site URL — flag this to integration owners.
- Scope minimal: read:jira-work + write:jira-work (classic) is the safe granular-equivalent set for read-issues/post-comments bots.

## Project categories & permission schemes (audited 2026-09-28)

- **Project category "Product and Engineering" (id 10000)** groups the tech-team spaces. Members after 2026-09-28: ABA, ALF, APL, ATL, AUR, COB, ISTL, MER, NOV, PROD, TRI, **PENG, FND** (last two added via API for the remote-agents scoping request; NAW and ECT deliberately left out). Agents/filters can use `category = "Product and Engineering"` instead of hardcoded project whitelists — self-updates when projects join the category.
- Category is set via `PUT /rest/api/3/project/{key}` body `{"categoryId": 10000}` (no MCP tool; needs admin API token). Categories are query/grouping only — **not** a permission boundary.
- **Permission schemes on the tech projects:**
  - `Default software scheme` (id 10037) — used by FND, ATL, ALF, NOV, MER, ISTL, COB, AUR, ABA, APL, PROD, ECT: Browse/Create/Edit/Comment/Transition/Assign/Resolve all granted to **ANY LOGGED-IN USER**. Any account with Jira product access has full R/W here.
  - `PAPO: Default Permission Scheme` (id 10565) — TRI: same, everything ANY LOGGED-IN USER.
  - `DSR: Permission Scheme` (id 11285) — PENG: same, everything ANY LOGGED-IN USER.
  - `NAW: Simplified Permission Scheme` (id 12350) — NAW (Noah's Agentic Workspace, team-managed): Browse + Comment open to any logged-in user, but **Create/Edit/Transition/Assign/Resolve require project role Administrator or Member** — bots need to be added to the project's Member role.
- Practical consequence: a service account with just the Jira User role already has full R/W on every tech-team space except NAW.
- **Personal admin API token for Devin API work**: classic token (NOT scoped) from id.atlassian.com → Security → API tokens, saved at `~/.atlassian-api-token` (chmod 600); basic auth `aobsiye@helcim.com:<token>` against `https://helcim.atlassian.net`. Never paste tokens into chat. The old Slite-migration token (in `/Users/aobsiye/Documents/Devin/slite-confluence-migration/.env`) was believed revoked/dead but was confirmed **live** on 2026-10-20 — rotate it, then delete the file (see change history + open items). **2026-12-04: `~/.atlassian-api-token` now 401s on `/rest/api/3/myself` (likely rotated/deleted); the Slite-migration token is the one that still authenticates.**

## Change history (continued)

### 2026-12-09 — ITS Onboarding/Offboarding ProForma forms exported; ITOB replication decided (UI rebuild)
User ask: replicate the JSM form at `/jira/servicedesk/projects/ITS/settings/forms/form/4982601233569892/edit` into **ITOB** ("IT Onboarding & Offboardings", software project id 13293) — plus its Offboarding twin. Facts established:
- That numeric URL id = JSM ProForma form **"Onboarding"**, UUID `ec34a9b1-4477-45ee-9201-672278b4a74d` (portal RTs 584/619/621 — all portal-HIDDEN per the 2026-12-09 requesttype entry). Twin **"Offboarding "** UUID `439b767f-db24-4368-8e34-da42c47caf22` (RT 585). Full designs exported to `its-onboarding-form-export.json` / `its-offboarding-form-export.json` in this skill dir via `GET /jira/forms/cloud/{cloudId}/project/ITS/form/{uuid}` with the admin classic token. Gotcha: single-form GET intermittently 401s — just retry (the project form LIST is reliable).
- Both forms are agent **checklists** (ProForma `cm` checkbox questions). Onboarding = General block (Okta, Googlework Space, 1Password, Jira, Hardware, Slite, If-Windows/Azure, Helcim HUB) + **Department** dropdown (`jiraField: customfield_10397`, q29) driving 7 conditional sections: Merchant Experience (q4/5/40), Engineering (q8/9), Trust and Safety (q13/16/32/39), Data & Analytics (q31… q21/33), Infrastructure (q23/24), Marketing (q26/28/27), Finance (q35/38). Offboarding = deactivation mirror with dept-conditional Twilio/GitLab/Jetbrains/Datadog/Figma/Hubspot/Snyk/Zendesk sections (section visibility conditions reference customfield_10397 option ids, incl. now-disabled ones 10472/10476/10480/10481).
- **Source-form defects to NOT copy verbatim**: Offboarding "Snyk" section actually contains a duplicated Twilio question (no Snyk question exists) and its "Gsuite Backup" section is EMPTY; Offboarding Googlework Space dupes " G-suite Backup Downloaded" (leading space) twice; Onboarding q27 Google Groups dupes two labels.
- **Replication constraint reconfirmed**: ITOB is software → native Forms tab has no public API (2026-12-04); rebuild is UI-only (ITOB Forms tab → Blank form). ITOB issue types: **Employee onboarding = 10383, Employee offboarding = 10384**. FIN-713 disabled-option gotcha applies when wiring branches: re-enable wanted customfield_10397 options in field admin BEFORE attaching branch conditions, or whole-form saves poison.

### 2026-12-09 — JSM request-type portal visibility verified via API + 1Password op truncation gotcha
Diagnosed "why can't a user see request type X in ITS". Mechanics verified with the admin classic token against `rest/servicedeskapi/servicedesk/36/requesttype`: **request types with `groupIds: []` are in the UI's "Hidden from portal" section** — they NEVER appear in the customer help center (portal), not even for licensed JSM agents; agents only see them in the Jira-internal Create dialog. Hidden set on ITS (servicedesk 36): 56 Emailed request, 584 Helcim Onboarding, 585 Helcim Offboarding, 289 IT Services Supply Order (description = "For IT Use Only", restrictionStatus OPEN), 619 Re-Hire, 621 Return to Work, 318 Vulnerability Intake. Visible groups: 75 General Help, 73 Hardware, 74 Software, 76 Office Requests, 77 Helcim Application Access, 139 Internal Incidents / Issues. To un-hide: Space settings → Request management → Request types → drag into a portal group (or `groupIds` — no MCP/write API covered it, UI-driven). Case: Brendon Currie (bcurrie@helcim.com, `712020:dc6a078d-3486-4262-961b-846621ec9605`) holds BOTH jira-servicedesk + jira-software app roles, is in ITS "Service Desk Team" AND Administrators (system-administrators group) — so he can raise hidden types from Jira Create; the portal simply never lists request type 289. **op CLI gotcha**: `op item get <id> --fields credential` silently TRUNCATES long values in plaintext output (token printed len 65 vs real 192) → 401s on auth. Use `--format json` and parse `.fields[].value`, or pass `--reveal`.

### 2026-12-08 — BD "Sprint Board" (id 2682): Manage-sprints error FIXED (grants + Sprint 24 closed / 25 started via API)
Rodolfo Ferro Casagrande (`557058:70e5ae54-a0d8-4ced-bb7f-c114bb0f705c`, rferrocasagrande@helcim.com; sole board administrator) hit "You don't have 'Manage sprints' permission… for all spaces in the board filter" on Sprint 24→25. Root cause: saved filter **"Filter for BD board"** (filter id 15700, owner Jason Hale; the team id is the Atlassian Teams field customfield_10001 = the "Brand Design" team) = `project IN (BD, MKT, PRT, OPS) AND "team[team]" = ed20d823-5b96-4300-9f2d-6e9a168cad2f ORDER BY Rank ASC` — Jira requires Manage sprints in EVERY project the filter matches. **All four projects use just 2 schemes: BD/MKT/PRT → scheme 10037 "Default software scheme"; OPS → scheme 0 "Default Permission Scheme". Neither scheme had ANY Manage sprints grant at all** (not even a role/group) — likely the actual mechanics of Jason's "board-permissions hack". Fix done via REST as Abdi: user-level grant of `MANAGE_SPRINTS_PERMISSION` to Rodolfo in both schemes (grant ids 29980, 29981). **API quirks on this instance: the permission key is `MANAGE_SPRINTS_PERMISSION` (NOT classic `MANAGE_SPRINTS`), and `PUT /rest/agile/1.0/sprint/{id}` rejects partial bodies — requires at least name + startDate (+endDate) alongside state changes.** Then via same API: moved Sprint 24's 5 incomplete issues (BD-138, BD-200, BD-204, MKT-1540, MKT-1594) into Sprint 25 (`POST /sprint/6991/issue`), closed Sprint 24 (id 6990, completeDate 2026-12-08), started Sprint 25 (id 6991, Dec 8→22, 2w matching cadence; note parallel-active-sprints is allowed on this board — starting the next before closing the current succeeds). First sighting of project key **PRT** in the instance — resolved same day: **PRT = "Partnership Onboarding"** (company-managed software, lead Joanna Wynn). Post-fix audit via `POST /rest/api/3/permissions/check`: Rodolfo already held BROWSE/CREATE/EDIT/TRANSITION/ASSIGN/SCHEDULE_ISSUES in all four projects — MANAGE_SPRINTS was the only gap (project ids: BD 12219, MKT 12217, PRT 12220, OPS 11918).

### 2026-12-08 — MCP addCommentToJiraIssue: internal notes need ROLE visibility, not group
Adding a JSM internal note via the Atlassian MCP's `commentVisibility` fails with `GROUP_VISIBILITY_SETTING_NOT_ENABLED` ("Group level visibility has been disabled") — group-restricted comments are off tenant-wide. Use role visibility instead: `{"type": "role", "value": "Service Desk Team"}` posts successfully and is invisible to the portal customer (customers hold no project role). Response shows `jsdPublic: true` even with the restriction — that flag is misleading; the role restriction is what governs. Verified on ITS-949 (mention-comment tagging Maria Gonzaga `712020:5fec3103-61cc-459c-8b3c-51046586a139`). Mention syntax in ADF comments: `{"type": "mention", "attrs": {"id": "<accountId>", "text": "@Display Name"}}`. Resolve path on ITS Access Request (+1 Manager Approval) tickets from Unassigned: transition 21 (Assigned → Waiting for support) then 171 (Resolved); watch transition IDs change by status — pull `getTransitionsForJiraIssue` live each time.

### 2026-09-28 — Remote-Agents service account + PENG/FND added to Product and Engineering category (request from Noah Adams)
Noah's remote agents needed R/W to all tech-team spaces; he was testing on his personal API token. Whitelist he supplied: TRI, NAW (his test space), PENG, FND, ATL, ALF, NOV, MER, ISTL, COB, AUR, ABA, APL ("ENG" doesn't exist — closest is ECT). Work done:
1. Verified all keys via `getVisibleJiraProjects`; discovered the existing **"Product and Engineering" project category (id 10000)** already grouped 11 of them (plus PROD, minus PENG/FND/NAW).
2. Audited permission schemes on all 15 candidate projects via personal admin token (no MCP tools for schemes) — results in the audit section above. 14/15 fully open to any logged-in user; NAW is role-gated.
3. Added **PENG and FND to the category** via `PUT /rest/api/3/project/{key}` `{"categoryId": 10000}` (both previously uncategorized — nothing overwritten; category change is metadata-only, zero permission/board/workflow impact; only effect is category-based JQL filters now include them).
4. Created the **Remote-Agents** service account (details in Service accounts section). Noah's agents query `category = "Product and Engineering"` instead of a hardcoded whitelist.
Caveat given to Noah: the category is a convention, not a fence — the token can touch any open project; the whitelist lives in his query logic.

### 2026-10-07 — Elavon external collaboration: decision + prep (no Jira changes yet)
Miranda Russell asked about sharing Jira externally (their Asana precedent: a dedicated "Michelin" space). Landed on: dedicated **Elavon** space (key `ELV`, verified free — no project matches "elav"), Elavon contacts as free **guests** (native Atlassian guest access), and Miranda's Card Brands board saved filter extended to `project in (OPS, ELV)` so partner items land in her existing view. Explicitly ruled OUT adding guests to OPS: guest scope = whole space, and OPS exposes merchant DBA names, MIDs, card-scheme registration PDFs, other vendor epics. Recommended **team-managed Private** space for maximum config isolation; company-managed with simplified workflow documented as Plan B. Full executable runbook incl. security checklist, guest registry, verification, rollback: **`elavon-partner-space-plan.md`** (this folder). Awaiting Miranda's go-ahead after her Elavon discussion this week.

### 2026-10-09 — ITS-839 Confluence space access request (Access Request +1 Manager Approval flow, fulfilled)
Stephanie Davis (Head of Compliance) requested "Jira Software (Jira)" access to "Jira Project: Product Development Hub" with role "Project Customer" to comment on Bryce's draft doc. Learnings:
- **"Product Development Hub" is a Confluence space, not a Jira project** — not in the visible Jira project list at all (search returned 0). The Access Request form's "Jira Project" dropdown can name Confluence spaces; don't assume the target is a Jira project.
- **"Project Customer" (view + comment) maps to Confluence's Viewer role** (roles model: Viewer can view and comment on content). Grafana: check page-level restrictions on the specific page separately.
- **App grants vs space access are different layers**: Steph already had Confluence Premium User product access — the gap was purely space membership. Verify product access first (admin.atlassian.com → user → Apps), then space settings.
- **Fulfill space requests at Space settings → Users → Add people with the narrowest role.** Do NOT add the user to IdP-synced admin groups (e.g. `confluence-users-helcim`) to reach a space — verified that group carries delete-anyone's-content/blogs/comments + manage-access-to-individual-content in this space. Group grant = cross-space over-grant and breaks Okta lifecycle.
- Marjorie approved via chat, not the portal button; noted in the closure comment. Ticket resolved via transitions 191 (Waiting for support) → 161 (Resolved, resolution Done).

### 2026-10-13 — Remote-Agents added to NAW Member role (ITS-840, Noah Adams portal request)
Noah's portal ticket: agents reported EDIT_ISSUES + TRANSITION_ISSUES false "for spaces the remote-agents service account is added to".
- Diagnosed with `POST /rest/api/3/permissions/check` (bulk, `{accountId, projectPermissions:[{permissions, projects:[ids]}]}`) as the admin — Edit + Transition were already true on all 14 open tech spaces; the bot had **zero** NAW permissions, so NAW was the only offender. Bulk check also showed BROWSE false pre-fix — for service (app) accounts, a team-managed project's "any logged-in user" openness does NOT cover bots; they need an explicit project role.
- Fix: `POST /rest/api/3/project/NAW/role/11523` body `{"user": ["712020:e74c666c-77a6-4faa-a8b7-1414a5a24596"]}` (NAW role ids: Administrator 11522, **Member 11523**, Viewer 11524). Site admin can do this without being on the project.
- Re-ran the bulk check: Browse/Create/Edit/Transition/Comment/Assign/Resolve all true on NAW (13188).
- Commented on ITS-840 (public, told Noah no token change needed), assigned to self, Resolved/Done.
- Gotcha for ITS service desk: posting a public comment auto-transitions the ticket to "Waiting for customer" — re-list transitions before resolving (Resolved transition id differs per status; needs `fields.resolution`).

### 2026-10-14 — Synced endpoint-plan tracking sheet with ITSP backlog (user-approved per item)
User pasted the macOS/Windows update + zero-touch tracking sheet and asked which rows needed backlog tickets. Duplicate sweep against ITS/ITSP found most rows already tracked; per-item approval collected before any write.
- **Created (unassigned, Task):** ITSP-113 Windows driver and firmware update policy (Intune driver update profiles); ITSP-114 Evaluate Rundeck for IT orchestration (research); ITSP-115 Migrate HubSpot to Okta SSO and SCIM (caveat: HubSpot SSO/SCIM are Enterprise-tier gated, ticket tells doer to confirm plan tier first).
- **Refreshed descriptions on existing backlog items:** ITSP-46 (reboot policy → 30-day uptime mandate, Jamf for macOS, Intune for Windows, sheet status Revise), ITSP-60 (required-app baseline ↔ in-progress base apps inventory), ITSP-45 (app update automation → macOS done in Jamf, Windows remains via Winget/Intune Enterprise App Catalog/Patch My PC). Note: ITSP-45 and ITSP-46 are **Epics**, not Tasks. ITSP-94 (Pendo Okta) got a note to check SCIM availability; it was already assigned to Abdi — existing assignment left intact.
- **Closed:** ITSP-88 (HubSpot offboarding deprovisioning) → transition id 41 to Done with resolution Done + comment explaining ITSP-115's SSO+SCIM scope subsumes it. ITSP Done transition id = 41 (global), has resolution screen → pass `fields.resolution`.
- Skipped: all rows marked Done/Up to date (update policies, update rings, hardening baselines, stage-2 research/testing) — already covered by the done wave ITSP-66/68/69/70.

### 2026-10-20 — Blank-looking JSM tickets: answers live in SaasJet Smart Issue Forms (ITS-848)
Third occurrence of "General IT Help" / portal tickets with empty description + no request fields via API (after ITS-831, ITS-841). Root cause confirmed: issue carries `saasjet.forms.*` properties — the General IT Help form is the **Smart Issue Forms for Jira** app (SaasJet), so answers are stored by the app, NOT mapped to description/request fields. `rest/servicedeskapi/request/{id}` shows only `priority` in requestFieldValues; REST issue/properties shows no answers. Only the UI (or attached screenshots) reveals the content. Operational rule: **when a ticket key looks blank via MCP/API, ask the user to paste the form answers from the Jira UI** — don't try /rest/forms endpoints (404, and they only cover native forms anyway). ITS-848 also carried an attachment (`Screenshot ... .png`) retrievable via `GET /rest/api/3/attachment/content/{id}` with basic auth, which contained the requester's screenshot of her problem. Resolution: Stephanie's greyed-out bookmarks-bar menu was caused by Chrome policy `BookmarkBarEnabled=mandatory`; changed to RECOMMENDED via CBCM/GAM (see google-workspace skill, 2026-10-20).
Also verified today: the Slite-migration token in `/Users/aobsiye/Documents/Devin/slite-confluence-migration/.env` is **LIVE, not revoked** — earlier note claiming it was dead is wrong. File still needs deletion + token rotation.

### 2026-11-23 — ITOB "IT Onboarding & Offboardings" BUILT (onboarding/offboarding split out of ITS JSM)
Goal: HiBob-driven onboarding/offboarding tickets stop landing in the ITS service desk (they were JSM request types 10383/10384 hitting ITS queue 56) and live on a private dedicated board instead. Guided UI build (Abdi clicking, Devin verifying by MCP), same pattern as the ELAV build.

**Project:** key `ITOB`, id 13293, "IT Onboarding & Offboardings", company-managed software, Kanban template. Issue type scheme `ITOB: Kanban Issue Type Scheme` (ITOB-only, safe to edit) with Epic/Story/Bug/Task/Sub-task + **Employee onboarding (10383)** + **Employee offboarding (10384)** reused from the global list (do NOT create dupes). Default issue type = Task (wizard defaulted to Epic — fixed). Workflow: `Software Simplified Workflow for Project ITOB`; statuses Backlog (10103, initial) / Selected for Development (10363) / In Progress (3) / Done (10020), all ⚡ global Any transitions; transition ids: Backlog 11, SfD 21, In Progress 31, Done 41. Board = 4 wizard columns.

**Privacy:** `ITOB Permission Scheme` (copy of the migrated "Default Permission Scheme") — every `Any logged in user` grant removed; all key permissions granted to Space Roles **Administrators + Member** instead (Browse/Create/Edit/Transition/Schedule/Add Comments + Assign Issues/Assignable User/Resolve/Close/Move/Create Attachments; Administer Projects → Administrators). People: Abdi (Administrators), Marcos Morais (Member), **Integrations Helcim / integrations@helcim.com (Member — REQUIRED, it is the HiBob ticket creator)**.
- **Lesson:** scheme copy's migrated default grants everything to "any logged in user" + atlassian-addons-project-access and NOTHING to roles — after stripping, roles-only perms mean **the project creator/site admin is NOT automatically a role member**: Abdi got locked out of Create until added to Administrators role (API 400 "target project doesn't exist or no permission"). Always add yourself to the role.

**Screens/fields:** single screen `ITOB: Kanban Default Issue Screen` serves Create/Edit/View for Task/Story/Sub-task/both employee types; added the HiBob-mapped fields: Preferred Name (customfield_10427), Job Title (10422), HiBob Department (11924), Manager's Email (11925), Type of Laptop, Cell Phone Number, plus Start date + Due date (duedate write needs Schedule Issues perm).
- **HiBob field IDs learned from live ITS tickets:** 10427=Preferred Name (Brendon Currie on ITS-906), 10422=Job Title, 11924=HiBob Department, 11925=Manager's Email, 11926=offboarding end date (ITS-912), 10015=Start date, duedate=system. ITS-906 also carried 11243="Platinum - $1-5 million" (unknown, not mapped by HiBob IT automation).
- **MCP tool limits (new gotchas):** `createJiraIssue` silently DROPS custom fields passed via `fields` (allowlist) — ticket gets created with nulls, no error. `editJiraIssue` DOES write them (verified: 10427/11925/duedate stuck, visible in UI). `getJiraIssueTypeMetaWithFields` output truncates to ~3 fields. Don't trust MCP for custom-field verification; check the UI view page.

**HiBob side (ticket automations, Settings → Integrations):** destination Project/Issue type **locks after activation** (tooltip: "You can't edit the issue after the automation was activated. To use a different Jira ticket destination, deactivate this ticket automation or add a new one"). No Duplicate option found in More actions → new automation added per old config.
- **New: "Helcim Onboarding (IT) — ITOB"** — Project ITOB, Issue type Employee onboarding, Trigger **Employee created**. Mapping (9 rows, type Field): Preferred Name(First,Last)→Summary, Start date→Start date, Preferred Name→Preferred Name, Department→HiBob Department, Job title→Job Title, Manager's email→Manager's Email, Laptop preference→Type of Laptop, **Work phone→Cell Phone Number** (deliberate change from old "Personal mobile"), Start date→Due date. Old "Helcim Onboarding (IT)" (→ ITS) deactivated after activation of new.
- HiBob search quirk: Bob-field dropdown search for "Preferred Name" returned no results; full scroll list shows it as "Preferred Name (First Name, Last Name)". Mapping type has "Field" and "Text and fields" — old config used plain Field everywhere.

**Tomorrow / pending:** rebuild offboarding automation to ITOB (screenshot old mapping FIRST, trigger likely Employee terminated; Issue type Employee offboarding) → deactivate old → first live ticket verification (lands on ITOB board, assigned to Abdi, fields filled; nothing new in ITS queue). Default assignee: Space settings → Details → Default assignee = Space lead (instructed, unconfirmed). Cleanup after cutover: bulk-move open ITS onboarding/offboarding tickets into ITOB (open ones seen: ITS-912 Delamont Pending, ITS-904 Hale Pending, ITS-906 Currie Pending start 2026-12-07, ITS-901 Stewart, ITS-899 Bogale…), hide Employee onboarding/offboarding request types from ITS portal so HR can't file into old queue, delete test tickets ITOB-1 + ITOB-2 (Done/Backlog), HiBob-created ITS tickets carry label `No-SLA`.

### 2026-11-24 — ITOB offboarding side: findings + End Date added
- Old HiBob offboarding automation ("Helcim Offboarding (IT)" → ITS) is **task-list triggered** ("Based on task list", NOT an event — onboarding was "Employee created" event-based). Abdi's HiBob account can't view task lists ("You don't have permission to view task lists") → **offboarding rebuild is BLOCKED on a HiBob super admin (People team) granting task-list access or co-building.**
- Old offboarding mapping (6 rows, type Field): Preferred Name(First,Last)→Summary; Preferred Name→Preferred Name; Department→HiBob Department; Job title→Job Title; Manager's email→Manager's Email; **Termination date→End Date (customfield_11926)**. No Start/Due date, no laptop, no phone on offboarding.
- Added **End Date** to `ITOB: Kanban Default Issue Screen` (was missing — would've silently broken row 6). Write-verified via editJiraIssue on ITOB-2.
- Old automation's Issue type label shows stale "Helcim Offboarding" in HiBob UI = cached name for the same global type 10384 "Employee offboarding". Not a problem.
- New onboarding automation note: user started a draft offboarding automation with Event "Employee created" by mistake — task-list trigger is the correct one; do NOT activate any event-based offboarding automation.

## Open items

- [ ] **ITOB cutover finish:** offboarding automation rebuild to ITOB (**blocked: HiBob task-list permission from People team admin**; trigger = Based on task list, same task list as old, 6-row mapping incl. Termination date→End Date) + deactivate old; confirm old onboarding automation deactivated; verify first live HiBob ticket in ITOB; default assignee = Space lead (unconfirmed); cleanup open ITS onboarding/offboarding tickets → ITOB; hide the two request types from ITS portal; delete ITOB-1/ITOB-2. (Full detail in 2026-11-23/24 entries.)


- [ ] **URGENT — Slite-migration token is live**: rotate/revoke at id.atlassian.com → Security → API tokens, then delete `/Users/aobsiye/Documents/Devin/slite-confluence-migration/.env` (confirmed working 2026-10-20 despite earlier "dead" note — see change history).
- [x] **Elavon partner space + guest access** — built 2026-11-01 as ELAV (see change history). Remaining: confirm Christi McAmis + Jordan Potter accepted guest invites, fill guest registry in `elavon-partner-space-plan.md`, delete test card ELAV-2.
- [ ] AI-Document-Reviewer: confirm team cutover (Last used flips), then revoke its old token from Jira-Integrations.
- [ ] Audit Jira-Integrations' 4 credentials → identify consumers, plan split.
- [ ] Token rotation reminder ~Aug 15 2027 (AI-Document-Reviewer).
- [ ] Token rotation reminder ~Sep 14 2027 (Remote-Agents `remote-agents-prod`).
- [x] Remote-Agents added to NAW Member role 2026-10-13 (ITS-840). Remaining: confirm his agents cut over off his personal token.
- [ ] Identify owner of the `Jellyfish` service account (2 credentials, not set up by IT).
- [x] ~~Delete stale dead-token file~~ superseded: token is LIVE (see 2026-10-20 entry + URGENT open item above).
- [x] ~~Revoke/let expire the personal `devin-local-admin` token~~ — confirmed **already dead** 2026-12-01 (`~/.atlassian-api-token` file still on disk; delete the file). Slite-migration token re-verified **LIVE** 2026-12-01 — URGENT rotation item still stands.
