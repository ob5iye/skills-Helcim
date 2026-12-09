# Artifactory Self Service (ITS-947 / FND-1913 Phase 3 prep)

Pilot Jamf Self Service actions that configure dev Macs for JFrog Artifactory
(helcim.jfrog.io). Owner: Abdi. Requester: Vladimir Banderov. Ticket: ITS-947.
Created 2026-12-09.

## What exists in Jamf (helcim.jamfcloud.com)

- **Script 40 "Artifactory Workstation Setup (GitLab fetch)"** — category
  `IT Scripts Test` (categoryId 15). On every run it fetches the latest
  `setup-workstation.sh` from GitLab project 1008 (`helcim/artifactory-tools`,
  branch master) via `/api/v4/projects/1008/repository/files/<file>/raw`,
  saves to mktemp, and executes it as the logged-in user via
  `launchctl asuser "$uid" sudo -u "$loggedInUser" ...` so `jf login` can open
  the browser for Okta SSO and write to the user's $HOME.
  - Parameter labels: `$4` action, `$5` Composer repo, `$6` npm repo,
    `$7` Go repo, `$8` reserved, `$9` PyPI repo. Defaults: alpha-php-dev /
    npm-dev-remote / go-dev / pypi-dev-remote (pilot repos; swap to production
    repo names in the policy params for Phase 1, never edit the script).
- **Policy 60 "Set up Artifactory"** — `$4 = setup --all`
- **Policy 61 "Refresh Artifactory Token"** — `$4 = refresh`
- **Policy 62 "Rollback Artifactory Setup"** — `$4 = rollback`
- All 3: Self Service only (no automatic triggers — Okta SSO is interactive),
  Ongoing frequency, Run/Re-run buttons, scoped ONLY to pilot machines
  (Abdi's Macs: Jamf computer IDs 34, 190, 192).
- Phase 3 expansion: rescope to all engineering Macs only after Phase 2 CI
  rollout is complete and production repo names are set.

## Outstanding blockers (as of 2026-12-09)

1. **GitLab fetch auth**: project 1008 has `internal` visibility, so
   unauthenticated curl of the raw-file endpoint returns 404. Script 40 has a
   `GITLAB_READ_TOKEN` placeholder; waiting on Vlad for a Project Access Token
   with `read_repository` scope (or anonymous access). Never commit the token —
   it only lives inside Jamf script 40.
2. **Tony's Mac not in Jamf** — no Jamf user record matches "Tony". Add his
   computer to policy scope once enrolled.

## Source script interface (setup-workstation.sh @ master, verified 2026-12-09)

- Subcommands: `setup [--all | --only composer,npm,go,pip]`, `refresh`,
  `rollback [timestamp]`, `status`
- Env overrides respected: `ARTIFACTORY_URL`, `ARTIFACTORY_COMPOSER_REPO`,
  `ARTIFACTORY_NPM_REPO`, `ARTIFACTORY_GO_REPO`, `ARTIFACTORY_PYPI_REPO`,
  `ARTIFACTORY_USER`/`ARTIFACTORY_TOKEN` (non-interactive), `GITLAB_USER`/
  `GITLAB_TOKEN` (composer http-basic), `PIP_CONFIG_FILE`
- Auto-installs `jfrog-cli` via Homebrew if missing.
- Keeps baseline backup at `~/.artifactory-setup/backups/baseline` so rollback
  survives repeated re-runs.

## Jamf API facts learned this session

- OAuth client (`jamf-api-client-id`/`jamf-api-client-secret` in Keychain,
  account `jamf`) CAN: create scripts (v1 POST), create policies (classic
  POST), read computers-inventory, read scripts.
- CANNOT: update scripts (v1 PUT /api/v1/scripts/{id} → 403
  INVALID_PRIVILEGE), read categories (403). Workaround for script edits:
  GET current contents, create a NEW script, repoint policies, ask an admin to
  delete/rename as needed... (or make the change in the Jamf console as
  a full-access admin).
- Token TTL confirmed short (~60s): re-mint per call batch. A reused token
  returns the classic "Unauthorized" HTML page on JSSResource endpoints.
- computers-inventory filterable fields do NOT include `username` top-level;
  use `userAndLocation.email`/`username` (with wildcard `*`), and request
  `section=USER_AND_LOCATION` to get names back.
- Category IDs: `IT Scripts Test` = 15, `IT Scripts Deployed` exists too
  (used for production-wide scripts).
