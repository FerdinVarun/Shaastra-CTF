# Constant Time (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`
**Files:** `ctaes.py`, `memo.txt`, `memo.txt.enc`, `vault.txt.enc`

### What I saw
`ctaes.py` is a small AES implementation whose S-box is computed with bit operations instead of a lookup table. Reading the code showed the S-box is just the AES affine transform — it never applies the GF(2^8) inverse.

### Tools used, and why
- Python to inspect `ctaes.py`, verify the S-box is a bijection, and call its block encrypt/decrypt functions directly.
- `solve_constant_time.py` builds the 128 linear columns and runs GF(2) Gaussian elimination.

### Why this makes it breakable
Without the inverse step, the S-box is affine over GF(2). An affine S-box makes the whole cipher — SubBytes, ShiftRows, MixColumns, AddRoundKey and the key schedule — affine in the key bits. So for a fixed plaintext block P:

```
E(P, K) = E(P, 0) XOR M·K        (over GF(2))
```

### The cycle
1. Verified the S-box has 256 distinct values (it is a bijection).
2. Took the first padded block of the known plaintext `memo.txt` as P and the matching ciphertext block from `memo.txt.enc` as C.
3. Computed `base = E(P, 0)` by using an all-zero key. Then for each of the 128 single-bit keys `e_i`, computed `E(P, e_i)`; the XOR difference with `base` is column i of the 128×128 binary matrix M.
4. Solved `M·K = C XOR base` over GF(2) by Gaussian elimination; recovered key `76bba2c68c5ad5edb0aa0eef76413e46`.
5. Verified the key: re-encrypting the whole padded memo reproduces `memo.txt.enc` exactly.
6. Decrypted `vault.txt.enc` with the same key and read the flag.

### Dead ends / pivots
- First idea was a classical AES attack on a reduced-round or fixed-key cipher; reading the code made the real weakness obvious (the missing inverse). Once I saw "affine", the linear system was the natural move.

### Result
```
recovered key: 76bba2c68c5ad5edb0aa0eef76413e46
memo re-encrypt matches: True
VAULT: ... Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
```

### Ferdin varun B — my run
I looked at `ctaes.py` and noticed the SubBytes routine had no GF inverse — just the affine part. That means the cipher is linear in the key, so I built the columns with single-bit keys and solved the binary system to get the key.

### Thilak C — my run
I re-ran the solver from scratch, checked the S-box bijection, and verified the recovered key by re-encrypting the entire memo before decrypting the vault.
