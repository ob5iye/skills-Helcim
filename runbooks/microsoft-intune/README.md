# Microsoft Intune (Windows fleet) — knowledge base

Windows/Intune side of the Helcim fleet. Macs live in Jamf (`zero-touch/`,
`hacks/helcim-zero-touch/`); Windows lives here. Intune admin center:
`intune.microsoft.com`.

## Environment facts (verified 2026-10-07)

**Compliance policies (Windows 10 and later):**

| Policy | Purpose | Key settings | Assignment |
|---|---|---|---|
| Default Device Compliance Policy | Intune built-in baseline | — | all |
| Default Windows 10 Compliance Policy (All devices) | Main baseline | BitLocker, Secure Boot, Code Integrity, encryption, firewall required; password: block simple, at-least-alphanumeric, **2 non-alphanumeric chars**, **min 12**, history **5**, expiry 41 days, idle lock 15 min | `Device\Production`; mark noncompliant **immediately** |
| Screen Lock Compliance Policy | **Vanta task — do not delete** (audit evidence) | password-to-unlock Required, inactivity 15 min only | devices |

Compliance policies are **measurement-only** — they never configure anything.
Overlap between them is fine as long as measured values don't contradict.

**Configuration profiles that touch DeviceLock CSP (the password knobs):**

- `Device Lock` (Settings catalog, created 2025-06-25) — **sole owner of device
  password enforcement going forward.** Device Password Enabled, no simple
  passwords, "Password/Numeric PIN/Alphanumeric PIN required", expiry 0,
  history **5**, max failed attempts 10, inactivity 15, min length 12.
- `Password Restrictions` (Device restrictions, created 2023-04-05) — **password
  category stripped 2026-10-07** to end the CSP conflict. Kept: Windows Hello
  device authentication Allow + Preferred Microsoft Entra tenant domain
  `helcim.com`. Edge Legacy (v45) section is dead-weight junk.
- `Hello Profile` (Identity protection, 2021) — Windows Hello PIN complexity;
  third place a password/PIN collision can originate from.

## Case file: "You need a more complex type of password" (2026-10-07)

**Symptom:** Company Portal → Check access → nag "you need a more complex type
of password"; device shown Non-compliant even though the user's password met
every rule.

**Root cause:** NOT the user's password. The compliance policy
`Default Windows 10 Compliance Policy` showed state **Conflict** (not "Not
compliant") on exactly one setting: `Require password type`. Cause: two
configuration profiles owned the same DeviceLock CSP nodes with different
values — old `Password Restrictions` (2023) vs new `Device Lock` settings
catalog (2025), most visibly password history 6 vs 4. Intune pinned the blame
on the newer settings-catalog profile: `Device Lock` fleet status was
**Succeeded 0 / Conflict 36** — the fix was fleet-wide, not per-device.
With "mark noncompliant immediately", the stuck Conflict instantly flagged
devices noncompliant, and Company Portal surfaced it as the generic
password-complexity nag.

**Fix:**
1. `Device Lock` profile: set `Device Password History` 4 → 5 (now matches the
   compliance policy). Nothing else changed.
2. `Password Restrictions` profile → Password category → set to Not configured:
   Require, min length, sign-in failures, inactivity, prevent-reuse, simple
   passwords. Kept Hello auth + preferred tenant domain (no overlap).

**Verify:** device Sync (Settings → Access work or school → Info → Sync) →
Company Portal → Check access → compliance flips Conflict → Compliant;
`Device Lock` conflict count drains 36 → 0 as machines check in. Spot-check a
couple of Production devices before calling it done.

## Microsoft 365 Business Standard → E3 (no Teams) migration (2026-10-07)

- Entra assigned security group `lic-m365-e3` has 31 members; the group is assigned **Microsoft 365 E3 (no Teams)**. This includes the Microsoft 365 desktop apps and Intune Plan 1; Intune Plan 2 is a separate add-on.
- The 30-person Business Standard (no Teams) export was used to add 29 new members via Microsoft Graph (one was already a member); Connor was already in the group. The Entra bulk-import UI rejected both the original license export and a converted CSV with a generic submission error.
- Group licensing initially reported `MutuallyExclusiveViolation` / "Conflicting services" for 30 users with direct Business Standard. Do not assume a long delay is merely portal caching: inspect a user's `licenseAssignmentStates` and the product's **Errors & issues** page. The pilot who did not have Business Standard had already received E3 while still holding standalone Intune Plan 1, so **Intune Plan 1 was not proven to be the conflict**.
- Direct Business Standard assignments were removed during the cutover (manual batches, then the remaining users via Graph). The E3 error count subsequently cleared **without a successful manual reprocess API call**. Final admin-center screenshots: **31/45 E3 assigned; licensing errors 0; members without licenses 0; Business Standard 0/33 assigned**. The product totals confirm the license cutover; spot-check a few users to confirm E3 is inherited from `lic-m365-e3` and key Office/Intune workflows still work.
- **Do not bulk-remove standalone Intune Plan 1**: only some holders are in the E3 group. Keep existing Intune Plan 1 and Plan 2 assignments until each affected user's coverage and the original assignment source have been checked. In particular, do not remove licensing from critical users merely to clear an E3 conflict when the pilot demonstrates Intune Plan 1 can coexist.
- No Azure subscription was available for Cloud Shell; Microsoft Graph PowerShell ran locally on macOS with delegated device-code sign-in. The tenant's E3 SKU part number is `Microsoft_365_E3_(no_Teams)` (not `SPE_E3`); use the SKU ID returned by Graph rather than assuming a generic E3 part number. Authentication failures and failed Graph commands are **not** evidence that a licensing operation completed.

### License state 2026-10-30 — POOL EXHAUSTED

- `lic-m365-e3` group grown to **43 direct members** (was 31 at cutover).
- Subscription blade shows **45/45 assigned — zero licenses free**. The 45/45 total is **group + direct assignments combined**, NOT the group alone; direct E3 assignments exist for at least Corey Jackson, Kimberly Vejvoda, Mike Delamont. A "43 members vs 45/45" discrepancy is expected math, not a sync failure (43 + 3 direct − overlap, or 42 licensed + 1 error + 3 direct).
- Errors & Issues (1) = **Tania Lyons (`tlyons@helcim.com`) — InsufficientLicenses, unlicensed 5–30 days**. Exact math confirmed: 42 group-licensed (43 members − Tania) + 3 direct (Corey Jackson, Kimberly Vejvoda, Mike Delamont) = 45/45, no duplicate counting. Portal **Reprocess keeps failing** because 0 seats are free; it cannot self-heal until a license is purchased or reclaimed.
- Tania holds **standalone Intune Plan 1** (from the kept Plan-1 cohort), so her **device management/Intune still works** — she only lacks the E3 workloads (Office apps, Exchange mailbox, OneDrive/SharePoint).
- Group licensing is near-real-time; no force-sync exists. After a seat frees: Errors & Issues page → **Reprocess** (or it re-evaluates on its own), or re-POST the same `assignLicense` via Graph.
- **Action needed**: buy ≥1 more E3 seat (current subscription "Sep 29, 2026, 45 purchased") or reclaim one from a departed/unneeded holder, then reprocess Tania. Every new `lic-m365-e3` member will land in Errors & Issues until then.

## BitLocker recovery key lookup by Key ID (2026-11-04)

Keys escrow to the **Entra device object**, not Intune — a laptop can be
missing from Intune's Windows devices list and still have its key in the
tenant. Lookup path:

1. Fastest GUI: entra.microsoft.com → **Devices → Recovery keys** → paste the
   Key ID (GUID from the laptop's BitLocker screen).
2. Graph (works on macOS, plain python3 + device-code flow, no pwsh needed):
   ```
   GET https://graph.microsoft.com/v1.0/informationProtection/bitlocker/recoveryKeys/{keyId}?$select=key
   ```
   with delegated scope `BitLockerKey.Read.All`.

Gotchas learned live:

- **`$select` must list `key` ALONE** — `?$select=key,id,createdDateTime`
  silently returns metadata with no key. Took four attempts to isolate.
- Require a device-like `User-Agent` header (e.g. `Dsreg/10.0 (Windows
  10.0.19043.1466)`) per docs; we sent one throughout, so the $select quirk
  was the real blocker.
- A **deleted Entra device leaves an orphaned key record** that still reads
  fine via the above GET — the device page and registeredOwners 404, but the
  key value is retrievable. Device name then has to come from elsewhere
  (serial, user report).
- Case file: Lenovo laptop (key `118E2ED5-…`, escrowed 2025-01-15) absent
  from Intune + Entra; key recovered via Graph. Follow-up: after unlock,
  re-enroll/re-escrow so the key maps to a live device.

## Device lookup by serial number (2026-11-30)

Serials are not searchable in the Intune/Entra portals by name — use Graph.
`find-device-by-serial.py <serial>` (plain python3 stdlib, device-code flow,
scopes `DeviceManagementManagedDevices.Read.All` + `Device.Read.All`) matches
Intune `managedDevices.serialNumber` first, then scans Entra device
`physicalIds` (where Autopilot serials live). Verified live: serial
`0F00WU222443FB` → `NBEIQUE-SURF5` (Surface Laptop 5, Nicolas Beique).
Gotcha: URL-encode the `$filter` query string — raw spaces in `eq '...'`
crash urllib on macOS python 3.9.

## Entra user creation + role assignment via Graph (2026-12-04)

`create-admin-user.py` (device-code flow, same public Graph PowerShell client as
`find-device-by-serial.py`, scopes `User.ReadWrite.All` +
`RoleManagement.ReadWrite.Directory`): creates a cloud-only Entra user with
force-password-change, writes the generated initial password to
`~/Desktop/<nick>-initial-password.txt` (0600, never printed), then assigns
directory roles by display name. Aborts if the UPN exists.

Usage: `python3 create-admin-user.py adminX@helcim.com "Name (Admin)"` — edit
the `ROLES` list at the top. No PtH/PIM: this grants **permanent active
roles**, not eligible.

`get-user-permissions.py <upn>` (same auth pattern, scopes `User.Read.All` +
`RoleManagement.Read.Directory` + `GroupMember.Read.All`): prints an account's
active directory roles (with scope), group memberships, license count, and
enabled state. 2026-12-04 baseline: `adminaobsiye@helcim.com` holds Global
Administrator, Global Reader, User Admin, Intune Admin, Windows 365 Admin,
Entra-Joined Device Local Admin; groups All Company + Finance; no licenses.
Device-code UX gotcha: entering the code then dismissing the "Are you trying
to sign in to Microsoft Graph PowerShell?" screen surfaces as AADSTS90135 /
"That code didn't work" on resubmit — the user must click Continue.

Created 2026-12-04: `adminbcurrie@helcim.com` (Brendon Currie admin account;
id `0ebbbfd9-fb5c-448b-b124-7f6ec8678779`) with **User Administrator** +
**Intune Administrator** roles, requested by Abdi. Later same day, staged-rollout
decision by Abdi: also granted **Windows 365 Administrator** + **Azure AD Joined
Device Local Administrator** via `assign-roles.py`; **Global Reader deliberately
withheld** (read-everything incl. audit/sign-in logs and role membership — not
needed for his user/group/device work) and **no Global Administrator**.

`assign-roles.py <upn> "Role" [...]` (same auth pattern, scope
`RoleManagement.ReadWrite.Directory`): assigns directory roles by display
name, skipping ones the user already holds.

Entra role-visibility fact (blocks "hide the GA list" plans): there is no way
to conceal directory role assignments — any tenant user can browse Roles and
administrators in entra.microsoft.com. Staged onboarding can limit what a new
admin can DO, not what they can SEE.

## Hard-won rules

- **ONE owner per CSP area.** Never let a Device restrictions template profile
  and a Settings catalog profile both configure DeviceLock (or any same-node
  area). Conflict reporting blames the newer settings-catalog profile while the
  old template profile looks "Succeeded".
- **Conflict ≠ Not compliant.** Intune refuses to evaluate a conflicted
  setting; with immediate-marking the device goes noncompliant and the
  user-facing remediation text is misleading generic advice.
- **Fastest diagnostic:** device page → Device compliance → *click the policy
  name* → per-setting view shows the exact Conflict/NotApplicable row. Then
  device page → Device configuration → click Conflict profiles for the
  colliding pair.
- Password evaluations (min length, complexity, history) measure the **local
  sign-in credential**. If a password was changed via web/Okta while the
  device was offline, sign in once with the new password on the device before
  re-running Check access.
- **Never paste live passwords in AI chats/tickets** — treat as exposed and
  rotate. (Happened during this incident too.)

## Related

- `runbooks/laptop-compliance/` — Jira structure plan (ITSP epics)
- `runbooks/zero-touch/` + `hacks/helcim-zero-touch/` — Mac side (Jamf, PSSO)
