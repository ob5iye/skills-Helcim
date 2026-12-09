# Google Workspace Hacks

A running collection of fixes and tips for Gmail, Groups, Calendar, and other Workspace tools. For GAM7-based Workspace administration and Shared Drive permission cleanup, use the **`google-workspace` skill** in `skills/google-workspace/SKILL.md`.

---

## GAM7 — CLI admin access (installed 2026-10-09)

GAM7 is installed on Abdi's Mac at `~/bin/gam7/gam` with config/cache in `~/.gam/` (contains `client_secrets.json`, `oauth2.txt`, `oauth2service.json` — **never commit these**).

**GCP wiring:** Reuses the existing `it-services-474319` GCP project ("IT Services") — GAM could not create a new project because no one held org-level `resourcemanager.projects.create` (Workspace super admin ≠ GCP org admin; project creation is denied org-wide). The service account is `it-services-474319@it-services-474319.iam.gserviceaccount.com` (Client ID `113094367552118324360`) with full domain-wide delegation (42 scopes). The OAuth client (`604434694659-rmfceqq453cvrgj9reklpne8jg4p6uaf`) is an Internal desktop app, trusted in Admin console → App access control. An older unused desktop client (`...9uhndkrem...fqssdg0`) was replaced during setup and can be deleted from GCP if it's still listed.

**Authorized as:** `aobsiye-admin@helcim.com` (DwD) / `aobsiye@helcim.com` (client OAuth).

**Credential cleanup:** An OAuth desktop-client secret was exposed in the setup conversation on 2026-10-09. Rotate that client secret in GCP and update/re-authorize GAM locally if this has not already been done. Never paste OAuth secrets, service-account keys, or token files into chat or Git.

**Verify health:** `gam user aobsiye@helcim.com check serviceaccount` — should print "All scopes PASSED!".

**2026-11-12 re-auth:** `~/.gam/` was found with only `gam.cfg` (no `client_secrets.json`, `oauth2.txt`, or `oauth2service.json`). Rebuilt client access: a new client secret was minted on the existing OAuth client (GCP no longer lets you download an existing secret, you must "Add secret" and download the JSON) and saved as `~/.gam/client_secrets.json`. `gam oauth create` was run as **`aobsiye-admin@helcim.com`** with read-only Directory group/user + Groups Settings scopes only. `aobsiye@helcim.com` has **no Workspace admin role** and gets 403 on every Directory call, so always authorize GAM with the `-admin` account. The GCP project `it-services-474319` is only visible when signed into the Cloud Console as `aobsiye@helcim.com` (the `-admin` account has no IAM role there). Still outstanding: restore `oauth2service.json` (service account key for `it-services-474319@...`) before any DwD / Drive-audit work, disable the old client secret `****bUnZ` in GCP, and widen the OAuth scopes (`gam oauth create` again) when write operations are needed. Note: `gcloud auth` cannot be used as a substitute, Google blocks its public OAuth client from requesting Admin SDK scopes ("This app is blocked").

**`team@helcim.com` coverage (2026-11-12):** "Helcim - Team" is a manually maintained nest of ~90 dept/team groups (37 direct members, 181 active users reached after recursion). 67 of 248 active users are NOT reached, including `kveiledal@` and `cjackson@`. The dynamic group `staff@helcim.com` (194 members, auto-populated) is the reliable all-company list. Fix options: nest `staff@` inside `team@`, or send company-wide mail to `staff@` directly. Check with `gam print group-members group team@helcim.com recursive`. Of the 67, 57 were service/`-admin`/kiosk/Okta-disabled accounts, 10 were real staff. On 2026-11-12 eight were added to their team groups (`cjackson`, `kveiledal` → `mx-sales-team@`; `gasejo` → `mx-support-team@`; `htanade` → `operations-supchain-team@`; `kmacgillivray` → `executiveteam@`; `dcardinal-ext`, `mchumakov` → `dev-dept@`; `jhoward` → `trustandsafety-dept@`). `rallan` was added to `people.n.culture-dept@` (a direct member of `team@`) at the user's request; `ssandhu` (last login 2026-01-30, likely on leave) remains the only staff member intentionally unreached. GAM OAuth now includes `admin.directory.group` (write). `oauth2service.json` (GAM Project SA key) was re-created the same day; `check serviceaccount` PASSes 35/38 scopes (drive OK; cloud-identity, cloud-platform, youtube.readonly FAIL but unused).

**Group/Drive cleanup (2026-11-12):** `1pass-all-temp@helcim.com` emptied (175 members removed; 1Password moved to Okta provisioning ~2 months prior, group was dead). Full pre-removal member list kept at runbooks/google-workspace/backups/1pass-all-temp-members-2026-11-12.csv` (restore: `gam csv runbooks/google-workspace/backups/<file> gam update group 1pass-all-temp@helcim.com add member ~email`). Group itself left in place, 0 members. MX - Success shared drive: restructured to direct management. `mgonzaga@` is now a **direct** user Manager (organizer) on the drive and `ac-mx-owner@` was removed from the drive ACL + emptied (it also gates the Sales drive as Manager and feeds MX reporter chains, so the group itself was left in place, empty). GAM shared-drive ACL writes need `asadmin` (e.g. `gam user aobsiye-admin@helcim.com add|delete drivefileacl <driveId> <email> [role X] asadmin`); plain calls fail with "Does not exist" because the admin isn't a member of most drives. MX - Success drive ID: `0AGdXeeMV42IEUk9PVA`; Product drive ID: `0AITCgl2PYCdxUk9PVA`. MX - Success has one orphaned fileOrganizer ACL (blank name/email, deleted account) pending cleanup. Final MX - Success structure (2026-11-12): `mgonzaga@` direct Manager; `mx-success-team@helcim.com` (the team@ newsletter feeder group: anadeem, ascego, cpocza, keze, kvejvoda, mgonzaga) as Content manager; `ac-mx-success-maintainer@`/`ac-mx-success-reporter@` removed from ACL (groups still exist, empty-ish, may gate future things via `ac-mx-dept@` nesting); duplicate direct entries for ascego/cpocza/keze removed. `smccaskill@`, `ldeleon@`, `tbarnden@` were later added to `mx-success-team@` (now 9 members) and their direct drive entries removed, leaving the ACL as exactly: mgonzaga (direct Manager) + mx-success-team@ (Content manager) + one orphaned ghost ACL. Note: group grants Content manager to all, so tbarnden@ went Commenter → Content manager; a group member cannot be demoted by a lower direct entry (highest role wins), demoting anyone now requires removing them from the team group. PILOT started 2026-11-12: all users stripped from `ac-mx-success-maintainer@` (was ascego, cpocza, keze, ldeleon, mgonzaga) and `ac-mx-success-reporter@` (was ascego, cpocza, keze + nested tier groups, which were kept). Success team is the test case for retiring `ac-*` tier groups; if no complaints by ~2026-12-12, apply the same to `ac-product-*`, `ac-mx-sales-*`, `ac-mx-support-*`, etc. Restore backups in runbooks/google-workspace/backups/ac-mx-success-*-members-2026-11-12.csv` (in git now). If someone complains: restore the CSV, tell this repo's runbook, revert the drive ACL too. Same day, success-team members were also stripped from the SUPPORT AC groups: `ac-mx-support-developer@` (removed keze, smccaskill, tbarnden) and `ac-mx-support-reporter@` (removed keze, smccaskill, tbarnden, anadeem, kvejvoda). Backups: runbooks/google-workspace/backups/ac-mx-support-{developer,reporter}-members-2026-11-12.csv`. Note smccaskill@ is still titled Merchant Support Specialist in the directory but intentionally lives in Success groups now. Full department-by-department rollout plan lives in `Drive-Consolidation-Tracker.md` in this folder. Note: `gam print group-members` can show stale/empty results immediately after an add; re-read after ~10s before trusting it. Product shared drive (`0AITCgl2PYCdxUk9PVA`) access is gated by the `ac-product-*@helcim.com` tier groups (owner/maintainer = content manager, developer/reporter = contributor, dept = viewer), NOT by `productteam@`. Consolidating that to `productteam@` as content manager was under discussion; `bmattas@` and `mkissinger@` are on `productteam@` but had NO drive access under the old scheme.

**Executive onboarding baseline (audited 2026-11-25, kmacgillivray@ CGO):** every `/Executives` member carries `executiveteam@`, `slt@`, `peopleleaders@`, `plugins@`, `managementteam@` (except mrussell), `staff@`/`townhall@` (dynamic), `gcp_helcim_employees@`, `gcp_kpi_readers@`, `floatcard@`, `curricula_sat@`. Each exec also has a role group `ac-exec.suite-<ceo|cfo|cos|cto>@` nested under `ac-exec.suite@` ("AC - Executive Suite"), which is the Manager of the **Executive Public Share** drive (`0ANrirVbmSe4-Uk9PVA`). No `ac-exec.suite-cgo@` exists yet — a new C-level hire needs one created + nested, or they get no access to that drive. **Board drives** (*Board of Directors* `0AMrHXXDkFuEdUk9PVA`, *Helcim Board Data* `0AEJdkl07-aQBUk9PVA`) are shared only to CEO/CFO/COS — CTO and CGO intentionally excluded unless requested. On 2026-11-25 kmacgillivray@ was added to `slt@`, `peopleleaders@`, `plugins@` (was missing all three; GAM group-write OAuth scope proved working for member adds). Watch: his 2SV was enforced but not enrolled 16 days after creation (grace period risk on new execs — check `isenrolledin2sv` at onboarding).

**Custom admin role for a service account (2026-11-26, PENG-1494):** created role "Directory User Reader" (roleId `41940094190305866`) with only Admin API > Users > Read (privilege name is `USERS_RETRIEVE`, serviceId `00haapch16h1ysv`). GAM syntax: `gam create adminrole "<name>" privileges USERS_RETRIEVE`. Assigned it to Chat-notifier SA `dev-payfac-gchat-notifier@development-349015.iam.gserviceaccount.com` (SA unique ID `117269188979369750030`), scope CUSTOMER, roleAssignmentId `41940094190305893`. Gotcha: `gam create admin` CANNOT target service accounts, it resolves the argument via Directory users.get and 404s on SA emails and numeric IDs alike. Workaround: call the Admin SDK directly, `POST /admin/directory/v1/customer/my_customer/roleassignments` with body `{"roleId": "...", "assignedTo": "<SA numeric uniqueId>", "scopeType": "CUSTOMER"}`, minting an access token from `~/.gam/oauth2.txt` + `client_secrets.json`. To find an SA's unique ID without project IAM access, run `gcloud iam service-accounts describe <sa-email> --project=<p>` and read the resource path in the PERMISSION_DENIED error, it leaks `serviceAccounts/<uniqueId>`. Verify with `gam print admins role id:<roleId> privileges` (column `assignedToServiceAccount` resolves the email). GAM OAuth now also carries `admin.directory.rolemanagement` (scope 37, "Directory API - Roles"), added this day via another `gam oauth create` as `aobsiye-admin@`. Also confirmed this tenant restricts Chat apps to an allowlist (Admin console, Apps > Google Workspace > Google Chat > Chat apps access): any new Chat app must be added there or users can't install it. Added "Mr. Meeseeks" (dev-agent-fleet Chat app, GCP project development-349015) on 2026-11-26.

**New super-admin account (2026-12-01):** created `bcurrie-admin@helcim.com` ("Brendon (Admin) Currie") as a mirror of `aobsiye-admin@` for Brendon Currie. Recipe: `gam create user <new>-admin@helcim.com firstname "<First> (Admin)" lastname <Last> password random changepassword on org "/Super Admin" gal off organization title SuperAdmin customtype custom primary` then `gam create admin <user> _seed_admin_role customer` (Super Admin in GAM7 is `_seed_admin_role` + scope `customer`; plain `SUPER_ADMIN` is rejected) and one `gam update group <grp> add member user <email>` per group (GAM7 rejects multiple emails in one call). Gotchas: (1) `gam create user` hard-fails with "Insufficient licenses … automatically assign" when the Workspace Enterprise Standard pool is fully assigned — ES auto-assign is tenant-wide, so free/buy a seat first; Cloud Identity Free is unlimited and never the blocker. (2) `password random` no longer echoes the password in GAM7 output — set the password explicitly to capture it for handoff. (3) Role/group changes take ~45s to show in `gam info user`. Tenant leaver pattern: suspended users get converted to the ES Archived User SKU (`1010340004`, e.g. cyates@, tcruz@); as of 2026-12-01 suspended `phunter@` and `mobile@` still hold full ES seats and are reclaim candidates.

**Data team roles via GAM (2026-12-01, tlau@ Data Science → Data Platform move):** Data org group structure in Google: `data-analyst-team@` / `data-platform-team@` (team lists), `ac-data-analyst-*` / `ac-data-platform-*` (access-control chains nesting developer/maintainer/reporter/owner under `ac-data-analyst@` / `ac-data-platform@`, then `ac-data-dept@`), and Okta-pushed `gcp_data_science@` / `gcp_data_platform@` / `gcp_data_security@` / `gcp_data_service_account_admin@`. Full Data Platform member baseline (from lcamelo/mbaculi/sreilly): ALL THREE of `ac-data-platform-platform-{developer,maintainer,reporter}@` + `data-platform-team@` + `gcp_data_platform@` + `gcp_data_security@`; dept-wide `dg-data-and-analytics@` (dynamic, needs department attribute = "Data and Analytics") covers both teams — no move needed. GAM side of a team swap = one add + one delete per `ac-*`/`data-*-team` group; the `gcp_*` half must be changed in Okta (Okta group push owns membership and will revert manual GAM edits). tlau@: added platform-developer(already had)/maintainer/reporter + data-platform-team, removed analyst-maintainer/reporter + data-analyst-team; Okta side completed same-day via Okta API with the local SSWS token (Keychain `okta-psso-onboarding` / `op://Employee/okta-psso-token/credential`): read groups `GET /api/v1/users/<login>/groups`, add `PUT /api/v1/groups/<groupId>/users/<userId>` (204 = OK); added him to Okta `GCP Data Platform` (00g1z06f4mbXK4e3P1d8) + `GCP Data Security` (00g217ltsrlyjF1je1d8), push landed in Google within ~90s. His Google `gcp_data_science@` had NO Okta membership behind it (orphan; he was never in Okta `GCP Data Science` 00g1z06ebblSqViHv1d8) — it disappeared on its own during reconciliation (`gam update group ... delete member` returned "Does not exist"). Lesson: a Google `gcp_*` membership with no Okta-group backing = stale/ghost; cross-check `GET /users/<login>/groups` before assuming Okta must remove it.

**pmolloy@helcim.com bounce investigation (2026-12-06/08):** user pmolloy@helcim.com is fully absent from the tenant — not a user, not an alias on any user or group, not a member of any of the ~345 groups (full scan: 2,719 membership rows). `teams@helcim.com` does not exist (no group, no group alias; the real group is `team@helcim.com`). Sender got "Address not found" bounces when mailing `team@helcim.com`; Gopinath "Gope" Ramanan (gramanan@helcim.com) was suspected because mail to pmolloy used to route to him, but his mailbox is clean (forwarding disabled, zero forwarding addresses). Full forwarding-address scan of all 197 unique team@ members found only cbrown@ → dhume@ + trustandsafety@; nothing points at pmolloy. Conclusion: address enters at send time on the sender's side (auto-complete/contact mislabeled as team@, or reply-all on an old thread); definitive sender-side test = fresh hand-typed mail to team@helcim.com, then Email Log Search in Admin console if it still repros. Scan technique: split a user list into chunks (`split -l 50`) and run parallel `gam csv chunk.csv gam user "~email" print forwardingaddresses` jobs — sequential full-team scans are slow (~10+ min) and /tmp results don't survive a session restart.

**Sales drive flattened (2026-12-08, ITSP-119):** second drive in the consolidation (see Drive-Consolidation-Tracker). Drive ID `0ADpcfrwggAEYUk9PVA`. Added `pmclellan@` (Patrick McLellan) as direct organizer + `mx-sales-team@helcim.com` (18 members, incl. suspended jhartford/mdelamont) as fileOrganizer; removed the `ac-mx-sales-{reporter,developer,maintainer}@` and `ac-mx-owner@` ACL entries. Tier groups left in place **with members still in them** (user skipped the strip step — revisit). Existing direct entries intentionally kept: nbeique@ / mjunioread@ organizers, sdavis@ / aobsiye@ fileOrganizers. Final ACL = 6 entries, no ghost ACLs. All reporter/developer/maintainer members were already covered by `mx-sales-team@`; effective uplift = cjackson/kveiledal/mturcios (cjackson/kveiledal gained drive access for the first time). Verified as awatt@ (existing) + kveiledal@ (new) — both resolve drive as fileOrganizer. Backups of pre-change ACL + all tier-group member lists (recursive) in runbooks/google-workspace/backups/*-2026-12-08.csv.

**MX - Support drive flattened (2026-12-08, ITSP-120):** third drive in the consolidation. Drive ID `0AK9qfCsjVZJNUk9PVA` (note: `restrictions.driveMembersOnly=True` here, unlike Sales). Added `askosareva@` (Anastasia Skosareva) as direct organizer + `mx-support-team@helcim.com` (20 members) as fileOrganizer; removed `mx-dept@` (whole-MX gate) — `finance-dept@` kept at user's decision. No `ac-mx-support-*` tier groups were on this ACL (they exist with members but gated nothing). All existing direct entries kept: mgonzaga/mjunioread/aobsiye/cfinnson/nbeique organizers (5), bpopkey/crobin/lcabatuando/mrussell fileOrganizers. Final ACL = 12 entries. Losing access by design: sdavis@/ctennant@/kmacgillivray@/phunter@ + all mx-sales-team + mx-success-team members not also in the support team (anadeem/ascego/cpocza/kvejvoda/ldeleon) — keze/smccaskill/tbarnden kept via dual membership in mx-support-team@. Verified: askosareva@/jlai@ (team) + jsu@ (finance) resolve OK; anadeem@/sdavis@/ctennant@ correctly return "Shared drive not found". Backups in runbooks/google-workspace/backups/*-2026-12-08.csv. If Stephanie asks for it back: `gam user aobsiye-admin@helcim.com add drivefileacl 0AK9qfCsjVZJNUk9PVA user sdavis@helcim.com role fileorganizer asadmin`.

**Legal drive flattened (2026-12-08, ITSP-131):** fourth drive in the consolidation. Drive ID `0ABSDKwkdBhzFUk9PVA`. No `ac-legal-*` tier structure exists and the ACL was 6 direct users only. Added `legalteam@helcim.com` (3 members: nbeique owner, mjunioread manager, pveilleux member) as fileOrganizer; all 6 direct entries kept (sdavis/mjunioread/mrussell/nbeique organizers, bpopkey/pveilleux fileOrganizers). User designated `sdavis@` (Stephanie Davis) as the named lead Manager — she was already a direct organizer, so no role change was needed. Final ACL = 7 entries (no gaps introduced, no one lost access). Verified as pveilleux@ + mjunioread@. Backup of pre-change ACL in runbooks/google-workspace/backups/legal-drive-acls-2026-12-08.csv.

**Design drives flattened (2026-12-08, ITSP-123):** both design drives got the anchor-group treatment: Design - Department (`0APKi9vxZXaCMUk9PVA`) and Design - Asset Library (`0AFIFFOukUqHDUk9PVA`). On each: added `design-dept@helcim.com` (11 designers via nested brand/product/systems teams, owner = rferrocasagrande) as fileOrganizer + `rferrocasagrande@` (Rodolfo, sole member of `ac-design-owner@`) as direct organizer, and removed `ac-design-owner@` from the ACL. **Deviation from pilot pattern**: `ac-design-dept@` was KEPT as fileOrganizer on both drives because its `ac-design-product-reporter@` chain grants 7 Product PMs Content manager access (blokken/bmattas/hjaiswal/jbains/jtaylor/mkissinger/ssenaratna — bmattas & mkissinger have no drive access anywhere else on Product's drive either) — user said "keep them". Whole-company `ac-helcim-team@` (181 unique users, manually fed by every dept's ac-* chains — NOT a dead-simple list) stays reader on Asset Library; swapping to dynamic `staff@` logged as an open cleanup. Department-drive direct entries (bpopkey/sdavis/mrussell fileOrganizers, nbeique organizer) untouched. Effective-access tests passed: jkhomenko@/ycheng@ (designers), bmattas@/hjaiswal@ (PMs), rferrocasagrande@ (organizer). Backups in runbooks/google-workspace/backups/*-2026-12-08.csv (incl. full ac-helcim-team@ recursion, 993-row dump).

**Full-tenant ac-* gate scan (2026-12-08):** after the first 4 flattens, `ac-mx-owner@`, `ac-mx-sales-*`, `ac-mx-support-*`, `ac-mx-success-*` appear on NO shared-drive ACL tenant-wide — those chains gate nothing now (they only still feed `ac-helcim-team@`, which is why their members can't be stripped blindly). `ac-design-owner@` is fully orphaned as a gate (sole member rferrocasagrande@, now direct organizer on both design drives) → candidate for member-strip/delete. `ac-design-dept@` still gates 4 drives (Design - Department, Design - Asset Library, Design - Public Drive `0AJgBBDJM-ck9Uk9PVA`, and Growth Final Output Files where it is ORGANIZER) — do not retire until PM access is rehomed. `ac-helcim-team@` gates 4 drives: reader on Design - Asset Library, Helcim, Mac OS Updates — **and fileOrganizer (Content manager) on "PGP Keys"** = every employee can edit the company's PGP keys, a probable misconfiguration worth a security ticket before any staff@ swap. Raw scan: /tmp copy not committed; rerun with `gam print shareddriveacls`.

**ac-* chain strip + linkage audit (2026-12-08):** stripped 52 direct user memberships from ac-mx-sales-{reporter,developer,maintainer}, ac-mx-support-{reporter,developer}, ac-design-owner (all users now reached via the anchor groups + direct lead Managers). Group objects and nested group links left intact per user instruction ("don't delete the groups"). Post-strip state: every ac-mx-sales/success/support tier = 0 users; reporter shells keep their 3 nested links (ac-mx-owner + developer + maintainer). ac-design-brand/-product/-systems chains NOT stripped (26 users) — ac-design-dept@ still gates 4 drives (Dept, Asset Library, Public Drive, Growth Final Output Files) and carries the 7 PMs. ac-mx-training-developer@ still holds askosareva + archived cyates (Training drive out of scope). Verified: NO ac-* group is part of team@helcim.com (direct feeders are the 28 newsletter/dept groups incl. design-dept@, legalteam@, mx-dept@); every anchor is correctly nested. ac-helcim-team@ after strip = 164 unique users (17 dropped: 14 sales incl. agibson/dhines/ewilson/pmclellan + ccorpuz, jvu) — those 17 lost Reader on Asset Library/Helcim/Mac OS Updates; baseline vs after lists in backups/ac-helcim-team-members-recursive-2026-12-08.csv + ac-helcim-team-after-2026-12-08.txt. Full per-group user counts: backups/ac-groups-direct-counts-2026-12-08.txt.

**dcardinal-ext@helcim.com deleted (2026-12-08):** the duplicate EXT account for Dagan Cardinal ("Dagan Cardinal (EXT)", OU `/Okta Disabled`, created 2026-12-08 16:29Z — same day as deletion) was suspended then deleted at Abdi's request. The real account `dcardinal@helcim.com` (created 2026-12-04, active) was NOT touched. The earlier 2026-11-12 note about adding `dcardinal-ext` to `dev-dept@` refers to an older incarnation of this EXT account. Google retains deleted users restorable for ~20 days (Admin console → Directory → Users → "Recently deleted"); after that the address is fully reusable. Note: `gam print users query` search index lagged the delete by minutes (still returned the user with suspended=False); verify deletes with `gam info user` → "Does not exist".

**Useful reports:**
```bash
gam print shareddrives          # all shared drives + restrictions
gam print shareddriveacls       # membership/roles per shared drive
gam print users all             # full user directory
gam print groups all
gam print group-members group <group@helcim.com>
gam user <user> print filelist fields id,name,parents   # per-user Drive listing
gam info domain                 # customer ID C02twm3z6, 245 users
```

**Update GAM:** `gam version battlereport` or rerun the installer script from gam-shortn.appspot.com.

**Groups / dynamic groups:** the tenant already runs 10 dynamic groups (`staff@`, `townhall@`, `dg-<department>@` …). Inventory, constraints and the Product-team pilot facts are in the `google-workspace` skill ("Groups landscape"); the department-attribute cleanup list that must be done before building more `dg-*` groups is `Department-Attribute-Cleanup.md` in this folder.

---

## Group emails land in "All Mail" instead of the Inbox

**Symptom:** A member of a Google Group (e.g. `compliance@helcim.com`) is subscribed to "Each email" and is receiving every message, but the messages skip the Inbox and land in All Mail.

**Fix this in the member's own Gmail settings — not in the Group admin panel.** The Group's "Each email" subscription is already correct.

### Cause 1 — You're the sender (most common)

If the member sends messages *to* the group they belong to, Gmail intentionally keeps their own copies out of the Inbox to avoid clutter. Those copies go to Sent and All Mail.

> Google: "To prevent clutter, Gmail doesn't deliver messages that you send to your own alias (or to a Group you belong to) to your inbox."

**Fix — add the group as a "Send mail as" address:**

1. Gmail → Settings (gear) → **See all settings**
2. **Accounts** tab → **Send mail as** → **Add another email address**
3. Enter the group address (e.g. `compliance@helcim.com`) → verify
4. Once registered, Gmail delivers the group copies to the Inbox.

### Cause 2 — A filter is archiving them

If the messages come from *other* senders and still skip the Inbox, a filter is archiving them.

**Fix:**

1. Gmail → Settings → **Filters and Blocked Addresses**
2. Find any rule matching the group address with **"Skip the Inbox (Archive it)"** and remove it.
3. Optionally add a filter: To = group address → **Categorize as Primary** + **Never send it to Spam**, leaving Skip Inbox unchecked.

### How to tell which one it is

Open a few of the All Mail messages and check the sender. From the member themselves → Cause 1. From other people → Cause 2.

**Source:** https://support.google.com/a/answer/1703601

---

## Mail merge blocked: "External recipients not allowed"

**Symptom:** User composes a mail merge (purple banner, `@firstname` tags) and gets "Your administrator has not allowed multi-send to recipients outside the organization."

**Cause:** The **Allow for external recipients** checkbox is **off by default on Enterprise edition**. Mail merge itself is on, but external sending is blocked.

**Fix (Admin console):**

1. admin.google.com → **Apps → Google Workspace → Gmail → User settings**
2. Select the sender's OU in the left panel (do NOT enable org-wide)
3. Pencil icon on the **Mail merge** card → check **Allow for external recipients → Override → Save**
4. Sender hard-reloads Gmail, retries in a few minutes (worst case up to 24h)

**Gotchas:**

- The override only applies if the sender's account is actually in that OU — verify in Directory → Users.
- Limits: 1,500 mail merge recipients/day, 500 external per message, 2,000 unique external/day.
- Unsubscribes are handled by mail merge automatically — always keep the merge in merge mode.

**Helcim config (2026-09-24):** Enabled **Mail merge → Allow for external recipients** as an override on the **Exec No Public Cal** OU only (inherited=off at Helcim Inc. root), for Nic's personal "No Hidden Fees" newsletter send. Long-term recommendation: exec newsletters should move off the corporate domain (e.g. Ghost on nicbeique.com) to protect helcim.com sender reputation.

---

## Group alias can't receive external email (vendor notifications bounce)

**Symptom:** An external sender (bank, vendor, monitoring service) emails a group alias like `dev-payments-team@helcim.com` and the message never reaches members — bounces or vanishes. (ITS-808: JPM notification emails.)

**Cause:** Two settings gate external posting, one per level:

1. **Org level (Admin console):** *Groups for Business → Sharing settings → "Group owners can allow incoming email from outside the organization"* — **unchecked by default**. If off, group owners can't enable external posting at all, and inbound external mail sits in a moderation queue for owner approval.
2. **Group level (Google Groups):** the group's own *Who can post* doesn't include External.

**Fix:**

1. admin.google.com → **Apps → Google Workspace → Groups for Business → Sharing settings** → check **Group owners can allow incoming email from outside the organization** → Save (one-time, org-wide).
2. groups.google.com → open the group → **Group settings → General**:
   - Simple view: set **Who can post = Anyone on the web**.
   - Custom access matrix: check **External** on the **"Who can post"** row only.
3. Leave External **unchecked** for *Who can view conversations* and *Who can view members* — external senders only need to post; they shouldn't see the member list or archive.

**Gotchas:**

- If the External checkboxes are greyed out or missing in group settings, the org-level toggle is off — do step 1 first, then revisit the group.
- Posting by email ≠ membership: external **senders** do NOT need "Group owners can allow external members" — that setting is for adding outsiders as group members. Keep it off.
- Opening a high-traffic team alias to the whole web invites spam/phishing into everyone's inbox. Prefer a **dedicated vendor alias** (e.g. `jpm-notifications@helcim.com`) with external posting on, and keep the team alias internal-only.
- Group-level changes apply on Save; org-level sharing changes can take a few minutes to propagate.

**Helcim config (2026-09-24, ITS-808):** Org-level sharing toggle already on (External boxes editable in group settings). Payments team needed JPM settlement/notification emails delivered to the whole team — fix is checking **Who can post → External** for `dev-payments-team@helcim.com` (or spinning up a dedicated vendor alias if opening the team alias proves too spammy).

---

## Chrome Web Store publisher (fuzz@helcim.com)

The Workspace service account **`fuzz@helcim.com`** (Helcim Fuzz) is Helcim's Chrome Web Store publisher. It owns two private (domain-restricted) extensions used by Trust & Safety / Credit Risk: **Autogenerating EDD Note Builder** and **Credit Risk EDD Note Builder**.

Full details — item IDs, update procedure, packaging gotchas — live in **`runbooks/chrome-extensions/README.md`**.

Key reminders:

- Dashboard: https://chrome.google.com/webstore/devconsole (sign in as `fuzz@helcim.com`, publisher `fuzz`) — this is NOT Google Play.
- Uploads need `manifest.json` at the **zip root** (Drive folder downloads nest it — repackage) and a version **higher** than the published one.
- Last update: 2026-09-29, Autogenerating EDD Note Builder 0.0.0.1 → 0.0.2.

---

## Google Chat via GAM7 (set up 2026-11-06)

> **Figma service account for Mr. Meeseeks agent fleet (2026-12-09, PENG/Platform ask):** created Workspace user `meeseeks@helcim.com` ("Mr. Meeseeks", OU `/Helcim Bot`, gal off, title "Automation Service Account", Google ID 104807343062628962685). License auto-assigned fine this time (ES pool had room — contrast bcurrie-admin gotcha). Recipe: `gam create user meeseeks@helcim.com firstname "Mr." lastname "Meeseeks" password "<explicit>" changepassword off org "/Helcim Bot" gal off organization title "Automation Service Account" customtype custom primary`. 2SV enforced but NOT enrolled — first login must enroll (store TOTP in the 1Password item). Login credentials live in 1Password IT vault item "Figma - Mr. Meeseeks (meeseeks@helcim.com)" (`zp5q332vnk7qkixal5iciao46y`). Figma is NOT in Okta (checked `GET /api/v1/apps?q=Figma` 2026-12-09 — no app; ITSP-93 SCIM never landed), so Figma login is via Google SSO + Figma admin console seat management, no Okta step. Remaining is browser-only: sign in as the account, enroll TOTP, Helcim Figma org picks up @helcim.com login, set seat to Full (paid), add to needed teams, mint PAT (90-day max expiry, rotation calendar mandatory), verify via `/v1/me`, store PAT in the same 1Password item, deliver to Anthony Thomasson. Gotcha: new Google-users do NOT appear in Figma Admin → People until invited (Admin → People → "Invite users" button, top right) or after their first Figma login — don't expect auto-provisioning.

A Chat app named **GAM** (App ID / project number `604434694659`) is now configured on the `it-services-474319` GCP project — required before ANY Chat write/admin API call works. Config: not a Workspace add-on, all interactive features off (no 1:1, no join spaces, no commands), Cloud Pub/Sub topic `projects/it-services-474319/topics/no-topic` (inert, GAM doesn't listen), visibility limited (unchecked domain-wide), Markdown syntax, error logging on. Read-only Chat calls worked without this; writes (`delete chatmember`, `print chatspaces`, `info chatspace` bot-context) fail with "Google Chat app not found" until the app exists.

**Working commands:**
```bash
gam user <user> show chatsearchmessages keywords "<text>"     # find messages/space
gam user <user> info chatspace spaces/<id>                    # space details
gam user <user> info chatspacedm <otherUser@helcim.com>       # resolve a DM space
gam user <user> show chatmembers spaces/<id>                  # members
gam user <admin> delete chatmember asadmin spaces/<id> user <member>   # spaces only
```

**Platform limitation (verified 2026-11-06):** Chat API **cannot delete human memberships in 1:1 DIRECT_MESSAGE spaces** — error: "Can't delete human user memberships in direct messages between human users or with an app." This applies both as admin (`asadmin`) and as the member. Membership removal only works on named/group spaces. For cleanup of an unwanted 1:1 DM, the user must Hide conversation and/or Block the other account in the Chat UI. (Observed case: Valentyna Ryzha's DM `spaces/54yuXqAAAAE` with service account `design@helcim.com`/Frosty Design — could not be removed via API.)

---

## Calendar meeting-room delegation via GAM (2026-11-06)

Helcim has 15 Calendar resources (`gam print resources`): conference rooms Pepper/Glacier/Lemonade/Midnight/Grape, phone booths Cherry/Kiwi/Peach/Lime/Blueberry/Tangerine, meeting spaces (Common Couch, Dev Meeting Table, Blurple), plus the "Recruitment Event Calendar".

**Grant a coordinator (e.g. recruiter/EA managing interviews+onboardings) the power to edit/move room bookings:** add a calendar ACL on the resource calendars. Roles: `reader|writer|editor|owner` — `editor` and `writer` both map to "Make changes to events" (API emits Role: writer); `owner` = "Make changes and manage sharing" (grants sharing power too — only give if they must hand access to others).

```bash
gam resources "<resourceId1>,<resourceId2>,..." create|add acls editor user:<someone@helcim.com> sendnotifications false
gam resources "<ids>" print acls            # verify
gam resources "<ids>" delete acls user:<someone@helcim.com>   # revoke
```

Note: `gam resources all ...` is NOT valid — pass the comma-separated resourceId list. Use `sendnotifications false` or the grantee gets one email per room.

**Post-ABT timezone ghosting (found 2026-11-06):** Alberta switched to permanent ABT (UTC-6) Nov 1, 2026. Recurring events created pre-switch carry legacy offsets; moving an instance on a device with a stale tz database writes a **dangling exception** (originalStartTime mismatches the post-switch expansion), leaving the original occurrence alive — visible case: design's "Peer Review 1" biweekly 11:00 on Lemonade keeps the 11:00 hold even after its visible noon move, so the room still declines new 11:00 bookings (can't be force-accepted; rooms won't override "conflicted" responses). Separately observed `csanderson@helcim.com` test bookings that cross ~11:15 ABT on Fri 2026-11-13 being **declined by ALL conference rooms with zero visible occupants** — no blocker found in room calendars; track as unresolved tenant-level anomaly (something day-specific to Nov 13; Tue Nov 17 and 10:00/short bookings on Friday accepted fine). Don't trust zero-conflict declines during a tz transition; probe empirically with test bookings (`addevent` + delete with `sendupdates none doit`).

**Meet hardware clock 1 hour behind after ABT (fixed 2026-11-24, Grape):** Fleet = 5 devices: 4× **Logitech Rally Bar Mini** (Blurple, Grape, Lemonade, +1) and 1× CTL ChromeOS unit (Glacier). Google documents that the Admin console **Time zone policy is NOT supported on Android Meet devices** (Rally Bar / Poly) — it's honoured only by the ChromeOS unit; the console's Device information → Time zone merely echoes what the Logitech has set (Grape reported `America/Cambridge_Bay` = Mountain w/ DST → UTC-7). Toggling/re-saving the OU policy, reboots, and CollabOS updates all did nothing. On the Tap the Logitech menu (**⋮ → Settings → Device settings**, unlocked by the Google-managed **Room settings password**: Devices → Google Meet hardware → Devices → \<room\> → Device settings card → Room settings password → Edit → Show Password — not the Meet room code, not in the OU Settings page, not reachable via GAM) shows **System → Regional Settings → Time zone greyed out** (locked by the Meet service provider) even with "Setup automatically" off. **What worked: Local Network Access (LNA) web UI.** On the Tap: System → More Settings → **Local Network Access → ON** (note credentials shown) → from a Mac on the office LAN open `https://<device IP>` (Grape = 192.168.11.199, IP is on the Admin console device page) → accept self-signed cert → login `admin` / **last 5 chars of hostname** (Grape hostname `RallyBarM-25122`) → forced to set a new password (store in IT vault; LNA auto-disables if default pw not changed within 48 h, or after 10 bad logins) → **System → Regional Settings → Time zone** is editable here → set to **Central Standard Time** (clock jumped 11:05 → 12:05). Caveats: (1) "Central Standard Time" in CollabOS = Winnipeg/Chicago with DST → will be UTC-5 (1 h *ahead*) from 2027-03-14 unless a Regina/Saskatchewan entry exists or Logitech ships ABT-aware tzdata — re-check in March; (2) leave **"Setup automatically" OFF** — it is tz auto-detect only and is broken on this firmware (Blurple with it ON showed "Central Standard Time" but ran 1 h *ahead*, i.e. applied UTC-5); NTP is the separate **Internet time → Auto-configuration** toggle further down, keep that ON so the clock still syncs. Transient: the room shows "Application load failure" in the Admin device list while CollabOS settings are open/updating. Repeat via LNA on each Rally Bar whose Time zone column shows `America/Edmonton` / `America/Cambridge_Bay`.

**Logitech Sync / vendor contacts:** a Sync org named "Helcim" already exists at sync.logitech.com — owner is **Marcos Morais (mmorais@helcim.com)** (ran the May 2025 Rally Bar Mini rollout; Logitech ticket 15428658; gets Sync/CollabOS release mail). Ask him for Org Admin rather than creating a duplicate org. Logitech account contacts from that rollout: Mat Renaud (mrenaud@logitech.com), Lynnette Whitfield (lwhitfield@logitech.com). No Helcim user has a Google OAuth grant to Logitech (checked `gam all users print tokens`), so Sync was created with email+password.

Granted 2026-11-06: **csanderson@helcim.com = editor ("Make changes to events") on all 15 resource calendars** (request: be able to shuffle rooms for interviews/onboardings). How she uses it: add the room calendars via Calendar → Other calendars → Browse resources; with editor rights she can open any booked room event, remove/swap the room, or create bookings directly on a room calendar.

**Moving a room booking via GAM7 (verified 2026-12-01, Glacier cleared for DR test):** edit the event on the ORGANIZER's calendar, not the room's. Resource calendar event copies are NOT writable via API — both `gam calendar <resourceEmail> update events ...` and `gam user X update events <resourceEmail> ...` return `Forbidden`, even with an owner ACL on the resource calendar. Working recipe (single instance of a recurring event):

```bash
gam calendar <organizer@helcim.com> update events id <seriesId>_20261209T150000Z \
  removeresource <oldResourceId> resource <newResourceId> sendupdates all
```

- Patching an instance ID that isn't detached yet creates a clean exception (verified post-ABT) as long as the instance ID matches the post-switch expansion (timezone-safe). The old room's copy flips to `cancelled` within ~1 min; the tombstone shows a 1999 placeholder date — confirm by re-printing the old room's events for the day. The new room accepts if free. Verify BOTH room calendars after.
- Resource numeric IDs needed for `resource`/`removeresource`: Glacier=17660853613, Pepper=16576866467, Lemonade=5717040735, Midnight=5893587319, Grape=5995021576. Floors: 3rd floor ("Meeting Area-3-Third Floor") = Pepper + Glacier ONLY; 4th floor = Lemonade/Midnight/Grape.
- **EXDATE tombstones existing overrides:** adding `EXDATE:<date>Z` to a master's recurrence for a date that already has a detached override (someone edited "this event only") CANCELS the override, wiping that occurrence from everyone's calendar (observed 2026-12-01: SLT Finance Dec-9 "this event only" exception died when the ghost fix added EXDATE to the master). The override cannot be revived — recreate the occurrence as a NEW standalone event (`gam calendar <organizer> create event ... attendee ... googlemeet sendupdates all`) with the same time/location text/attendees. Goal: ghost hold gone from room + occurrence still on calendars.
- Ghost-hold fix pattern (room shows event confirmed after organizer already moved an instance): add EXDATE to the master on the ORGANIZER's calendar (`gam calendar <organizer> update events id <seriesId> recurrence "RRULE:<unchanged>" recurrence "EXDATE:<occurrenceDate>Z" sendupdates none`), then re-create the intended standalone. Don't fight the room copy directly.

**Cutting an account off Chat (verified 2026-11-06)** Chat service status is Admin-console only (Apps → Google Workspace → Google Chat → Service status), settable per OU — GAM cannot toggle it. Pattern used for `design@helcim.com`: created OU `/Helcim Service Accounts/Chat Disabled` ("Chat Disabled" = service accounts with Chat turned off; do NOT move humans there), moved the account with `gam create org` + `gam update user <user> ou ...`, then set Google Chat Service status = OFF for that OU in the console. Effect: account can't sign in to Chat, disappears from the Chat picker, and new messages to it are refused; existing DM history stays visible to the other party. The parent OU `/Helcim Service Accounts` has 46 accounts incl. functional shared inboxes (help@, success@, finance@) — do NOT turn Chat off OU-wide without confirming nobody signs into those mailboxes directly.

## Shared Drive folder "not updating for the team, only for the uploader" (diagnosed 2026-11-20)

Report (Darcy Hume): "Trust and Safety > Chargebacks > To Enter" not updating for the team, only for Mariana. Recurring complaint.

Verified healthy server-side — diagnosis was client-side (Drive for desktop cache/streaming or stale view), NOT permissions:

- Drive: `Trust and Safety` = `0AAKnzeXubdMjUk9PVA`; `Chargebacks` = `11R98Hvt-HTeg5kOtB_IJNMXdwqgBNv0J`; `TO ENTER` = `1I946RpCj0SFk2foUzUnQm2zR2Miodxmx` (note name is ALL CAPS — grep `Enter` alone won't match). Only ONE "TO ENTER" exists in the drive; Mariana has no duplicate in My Drive.
- Folder ACLs: inheritance ON, no limited-access flag (`inheritedpermissionsdisabled` not set); all drives members incl. `ac-ts-dept@` (→ ac-ts-fraud/creditrisk → reporter groups) have Content manager. Direct extra grants on the folder: dhume (fileOrganizer), pmashhadi (writer via parent), aobsiye (writer).
- Mariana Rosa = `mrosa@helcim.com`, member via ac-ts-fraud-reporter. Her latest uploads (2026-11-17, naming pattern `<caseId>0100 ... .pdf`) land in the shared drive correctly。
- Proof-of-health test: list direct children of the folder as a manager AND as a group-only member and diff IDs:
  ```bash
  gam user mjunioread@helcim.com print filelist select <folderId> depth 0 fields id,name,modifiedtime > mgr.csv
  gam user rfournier@helcim.com print filelist select <folderId> depth 0 fields id,name,modifiedtime > member.csv
  ```
  Both returned the same 46 items → no hidden items, no per-user ACL divergence.

Action for end users when this recurs: confirm on drive.google.com web first (server truth). If web shows the new files, the problem is that user's Google Drive for desktop — check its sync status, quit/restart, or sign out/in. If web also misses files, then re-check folder ACLs for a newly flipped limited-access flag.

**Recurred + resolved 2026-11-25 (mrosa uploads invisible to the team again):** menu-bar app showed "Up to date / Synced" while her uploads weren't visible to T&S. **Fix that worked this time: sign OUT of Drive for desktop on her Mac, then sign back in** — forces a cache + membership re-enumeration. Pending uploads resumed and the team could see the files. Try this before ACL forensics; the 11-20 server-side verification above still holds. Note the desktop app talks to the macOS File Provider: if Finder's "Google Drive" location or `~/Library/CloudStorage/GoogleDrive-*` is missing entirely, the FP domain isn't mounted — sign out/in re-registers it (`fileproviderctl dump` shows whether a Google Drive domain exists under `com.google.drivefs.fpext`). After re-login the folder uploads flushed and landed correctly in TO ENTER (verified same-day in folder listing; folder unmodified ACL-wise). Follow-up confusion to expect: the uploader "can't find the folder in Finder" — the re-login resets their Finder view and shared drives are NOT under "My Drive": Finder path is **Google Drive → Shared drives → Trust and Safety → Chargebacks → TO ENTER**; quickest re-entry is the Drive status window's **"Open Drive folder"** button, then drag the folder into Finder sidebar Favorites. If the Google Drive location is absent from the sidebar, enable Finder → Settings → Sidebar → Cloud Storage.

## Gmail delegation for holiday/absence cover (set 2026-11-26)

`knako@helcim.com` (Kris Nako) → delegate `bcarron@helcim.com` (Brandon Carron, his manager) so Brandon can read/reply from Kris's inbox while Kris is on holiday. Done admin-side via GAM, no verification email needed:

```bash
gam user <mailbox@helcim.com> delegate to <delegate@helcim.com>
gam user <mailbox@helcim.com> print delegates   # verify — expect delegationStatus: accepted
```

Remove when back: `gam user <mailbox@helcim.com> delete delegate <delegate@helcim.com>`.

**Shared-inbox access = delegates, not groups (2026-12-01):** functional mailboxes like `chargebacks@helcim.com` ("Helcim Chargebacks", OU `/Helcim Service Accounts`) grant access purely via Gmail delegation — no group fronts them. Granting a new person = `gam user chargebacks@helcim.com add delegate <newuser@helcim.com>`, which is how JSM "Editor" role requests on a Gmail inbox should be fulfilled. Added `ihryha@helcim.com` this day; delegate list was mrosa, tlyons, nbeique, cbrown, jschmidt, rfournier, dhume, lcabatuando, jraza + ihryha. When someone leaves, remove them here too — Delegates are invisible in group audits.

Alternatives not used here: admin Gmail routing rule ("Also deliver to" in Apps → Google Workspace → Gmail → Routing) copies every message into the manager's own inbox; user-level Gmail forwarding requires a verification code sent to the destination. Delegation is cleanest for absence cover — mail flow is unchanged and the delegate opens the mailbox from their own account avatar menu.

## Converting an alias to a standalone mailbox (dcardinal-ext case, 2026-12-08)

Needed so Dagan Cardinal could log in directly to an `dcardinal-ext@helcim.com` mailbox (e.g. to receive fresh 1Password reset mail). Steps that worked, in order:

```bash
gam user dcardinal-ext@helcim.com delete alias          # GAM7 syntax: alias ADDRESS as the user arg, bare "delete alias" — "gam user <primary> delete alias <alias>" is REJECTED (Extra argument). Deleting the alias auto-removes its .test-google-a.com non-editable alias too.
gam create user dcardinal-ext@helcim.com firstname "Dagan" lastname "Cardinal (EXT)" password "<temp>" changepassword on org "/Okta Disabled"
```

- **`/Okta Disabled`** is the OU for accounts excluded from Okta provisioning (children: `/Okta Disabled/Offboarded`, `/Okta Disabled/Pre-Onboarded`) — put ext/temp/non-Okta accounts there.
- New users get **Enterprise Standard + Cloud Identity Free auto-licensed** without an explicit `add license` call — but always verify `gam info user` before assuming Gmail will work, and check `Mailbox is setup: True`.
- Verify the routing flip end-to-end: send a test TO the new address from another user, then confirm `gam user <newuser> print messages query "in:inbox"` shows it AND `gam user <primary> print messages query "to:<alias> in:inbox"` shows nothing new (ignore Sent-folder copies in `in:anywhere` results — the sender's own Sent copy matches `to:` queries).

Removed the alias mid-morning 2026-12-08; pre-removal deliveries to the alias (Dec 4 calendar invite, a Confluence invite sent minutes before removal) remain in Dagan's main mailbox history. Temp password handed to Abdi to pass to Dagan verbally — never commit it here.

## Recreating a departed employee's mailbox for portal password recovery (kellergodt case, 2026-12-08)

Tanner Litwin needed the password-reset email for a partnership portal registered years ago under Kyle Ellergodt (`kellergodt@helcim.com`). No such user, alias, or spelling variant existed in the tenant — the account had been fully deleted (deleted-user restore only works within 20 days), so mail to that address was bouncing. Fix = recreate the mailbox with a temp password, hand over for the reset link:

```bash
gam create user kellergodt@helcim.com firstname "Helcim" lastname "Kellergodt" password "<temp>" changepassword on org "/Okta Disabled"
```

- First name **`Helcim`** is the service-account convention — required here so the recreated identity does NOT match the `staff@`/`townhall@` dynamic-group rule (`given_name != 'Helcim'`) and get Shared drive / all-staff list access. Verified `Groups: (0)` after creation.
- Old mail is gone for good — reset links must be RE-TRIGGERED after recreation; anything sent before the mailbox existed bounced at the sender.
- Verified end-to-end same day: `gam info user` (OU `/Okta Disabled`, `Mailbox is setup: True`, auto-licensed Ent Standard + Cloud Identity Free) + test send from aobsiye@ confirmed in inbox.

## Diagnosing "alias not receiving mail" (dcardinal-ext case, 2026-12-07)

Complaint: mail to `dcardinal-ext@helcim.com` (alias of `dcardinal@helcim.com`, account created 2026-12-04) "not received", alias confirmed set. Procedure that proved the alias healthy:

```bash
gam info user <user>                          # confirm alias listed under Email Aliases; not a separate user/group
gam user <user> show filters                  # 0 filters here; also: show forward (disabled), delegates
gam user <user> print messages query "to:<alias> in:anywhere"   # includes Spam/Trash — plain Gmail search hides them
gam user <user> sendemail to <alias> subject "..." message "..."# live delivery test
gam user <user> print messages query "to:<alias>"               # re-run; plain query (no in:anywhere) proves it landed outside Spam/Trash
```

Findings: alias correct since account creation, live test delivered to inbox in seconds, and the mailbox had only ever received ONE message to the alias (a calendar invite) → nothing was being delivered and lost; the failure was sender-side (senders mailed the alias before the account existed / cached bad autocomplete / expected mismatch). Key facts: alias mail lands in the SAME inbox as the primary with no visual distinction — offer a filter+label on `to:<alias>` if the user wants it highlighted. GAM cannot read Admin console **Email Log Search** (Reports → Email log search) — if senders claim sent-without-bounce, check a sender+timestamp pair there; also check Apps → Google Workspace → Gmail → Routing/Compliance for rules matching the address. MX for helcim.com points straight at Google (verified `dig MX helcim.com +short`), no inbound gateway in the path.
