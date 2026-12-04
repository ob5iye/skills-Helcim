# Pending Items — open actions, ordered by urgency

## Security (do first)

1. **Rotate `jamf-ldap@helcim.com` password** — exposed in chat during Aug-21 troubleshooting. Steps: Okta reset → update Jamf LDAP server password field. Then delete/deactivate the dead GSP "LDAP Service Accounts [No MFA]" policy (it grants password-only interactive sessions to that account as long as the password is stale).
2. **API token hygiene** — 2026-10-16: the original 2026-09-01 `psso-onboarding` token was already gone from the console (silent delete → E0000011). Recreated 2026-10-16; zone-restriction attempt self-rejected the caller (no Office Egress zone exists — see catalog #31) so it's **Any IP for now**. TODO: create "Office Egress" IP zone (Security → Networks) → restrict token to it → re-verify from office. **Office egress candidate: `162.217.233.210`** (C7RQFYWHYG check-in 2026-10-16; also Zach U. sign-in IP Sep-28) — confirm with `curl ifconfig.me` from an office Mac before committing the zone. A 2026-10-16 token string was pasted in chat and then REUSED live (zone flipped to Any IP) to set Sue's password — the exposed string is a **proven-working password-set token and must be rotated out today**: delete → recreate via `read -s` → update 1Password. Helper script delivered 2026-10-16: `tools/psso-setpass.sh` (token in macOS Keychain via `--set-token`, generates policy-compliant passwords). **Rotation flow is now concrete:** delete the exposed token → create the final one → `psso-setpass.sh --set-token` once → done.
3. Netskope enrollment tokens appeared in screenshots/shared output — low sensitivity, treat as internal.
3b. **ROTATE BOTH API CREDENTIALS EXPOSED IN CHAT ON 2026-10-20 (same day, non-negotiable):** (a) ~~Okta SSWS `psso-onboarding`~~ **SELF-RESOLVED 2026-11-25:** Okta auto-revoked the token after 30 days idle (System Log `api.token.revoke`, Actor = SystemPrincipal — no human involved; confirmed 2026-11-27 via E0000011). Exposed string is now dead. Replacement flow executed 2026-11-27: fresh `psso-onboarding` token created (Any IP) → `psso-setpass.sh --set-token` → verified live (set nbogale's password). New token will auto-revoke again if idle 30 days — recreate on demand; (b) **Jamf API client `devin-psso`** (client ID + secret pasted in chat) → Settings → API Roles & Clients → client → *Generate client secret* (invalidates the old one) → `security add-generic-password -U -a jamf -s jamf-api-client-secret -w '<new>'`. Role `Automation-Psso` is narrow (profiles/PreStage/computers/static groups) — add *Read Smart Computer Groups* if API work continues.

## New-MacBook fleet intake (started 2026-11-30)

5e. **Serials manually added to ABM via the Apple Configurator iPhone app** (purchased outside an ABM-linked reseller — never would have auto-deposited). **Status 2026-12-01:** HL7X7R0239 (MBP 14" M6, added 11-30) = **OKTA-READY** (PreStage Assigned, booted clean, shelved at the Okta sign-in pane awaiting its hire); MPM0445R6X (added 12-01) = **OKTA-READY** (same); H67JH14FXX (added 12-01) = **OKTA-READY** (same); FGKQ2JLKX2 (MacBook Air, added 12-01) = **OKTA-READY** (same); LNP771JNHP (added + Okta-ready 12-01); D16Q66G2RT (added + Okta-ready 12-01); D4MVNC4G56 (added 12-01) = in ABM, needs Jamf MDM Server assign → PSSO-Sandbox scope → Assigned → boot; **HTXJ546F2G (MBP 14" M6)** = **OKTA-READY** (had hit the #16 trap — first boot finished Setup Assistant unmanaged as local "Holiday" account → Erase All Content and Settings with PreStage Assigned → clean Remote Management → Okta pane; resolved 12-01). TODO remnant: delete its stale late-enrollment Jamf computer record (`RealName:_Holiday-…` / Setup_User-style) once the clean enroll registration exists (5b noise loop). Manually-added devices sit in a **30-day provisional window** (releasable, user sees a notice) — permanent after. Remaining new-box MacBooks still need the same treatment (SOP step 0), then the full chain per unit: ABM verify MDM server = **Jamf MDM Server** (Kandji trap) → Jamf Device Enrollments Refresh → scope serial to **PSSO-Sandbox PreStage** → wait for **Assigned** → **Erase All Content and Settings** → clean zero-touch run (activation must happen WITH the ADE profile, #16/#30). Goal stated by Abdi: complete the whole fleet onto the PSSO profile chain. **Erase-vs-no-erase rule (2026-12-01):** the Configurator scan shares the iPhone's Wi-Fi creds to the Mac, so these boxes may have already contacted Apple's activation servers WHILE unassigned → activated "unmanaged" → current install will never see later PreStage assignment (#16). Therefore per device: scope to Assigned FIRST, then boot and watch — Remote Management pane = no erase needed; plain "Create a Mac Account" = Erase All Content and Settings and boot again. Handoff model: leave each Mac stopped AT the Okta sign-in pane (or shut down there — it resumes at the pane); hire completes with their handover password. Never sign in a test identity on a hire-destined machine (local account binds to first identity). Also: future purchases — give the reseller Helcim's ABM Customer Number and link their Reseller ID so serials auto-deposit (kills the 30-day provisional + the Configurator dance).

## Zero-touch polish — Dock + wallpaper (started + deployed 2026-12-04, requested by Abdi)

Goal: zero-touch Macs ship with a clean Dock (Finder + System Settings + Safari only, plus Trash — Finder/Trash are never removable) and a Helcim wallpaper. **Scope: zero-touch lane only (smart group `PSSO-Sandbox Enrolled`, id 58), NOT fleet-wide.**

**DEPLOYED via API (devin-psso, role widened by Abdi same day):**
- Profile **47 "Helcim Dock (Zero-Touch)"** — com.apple.dock static-apps = Safari + System Settings, show-recents=false
- Profile **48 "Helcim Wallpaper (Zero-Touch)"** — com.apple.desktop override-picture-path=/Library/Desktop Pictures/Helcim.png, locked=false
- Script **36 "Helcim Dock Reset (Zero-Touch)"** + Policy **54** (login + enrollment-complete triggers, once per user per computer) — strips Apple's default pins; profile alone only pins
- Role additions used: Create+Update+Read macOS Configuration Profiles, Read Smart Computer Groups, Create/Read Scripts, Create/Read Policies, Create/Read Packages, Create/Read Dock Items, Create JCDS files. **Role-edit gotcha:** editing privileges in the new console DROPS unselected existing privileges (Read macOS Configuration Profiles vanished → profile reads = 401) — re-add Read/Update after any edit.

**Jamf API facts (verified 2026-12-04):** URL `https://helcim.jamfcloud.com`; client creds in Keychain `jamf-api-client-id` / `jamf-api-client-secret` (account `jamf`); token = POST /api/oauth/token (60s expiry, re-mint per call batch); profiles = classic `JSSResource/osxconfigurationprofiles` (omit `<category>`/`<site>` from POST body — "No category selected" string = 409 Conflict); uploaded mobileconfig gets re-parsed by Jamf — classic GET returns an empty-PayloadContent shell, verify keys in console or on-device. Smart group `PSSO-Sandbox Enrolled` = id 58.

**Wallpaper chain DONE (2026-12-04):** source image `/Users/aobsiye/Documents/Helcim-WP/Old.png` (2216x1455) → unsigned pkgbuild pkg `Helcim-Wallpaper.pkg` payload `Helcim.png` → `/Library/Desktop Pictures/` → uploaded to JCDS via `POST /api/v1/jcds/files` (201) → package record **id 20** (classic `JSSResource/packages/id/0`) → Policy **55 "Helcim Wallpaper Deploy (Zero-Touch)"** (enrollment-complete trigger, Once per computer, scope group 58, package 20 Install). Verified readback OK. 

**ROOT CAUSE FOUND (2026-12-04):** device record Management tab showed both new profiles as **Failed** (not Pending — the profile Logs "Pending" rows were just Jamf's retry spinner). macOS rejects `com.apple.dock` + `com.apple.desktop` payloads delivered on the DEVICE channel (PayloadScope "System" + Jamf level=computer) — they are user-domain settings. Fix: PayloadScope **User** in the mobileconfig + `<level>user</level>` in the Jamf profile general (PUT update worked, redeploy_on_update=All auto re-pushes). Lesson: Jamf config profiles carrying user-domain payloads (Dock, Desktop/wallpaper) must be **user-level**, and "Pending >20 min on an awake device" = check the computer record's Management → Failed Commands first, not the profile Logs tab.

**More traps found on Piyush's live run (2026-12-04, log evidence):** (1) jamf binary log showed Dock Reset policy 54 EXECUTED clean → dock strip works agent-side. (2) Wallpaper policy ran at 13:54 but `Error: Helcim-Wallpaper.pkg is not available on the HTTP server` — **the v1 JCDS files upload (201!) does NOT reliably attach the file to the package record; use classic `POST /JSSResource/fileuploads/packages/id/<id>` (returns 204) — verified working after.** (3) **`once per computer` policies are permanently consumed by a FAILED run** ("No policies were found for ID 55" afterwards; sidebar scope count 25→23) — one-shot downloads must use a retryable frequency (Ongoing + custom trigger, or patch after failure). (4) Policy 55's rerun therefore needs `Update Policies` privilege (queued with Abdi) to flip frequency/trigger; affected Macs = any that attempted between policy creation (~13:2x) and the fileuploads fix (~14:00). (5) Config-profile instant-fail reason STILL unread — pending console click on the Failed Command row.

**Earlier diagnostics (same day, superseded by root cause above):** all InstallProfile commands sat Pending ~1h fleet-wide, zero Failed. Verified NOT an incident: helcim pod = us-west-2 (`usw2-cool-sharedstandar...elb.amazonaws.com`), Jamf 11.34.0, status page us-west-2 Operational (11.34.1 upgrade that day was ap-northeast-1 only). MDM rail proven live same day (PSSO profile Completed rows + Piyush's enrollment chain). Verdict: Jamf Cloud per-device APNs batch latency + asleep/shelved laptops; profile Log rows are historical strings (keep the computer name from command day — "Jack_Hartford-H67JH14FXX" rows are Dec-1 history, record re-stamped to Piyush_Malhotra today). Profile Logs vs PSSO-Extension logs are separate pages — check the right one. Scope-toggle force re-push worked via API (exclude computer → PUT → 90s → re-add → PUT; Update macOS Configuration Profiles privilege). CAUGHT REAL BUG: policy 55 had enrollment-complete-only trigger → devices enrolled before policy creation never receive the wallpaper; fix = add checkin trigger, blocked on `Update Policies`/`Delete Policies` privileges (queued for Abdi). Reminder: never scope-toggle PSSO-Extension/PSSO-Device Access profiles — removal kills the sign-in chain. STILL OPEN: console sanity check of profile 47's parsed payload (classic API returns empty-PayloadContent shell after Jamf re-parse); fleet verification tomorrow morning when pilot Macs wake.

Dock-reset script (run as the console user, lives as Jamf script 36):

```sh
#!/bin/sh
curUser=$(stat -f%Su /dev/console); curUID=$(id -u "$curUser")
launchctl asuser "$curUID" sudo -u "$curUser" defaults write com.apple.dock persistent-apps -array \
  '{tile-data={file-data={_CFURLString="file:///System/Applications/Safari.app";_CFURLStringType=0;};file-label=Safari;};tile-type=file-tile;}' \
  '{tile-data={file-data={_CFURLString="file:///System/Applications/System Settings.app";_CFURLStringType=0;};file-label="System Settings";};tile-type=file-tile;}'
launchctl asuser "$curUID" sudo -u "$curUser" defaults write com.apple.dock show-recents -bool false
launchctl asuser "$curUID" sudo -u "$curUser" killall Dock
```

Users keep the freedom to re-pin anything (profile is not contents-immutable; wallpaper not locked).

## Confirmations still open (tests not closed)

3a. **Jamf LDAP server "Okta LDAP" — Group Mappings tab never re-verified live** (Noah Adams, 2026-12-01). User Mappings tab is documented/verified; Group Mappings only exist as prescribed runbook values (Phase 2 of Okta-LDAP runbook: object class `groupOfUniqueNames`, Group ID → `uniqueIdentifier`, Name → `cn`, UUID → `entryUUID`, membership in Group object via `uniqueMember`, Use DNs ON). Needs a UI check — `devin-psso` API role returns 403 on /ldap/servers. Low functional risk: Jamf LDAP only feeds User & Location inventory; group mappings aren't used by the stamp/$EMAIL chain. Okta side verified same day via API: "LDAP Service Accounts" group (00g2699avvdGxK59D1d8) exclusive with jamf-ldap@helcim.com only; PSSO-Pilot (00g24y4divxkLIKs51d8) = 9 members, assigned to Platform SSO (0oa1w2y9e0jWfdw701d8) + Netskope Enrollment (0oa234kg25yTGkxyN1d8).
4. ~~Sue's laptop final confirmation~~ → superseded: **the clean proof run is Marcelo Ramos / L9MF750DC9, 2026-10-21** (full Okta chain, no manual steps). H6V and KR29 were wiped 2026-10-20 and sit unenrolled (records show mdm=False, last contact 17:52Z) — re-enroll them under the final config when convenient; they'll land in the smart group automatically.
5. **Mike Quick / JR2X3X4MD2** — JR2 currently carries the `Setup_User` local account and an Okta device record bound to Sandra Mastrovito. Wipe and re-enroll as Mike under the final config (his password `LuckyMorning-18*` is live). Same for any other pilot laptop still showing `Setup_User-…` / `RealName:_…` names.
5b. **Stale Jamf records are generating a SCEP-challenge loop**: pending `Install Configuration Profile PSSO-Device Access` commands to offline/stale records (PMQG "Test's MacBook Pro", JR2 Setup_User, old MQ6K) make Jamf fetch a new Okta dynamic challenge every ~5 min (`device.platform.add` all night 2026-10-20/21). Clean up: delete truly stale records, let online ones complete. Not harmful to enrollments, but noisy in Okta's log and wasteful.
5c. **Retire the static group `SSO-Sandboxing` (54)** from the three profiles' scope once a second clean enrollment confirms the smart group alone is sufficient (it is redundant now; keeping both is harmless).
5d. **Confluence walkthrough page 312737890** still says "validated Oct 16" and lacks the Oct 20–21 lessons (Device first, all-apps access, smart-group scope, the identity-first trap). Update the troubleshooting table and the pre-flight list.
6. **Netskope pilot on Sue's + Test's Macs** — clean old client (`jamfuninstall.sh`), assign both users to the Netskope enrollment app, confirm Touch-ID enrollment + user records appear in console.

## Netskope production rollout (from pilot)

7. Assign Netskope "Client Enrollment - SAML Forward Proxy" app to **Everyone**/group (was 6 individuals)
8. **Disable** legacy email-mode install policy (keep as rollback)
9. Update Jamf `nsclientconfig` script to the **latest JAMFScripts bundle** (ENFORCEENROLL support)
10. Fix param 10: `ENFORCEENROLLFREQUENCY=10`; verify steering profile `459fa765-9e75-43b5-b03b-cacdd9725e5d` is the intended restrictive pre-enrollment profile
11. Watch "Netskope - Not Installed" membership drain to 0 after rollout; then idp mode is the standing install path
12. Optional: SCIM provisioning app for deprovisioning hygiene; EA + smart group for "installed but unenrolled" stragglers

## Cleanup

13. GSP "LDAP Service Accounts [No MFA]" — delete (see #1)
14. "Testing & Migration (MFA Bypass)"→ check Rules tab for stray LDAP-group rule copy; delete the RULE only (policy serves Rundeck + Argo CD)
15. Stale duplicate Jamf computer records (post-wipe duplicates — e.g. double "Sue's MacBook Pro") — delete old
16. ~~"PSSO-Device Access" zombie profile — delete~~ **REVERSED same day:** it is now the LIVE SCEP profile (scoped SSO-Sandboxing + PreStage-attached) after #35 proved dynamic SCEP can't live in the pre-enrollment SSOe profile. Keep. The SCEP challenge password's only copy is the 1Password note "OKTA - SCEP configuration" (Helcim vault) — Okta never re-displays it.
17. **Raise PreStage min macOS from 15.8.1 to a 26.x** once every test/loaner Mac is ≥ that build (currently 26.5.1 on H6V/KR29 blocks picking 26.5.2).
18. **Office Egress IP zone** → restrict `psso-onboarding` token to it (candidate IP `162.217.233.210`, verify with `curl ifconfig.me` from office first).
19. **Three enrolled Macs (JR2, MQ6K, PMQG) → confirm they take the re-split profiles cleanly**: PSSO-Extension (now SCEP-less) Completed, PSSO-Device Access Completed, user pane still Registered ●, `app-sso platform -s` still returns config. JR2 note: its Okta device record is bound to Sandra Mastrovito, not Mike — resolve ownership before handover.
16. Remove accidentally-created duplicate password-only rule if any lingering on Okta Account Management Policy (July note: one was deactivated — verify it's gone/inactive)

## Parked decisions

17. **Custom domain `login.helcim.com`** — needs DNS CNAME owner; unlocks code editor + "Powered by Okta" removal + new brand
18. **End-User Dashboard layout** — sections ("New hire essentials" Everyone / "IT & Security" IT-only), Recently used + Favorites
19. **Chrome as default browser fleet-wide** — Jamf deploys Chrome; macOS 26 asks user to confirm default change; enable Okta EA "SSO extension support for Chrome on macOS"
20. **HiBob activation emails** — check whether the integration auto-sends Okta activation emails on push (confusing parallel path vs the laptop-handover flow); disable if so
21. **HiBob → secondEmail mapping** — Sue's secondEmail is null; if HiBob carries personal email, map it (powers self-service resets)
22. **Device-Bound SSO** (`OktaJoinEnabled`, `com.okta.deviceaccess.servicedaemon`) — silent app SSO after device login; explore as v2 polish
23. **macOS 27 Platform SSO** — QR-code/web-based + require Touch ID at PSSO window; revisit onboarding to fully passwordless when fleet moves

## Other org threads (outside this project's core, don't lose them)

24. Lingo SSO cutover — Okta app done; pending Brad Root's cutover confirmation (was scheduled Tue 2026-08-25) + reconcile user #138
25. Okta org email suppression (bounce issue from Aug) — confirm with Okta whether resolved; it underpins why secondary-email/API flows matter
