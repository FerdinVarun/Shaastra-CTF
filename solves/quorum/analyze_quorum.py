#!/usr/bin/env python3
# Inspect quorum share structure for weaknesses.
import csv, sys

d = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\quorum\c3_quorum_extracted"

def load(path):
    rows = {}
    with open(path, newline="") as f:
        r = csv.reader(f)
        hdr = next(r)
        for hour, x, share in r:
            rows.setdefault(int(hour), {})[int(x)] = bytes.fromhex(share)
    return rows

meera = load(d + r"\shares_meera.csv")
kabir = load(d + r"\shares_kabir.csv")
print("meera hours:", len(meera), "min/max", min(meera), max(meera))
print("kabir hours:", len(kabir), "min/max", min(kabir), max(kabir))
print("share length bytes:", len(next(iter(meera[min(meera)].values()))))

common = sorted(set(meera) & set(kabir))
print("common hours:", len(common))

# Check: for each deal, is (share_x2 XOR share_x5) constant across bytes?
# (would indicate same poly coeffs used for all bytes)
from collections import Counter
for h in common[:5]:
    a = meera[h][2]; b = kabir[h][5]
    diffs = [a[i] ^ b[i] for i in range(len(a))]
    print("hour", h, "diff set size", len(set(diffs)), "sample", [hex(x) for x in diffs[:8]])

# Check if share at x=2 is same across hours for a given byte (would reveal structure)
print("byte0 x=2 across first 8 hours:", [hex(meera[h][2][0]) for h in common[:8]])
print("byte0 x=5 across first 8 hours:", [hex(kabir[h][5][0]) for h in common[:8]])

# Check whether any two hours have identical x=2 shares
seen = {}
dups = 0
for h in common:
    s = meera[h][2]
    if s in seen:
        dups += 1
    else:
        seen[s] = h
print("duplicate x=2 shares across hours:", dups)
