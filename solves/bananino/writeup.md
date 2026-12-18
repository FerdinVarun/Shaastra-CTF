# bananino (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`
**File:** `bananino` (ELF64 PIE, stripped)

### What I saw
A license checker that prints "Enter license key:", then either "Invalid key." or "License accepted. Your reward: ...". The rules said brute force is hopeless and to understand the program first; running it is Linux/WSL only.

### Tools used, and why
- `readelf`, `strings`, `objdump -d -M intel` → disassembly of `main` and `.rodata` tables.
- Python (`solve_bananino.py`) to model the checker and brute-force only `key[0]`.
- WSL to actually run `./bananino` with the recovered key and confirm the printed flag.

### The cycle
1. Disassembled the checker: requires a 12-character key, chars only `A-Z` / `0-9`.
2. For `i = 0..10`: `(3*key[i] + key[i+1]) % 256 == T1[i]`, with `T1` = 11 bytes at `.rodata 0x2020`: `29ef35eb492ce61bea3124`.
3. Final check: XOR of all 12 key bytes == `0x09`.
4. Reward loop uses 32-byte table `T2` at `0x2040`: `reward[j] = T2[j] ^ key[j % 12] ^ (j*7)`.
5. Brute-forced only `key[0]` over 0..255; each choice determines the rest through the recurrence. Filtered for the allowed charset and the XOR check → only `R3V3RS3M4NGO`.
6. Computed `reward` in Python to predict the flag, then verified by running the binary in WSL (`printf 'R3V3RS3M4NGO\n' | ./bananino`).

### Dead ends / pivots
- Considered patching the binary, but that would not give the accepted key (the challenge wants the program to print the flag itself). The recurrence plus checksum made the search only 256 possibilities.

### Result
```
key = R3V3RS3M4NGO
reward = Shaastra{k3y_g3n_m4k3s_m3_d1zzy}
```

### Ferdin varun B — my run
I disassembled `bananino`, pulled the two tables from `.rodata`, and wrote the recurrence/checksum model. Trying all 256 values for the first character gave exactly one valid key, `R3V3RS3M4NGO`.

### Thilak C — my run
I ran the binary in WSL with that key to confirm it actually accepts it and prints the reward, and checked the predicted reward string matched.
