# Constant Time (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

## Recon

The archive contained `ctaes.py`, a known plaintext memo (`memo.txt`), the encrypted memo (`memo.txt.enc`), and the encrypted vault (`vault.txt.enc`).

Inspecting `ctaes.py` showed the S-box is computed with bit operations and **omits the GF(2^8) inverse** — only the AES affine transform remains. That makes the S-box affine over GF(2), and as a result the entire cipher (including the key schedule) is affine in the key bits.

## Approach

1. Verified the S-box is a bijection.
2. Because the cipher is affine in the key, for a fixed plaintext block `P`:

   `E(P, K) = E(P, 0) XOR M·K` over GF(2).

3. Took the first block of the padded known plaintext `memo.txt` as `P` and its ciphertext block from `memo.txt.enc`.
4. Computed `E(P, 0)` and then `E(P, e_i)` for each of the 128 single-bit keys `e_i`; the XOR difference gives the 128 columns of the linear map `M`.
5. Solved the 128×128 linear system `M·K = C XOR E(P, 0)` by Gaussian elimination over GF(2), recovering the AES key:
   `76bba2c68c5ad5edb0aa0eef76413e46`.
6. Verified the key by re-encrypting the full memo and matching `memo.txt.enc`, then decrypted `vault.txt.enc`.

## Scripts

- `solves/constant-time/solve_constant_time.py` — builds the affine map and solves the GF(2) system.
- `solves/constant-time/output.txt` — recovered key and vault plaintext notes.

## Result

```
recovered key: 76bba2c68c5ad5edb0aa0eef76413e46
memo re-encrypt matches: True
VAULT: ... Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
