# Quorum (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{never.zero.is.never.random.c58e}`

## Recon

The archive contained `quorum.py`, `shares_meera.csv`, `shares_kabir.csv`, and `vault.enc`.

Reading `quorum.py`:

- The 32-byte vault key is split with a degree-2 Shamir polynomial over GF(2^8) (3-of-5 threshold).
- Shares are re-dealt every hour; Meera (x=2) and Kabir (x=5) kept every share they received (1080 hourly deals).
- The bug: `deal()` forces the degree-1 and degree-2 coefficients to be **nonzero** via `1 + secrets.randbelow(255)`.

## Approach

1. Parsed the two share CSVs and aligned the 1080 hours where both are present.
2. For each key byte position `j` and each candidate key byte `k ∈ 0..255`, used the two shares `a` (Meera, x=2) and `b` (Kabir, x=5):

   ```
   a = k + 2·c1 + 4·c2
   b = k + 5·c1 + 17·c2      (5² = 0x11 = 17 in GF(2^8))
   ```

   Inverting the 2×2 system over GF(2^8) (`det = 0x36`) gives `(c1, c2)` for that candidate `k`.
3. Kept only candidates `k` for which `c1 ≠ 0` and `c2 ≠ 0` across all 1080 hourly deals (the forced-nonzero bug). Exactly one candidate survives per byte, uniquely determining the full 32-byte key.
4. Recovered key:
   `26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23`.
5. The vault is AES-256-GCM with a 12-byte nonce and 16-byte tag; decrypted and verified the tag.

## Scripts

- `solves/quorum/solve_quorum.py` — recovers the key byte-by-byte and decrypts the vault.
- `solves/quorum/analyze_quorum.py` — initial inspection helper.
- `solves/quorum/output.txt` — recovered key and vault plaintext.

## Result

```
key: 26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23
PRIZE VAULT // release code
code: Shaastra{never.zero.is.never.random.c58e}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
