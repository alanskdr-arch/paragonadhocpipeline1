import os, json, urllib.request

APP_ID = os.environ["LARK_APP_ID"]
APP_SECRET = os.environ["LARK_APP_SECRET"]
APP_TOKEN = os.environ["LARK_BASE_APP_TOKEN"]
TABLE_ID = os.environ["LARK_BASE_TABLE_ID"]

def post(url, data, token=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def get(url, token):
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

t = post("https://open.larksuite.com/open-apis/auth/v3/tenant_access_token/internal",
         {"app_id": APP_ID, "app_secret": APP_SECRET})
token = t.get("tenant_access_token")
assert token, f"Token gagal: {t}"

records, page_token = [], None
while True:
    url = f"https://open.larksuite.com/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records?page_size=500"
    if page_token:
        url += f"&page_token={page_token}"
    res = get(url, token)
    assert res.get("code") == 0, f"Bitable error: {res}"
    records += [r["fields"] for r in res["data"]["items"]]
    page_token = res["data"].get("page_token")
    if not res["data"].get("has_more"):
        break

with open("data.json", "w", encoding="utf-8") as f:
    json.dump({"total": len(records), "records": records}, f, ensure_ascii=False, indent=2)
print(f"OK: {len(records)} records -> data.json")
