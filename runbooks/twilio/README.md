# Twilio Flex / TaskRouter

Helcim's phone system runs on Twilio Flex. Agents are TaskRouter **Workers** in the
**Flex Task Assignment** workspace. Each worker's `attributes` JSON holds the
phone extension under the `ext` key, e.g.

```json
{"ext":"1165","full_name":"Cordell Finnson","roles":["admin"],"email":"cfinnson@helcim.com", ...}
```

The Console worker list does not show extensions; use the API.

## Credentials

Account SID and auth token (Helcim main account) live in the repo-root `.env`
(git-ignored) and in 1Password:

```
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=...
```

An API key pair works too (`TWILIO_API_KEY` / `TWILIO_API_SECRET`), the script prefers it when set.
Console path for both: Account > API keys & tokens.

## List all workers + extensions

```bash
cd ~/Documents/Devin/skills-Helcim
python3 runbooks/twilio/list_workers.py          # table to stdout + workers.csv
python3 runbooks/twilio/list_workers.py --no-csv
```

Stdlib only (no `requests`). Pages through every workspace and every worker,
sorted by extension. `workers.csv` is git-ignored because it is a staff roster.

Underlying call:
`GET https://taskrouter.twilio.com/v1/Workspaces/{WS}/Workers?PageSize=1000` with Basic auth.

## Queue routing map (verified 2026-12-04 via API)

Chain: phone number → Studio flow → phone-api enqueue (Extension param) →
TaskRouter workflow → TaskRouter queue (worker `routing.skills`).

- **CPO**: +1 877 850 0607 ("Partners - Card Payment Options") → Studio
  "CPO Ingress" `FW78fff5efa69779afc46b0334030e5a8a` → subflow "CPO Subflow"
  `FW6a8b5c4edbc06641a7a619cf9d5024a1` → enqueue + voicemail **Extension 3003** →
  workflow `WW4476178a922cd172ccc247be116b528f` (`"CPO" IN task.skillsNeeded`) →
  queue `WQ060329839edd913fbbe1d1bc973e859e` (targets `routing.skills HAS "CPO"`).
  +1 587 327 9562 ("LOCAL - TEST") also points at CPO Ingress.
- Queue extensions like 3003 are queue-level (phone-api routing), NOT worker
  `ext` values — worker extensions stay in the 1135–1413 tracker range.
- Workspace `WS031a2d888acc44a799eba5dc23429484` queues: Direct to Extension
  (1==1), TS, MX, Outbound Calling (1==1), Sales, CPO, Success, Credit Risk (1==0).
- To trace any number: list IncomingPhoneNumbers, read `voice_url` Flow SID,
  then fetch `https://studio.twilio.com/v2/Flows/{sid}` and follow
  run-subflow / add-twiml-redirect states.

## Extension tracker sheet

Google Sheet **"Twillio extensions"** (tab `extensions`):
https://docs.google.com/spreadsheets/d/150TZ_oQgUc1OdTbTtuDEHxJWDoZ6CuajMX_BJVOhCkQ/edit
Full index 1135–1413, unassigned numbers labeled `Available`. Update via GAM7:
`gam user aobsiye@helcim.com update sheetrange <id> json file rows.json charset utf-8 raw`
(2026-11-09: wrote the full index, 44 assigned / 235 available)

## State as of 2026-11-09

- 157 workers, 44 with an `ext`, range 1135 to 1403 (next free 1404).
- Duplicates 1317 (jsandhu, ltaylor) and 1399 (bnguyen, ldeleon) resolved by
  removing `ext` from ltaylor and bnguyen; both numbers free again.
- ~12 people have two worker records, one bare username and one email
  (cbeauchamp, rng, sdavis, tmanchee, mcharath, smacisaac, rmccaughey, jgunby,
  avanee, tlitwin, wmcfarland, aobsiye). Likely leftovers from an older login format.
