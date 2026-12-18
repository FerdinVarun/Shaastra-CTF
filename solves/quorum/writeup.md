# Quorum (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{never.zero.is.never.random.c58e}`
**Files:** `quorum.py`, `shares_meera.csv`, `shares_kabir.csv`, `vault.enc`

### What I saw
`quorum.py` splits the 32-byte vault key with a degree-2 Shamir polynomial over GF(2^8) (3-of-5 threshold). Shares are re-dealt every hour; only two custodians kept every share: Meera (x=2) and Kabir (x=5), across 1080 hourly deals. The vault is AES-GCM (nonce + tag + ciphertext).

### Tools used, and why
- Python + `Crypto.Cipher.AES` for GF(2^8) arithmetic and the GCM decrypt (`solve_quorum.py`).
- `analyze_quorum.py` for the first inspection of the code and CSV layout.

### The bug
`deal()` forces the degree-1 and degree-2 coefficients to be nonzero (`1 + secrets.randbelow(255)`). With only x=2 and x=5 shares, for each candidate key byte k the 2×2 system is:

```
a = k + 2·c1 + 4·c2
b = k + 5·c1 + 17·c2       (5² = 0x11 = 17 in GF(2^8))
```

Solving for (c1, c2) for every candidate k gives a huge filtering condition: the true key byte must produce `c1 != 0` and `c2 != 0` for all 1080 hours.

### The cycle
1. Parsed both CSVs and intersected on the hour (1080 common deals).
2. For each byte position `j`, tried `k = 0..255`; inverted the 2×2 matrix (det = `0x36`, invertible in GF(2^8)) and kept k only if c1 and c2 are nonzero for every hour.
3. Exactly one k survived per position → key `26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23`.
4. Decrypted `vault.enc` with AES-GCM and verified the tag; the plaintext is the prize vault code.

### Dead ends / pivots
- First thought was to interpolate using a third share; we have none. The forced-nonzero bug in `deal()` is what makes two shares + all the redeals enough.

### Result
```
key: 26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23
PRIZE VAULT // release code
code: Shaastra{never.zero.is.never.random.c58e}
```

### Ferdin varun B — my run
I read `quorum.py` and spotted the `1 + randbelow(255)` lines — the coefficients can't be zero. For each byte I solved the 2×2 system from Meera and Kabir for every candidate key byte and required both coefficients to be nonzero across all 1080 hours; only one byte survived per position.

### Thilak C — my run
I re-derived the GF(2^8) inverse and determinant, double-checked the hour alignment between the two CSVs, and verified the final key by decrypting the AES-GCM vault with tag checking.
