#!/usr/bin/env python3
"""Discover the per-iteration formula of the torsion.bf transform.

For every pass/position we collect: old[w], next, prev, u (=(2,4)), v=(8,10), r=(4,11), t=new value.
Model: t = c1*old + sgn*next*prev + u   (mod 251)
"""
import sys, random
sys.path.insert(0, r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion")
import trace_torsion as T

SRC = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion\torsion_extracted\torsion.bf"

def collect(inp):
    src = open(SRC).read()
    col = {}
    T.run(src, inp.decode("latin1"), collect=col, maxsteps=2_000_000)
    pw = [t for t in col["p"] if t[0] > 3500]
    groups = []; cur = None
    for st, xx, yy, v in pw:
        if (xx, yy) == (1, 4):
            if cur is not None: groups.append(cur)
            cur = {"i": v, "w": {}}
        elif cur is not None:
            cur["w"].setdefault((xx, yy), []).append(v)
    if cur: groups.append(cur)
    res = []; cur_arr = list(inp)
    for passno in range(4):
        start_arr = cur_arr[:]; gs = groups[passno*32:(passno+1)*32]; newvals = []
        for w, g in enumerate(gs):
            ww = g["w"]
            t = ww[(3, 4)][0]; u = (ww.get((2, 4)) or [0])[-1]
            v = (ww.get((8, 10)) or [0])[-1]; r = (ww.get((4, 11)) or [0])[-1]
            res.append({"p": passno, "w": w, "old": start_arr[w], "next": start_arr[w+1] if w < 31 else newvals[0] if newvals else None,
                        "prev": start_arr[31] if w == 0 else newvals[w-1], "t": t, "u": u, "v": v, "r": r})
            newvals.append(t)
        cur_arr = newvals[:]
    return res

def opts_for(r):
    old, next_, prev, t, u = r["old"] % 251, r["next"] % 251, r["prev"] % 251, r["t"] % 251, r["u"] % 251
    out = []
    for sgn in (1, -1):
        if old == 0: continue
        c1 = ((t - u - sgn * next_ * prev) * pow(old, -1, 251)) % 251
        if 1 <= c1 <= 9: out.append((sgn, c1))
    return out

if __name__ == "__main__":
    rng = random.Random(7)
    allowed = [c for c in range(1, 128) if c not in (10, 13)]
    samples = [bytes(rng.choice(allowed) for _ in range(32)) for _ in range(4)]
    rows = []
    for s in samples:
        for r in collect(s):
            r["opts"] = opts_for(r)
            rows.append(r)
    uniq = [r for r in rows if len(r["opts"]) == 1]
    print("rows", len(rows), "unique", len(uniq), "ambiguous", len(rows) - len(uniq))
    tests = {
        "r==43": lambda r: 1 if r["r"] == 43 else -1,
        "old even": lambda r: 1 if r["old"] % 2 == 0 else -1,
        "next even": lambda r: 1 if r["next"] % 2 == 0 else -1,
        "prev even": lambda r: 1 if r["prev"] % 2 == 0 else -1,
        "w even": lambda r: 1 if r["w"] % 2 == 0 else -1,
        "c1==prev%9+1": None,
    }
    for nm, f in tests.items():
        if f is None: continue
        ok = sum(1 for r in uniq if f(r) == r["opts"][0][0])
        print("sign", nm, ok, "/", len(uniq))
    okc = sum(1 for r in uniq if r["opts"][0][1] == (r["prev"] % 9) + 1)
    print("c1==prev%9+1:", okc, "/", len(uniq))
    # For mismatches of r==43 sign, look at rows
    bad = [r for r in uniq if (1 if r["r"] == 43 else -1) != r["opts"][0][0]]
    print("sign mismatches vs r:", len(bad))
    for r in bad[:8]:
        print("  ", {k: r[k] for k in ("p", "w", "old", "next", "prev", "u", "v", "r", "t", "opts")})
