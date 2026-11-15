import urllib.request, json, os, sys

API_KEY    = os.environ.get("PORKBUN_API_KEY", "")
SECRET_KEY = os.environ.get("PORKBUN_SECRET_KEY", "")
DOMAIN     = "atomiclithosphere.com"
if not API_KEY or not SECRET_KEY:
    sys.exit("PORKBUN_API_KEY and PORKBUN_SECRET_KEY must be set in environment")

auth = {"apikey": API_KEY, "secretapikey": SECRET_KEY}

def api(method, endpoint, data=None):
    url = f"https://api.porkbun.com/api/json/v3/{endpoint}"
    body = json.dumps(data or auth).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"}, method=method)
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())

# 1. List existing records
print("=== Current DNS records ===")
existing = api("POST", f"dns/retrieve/{DOMAIN}")
for r in existing.get("records", []):
    print(f"  {r['id']:>10}  {r['type']:6}  {r['name']:40}  {r['content']}")

# 2. Delete existing A/AAAA records for root
for r in existing.get("records", []):
    if r["name"] == DOMAIN and r["type"] in ("A", "AAAA", "ALIAS", "CNAME"):
        print(f"\nDeleting {r['type']} {r['content']} (id={r['id']})")
        res = api("POST", f"dns/delete/{DOMAIN}/{r['id']}")
        print(f"  -> {res.get('status')}")

# 3. Create new A and AAAA records pointing to Fly.io
print("\n=== Creating Fly.io DNS records ===")
for rtype, value in [("A", "66.241.124.98"), ("AAAA", "2a09:8280:1::103:ff75:0")]:
    payload = {**auth, "type": rtype, "content": value, "name": "", "ttl": "600"}
    res = api("POST", f"dns/create/{DOMAIN}", payload)
    print(f"  {rtype:6} {value:40} -> {res.get('status')} (id={res.get('id')})")

# 4. Verify
print("\n=== Updated DNS records ===")
updated = api("POST", f"dns/retrieve/{DOMAIN}")
for r in updated.get("records", []):
    print(f"  {r['id']:>10}  {r['type']:6}  {r['name']:40}  {r['content']}")

print("\nDone! DNS propagation may take a few minutes.")
