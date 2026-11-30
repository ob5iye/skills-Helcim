#!/usr/bin/env python3
"""Find an Intune/Entra device by serial number via MS Graph device-code flow."""
import json, sys, time, urllib.parse, urllib.request

SERIAL = sys.argv[1] if len(sys.argv) > 1 else input("Serial number: ")
CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph PowerShell (well-known public client)
SCOPES = ("https://graph.microsoft.com/DeviceManagementManagedDevices.Read.All "
          "https://graph.microsoft.com/Device.Read.All")
BASE = "https://login.microsoftonline.com/organizations/oauth2/v2.0"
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

token = None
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
print("Sign-in complete. Searching...\n", flush=True)

found = False

# 1) Intune managed devices
q = urllib.parse.urlencode({"$filter": f"serialNumber eq '{SERIAL}'"})
data, err = get(f"https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?{q}", token)
if err:
    print(f"Intune query failed: {err}")
else:
    for d in data.get("value", []):
        found = True
        print("== Intune match ==")
        print(f"  deviceName : {d.get('deviceName')}")
        print(f"  serialNumber: {d.get('serialNumber')}")
        print(f"  user       : {d.get('userDisplayName')} <{d.get('userPrincipalName')}>")
        print(f"  model      : {d.get('manufacturer')} {d.get('model')}")
        print(f"  osVersion  : {d.get('osVersion')}")
        print(f"  enrolled   : {d.get('enrolledDateTime')}")
        print(f"  lastSync   : {d.get('lastSyncDateTime')}")
        print(f"  compliance : {d.get('complianceState')}")

# 2) Entra devices (registered serials sit in physicalIds, e.g. [SerialNumber]:...)
data, err = get("https://graph.microsoft.com/v1.0/devices?$select=id,deviceId,displayName,"
                "physicalIds,operatingSystem,operatingSystemVersion&$top=999", token)
if err:
    print(f"Entra devices query failed: {err}")
else:
    for d in data.get("value", []):
        if any(SERIAL.lower() in p.lower() for p in d.get("physicalIds", [])):
            found = True
            print("== Entra device match ==")
            print(f"  displayName: {d.get('displayName')}")
            print(f"  deviceId   : {d.get('deviceId')}")
            print(f"  os         : {d.get('operatingSystem')} {d.get('operatingSystemVersion')}")
            print(f"  physicalIds: {d.get('physicalIds')}")

if not found:
    print(f"No device with serial {SERIAL} found in Intune or Entra.")
