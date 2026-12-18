import urllib.request, urllib.error, json, sys, ssl

def req(url, method="GET", data=None, headers=None, timeout=10):
    h = {"User-Agent":"Mozilla/5.0"}
    if headers: h.update(headers)
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()
    except Exception as e:
        return None, {}, str(e).encode()

base = sys.argv[1]
paths = sys.argv[2:]
for p in paths:
    st, hd, body = req(base + p)
    snippet = body[:200].decode('utf-8','replace').replace('\n',' ')
    print(f"{st} {p} len={len(body)} :: {snippet}")
