# Bananino (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`

## Recon

`bananino` is a stripped ELF64 PIE license checker. Disassembly showed it reads a license key and:

- requires a 12-character key using only `A-Z` and `0-9`;
- checks, for `i = 0..10`:

  ```
  (3*key[i] + key[i+1]) mod 256 == T1[i]
  ```

  where `T1` is the 11-byte table at `.rodata` `0x2020`:
  `29ef35eb492ce61bea3124`;
- checks that the XOR of all 12 key bytes equals `0x09`;
- on success, computes a 32-byte reward from the table `T2` at `0x2040`:

  ```
  reward[j] = T2[j] ^ key[j % 12] ^ (j*7)
  ```

## Approach

1. Extracted the `T1` and `T2` tables from `.rodata`.
2. Brute-forced only `key[0]` over `0..255`; for each candidate, propagated the recurrence to recover `key[1..11]` uniquely.
3. Filtered candidates to printable `[A-Z0-9]` and required the final XOR to be `0x09`; this left a single key: `R3V3RS3M4NGO`.
4. Computed the reward bytes and verified locally in WSL:

   ```
   printf 'R3V3RS3M4NGO\n' | ./bananino
   ```

   The binary printed the flag.

## Scripts

- `solves/bananino/solve_bananino.py` — solves the key recurrence and computes the reward.
- `solves/bananino/disasm.txt` — disassembly notes.
- `solves/bananino/rodata.txt` — extracted `.rodata` tables.
- `solves/bananino/output.txt` — recovered key and flag.

## Result

```
key    = R3V3RS3M4NGO
reward = Shaastra{k3y_g3n_m4k3s_m3_d1zzy}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
