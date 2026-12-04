#!/usr/bin/env python3
"""Create an Entra admin account (admin<login>@helcim.com) with directory roles.

Same auth pattern as find-device-by-serial.py: device-code flow against the
public Microsoft Graph PowerShell client. Prints the initial password to a
local 0600 file only (rule: never paste live passwords in chats/tickets).
"""
import json, os, secrets, stat, string, sys, time, urllib.parse, urllib.request

UPN = sys.argv[1] if len(sys.argv) > 1 else "adminbcurrie@helcim.com"
DISPLAY_NAME = sys.argv[2] if len(sys.argv) > 2 else "Brendon Currie (Admin)"
ROLES = ["User Administrator", "Intune Administrator"]

CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph PowerShell (public client)
SCOPES = ("https://graph.microsoft.com/User.ReadWrite.All "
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

# --- sign in ---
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

# --- exists already? ---
existing, _ = get(f"{GRAPH}/users/{UPN}?$select=id", token)
if existing:
    print(f"ABORT: {UPN} already exists (id {existing['id']}). No changes made.")
    sys.exit(1)

# --- create ---
alpha = string.ascii_letters + string.digits + "!@#$%^*"
password = "".join(secrets.choice(alpha) for _ in range(16))
nickname = UPN.split("@")[0]
created, code, err = post(f"{GRAPH}/users", {}, token, {
    "accountEnabled": True,
    "userPrincipalName": UPN,
    "displayName": DISPLAY_NAME,
    "mailNickname": nickname,
    "passwordProfile": {"forceChangePasswordNextSignIn": True, "password": password},
})
if err:
    sys.exit(f"user create failed (HTTP {code}): {err}")
uid = created["id"]
print(f"Created {UPN} (id {uid})")

pwfile = os.path.expanduser(f"~/Desktop/{nickname}-initial-password.txt")
with open(pwfile, "w") as f:
    f.write(f"{UPN}\ninitial password (force change at first sign-in): {password}\n")
os.chmod(pwfile, stat.S_IRUSR | stat.S_IWUSR)
print(f"Initial password written to {pwfile} (0600) — deliver via secure channel, not chat")

# --- roles ---
for role in ROLES:
    q = urllib.parse.urlencode({"$filter": f"displayName eq '{role}'"})
    defs, err = get(f"{GRAPH}/roleManagement/directory/roleDefinitions?{q}", token)
    if err or not defs or not defs.get("value"):
        print(f"ROLE NOT FOUND: {role} ({err})")
        continue
    rid = defs["value"][0]["id"]
    _, code, err = post(f"{GRAPH}/roleManagement/directory/roleAssignments", {}, token, {
        "@odata.type": "#microsoft.graph.unifiedRoleAssignment",
        "principalId": uid,
        "roleDefinitionId": rid,
        "directoryScopeId": "/",
    })
    if err:
        print(f"role assign FAILED for {role} (HTTP {code}): {err.get('error', {}).get('message', err)}")
    else:
        print(f"Role assigned: {role}")

print("\nDone.")
