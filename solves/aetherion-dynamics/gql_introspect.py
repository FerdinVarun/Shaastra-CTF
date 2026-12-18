import json, urllib.request, urllib.error
URL="http://34.14.161.157:8083/graphql"
def gql(q, variables=None, headers=None, method="POST"):
    h={"Content-Type":"application/json"}
    if headers: h.update(headers)
    if method=="POST":
        data=json.dumps({"query":q,"variables":variables or {}}).encode()
        r=urllib.request.Request(URL,data=data,method="POST",headers=h)
    else:
        r=urllib.request.Request(URL,method="GET",headers=h)
    try:
        with urllib.request.urlopen(r,timeout=20) as resp:
            return resp.status, resp.read().decode("utf-8","replace"), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8","replace"), dict(e.headers)

introspection = """
query IntrospectionQuery {
  __schema {
    queryType { name }
    mutationType { name }
    subscriptionType { name }
    types {
      kind name description
      fields(includeDeprecated: true) { name description args { name description type { kind name ofType { kind name ofType { kind name ofType { kind name } } } } defaultValue } type { kind name ofType { kind name ofType { kind name ofType { kind name } } } } }
      inputFields { name description type { kind name ofType { kind name ofType { kind name ofType { kind name } } } } defaultValue }
      enumValues { name description }
    }
  }
}
"""
s,b,h=gql(introspection)
print(s, len(b))
open(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\aetherion-dynamics\introspection.json","w",encoding="utf-8").write(b)
try:
    j=json.loads(b)
    if "data" in j and j["data"]:
        sc=j["data"]["__schema"]
        print("queryType:", sc["queryType"], "mutationType:", sc["mutationType"])
        for t in sc["types"]:
            if t["name"].startswith("__"): continue
            print("TYPE", t["kind"], t["name"])
            for f in (t.get("fields") or []):
                print("   field", f["name"], f.get("type"), "args", [(a["name"],a["type"]) for a in (f.get("args") or [])])
            for f in (t.get("inputFields") or []):
                print("   input", f["name"], f.get("type"))
            for e in (t.get("enumValues") or []):
                print("   enum", e["name"])
    else:
        print(b[:1500])
except Exception as e:
    print("parse err", e, b[:1000])
