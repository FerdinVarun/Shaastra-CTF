#!/usr/bin/env python3
# quorum: Shamir 3-of-5 over GF(2^8), key constant, shares redealt hourly.
# Vulnerability: deal() forces degree-1 and degree-2 coefficients to be
# NONZERO (1 + secrets.randbelow(255)). We only have two custodians
# (Meera x=2, Kabir x=5), but for each byte we can solve the 2x2 linear
# system for (c1,c2) given candidate key byte k:
#     a = k + 2*c1 + 4*c2      (2^2 = 4 in GF)
#     b = k + 5*c1 + 17*c2     (5^2 = 0x11 = 17 in GF)
# The true k must give c1 != 0 and c2 != 0 for ALL 1080 hourly deals.
# That constraint uniquely identifies every key byte.
import csv
from Crypto.Cipher import AES

d = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\quorum\c3_quorum_extracted"

def gmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11B
        b >>= 1
    return r

def ginv(a):
    r = 1
    for _ in range(254):
        r = gmul(r, a)
    return r

def load(path):
    rows = {}
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        for hour, x, share in r:
            rows[int(hour)] = bytes.fromhex(share)
    return rows

meera = load(d + r"\shares_meera.csv")   # x = 2
kabir = load(d + r"\shares_kabir.csv")   # x = 5
hours = sorted(set(meera) & set(kabir))
print("hours:", len(hours))

# Matrix [[2,4],[5,17]], det = 2*17 ^ 4*5 = 0x36
det = gmul(2, 17) ^ gmul(4, 5)
idet = ginv(det)
print("det:", hex(det), "inv:", hex(idet), "check:", hex(gmul(det, idet)))

def coeffs(a, b, k):
    A = a ^ k
    B = b ^ k
    c1 = gmul(idet, gmul(17, A) ^ gmul(4, B))
    c2 = gmul(idet, gmul(5, A) ^ gmul(2, B))
    return c1, c2

key_bytes = []
for j in range(32):
    ab = [(meera[h][j], kabir[h][j]) for h in hours]
    cand = [k for k in range(256)
            if all(0 not in coeffs(a, b, k) for a, b in ab)]
    print(f"byte {j:2d}: candidates = {[hex(x) for x in cand]}")
    if len(cand) != 1:
        raise SystemExit("not unique!")
    key_bytes.append(cand[0])

key = bytes(key_bytes)
print("KEY:", key.hex())

blob = open(d + r"\vault.enc", "rb").read()
nonce, tag, ct = blob[:12], blob[12:28], blob[28:]
pt = AES.new(key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ct, tag)
print("VAULT:", pt.decode())
open(d + r"\output.txt", "w").write("key: " + key.hex() + "\n" + pt.decode() + "\n")
