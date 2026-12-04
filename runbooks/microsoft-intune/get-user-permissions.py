#!/usr/bin/env python3
"""Look up an Entra user's directory roles, groups, and licenses via MS Graph."""
import json, sys, time, urllib.parse, urllib.request

UPN = sys.argv[1] if len(sys.argv) > 1 else "adminaobsiye@helcim.com"
CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph PowerShell (public client)
SCOPES = ("https://graph.microsoft.com/User.Read.All "
          "https://graph.microsoft.com/RoleManagement.Read.Directory "
          "https://graph.microsoft.com/GroupMember.Read.All")
BASE = "https://login.microsoftonline.com/organizations/oauth2/v2.0"
GRAPH = "https://graph.microsoft.com/v1.0"
UA = {"User-Agent": "Dsreg/10.0 (Windows 10.0.19043.1466)"}

def post(url, data):
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode(), headers=UA)
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        return None, json.load(e)

def get(url, token):
    req = urllib.request.Request(url, headers={**UA, "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode()}"

body, err = post(f"{BASE}/devicecode", {"client_id": CLIENT_ID, "scope": SCOPES})
if err:
    sys.exit(f"devicecode failed: {err}")
print(f"\n>>> Go to {body['verification_uri']} and enter code: {body['user_code']} <<<\n", flush=True)

while True:
    tok, err = post(f"{BASE}/token", {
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

user, err = get(f"{GRAPH}/users/{UPN}?$select=id,displayName,userPrincipalName,accountEnabled,assignedLicenses", token)
if err:
    sys.exit(f"user lookup failed: {err}")
uid = user["id"]
print(f"{user['displayName']} <{user['userPrincipalName']}>")
print(f"  accountEnabled: {user['accountEnabled']}")
print(f"  licenses: {len(user.get('assignedLicenses', []))} assigned")

print("\n== Directory role assignments (active) ==")
f = urllib.parse.urlencode({"$filter": f"principalId eq '{uid}'"})
data, err = get(f"{GRAPH}/roleManagement/directory/roleAssignments?{f}", token)
if err:
    err_s = json.dumps(err)
    if "Resource '" in err_s:
        # roleAssignments sometimes 404s oddly; try transitive memberOf path
        print(f"roleAssignments query failed: {err}")
    else:
        print(f"roleAssignments query failed: {err}")
else:
    if not data.get("value"):
        print("  (none)")
    for a in data["value"]:
        rid = a["roleDefinitionId"]
        rd, _ = get(f"{GRAPH}/roleManagement/directory/roleDefinitions/{rid}?$select=displayName", token)
        scope = a.get("directoryScopeId", "/")
        print(f"  {rd['displayName'] if rd else rid}  (scope {scope})")

print("\n== Group memberships ==")
data, err = get(f"{GRAPH}/users/{UPN}/memberOf/microsoft.graph.group?$select=displayName&$top=999", token)
if err:
    print(f"groups query failed: {err}")
else:
    for g in sorted(data.get("value", []), key=lambda x: (x.get("displayName") or "").lower()):
        print(f"  {g.get('displayName')}")
