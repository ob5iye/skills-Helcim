#!/usr/bin/env python3
"""Assign Entra directory roles to a user, skipping roles they already hold.

Usage: assign-roles.py <upn> "Role Display Name" ["Another Role" ...]
Same auth pattern as the other scripts (device code, Graph PowerShell client).
"""
import json, sys, time, urllib.parse, urllib.request

UPN = sys.argv[1] if len(sys.argv) > 1 else sys.exit("usage: assign-roles.py <upn> Role [...]")
ROLES = sys.argv[2:] or sys.exit("usage: assign-roles.py <upn> Role [...]")

CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph PowerShell (public client)
SCOPES = ("https://graph.microsoft.com/User.Read.All "
          "https://graph.microsoft.com/RoleManagement.ReadWrite.Directory")
BASE = "https://login.microsoftonline.com/organizations/oauth2/v2.0"
GRAPH = "https://graph.microsoft.com/v1.0"
UA = {"User-Agent": "Dsreg/10.0 (Windows 10.0.19043.1466)"}

def post(url, data, token=None, raw_json=None):
    body = json.dumps(raw_json).encode() if raw_json is not None else urllib.parse.urlencode(data).encode()
    headers = dict(UA)
    if token:
        headers["Authorization"] = f"Bearer {token}"
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, body, headers=headers)
    try:
        with urllib.request.urlopen(req) as r:
            text = r.read().decode()
            return (json.loads(text) if text else {}), r.status, None
    except urllib.error.HTTPError as e:
        return None, e.code, json.loads(e.read())

def get(url, token):
    req = urllib.request.Request(url, headers={**UA, "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode()}"

body, _, err = post(f"{BASE}/devicecode", {"client_id": CLIENT_ID, "scope": SCOPES})
if err:
    sys.exit(f"devicecode failed: {err}")
print(f"\n>>> Go to {body['verification_uri']} and enter code: {body['user_code']} <<<\n", flush=True)

while True:
    tok, _, err = post(f"{BASE}/token", {
        "client_id": CLIENT_ID, "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        "device_code": body["device_code"]})
    if tok:
        token = tok["access_token"]
        break
    if err and err.get("error") == "authorization_pending":
        time.sleep(body.get("interval", 5))
        continue
    sys.exit(f"token failed: {err}")
print("Sign-in complete.\n", flush=True)

user, err = get(f"{GRAPH}/users/{UPN}?$select=id", token)
if err:
    sys.exit(f"user lookup failed: {err}")
uid = user["id"]

f = urllib.parse.urlencode({"$filter": f"principalId eq '{uid}'"})
cur, err = get(f"{GRAPH}/roleManagement/directory/roleAssignments?{f}", token)
if err:
    sys.exit(f"could not read existing assignments: {err}")
have = {a["roleDefinitionId"] for a in cur.get("value", [])}

for role in ROLES:
    q = urllib.parse.urlencode({"$filter": f"displayName eq '{role}'"})
    defs, err = get(f"{GRAPH}/roleManagement/directory/roleDefinitions?{q}", token)
    if err or not defs or not defs.get("value"):
        print(f"ROLE NOT FOUND: {role} ({err})")
        continue
    rid = defs["value"][0]["id"]
    if rid in have:
        print(f"already has: {role} (skipped)")
        continue
    _, code, err = post(f"{GRAPH}/roleManagement/directory/roleAssignments", {}, token, {
        "@odata.type": "#microsoft.graph.unifiedRoleAssignment",
        "principalId": uid,
        "roleDefinitionId": rid,
        "directoryScopeId": "/",
    })
    if err:
        print(f"FAILED: {role} (HTTP {code}): {err.get('error', {}).get('message', err)}")
    else:
        print(f"assigned: {role}")

print("\nDone.")
