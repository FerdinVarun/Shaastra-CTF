#!/usr/bin/env python3
# constant-time: ctaes.py's S-box is the AES affine transform WITHOUT the
# GF(2^8) inverse -> an affine (actually linear+const) map over GF(2).
# If that map is a bijection, the ENTIRE cipher (key schedule included) is
# affine in the key bits. So for fixed plaintext:
#     E(P, K) = E(P, 0) XOR M*K   (over GF(2))
# Recover M by encrypting with K=0 and each single-bit key e_i, then solve
#     M*K = C XOR E(P,0)
# using one known plaintext/ciphertext block (memo.txt known).
import sys
from Crypto.Util.Padding import pad
sys.path.insert(0, r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\constant-time\c2_constant_time_extracted")
import ctaes

d = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\constant-time\c2_constant_time_extracted"
memo = open(d + r"\memo.txt", "rb").read()
memo_enc = open(d + r"\memo.txt.enc", "rb").read()
vault_enc = open(d + r"\vault.txt.enc", "rb").read()

# verify sbox is a bijection
S = ctaes.SBOX
print("sbox bijective:", len(set(S)) == 256)

# use first block of padded memo
pt = pad(memo, 16)[:16]
ct0 = memo_enc[:16]
P = bytes(pt)

def enc_block(key, block):
    rk = ctaes.expand_key(key)
    return ctaes.encrypt_block(block, rk)

k0 = bytes(16)
base = enc_block(k0, P)
target = bytes(a ^ b for a, b in zip(ct0, base))
# target is 128-bit vector; bit ordering: define bit i of output and key.
# columns[i] = output difference when key bit i is toggled.
cols = []
for i in range(128):
    kb = bytearray(16)
    kb[i // 8] |= (1 << (7 - (i % 8)))  # MSB-first bit indexing
    c = enc_block(bytes(kb), P)
    diff = bytes(a ^ b for a, b in zip(c, base))
    cols.append(int.from_bytes(diff, "big"))

# Solve over GF(2): sum_i x_i * cols[i] = target_int
def to_int(b):
    return int.from_bytes(b, "big")
t = to_int(target)
# Gaussian elimination on 128 equations (bits) with 128 unknowns
# Represent each column as equation? Easier: build rows by output bit.
# unknown x_i, equation for output bit r: XOR_i (bit r of cols[i]) * x_i = bit r of t
rows = []
for r in range(128):
    mask = 0
    # output bit r (MSB-first: bit position in 128-bit int = r? let's use LSB indexing consistently)
    for i in range(128):
        if (cols[i] >> r) & 1:
            mask |= (1 << i)
    rhs = (t >> r) & 1
    rows.append((mask, rhs))

# Gaussian elimination
pivots = {}
mat = list(rows)
r = 0
for i in range(128):
    # find row >= r with bit i set
    piv = None
    for j in range(r, len(mat)):
        if (mat[j][0] >> i) & 1:
            piv = j; break
    if piv is None:
        continue
    mat[r], mat[piv] = mat[piv], mat[r]
    pm, pr = mat[r]
    for j in range(len(mat)):
        if j != r and ((mat[j][0] >> i) & 1):
            mat[j] = (mat[j][0] ^ pm, mat[j][1] ^ pr)
    pivots[i] = r
    r += 1

print("rank:", r)
consistent = all(not (m == 0 and b == 1) for m, b in mat)
print("consistent:", consistent)
if not consistent:
    sys.exit("No solution!")

xs = [0] * 128
for i, row in pivots.items():
    xs[i] = mat[row][1]
# x_i is MSB-first bit i of the key
kb = bytearray(16)
for i in range(128):
    if xs[i]:
        kb[i // 8] |= (1 << (7 - (i % 8)))
key = bytes(kb)
print("recovered key:", key.hex())

# verify against all memo blocks
rk = ctaes.expand_key(key)
full = b"".join(ctaes.encrypt_block(pad(memo,16)[i:i+16], rk) for i in range(0, len(pad(memo,16)), 16))
print("memo re-encrypt matches:", full == memo_enc)

# decrypt vault
vn = 16 - len(vault_enc) % 16
# vault is ECB PKCS7; decrypt_block
rk = ctaes.expand_key(key)
ptv = b"".join(ctaes.decrypt_block(vault_enc[i:i+16], rk) for i in range(0, len(vault_enc), 16))
ptv = ptv[:-ptv[-1]]
print("VAULT:", ptv)
open(d + r"\output.txt", "w").write("key: " + key.hex() + "\n" + ptv.decode(errors="replace") + "\n")
