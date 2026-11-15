import urllib.request, json, os, sys

API_KEY    = os.environ.get("PORKBUN_API_KEY", "")
SECRET_KEY = os.environ.get("PORKBUN_SECRET_KEY", "")
DOMAIN     = "atomiclithosphere.com"
if not API_KEY or not SECRET_KEY:
    sys.exit("PORKBUN_API_KEY and PORKBUN_SECRET_KEY must be set in environment")

auth = {"apikey": API_KEY, "secretapikey": SECRET_KEY}

def api(endpoint, data=None):
    url = f"https://api.porkbun.com/api/json/v3/{endpoint}"
    body = json.dumps(data or auth).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())

# Delete old _acme-challenge TXT records (Porkbun static hosting ones)
print("Cleaning old ACME TXT records...")
existing = api(f"dns/retrieve/{DOMAIN}")
for r in existing.get("records", []):
    if r["name"] == f"_acme-challenge.{DOMAIN}" and r["type"] == "TXT":
        print(f"  Deleting TXT {r['id']}: {r['content'][:40]}")
        api(f"dns/delete/{DOMAIN}/{r['id']}")

# Add CNAME for Fly ACME challenge
print("Adding Fly ACME CNAME...")
payload = {**auth, "type": "CNAME", "content": "atomiclithosphere.com.jqpje8e.flydns.net", "name": "_acme-challenge", "ttl": "600"}
res = api(f"dns/create/{DOMAIN}", payload)
print(f"  CNAME _acme-challenge -> {res.get('status')} (id={res.get('id')})")

print("Done")
