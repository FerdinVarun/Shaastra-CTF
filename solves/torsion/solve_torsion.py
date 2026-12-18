#!/usr/bin/env python3
"""Invert the 4-pass torsion.bf transform and recover the accepted input (the flag).

Model (fitted + verified against the reference interpreter):
  B[w] = (c1 * A[w] + sgn * next * prev + C[p][w]) mod 251
  c1 = (prev % 9) + 1 ; sgn = +1 if prev % 2 == 0 else -1
  prev = B[w-1] for w>0, else A[31] (old); next = A[w+1] for w<31, else B[0]
  C[p][w] = constant per pass/position, taken from the interpreter trace (value written to (2,4)).
"""
import sys, random, json
sys.path.insert(0, r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion")
from fit_formula import collect

SRC = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion\torsion_extracted\torsion.bf"
MOD = 251

def get_consts():
    base = collect(b"0123456789abcdef0123456789abcdef")
    C = [[base[p*32+w]["u"] % MOD for w in range(32)] for p in range(4)]
    return C

def fwd(A, C):
    B = [0]*32
    for w in range(32):
        prev = A[31] if w == 0 else B[w-1]
        nxt = A[w+1] if w < 31 else B[0]
        c1 = (prev % 9) + 1
        sgn = 1 if prev % 2 == 0 else -1
        B[w] = (c1 * A[w] + sgn * nxt * prev + C[w]) % MOD
    return B

def inv(B, C):
    A = [0]*32
    for w in range(31, -1, -1):
        prev = A[31] if w == 0 else B[w-1]
        nxt = A[w+1] if w < 31 else B[0]
        c1 = (prev % 9) + 1
        sgn = 1 if prev % 2 == 0 else -1
        A[w] = ((B[w] - sgn * nxt * prev - C[w]) * pow(c1, -1, MOD)) % MOD
    return A

def target_array():
    # From torsion.bf rows 2 and 3 (letters A-P = nibbles 0..15):
    # A_end[i] = 16*(row2[i]-65) + (row3[i]-65)
    rows = open(SRC).read().split("\n")
    r2 = rows[2].strip(); r3 = rows[3].strip()
    assert len(r2) == 32 and len(r3) == 32, (len(r2), len(r3))
    return [16*(ord(r2[i])-65) + (ord(r3[i])-65) for i in range(32)]

def verify_forward_model(C):
    rng = random.Random(123)
    allowed = [c for c in range(1, 128) if c not in (10, 13)]
    ok = 0
    for _ in range(3):
        A = [rng.choice(allowed) for _ in range(32)]
        seq = collect(bytes(A))
        B = A[:]
        for p in range(4):
            B = fwd(B, C[p])
            actual = [seq[p*32+w]["t"] for w in range(32)]
            if B == actual: ok += 1
            B = actual  # continue with actual concrete values
    print("forward model matching passes:", ok, "/ 12")

def main():
    C = get_consts()
    print("constants C:")
    for p in range(4): print("  pass", p, C[p])
    verify_forward_model(C)
    B = target_array()
    print("target after 4 passes:", B)
    A = B
    for p in range(3, -1, -1):
        A = inv(A, C[p])
        print("after inverse pass", p, ":", A)
    s = bytes(A)
    print("recovered input:", repr(s))
    try:
        print("as text:", s.decode())
    except Exception as e:
        print("decode error", e)
    # forward check
    F = A[:]
    for p in range(4): F = fwd(F, C[p])
    print("forward reproduces target:", F == target_array())
    json.dump({"consts": C, "target": B, "input": A}, open(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion\solution.json", "w"))

if __name__ == "__main__":
    main()
