---
name: google-workspace
description: Helcim Google Workspace administration via GAM7, especially Shared Drive inventory, access audits, nested group membership, limited-access folders, and safe Drive permission cleanup. Use before changing Google Drive sharing or diagnosing Workspace access.
---

# Google Workspace — Helcim

Use this skill for Google Workspace admin and Drive permission tasks. Read `runbooks/google-workspace/Google Workspace Hacks.md` for the local GAM setup and related procedures. Treat Shared Drive and payroll data as sensitive: inspect metadata and ACLs only unless the user explicitly asks for content review.

## GAM7 environment

- GAM7 is installed at `~/bin/gam7/gam`; the configuration and credentials are in `~/.gam/`. Never copy or commit that directory, OAuth files, service-account keys, tokens, or credential JSON.
- GAM uses GCP project `it-services-474319` (IT Services), client OAuth as `aobsiye@helcim.com`, and a service account with Workspace domain-wide delegation. Health check: `gam user aobsiye@helcim.com check serviceaccount`.
- The delegated setup has broad scopes, including write-capable scopes. Use read-only commands for investigation; treat write commands as production changes and verify before/after.
- Current Workspace customer ID and inventory counts are time-sensitive; retrieve them live with `gam info domain` and `gam print shareddrives` rather than relying on old counts.

## Safe Shared Drive permission cleanup

### 1. Confirm the request and exact scope

Before changing anything, identify the exact Shared Drive or folder, the principals to remove, the intended keepers, and whether the request is folder-only or drive-wide. A Shared Drive membership change affects the whole drive. Do not remove a person or group from the entire drive to solve a folder-specific request.

Payroll and employee-compensation data require extra care. Confirm the requester/owner's intent and expected keepers before editing access. Never assume the request means the requester cannot see the folder; read the actual form text and attachment if available.

### 2. Inventory and trace access paths

GAM7's current command names use `shareddrives`, not the older `teamdrives` aliases:

```bash
gam print shareddrives matchname "^Accounting$"
gam print shareddriveacls matchname "^Accounting$"
gam user <member@helcim.com> info teamdrive <sharedDriveId>
gam user <member@helcim.com> show drivefileacls <folderId>
gam user <member@helcim.com> print drivefileacls <folderId>
gam user <member@helcim.com> print fileparenttree <fileId>
gam print group-members group <group@helcim.com>
```

- `organizer` = Manager; `fileOrganizer` = Content manager. Confirm the actual role names in the API output, not just the UI label.
- For every target's access, distinguish direct file/folder grants from inherited Shared Drive membership. `permissionDetails.inherited` and `inheritedFrom` identify inheritance when returned.
- Expand group membership recursively. A group can contain nested groups, so check each nested group until all user paths are known. There is no per-user deny rule that overrides access inherited through a group.
- Use `gam user <known member> print filelist select <folderId> depth 1 fields id,name,mimetype,modifiedtime` to enumerate a folder tree as a member. Use `print fileparenttree <fileId>` to establish the full path of a found item.
- Avoid treating a zero-result Drive search as proof that a file/folder is absent. Search queries can miss nested or otherwise non-returned items. For an absence check, enumerate the relevant drive tree with an authorized member, filter the local metadata listing, and verify the scope/coverage. Large drive inventories can take time and contain sensitive filenames; keep temporary reports local and remove them when done. Never put payroll listings into Git.

### 3. Choose a folder-only isolation pattern when needed

If the intent is to remove one person from one folder while preserving the rest of the drive:

1. Save a baseline of the folder ACL and drive membership locally (do not commit sensitive reports).
2. Confirm who must retain access, including service accounts/integrations and every user inherited via groups.
3. Use Google Drive limited access on that folder, which GAM exposes as:
   ```bash
   gam user <driveManager@helcim.com> update drivefile <folderId> inheritedpermissionsdisabled true
   ```
4. Expect inherited Shared Drive permissions to stop providing normal content access to the limited folder. In the observed Helcim case, inherited non-organizer members appeared as reader/shadow ACL entries and could not list contents. Existing direct grants/organizer behavior may differ; inspect the effective ACL after the change.
5. Re-add the keepers explicitly at their required roles. If a broad group contains the excluded person, do **not** grant that group back. Instead grant an approved narrower subgroup and/or the known individual members who should retain access, excluding the target. Keep service accounts only if the data owner confirms they need this folder.
6. Do not disable limited access again until all group paths to the excluded user are understood; restoring inheritance can silently restore their access.

Example ACL commands (verify GAM help/syntax and principal IDs before use):

```bash
gam user <folderManager@helcim.com> create drivefileacl <folderId> user <keeper@helcim.com> role fileOrganizer
gam user <folderManager@helcim.com> create drivefileacl <folderId> group <approved-group@helcim.com> role fileOrganizer
gam user <folderManager@helcim.com> delete drivefileacl <folderId> <principalEmail>
```

A folder-only allowlist is an operational trade-off: future Shared Drive members do not automatically gain normal access to the limited folder. Assign an owner to maintain the allowlist and review it when staff/groups change.

### 4. Verify effective access, not just the ACL display

After changes:

- Re-read folder ACLs and confirm the limited-access flag and each intended principal/role.
- Test as the excluded user: their folder listing should return no items (or otherwise show no content access).
- Test as representative intended keepers—including one member who previously got access through a group, and any relevant service account—to confirm expected folder contents remain available.
- Recheck nested groups after any group change. A direct allowlist that accidentally re-adds a broad group can restore the excluded user's access.
- Record the exact before/after state and any trade-offs in the ticket; do not resolve the ticket until the requester confirms the outcome when the requested access model is ambiguous.

## Case study — ITS-838 payroll folder (2026-10-09)

This is a cautionary example and current-state breadcrumb, not a universal policy:

- Gelo Perante's request was to remove `jjariwala@helcim.com`, `finance-dept@helcim.com`, and `finance@helcim.com` from the Payroll folder, not to report that he could not find it.
- The resource was `Accounting` Shared Drive (`0AGmh4Kam0MMCUk9PVA`) → `07_Payroll` folder (`1qepxBNYod9lmf422Z4BAaQorz-EW4RAx`). Payroll content was nested inside Accounting. A drive-root-only or search-only check falsely suggested there was no Payroll folder; an authorized recursive listing found it and current payroll register files.
- The original folder permissions were inherited from the Accounting Shared Drive. Disabling inheritance exposed role changes; keepers had to be explicitly restored to Manager/Content manager roles.
- `jjariwala@helcim.com` was in `finance-ops-team@helcim.com`, nested under `finance-dept@helcim.com`. Re-adding `finance-dept` to the folder restored Jaivik's access. The final folder configuration therefore kept limited access, did not grant the broad `finance-dept` group normal content access, and explicitly restored the approved Finance/reporting members/groups instead. Jaivik was tested and returned zero folder items; Gelo and approved keepers were tested for visibility.
- Re-linking `finance@helcim.com` was specifically requested by Gelo because it is Finance Reporting's functional address. Future admins should verify the service account's workflow ownership with the data owner; do not remove or retain it based only on the email name.
- When Gelo clarified that he wanted the original setup except Jaivik, the group nesting meant literal inheritance could not satisfy that requirement. The solution approximated the original effective access with a scoped allowlist. Explain that future members will require explicit folder grants.
- The user later said the Payroll access change should be specific to the Payroll folder and wanted `finance@helcim.com` linked back. Preserve that scope; do not remove members from the whole Accounting drive.

Do not assume ITS-838 was commented on or resolved: the work in this session changed Drive permissions, but no Jira comment/transition was performed.

## Groups landscape — dynamic groups and the `dg-*` convention (audited 2026-10-16)

- Tenant: Google Workspace **Enterprise Standard** → dynamic groups are available. 344 groups total; 203 carry the Security label; **10 are dynamic**. Inspect with `gam print cigroups fields groupkey,displayname,labels,dynamicgroupmetadata` or `gam info cigroup <group>`.
- Existing dynamic groups: `staff@` and `townhall@` (all humans: `given_name != 'Helcim'`, not suspended, title != `SuperAdmin`); `dg-software-development@`, `dg-data-and-analytics@`, `dg-cybersecurity@`, `dg-infrastructure@`, `dg-channelpartnerships@` (pattern `department=='X' && suspended==false && is_guest_user==false`, Security label on); `dg-developers@` (Software Dev minus two named leaders); `design-product-software@` (three departments OR'd); `app-hubspot@` (custom schema `Flex_Details.Roles` contains `admin`).
- Dynamic groups are already used as Shared Drive members (`dg-*` → "AI Idea Incubator" drive as Content manager; `staff@` → "Shared" drive). Follow this convention for new departments: `dg-<department>@`, Security label, Content manager on the department drive, a tiny static `ac-<dept>-owner@` for the Manager role.
- Verified constraints (Google docs): dynamic groups take **no manual members**, **cannot contain groups and cannot be members of groups**, cannot be a SCIM provisioning scope; they can be email lists, Drive members and security groups. Queries support department, title, cost center, manager (`user.managers.exists(...)`), custom schemas and exclusions.
- The `department` attribute is hand-edited in Google (users created manually by `nstewart-admin@`; Okta pushes only the `gcp_*` groups, not profile attributes). Before building any `dg-*` group, run the department-vs-list diff and fix the attribute first — the cleanup list, evidence and proposed GAM commands live in `runbooks/google-workspace/Department-Attribute-Cleanup.md`.
- `dev-nova-team@helcim.com` ("Nova", static, admin-created, 8 direct members): owners abudvytis@ (requester's manager/approver) and lcabatuando@; members czheng@, dwilkinson@, lwilkie@, muddin@, tkhan@, vzhyhula@. ITS-895 (2026-11-13): dwilkinson requested a new Google group/email covering the same four members as this existing group — asked him in the ticket what the existing group does not cover before creating anything. Resolved 2026-12-01: created **qbo-testing@helcim.com** ("QBO Testing Group", static) with all 7 as MEMBER: dwilkinson, czheng, tkhan, muddin, abudvytis, lwilkie, vzhyhula. GAM7 does not accept multiple emails in one `update group add member` call ("Extra arguments") — loop one per call. Only Nova group in tenant (`email:*nova*` did not work in GAM query; use `email:dev-nova*`).
- **Credit Risk Team** drive (`0APSnC9OQbip2Uk9PVA`), audited 2026-12-01: Managers mnar@, mjunioread@, sgale@, nbeique@ + ccorpuz@ (direct Content manager). Team access via three nested enrollment groups: `ac-ts-creditrisk-developer@` (Team Member → Content manager; members jhoward, rfournier, sgale, nbogale), `ac-ts-creditrisk-maintainer@` (Team Lead → Content manager), `ac-ts-creditrisk-reporter@` (Minimal → Writer). Standard add for a Credit Risk Analyst = join `ac-ts-creditrisk-developer@` (done for nbogale@ 2026-12-01). One ghost/deleted-group fileOrganizer ACL remains.
- `ac-mx-dept@helcim.com` ("AC - Merchant Experience - Department", static, archive-only DL): owner mgonzaga@, manager askosareva@; nested groups `ac-mx-owner@`, `ac-mx-sales-reporter@`, `ac-mx-success-reporter@`, `ac-mx-support-reporter@`, `ac-mx-training-reporter@`. Membership gates **BigQuery fine-grained access for the Funds Tracker tool** — users outside the group get "Access Denied" on column `raw_Hub.bankAccountDetails.bankAccountL4` (policy tag "Yellow : Bank account last 4", neither fine-grained reader nor masked get). Standard add for a Merchant Support Specialist = join this group (jvu@helcim.com added 2026-12-09 per Data team diagnosis). Ref doc: Confluence HEL page 323420367 "Funds tracker: how to use it".
- Product pilot facts: `productteam@` (static DL, 15 members) is not on any drive; the Product Shared Drive (`0AITCgl2PYCdxUk9PVA`) is fed by five nested `ac-product-*` security groups that all resolve to the same ~10 people, plus 13 direct user grants (6 Managers, one of them suspended). `bmattas@` and `mkissinger@` (department = Product) have no drive access at all. `design-product-software@` is dynamic but unlabelled and unused on drives.

## External-sharing "Public" Shared Drives — documented 2026-11-03 (ITS-877)

- Tenant convention for sharing files with external parties (partners, vendors): Shared Drives with `domainUsersOnly: False`. Four exist: **Public Share Drive** (`0ANK6wEXkjJhlUk9PVA`, general; organizers incl. cbrown, tlyons, cfinnson, aobsiye), **Partnerships-Public** (`0AEqZPKeZfoy-Uk9PVA`), **Design - Public Drive** (`0AJgBBDJM-ck9Uk9PVA`), **Executive Public Share** (`0ANrirVbmSe4-Uk9PVA`). Pick the functional owner (Partnerships-Public for partner material), or Public Share Drive as the general default.
- **NEW 2026-11-25 (ITS-917) — personal-account sharing is governed by the Shared Drive's OU, not a global block.** New drives created via GAM land in the creator's OU (root `/`), where sharing with personal Google accounts is BLOCKED. Error signature: `"An item can't be shared with <email> because the email address is linked to a personal Google Account. Helcim Inc. doesn't allow sharing with personal accounts."` Drives that share with personal accounts (Brand Work, Freelance Writers Hub, Neubreed, Ringstone diligence) all live in OU **`/Public Share`**. Fix for any new external-facing drive: `gam user aobsiye-admin@helcim.com update shareddrive <id> adminaccess ou "/Public Share"` (takes ~30s to propagate; then member adds to gmail accounts succeed). Restrictions to match convention: `domainusersonly false drivemembersonly false sharingfoldersrequiresorganizerpermission false`. Check a drive's OU via `gam print shareddrives matchname "^Name$"` (returns `orgUnit` column).

### Case — ITS-917 "Helcim Content Creators" drive (2026-11-25, Alexis David, approved by Joanna Wynn)

- Created Shared Drive **"Helcim Content Creators"** (`0APqlZ5HiZDxZUk9PVA`) for external content creators uploading video. Moved to `/Public Share` OU (see above), externals added as `fileOrganizer` (Content manager): `chris@holisticconnection.ca`, `jaimetherelationshipexpert@gmail.com`; requester `adavid@helcim.com` also fileOrganizer; `aobsiye@helcim.com` organizer. More creators will be added later as they sign — same add-command pattern; no OU work needed again for this drive.
- Requesters often say "Google Public Drive" and answer the JSM form's Role question with their job title; default them to **Content manager** (`fileOrganizer`) so they can upload and share externally. Ask for the external recipient email and whether named-share vs anyone-with-link is acceptable before advising a share method.
- Add a member (as an existing organizer): `gam user aobsiye@helcim.com create drivefileacl <driveId> user <user@helcim.com> role fileorganizer`. Verify with `gam user <user> info teamdrive <driveId>` (resolves = access OK; "Shared drive not found" = no access).
- **NEW 2026-12-07 — Shared Drive members must be Google accounts.** Adding an email that is not registered with Google (e.g. `mjenniferpriest@yahoo.ca`) fails with `"Cannot share a shared drive with non Google accounts"` (GAM error 50) — the external must first create/link a Google account under that email (accounts.google.com → "Use my current email address"), or supply an existing Google-linked email (gmail accounts pass immediately, e.g. existing member `vh2104@gmail.com`). Visitor/PIN sharing cannot be used as a workaround: visitors cannot be members of a shared drive. The JSM form's "whitelist the domain?" = No does NOT bypass this (that question is about the admin-console trusted-domain list; non-Google emails can never be drive members). Also seen: requester said "same permissions as tanyachopp@gmail.com" but Tanya was not a member at request time — always check the current ACL before copying "same as <user>". Resolved 2026-12-08 (ITS-948): requester (Tyler Fraser) supplied Jennifer's Gmail `housecraft.ca@gmail.com`; added to Freelance Writers Hub (`0AFnAWJusbgqzUk9PVA`) as `fileOrganizer` (Content manager, matching existing external writer `vh2104@gmail.com`) via `gam user aobsiye-admin@helcim.com create drivefileacl 0AFnAWJusbgqzUk9PVA user housecraft.ca@gmail.com role fileorganizer`.
- ITS-877 (2026-11-03): mkissinger@helcim.com (Product) added as fileOrganizer to Public Share Drive to share the Bill Pay onboarding walkthrough with J.P. Morgan. He still has no access to the Product Shared Drive (`0AITCgl2PYCdxUk9PVA`) — separate known gap from the department-attribute audit; do not bundle without approval.

## Chrome Browser Cloud Management (CBCM) — verified 2026-10-20

- Helcim Chrome policies are pushed from **CBCM** (Google Admin → Devices → Chrome → Settings), NOT from Jamf plists — macOS managed devices have no `/Library/Managed Preferences/com.google.Chrome.plist`.
- GAM commands: `gam show chromepolicies ou / show all filter "chrome.users.<PolicyName>"` (read); `gam update chromepolicy chrome.users.<PolicyName> <field> <value> ou /` (write). `bookmarkBarPolicyMode` accepts `MANDATORY|RECOMMENDED`; RECOMMENDED = Admin console's "Allow user to decide" (sets default, user can override).
- **Change 2026-10-20 (ITS-848, Stephanie Davis, Compliance):** `chrome.users.BookmarkBarEnabled` at root OU `/` changed from `TRUE + MANDATORY` (forced Always Show — greys out the bar visibility menu in Chrome 156+: Always show/Only on New Tab Page/Always hide) to `TRUE + RECOMMENDED` (bar shown by default, employees may hide it). Self-serve now: right-click bar → visibility options, or ⌘+Shift+B. The managed **Helcim Bookmarks** folder is unaffected (not set via CBCM policy — delivered through another channel) and remains undeletable regardless.
- Clean audit-screenshot trick (gave to Compliance): DevTools ⌘⌥I → ⌘⇧P → `Capture full size screenshot` — page content only, no browser UI, no policy change needed.

## Google Meet recording location change — diagnosed 2026-10-28

- **Google platform change (announced 2026-07-22, rolled out Jul 23–24 on helcim.com):** Meet recordings/transcripts/notes no longer save to the flat `Meet Recordings` folder. They now go to `My Drive → Google Meet → <meeting title/date>` subfolders in the **meeting organizer's** Drive, and attendees with access get shortcuts in their own `Google Meet` folder. Old `Meet Recordings` folders were supposed to be auto-renamed `Legacy Meet Recordings` and moved under `Google Meet`; on our tenant the migration was inconsistent (Dhines/Josha still have top-level `Meet Recordings` folders with all historical content intact, last receipt Jul 31 / Aug 20 2026).
- Google explicitly warned admins to audit scripts relying on specific folder names/IDs.
- **Outbound sales team symptom (jhartford, mdelamont, jwalwyn):** recordings "not saving to Drive/Docs" = recordings saving fine server-side (verify via `gam user X print meetconferences` + `gam user X show meetrecordings conferenceRecords/<id>` — state FILE_GENERATED with Drive file IDs) but landing orphaned (no parent folder) instead of inside the `Google Meet/<meeting>/` subfolder.
- **Orphan cause — "Share Meeting Script":** each sales user (incl. dhines) has an authorized Apps Script OAuth token with `calendar` + full `drive` scope (named "Share Meeting Script" on mdelamont, default "Untitled project" on others). ~40 min after each meeting it (a) adds `helcim.com` domain + six leaders (mgonzaga, kweaver, mmontenegro, pmclellan, mtai, jwynn) as EDITORS, and (b) removes the file from its meeting subfolder, leaving it parentless. Verified via `gam user X print driveactivity fileid <id>` (consolidated move.removedParents + permissionChange, actor = file owner). Written against the pre-July folder topology; needs rewrite or the move step removed. Likely authored by Dakota Hines (dhines@helcim.com) — confirm owner.
- Users who never recorded before Jul 2026 (jhartford, mdelamont) have no `Meet Recordings` folder at all — nothing was deleted.
- Finding recordings meanwhile: Drive search `type:video` or meeting-title search, the post-meeting email link, or the organizer's `Google Meet` folder.

## Marketing department access model — 2026-12-04 (via Joanna Wynn, tfraser)

Marketing splits **email lists** from **drive access**:

- Email: `marketing-dept@` (dist list; members = five `marketing-<team>-team@` lists + ~3 direct users). Teams: `marketing.ops`, `performance`, `pr.comms`, `product`, `segment`. DL membership grants NO Drive access.
- Drive **"Marketing - Department"** (`0ANzYLsIrnz6GUk9PVA`) ACLs: organizers edeacon@ + group `ac-marketing-dept@` (organizer); fileOrganizers jkhomenko@, adavid@, nbeique@. No `-reporter@` role lives on this drive — `ac-marketing-dept` itself is organizer, so every nested member effectively gets Manager folder ops.
- Access chain: `ac-marketing-dept@` ← five `ac-marketing-<team>-reporter@` groups ← `ac-marketing-<team>-developer@` (Team Member) / `ac-marketing-<team>-maintainer@` (Team Lead); `ac-marketing-owner@` nested everywhere.
- **New Marketer checklist**: add to BOTH `marketing-<team>-team@` (email) AND `ac-marketing-<team>-developer@` (drive). Missing the ac chain = "shared drive not found" for that user (verified 2026-12-04: tfraser@ was in marketing-dept@ + demgen@ only; fixed with `ac-marketing-segment-developer@` + `marketing-segment-team@`, per Joanna Wynn ask; verified `gam user tfraser@ info teamdrive <id>` resolves, role organizer).
- GAM7 gotcha: `gam print shareddriveacls id <driveId>` = "Invalid argument"; use `matchname "^Marketing - Department$"`.

## MX Support (Merchant Experience) onboarding profile — 2026-12-04

Standard Google-side profile for a new **Merchant Support Specialist** (manager normally Anastasia Skosareva). Org fields (department `Merchant Experience`, title, manager) and the 4 base groups (`staff@` dynamic, `gcp_helcim_employees@` / `gcp_kpi_readers@` Okta-pushed, `curricula_sat@`) usually already exist on account creation — verify, don't re-add.

Replicate with GAM (user JSON files):

```bash
gam update user <email> json file schema.json   # customSchemas only
for g in ac-mx-dept@helcim.com ac-mx-support-developer@helcim.com ac-mx-support-reporter@helcim.com mx-support-team@helcim.com sendgrid.sso@helcim.com; do gam update group "$g" add member user <email>; done
```

```json
{"customSchemas": {
  "Certent": {"CertentCompanyID": "HELT2P5E9", "CertentRole": "PARTICIPANT"},
  "Flex_Details": {"Full_Name": "<Full Name>",
    "Roles": [{"type": "work", "value": "supervisor"}, {"type": "work", "value": "wfo.dashboard_viewer"}]}}}
```

Notes: Flex_Details `supervisor` + `wfo.dashboard_viewer` is the standard NON-elevated template for the whole MX Support team (verified against asalgania + bsady) — not a personal supervisor grant. `sendgrid.sso@` and the `ac-mx-support-*` groups are static manual adds. Group counts in `gam info user` can lag a few seconds after adds; re-check before declaring a miss. The `customschemas` field is NOT exportable via `gam print users fields` (invalid choice) — audit via Directory query `gam print users query "Certent.CertentCompanyID='HELT2P5E9'"` and diff against `gam print users query "isSuspended=false"`; search index lags writes by a minute+, verify individuals with `gam info user`. Direct field syntax `gam update user <email> Certent.CertentCompanyID HELT2P5E9 Certent.CertentRole PARTICIPANT` works and only patches that schema (safer than user JSON when other schemas exist). 2026-12-04: profile applied to lnkwonta@ + pmalhotra@ (new MX Support joins); same day, Certent backfilled tenant-wide for all active humans EXCEPT jhoward@, htanade@, schiang@, rallan@ (excluded per Abdi) and test-looking accounts dbelgrave@/stemp@ — service/shared/bot accounts intentionally left without Certent.

## Finding a private Google Chat app (Meeseeks case — 2026-12-02)

Helcim runs internal Chat bots backed by GCP service accounts (e.g. `dev-payfac-gchat-notifier@development-349015`, role assigned via `aobsiye-admin@`; one exists per app). Investigated a user report that athomasson could add a "Meeseeks" Chat app in Google Chat (New chat → search people/apps) while the admin could not.

**Confirmed app facts (from owner Noah Adams, 2026-12-02): display name "Mr. Meeseeks" (search "meeseeks" misses nothing but note the spaces), GCP project number `161717518101`. Visibility (Chat API → Configuration) restricted to the dev and eng groups while athomasson/vbanderov develop it — do not add IT or broaden visibility without Noah. Events are delivered via Cloud Pub/Sub (topic `projects/development-349015/topics/dev-agent-fleet-chat-events`); Google's delivery agent is `service-161717518101@gcp-sa-gsuiteaddons.iam.gserviceaccount.com` (needs Pub/Sub Publisher on the topic, and the topic must live in the SAME project as the Chat app config — cross-project topic = zero events, no error). Tony's bot SA handles the subscription side. First install observed 2026-12-02 16:59Z by athomasson; initial symptom: "Mr Meeseeks is not responding", no events arriving.

### Internal Chat-bot admin model — Penny vs Meeseeks pattern (confirmed during Mr. Meeseeks setup)

- **Penny pattern (webhook)**: Chat API config connection = HTTP endpoint. Bot receives event via POST and replies in the HTTP response. No scopes, no admin action, ever.
- **Meeseeks pattern (Pub/Sub)**: events go to a topic (message text included in the event — the bot does NOT need `chat.app.messages.readonly` just to see what was said). Bot replies by calling Chat API messages.create with app auth + `chat.bot` scope, which needs NO admin approval. So a reactive-only bot needs ZERO Workspace admin changes.
- **Admin is only needed when**: (a) the bot wants `chat.app.*` scopes (read message history, manage spaces) — that requires Tony/Noah to PUBLISH the app to the Workspace Marketplace with Private visibility, then `aobsiye-admin` does admin install under Apps → Google Workspace Marketplace apps → Internal apps → Mr. Meeseeks, approving the listed app permissions (one-time). A Domain-Wide Delegation or App-access-control trust entry does NOT grant `chat.app.*` scopes in the current model (Frosty's 55642200765 client+`chat.app.memberships` DWD entry is the legacy pattern). (b) the bot needs user/directory data as a user — then DWD entry with that SA's client ID + exact user scopes, or a narrow admin role like the payfac notifier's "Directory User Reader" (grant only to that bot's OWN service account — an AI-drafted checklist tried to reuse `dev-payfac-gchat-notifier`'s grant for Meeseeks; wrong account, rejected).
- Tenant baselines seen in Admin Chat settings (2026-12-02): Chat service "ON for some" (check which OU is off before assuming intentional); install Chat apps ON, incoming webhooks ON; external chat and external spaces ON; chat history ON everywhere, auto-deletion OFF; invitations auto-accept. Bot/service-account OUs exist: `Helcim Bot`, `Helcim GitLab`.

Findings and reusable techniques:

- **Chat audit log only covers what exists.** `gam report chat user all <window> events app_added,app_invoked` lists every Chat app ever added/invoked by title + `gcp/<projectNumber>` in `resourceDetails.1`. The tenant's full known app list (6-mo retention, Enterprise Standard): Jira (gcp/1063804824442), Penny (gcp/627158632817, same project as the "Data - Analytics" OAuth clients), Poll, Ask Gemini, Confluence, HubSpot, Google Drive, Figma, Zendesk, Datadog, Frosty (gcp/55642200765, Secret Santa), gen-api (gcp/629097986241), Asana, PagerDuty, Google Chat. If an app was literally never installed before today, this search finds nothing — confirm the install actually happened before concluding absence.
- **App installs via DM do not generate a named `app_added` audit event** (observed zero same-day event for a DM install at 16:59Z). Find the app on a specific user instead: `gam user <u> print chatspaces fields name,displayname,spacetype` → filter `DIRECT_MESSAGE` rows (no createTime on DMs) → loop `gam user <u> print chatmembers <space> filter 'member.type = "BOT"'` (default filter is `member.type != "BOT"`, which HIDES apps). A BOT member's `createTime` = install time. Bot member ID format `users/<numeric>`; it is NOT a Directory user and `gam info chatmember` returns no display name.
- **Bot display name is not resolvable via any GAM surface.** Chat members API returns only the numeric ID. To identify "which group is linked" to a private Chat app, the visibility setting lives in GCP Console → project's APIs & Services → Google Chat API → Configuration → Visibility (can restrict to specific users/groups). GAM/Workspace APIs cannot read it; need Cloud Console or the dev who deployed it. athomasson's extra groups vs aobsiye (likely visibility gate): `gcp_software_development@` (Okta-pushed, use for GCP app access), `dg-software-development@`, `dg-developers@`, `dev-sl-software-team@`, `devleads@`, `ac-teamleads@`, `ac-dev-*`, `design-product-software@`.
- GAM7 syntax gotchas (verified 2026-12-02): `gam user X info groups` is invalid (use `gam print group-members member <email>` and diff column 1); CSV loops need explicit `~primaryEmail` substitution — `gam csv users.csv gam print tokens ~primaryEmail` (run `multiprocess`/redirect OUTSIDE: `gam redirect stdout <file> csv ...`, num_threads=5 already in gam.cfg); `gam print tokens` needs no flag per user but a tenant scan = csv loop over `gam print users fields primaryemail`.
- OAuth-diff technique for "who has app X access": pull both users' `gam user <u> print tokens` and comm the clientId+displayText — catches OAuth-consented apps only; SSO/IAP apps leave no token trace.
