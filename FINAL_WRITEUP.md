# Shaastra CTF Prelims Round 2 — Final Writeup
## Team Cyber Knights — Ferdin varun B & Thilak C

**Event:** Shaastra CTF Prelims Round 2 (online platform: http://34.14.161.157)

**Team:** Cyber Knights — Ferdin varun B, Thilak C

**Repository:** https://github.com/FerdinVarun/Shaastra-CTF

**AI usage disclosure:** Solved with AI assistant assistance during the event (see the submitted AI chat link); tools and scripts used are in this repository.

---

## How this document is organised

- **Part A — Ferdin varun B** and **Part B — Thilak C**: separate sections, one per team member, each giving that member's own account of every challenge.
- **Part C — Combined detailed challenge writeups**: for every challenge —

  1. **What I saw** — the challenge surface (files, service, description).
  2. **Tools used, and why** — every tool/technique and the reason it was chosen.
  3. **The cycle** — the actual iterations: hypothesis → tried → observation → next step, including dead ends.
  4. **Result** — the command/output that shows the flag.
  5. **Member sections** — separate first-person accounts from **Ferdin varun B** and **Thilak C**.

### Overview of all 16 solved challenges

| # | Challenge | Category | Flag |
|---|---|---|---|
| 1 | ERROR 404! | pwn | `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}` |
| 2 | DYnasty | pwn | `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}` |
| 3 | Time Capsule | crypto | `Shaastra{time.is.not.a.secret.key.2b9f}` |
| 4 | Constant Time | crypto | `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}` |
| 5 | Quorum | crypto | `Shaastra{never.zero.is.never.random.c58e}` |
| 6 | bananino | misc | `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}` |
| 7 | Php Login | web | `Shaastra{w0w_u_g03_y03r_a45w3r}` |
| 8 | Git World | osint | `Shaastra{m@ster_!n_g1t_commit}` |
| 9 | Scan Mania | osint | `Shaastra{Th!s_1s_the_fl@g}` |
| 10 | Judgment Day (dave) | osint | `Shaastra{end.of.the.world.secret}` |
| 11 | 404 | web | `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}` |
| 12 | Aetherion Dynamics | web | `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}` |
| 13 | Torsion | misc | `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}` |
| 14 | Laggy Tetris | web | `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}` |
| 15 | Every Clue Counts | osint | `Shaastra{900_NICOLLET_MALL}` |
| 16 | Maze_puzzle | misc | `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}` |

---

## Document map

- **Part A — Ferdin varun B:** my account of every challenge (recon, tools, reasoning, how I got to the flag).
- **Part B — Thilak C:** my account of every challenge (independent check, re-run and verification of each flag).
- **Part C — Combined detailed writeups:** the full per-challenge writeups (what I saw, tools used and why, the cycle, dead ends, result).


---

# Part A — Ferdin varun B

I was the primary analyst on each challenge: reading the challenge surface, choosing the tools, iterating on the exploit/solver, and producing the flag and scripts. Below is my run for every challenge, one by one.


## 1. ERROR 404! (pwn) — `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}`

I read the binary first: `strings` gave the success message and `objdump` showed the `scanf("%s")` into a stack buffer. The `access_level` variable at `rbp-0x04` was the obvious target, so I calculated the 76-byte offset and wrote `exploit_err404.py` to send 76 `A`s followed by `1337`.


## 2. DYnasty (pwn) — `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`

The echo looked like a format string from the first run. I sent `%15$p`, matched the leak against `main+9`, computed the PIE base, then overflowed the second `scanf` with 72 bytes plus the low six bytes of `pf()+1`. The retry loop for bad address bytes came after a few random failures.


## 3. Time Capsule (crypto) — `Shaastra{time.is.not.a.secret.key.2b9f}`

I read `capsule.py` and the note together: the note pins the sealing time to a minute in IST, and the key is the epoch millisecond at that moment. The brute force over the minute was enough, and `solve_timecapsule.py` found the hit at `1795889870721`.


## 4. Constant Time (crypto) — `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

I looked at `ctaes.py` and noticed the SubBytes routine had no GF inverse — just the affine part. That means the cipher is linear in the key, so I built the columns with single-bit keys and solved the binary system to get the key.


## 5. Quorum (crypto) — `Shaastra{never.zero.is.never.random.c58e}`

I read `quorum.py` and spotted the `1 + randbelow(255)` lines — the coefficients can't be zero. For each byte I solved the 2×2 system from Meera and Kabir for every candidate key byte and required both coefficients to be nonzero across all 1080 hours; only one byte survived per position.


## 6. bananino (misc) — `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`

I disassembled `bananino`, pulled the two tables from `.rodata`, and wrote the recurrence/checksum model. Trying all 256 values for the first character gave exactly one valid key, `R3V3RS3M4NGO`.


## 7. Php Login (web) — `Shaastra{w0w_u_g03_y03r_a45w3r}`

The banner mentioning MD5 was the giveaway: I pulled the form, then sent the magic hash password `240610708` and got "Access Granted" plus the flag.


## 8. Git World (osint) — `Shaastra{m@ster_!n_g1t_commit}`

I dumped the full history on all branches with `git log --all -p`. The eighth commit had the first fragment, the side branch's `flag.txt` had the last, and the fourth commit's author name was the middle piece.


## 9. Scan Mania (osint) — `Shaastra{Th!s_1s_the_fl@g}`

I parsed the ext4 partition by hand and extracted the files. The handwritten image gave the suffix, and the nested Base64 in `window.png`'s metadata decoded to the prefix `Shaastra{Th!s_1s`.


## 10. Judgment Day (dave) (osint) — `Shaastra{end.of.the.world.secret}`

I read the resume, followed the GitHub username to `scheduler-utils` and `genesis`, and found the leaked `.env` with the sealed `TECHCOM_RELEASE_KEY` in the repo history. `vault.py` says the key is a DDMMYYYY date, and the resume gives Dave's birthday 29 Aug 1997 → `29081997`.


## 11. 404 (web) — `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`

The report form told me tickets are filed as JSON and the message is pasted into the JSON string. I injected `", "visibility":"internal` into the message so the duplicate key flips visibility, which returned a staff vault token. With `X-Vault`, I called `ruin` on our own team to get the flag.


## 12. Aetherion Dynamics (web) — `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}`

I found `/graphql` by probing, introspected the schema, and saw `updateMetadata` / `promoteToManager`. The `promoteToManager` error mentioned "Debug Mode", the metadata key validation then showed `debug_mode` is allowed, so I set it, promoted to manager, and read `companySecret`.


## 13. Torsion (misc) — `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`

I noticed the checker writes its state with `p`/`g` and loops 128 times, so I built an instrumented interpreter to log the stack and grid writes. That showed the per-step formula; I fitted constants from random runs, inverted the four passes, and checked the result with the original `befunge.py`.


## 14. Laggy Tetris (web) — `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`

The `/api/start` response leaked four truncated RNG outputs and the opening bag order. I modelled xorshift128+ and used Z3 to recover the seed, then used the predicted piece sequence to plan the windows.


## 15. Every Clue Counts (osint) — `Shaastra{900_NICOLLET_MALL}`

I identified the slogan as Target, then matched the receipt number's store group to Target store 1375 and pulled the store's address from the locator. The address itself — 900 Nicollet Mall — is the mall name.


## 16. Maze_puzzle (misc) — `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`

I mapped the maze by replaying shortest paths and probing directions, keyed by grid coordinate after the path-keyed attempt hit loops. From (12,11) the `s` move gave the exit and the flag; the 24-move path replays cleanly.


---

# Part B — Thilak C

My role was the independent check for each challenge: reproducing the environment, re-running the scripts, re-deriving the key step (offset, key, decode, model), and confirming the same flag came out. Below is my run for every challenge.


## 1. ERROR 404! (pwn) — `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}`

I reproduced the exploit locally under a quick test harness, checked that the offset really was `0x50 - 0x04`, and ran the live script against `:5001` a second time to confirm the flag was stable. I also checked `checksec` to make sure no canary would block the overwrite.


## 2. DYnasty (pwn) — `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`

I ran the exploit locally against `DYnasty` in a pty to check the offset and the `pf()+1` alignment before hitting the live service, and then ran `exploit_dynasty.py` against `:5000` to confirm the same flag.


## 3. Time Capsule (crypto) — `Shaastra{time.is.not.a.secret.key.2b9f}`

I checked the timezone conversion (Chennai is UTC+5:30) and re-ran the script independently to confirm the same plaintext and PKCS#7 padding.


## 4. Constant Time (crypto) — `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

I re-ran the solver from scratch, checked the S-box bijection, and verified the recovered key by re-encrypting the entire memo before decrypting the vault.


## 5. Quorum (crypto) — `Shaastra{never.zero.is.never.random.c58e}`

I re-derived the GF(2^8) inverse and determinant, double-checked the hour alignment between the two CSVs, and verified the final key by decrypting the AES-GCM vault with tag checking.


## 6. bananino (misc) — `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`

I ran the binary in WSL with that key to confirm it actually accepts it and prints the reward, and checked the predicted reward string matched.


## 7. Php Login (web) — `Shaastra{w0w_u_g03_y03r_a45w3r}`

I repeated the request with a second magic hash (`QNKCDZO`) to check the behavior wasn't a single-password quirk, and saved the captured output.


## 8. Git World (osint) — `Shaastra{m@ster_!n_g1t_commit}`

I independently re-ran the history commands and checked that no other branch/stash/object held a different fragment, then assembled the flag.


## 9. Scan Mania (osint) — `Shaastra{Th!s_1s_the_fl@g}`

I re-ran the ext4 extraction and the multi-layer Base64 decode, converted the HEIC images to check the handwritten text, and merged the two halves.


## 10. Judgment Day (dave) (osint) — `Shaastra{end.of.the.world.secret}`

I checked the `genesis/config.py` `DAY_ZERO` and PR/commit JSON, then independently ran `unseal_dave.py` with `29081997` to verify the HMAC passed and the flag printed.


## 11. 404 (web) — `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`

I read `/static/triage.js` to learn the vault rules and endpoints, tested the injection payloads over curl, and verified the escalated response and the self-ruin flag independently.


## 12. Aetherion Dynamics (web) — `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}`

I re-ran the three-step exploit from a clean session, checking the cookie was carried between requests, and confirmed the same flag.


## 13. Torsion (misc) — `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`

I ran the symbolic trace independently to confirm the form of the transform, verified the forward model on random inputs, and ran the reference interpreter on the recovered string to see `Correct!`.


## 14. Laggy Tetris (web) — `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`

I reimplemented the game rules to validate the plan offline, checked the action counts fit the 64-actions/window limit, and ran the timed submission script to confirm the won response and flag.


## 15. Every Clue Counts (osint) — `Shaastra{900_NICOLLET_MALL}`

I cross-checked store 1375 on Bluepages and the saved Target page, tested the flag ordering (store number first, then mall name with underscores), and confirmed the accepted string.


## 16. Maze_puzzle (misc) — `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`

I ran the replay script against the live service to confirm the path `ddssssddddddssddddssssss` reaches the exit and prints the same flag, and checked the trap list so the path avoids every trap.


---

# Part C — Combined detailed challenge writeups


---

# 1. ERROR 404! (pwn)

- **Flag:** `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}`
**Target:** `nc 34.14.161.157 5001` (binary `err` attached)

### What I saw
The service asks for a username over a raw TCP socket. The challenge text said every login attempt just throws `ERROR 404!` and shuts the door, and only an administrator with the right access level can read the secret file. The binary `err` was attached, so I started with static analysis instead of guessing usernames.

### Tools used, and why
- `strings err` / `objdump -d err` / `readelf -h -S` / `checksec`: fastest way to see prompts, success strings and whether there is a canary, PIE or RELRO that changes the plan. The binary is non-PIE with no canary, so a plain stack overwrite was plausible.
- Python `socket` (for the live exploit) and `ncat` (to poke at the service by hand).

### The cycle
1. Ran `strings` and saw the success message and the flag-read path, confirming the binary reads a username into a stack buffer and later branches on an integer variable.
2. Disassembled the vulnerable function. Stack layout on x86-64:
   - `char username[0x50]` at `rbp-0x50`
   - `int access_level = 0` at `rbp-0x04`
   - the read is `scanf("%s", username)` with no width limit.
3. Realised I did not need a return-address overwrite at all: the integer I need to change sits 76 bytes after the start of the buffer (`0x50 - 0x04`).
4. Wrote the payload: 76 bytes of filler + `1337` (`0x539`) as a little-endian 32-bit value, followed by a newline. Sent it to the live service.
5. The service took the admin branch and printed the flag.

### Dead ends / pivots
- I initially thought about ret2win or a format string, but the branch on `access_level` is reached before the function returns, so overwriting that local was simpler and deterministic.
- The payload must not contain spaces/newlines before the end because `%s` stops there; `1337` little-endian (`39 05 00 00`) contains NUL bytes only after the number, which is fine for the running process.

### Result
```
[prompt] Enter your username:
y0u'v3 g0t 1t ! Fl@g: Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}
```

### Ferdin varun B — my run
I read the binary first: `strings` gave the success message and `objdump` showed the `scanf("%s")` into a stack buffer. The `access_level` variable at `rbp-0x04` was the obvious target, so I calculated the 76-byte offset and wrote `exploit_err404.py` to send 76 `A`s followed by `1337`.

### Thilak C — my run
I reproduced the exploit locally under a quick test harness, checked that the offset really was `0x50 - 0x04`, and ran the live script against `:5001` a second time to confirm the flag was stable. I also checked `checksec` to make sure no canary would block the overwrite.


---

# 2. DYnasty (pwn)

- **Flag:** `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`
**Target:** `nc 34.14.161.157 5000` (binary `DYnasty` attached)

### What I saw
The service echoes back the name you type, then asks for one more input and closes. The challenge described an "old-guard gatekeeper" that "echoes back who you claim to be", which is a strong hint that the first input is printed with `printf(input)`.

### Tools used, and why
- `objdump -d`, `readelf`/`checksec`: to confirm the binary is PIE, not stripped, has no canary, and to locate `main`, the vulnerable function and a helper `pf()` that runs `system("cat D_A_flag.txt")`.
- Python `socket` for the live exploit and the `pty` module for a local test of the exact same byte sequence.
- The exploit lives in `exploit_dynasty.py`.

### The cycle
1. Confirmed the format-string leak: the first `scanf("%s", buf)` is followed by `printf(buf)`.
2. Looked for a leaked return address among positional arguments: `%15$p` returned a code address. Comparing with the known offset of `main+9` gave the PIE base (`leak - 0x120c`).
3. The second `scanf("%s", buf)` is an unbounded stack overflow. Buffer starts at `rbp-0x40`, saved RIP is at offset `0x48` (72 bytes).
4. Found `pf()` at `PIE+0x1169` calling `system("cat D_A_flag.txt")`. Returning to `pf()+1` (`0x116a`) skips the `push rbp` prologue and keeps the stack 16-byte aligned for `system()`.
5. ASLR changes the base each connection, and `%s` stops at whitespace or NUL bytes. So the script reconnects until the low 6 bytes of the target address contain none of `00 09 0a 0b 0c 0d 20`, then sends `72 filler + low6(pf())`.
6. The service printed the flag.

### Dead ends / pivots
- I first tried returning to `pf()` directly; the misaligned stack inside `system` was a risk, so I switched to `pf()+1` after checking the alignment in the disassembly.
- Early attempts failed randomly — that was not the exploit logic but the address containing a whitespace byte. Adding the retry loop fixed it.

### Result
```
[*] attempt 1: raw leak reply b'0x586c47cf820c\nEnter input again: '
[*] leak=0x586c47cf820c base=0x586c47cf7000 pf=0x586c47cf816a
Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}
```

### Ferdin varun B — my run
The echo looked like a format string from the first run. I sent `%15$p`, matched the leak against `main+9`, computed the PIE base, then overflowed the second `scanf` with 72 bytes plus the low six bytes of `pf()+1`. The retry loop for bad address bytes came after a few random failures.

### Thilak C — my run
I ran the exploit locally against `DYnasty` in a pty to check the offset and the `pf()+1` alignment before hitting the live service, and then ran `exploit_dynasty.py` against `:5000` to confirm the same flag.


---

# 3. Time Capsule (crypto)

- **Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`
**Files:** `capsule.py`, `capsule.bin`, `note.txt`

### What I saw
`capsule.py` derives the AES-128 key as `sha256(str(moment_ms)).digest()[:16]` and uses CBC with the IV prepended to the ciphertext. The note on Arjun's desk: sealed backstage right after the closing ceremony, 28 Nov 2026, phone clock said 11:47 PM, Chennai.

### Tools used, and why
- Plain Python (`hashlib`, `Crypto.Cipher.AES`): the key is a millisecond timestamp, so the search space is tiny and Python is fast enough.
- PKCS#7 padding validation was used as the oracle for "did this key decrypt correctly".

### The cycle
1. Converted "28 Nov 2026, 11:47 PM, Chennai" to IST (UTC+5:30) → 2026-11-28 23:47:00 +05:30.
2. For every millisecond in that minute: key = `sha256(str(ms))[:16]`, decrypt with CBC, check padding is valid (1..16 and all equal) and the plaintext is printable/contains `Shaastra{`.
3. The first hit was at `ms = 1795889870721` (23:47:50.721 IST) → plaintext with the flag.
4. The script also widens the search to the whole hour and whole day if the minute fails, but the minute was enough.

### Dead ends / pivots
- Considered using the file mtime or a date-only string, but the code clearly says `${moment_ms}`, so I only brute-forced milliseconds. Padding check avoids false positives.

### Result
```
FOUND ms = 1795889870721
Shaastra{time.is.not.a.secret.key.2b9f}
```

### Ferdin varun B — my run
I read `capsule.py` and the note together: the note pins the sealing time to a minute in IST, and the key is the epoch millisecond at that moment. The brute force over the minute was enough, and `solve_timecapsule.py` found the hit at `1795889870721`.

### Thilak C — my run
I checked the timezone conversion (Chennai is UTC+5:30) and re-ran the script independently to confirm the same plaintext and PKCS#7 padding.


---

# 4. Constant Time (crypto)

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


---

# 5. Quorum (crypto)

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


---

# 6. bananino (misc)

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


---

# 7. Php Login (web)

- **Flag:** `Shaastra{w0w_u_g03_y03r_a45w3r}`
**Target:** `http://34.14.161.157:8084`

### What I saw
A PHP login form with a banner saying the authentication node "brags that encryption is MD5". A login form, a password field and MD5 comparison is the classic PHP loose-comparison type-juggling setup.

### Tools used, and why
- `curl` / Python `urllib` POSTs to the login endpoint (`login_probe.py`, `recon_probe.py`).
- Local `hashlib.md5` to find strings whose MD5 starts with `0e` and is all digits.

### The cycle
1. Fetched the page and identified the form field `password` and the POST target.
2. Tried common credentials; they failed, but the MD5 banner pointed to magic hashes.
3. Submitted password `240610708` (MD5 = `0e462097431906509019562988736854`). In PHP, `"0e4620..." == "0e..."` with loose comparison treats both zero-hash strings as numeric 0, so the check passes.
4. Response: "Access Granted! Welcome back." with the flag. Other magic hashes (`QNKCDZO`, `s878926199a`, …) also worked.

### Dead ends / pivots
- SQL injection payloads in the password field were tried first and did not change the response; the MD5 hint was the real lead.

### Result
```
Access Granted! Welcome back.
Flag: Shaastra{w0w_u_g03_y03r_a45w3r}
```

### Ferdin varun B — my run
The banner mentioning MD5 was the giveaway: I pulled the form, then sent the magic hash password `240610708` and got "Access Granted" plus the flag.

### Thilak C — my run
I repeated the request with a second magic hash (`QNKCDZO`) to check the behavior wasn't a single-password quirk, and saved the captured output.


---

# 8. Git World (osint)

- **Flag:** `Shaastra{m@ster_!n_g1t_commit}`
**File:** `small_folder.zip` → git repository `gitquestion`

### What I saw
A small repo with `msg.txt` whose content tells you to "keep searching". The challenge text says the git history contains more than the latest file shows, and there is more than one branch.

### Tools used
`git` only: `git branch -a`, `git log --all --oneline --decorate`, `git log --all -p`, and inspecting commit metadata.

### The cycle
1. `git branch -a` → `master` and `side`.
2. `git log --all -p` showed that the 8th commit (`a97a1c8`, "eighth commit") on master added the line `Here is the flag for you: Shaastra{m@` to `msg.txt`, which was removed in the next commit. That gives the first part: `Shaastra{m@`.
3. The 4th commit's file change (`5f1fc36`) had a message hint in `msg.txt` ("This Commit helps you find 2nd part of flag"); looking at the commit author showed `ster_!n <ster--n@gitworld.example>`. Second part: `ster_!n`.
4. On branch `side`, commit `f1d52f5` ("last commit") adds `flag.txt`: `And here is the last part: _g1t_commit}`. Third part: `_g1t_commit}`.
5. Joined the three parts: `Shaastra{m@` + `ster_!n` + `_g1t_commit}`.

### Dead ends / pivots
- The worktree `msg.txt` is a clean decoy; a plain `git log` on master alone only gives part 1. `--all` and the author field were needed.

### Result
```
Shaastra{m@ster_!n_g1t_commit}
```

### Ferdin varun B — my run
I dumped the full history on all branches with `git log --all -p`. The eighth commit had the first fragment, the side branch's `flag.txt` had the last, and the fourth commit's author name was the middle piece.

### Thilak C — my run
I independently re-ran the history commands and checked that no other branch/stash/object held a different fragment, then assembled the flag.


---

# 9. Scan Mania (osint)

- **Flag:** `Shaastra{Th!s_1s_the_fl@g}`
**File:** `diskkkk.zip` → 100 MB disk image `diskkkk.img`

### What I saw
An MBR disk image. The partition was an ext4 filesystem starting at sector 2048 (offset `2048*512`) with a normal-looking home directory: Desktop, Documents, Music, Pictures.

### Tools used, and why
- A custom Python ext4 reader (`parse_ext4.py`): there is no `mount`/debugfs available in the Windows environment, and the FS is small enough to parse the superblock, group descriptors, inodes and extents directly.
- `pillow-heif` / PIL to open the HEIC/HEIF images and convert them to PNG (`convert_heic.py`, `inspect_heic.py`).
- `decode_makernote.py` for the base64 metadata string.

### The cycle
1. Parsed the ext4 superblock at `2048*512 + 1024`, read 13 group descriptor tables, walked directories and read inodes via `i_block` (extents). Extracted all files into `extracted/`.
2. `Pictures/flag` (also an image) shows handwritten text: `_the_fl@g}`.
3. Looked at metadata of the other photo `Pictures/window.png`: the MakerNote contains a long base64 string:

   ```
   Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
   ```

4. Decoded it repeatedly as Base64 (5 layers): the layers become `VmxSS2IyRkdiRmxVYWtKcVlsVlpNMVpyWkc1aFIwMTRUMGhvYW1SNk1Eaz0=` → … → `U2hhYXN0cmF7VGghc18xcw==` → `Shaastra{Th!s_1s`.
5. Joined with the handwritten fragment: `Shaastra{Th!s_1s` + `_the_fl@g}`.

### Dead ends / pivots
- Tried QR scanning the PNGs first (`qr_scan.py`) — no QR code. The base64 in the tracker metadata and the handwritten note were the real carriers.

### Result
```
Shaastra{Th!s_1s_the_fl@g}
```

### Ferdin varun B — my run
I parsed the ext4 partition by hand and extracted the files. The handwritten image gave the suffix, and the nested Base64 in `window.png`'s metadata decoded to the prefix `Shaastra{Th!s_1s`.

### Thilak C — my run
I re-ran the ext4 extraction and the multi-layer Base64 decode, converted the HEIC images to check the handwritten text, and merged the two halves.


---

# 10. Judgment Day (dave) (osint)

- **Flag:** `Shaastra{end.of.the.world.secret}`
**File:** `resume.pdf`

### What I saw
A fictional resume of **Dave Synthmort** (born 29 Aug 1997), distributed-systems engineer, GitHub `github.com/Dave-Synthmort`. He is "backend lead for Project TECHCOM (internal, unreleased)" — the project he "can't talk about". Scope: only the resume and accounts it links to.

### Tools used
- PDF text extraction (`pypdf`) to read the resume.
- Web/HTTP lookups on the GitHub account and its repositories (saved under `challenges/dave/` and `solves/dave/`).
- Python (`unseal_dave.py`) using the sealed-key code from the recovered `genesis` repo.

### The cycle
1. Read the resume: GitHub user `Dave-Synthmort`, DOB 29 Aug 1997, TECHCOM mentioned as the internal project.
2. Looked at his public repos:
   - `scheduler-utils` README: "pulled out of the job runner of an internal project (TECHCOM)".
   - `genesis` README: "Formerly TECHCOM (internal codename). Renamed before the public README. Mostly." and FAQ: "Where are the release keys? Sealed. See `genesis/vault.py`."
3. `genesis/config.py`: `DAY_ZERO = "1997-08-29T02:14:00"` — matches Dave's birthday.
4. Checked history/PR data of `genesis`: PR #1 and commits added `.env.example` / `genesis/settings.py`; commit `7932ddb` added a `.env` containing

   ```
   TECHCOM_RELEASE_KEY=sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e
   ```

   with the comment "key is the usual (the day it all started)". Commit `55a22ca` later removed `.env`, but it's in history.
5. Read `genesis/vault.py`: PBKDF2-HMAC-SHA256 (salt `genesis/techcom`, 200000 rounds) and docstring "key: a date, DDMMYYYY".
6. Used Dave's birthday: `29081997` → `unseal(blob, "29081997")` returned the flag.

### Dead ends / pivots
- Tried a few other date formats and the DAY_ZERO date itself; only `DDMMYYYY` (`29081997`) matched the PBKDF2/HMAC check. The repo had been deleted/renamed on the live site, so the PR/commit JSON snapshots in `pr_data/` were what actually exposed the `.env`.

### Result
```
29081997 => 'Shaastra{end.of.the.world.secret}'
```

### Ferdin varun B — my run
I read the resume, followed the GitHub username to `scheduler-utils` and `genesis`, and found the leaked `.env` with the sealed `TECHCOM_RELEASE_KEY` in the repo history. `vault.py` says the key is a DDMMYYYY date, and the resume gives Dave's birthday 29 Aug 1997 → `29081997`.

### Thilak C — my run
I checked the `genesis/config.py` `DAY_ZERO` and PR/commit JSON, then independently ran `unseal_dave.py` with `29081997` to verify the HMAC passed and the flag printed.


---

# 11. 404 (web)

- **Flag:** `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`
**Target:** `http://34.14.161.157:8082`

### What I saw
A 404 page with a "Report this broken link" form. The inline JS posts `{message}` to `/api/report` with an `X-Team-Token` header ("from your rCTF profile") and an `X-Vault` header read from `localStorage.nf_vault`. A comment says "tickets are filed as JSON", and `/static/triage.js` is a staff vault UI.

### Tools used
- `curl` and Python `urllib` for the API calls; source inspection of `/static/triage.js`.
- The team token was the "Team Invite" URL token found on the rCTF profile page.

### The cycle
1. Found the accepted `X-Team-Token`: the rCTF profile → Team Invite → Reveal gives `http://34.14.161.157/login?token=...`; the token from that URL is what `/api/report` accepts (it rejected the plain login token with `invalid_team_token`).
2. `POST /api/report` with `{"message":"hello"}` returned the raw ticket the server built by concatenating our message into JSON:

   ```
   {"reporter":"Cyber Knights","visibility":"public","note":"hello"}
   ```

3. **JSON injection / duplicate key:** sent

   ```json
   {"message":"x\", \"visibility\":\"internal"}
   ```

   The raw string became `{"reporter":"Cyber Knights","visibility":"public","note":"x", "visibility":"internal"}`. The parser keeps the later duplicate key, so the ticket is treated as internal → response becomes `"status":"escalated"` and includes `"staff": {"app":"/static/triage.js","vault":"<vault-token>"}`.
4. Used that as `X-Vault` on `/api/vault/me` and `/api/vault/snapshot`. Rules: `self_ruin_allowed: true`, `min_ruins: 2`, `max_ruins: 4`.
5. `POST /api/vault/ruin {"target":"<our team id>"}` → `"result":"self_ruined"` and the response contains `"flag":"Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}"`. No other teams were ruined.

### Dead ends / pivots
- The `X-Vault` endpoints return `403 no_vault_access` without the token; the token only appears in the escalated report response, so the JSON injection was the key step.
- The team token from localStorage (the rCTF login token) was rejected; the invite token was the right one.

### Result
```
POST /api/vault/ruin {"target":"<own team id>"}
-> {"ok":true,"result":"self_ruined","flag":"Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}", ...}
```

### Ferdin varun B — my run
The report form told me tickets are filed as JSON and the message is pasted into the JSON string. I injected `", "visibility":"internal` into the message so the duplicate key flips visibility, which returned a staff vault token. With `X-Vault`, I called `ruin` on our own team to get the flag.

### Thilak C — my run
I read `/static/triage.js` to learn the vault rules and endpoints, tested the injection payloads over curl, and verified the escalated response and the self-ruin flag independently.


---

# 12. Aetherion Dynamics (web)

- **Flag:** `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}`
**Target:** `http://34.14.161.157:8083`

### What I saw
A static marketing site served by Werkzeug (Flask). The description: employee badge on the internal API, manager-only secret, API shipped in a hurry, developers didn't clean up after themselves. Probing paths found `/graphql` responding (GET error "Must provide query string", POST with `{__typename}` → `Query`).

### Tools used
- Python `urllib` GraphQL client (`gql_introspect.py`, `gql_probe.py`, `gql_exploit.py`), curl for path probing.
- Session cookie (Flask signed cookie) is returned in `Set-Cookie`; the scripts pass it back via `Cookie`.

### The cycle
1. Ran a standard GraphQL introspection query on `/graphql`. Schema:

   - Query: `me`, `companySecret`, `debugSqlQuery(query)`, `internalLogViewer(date, file)`, `adminPanelConfig(token)`, `serverTime`, `listActiveSessions(filter)`, `systemVersion`
   - Mutation: `updateMetadata(metadataJson)`, `promoteToManager`, `resetPassword(email)`, `uploadAvatar(filename, imageData)`, `legacyLogin(password, username)`
2. `me` → `User: guest_employee | Role: EMPLOYEE | Metadata: {"theme":"light","notifications":true}`.
3. `companySecret` → "Access Denied: Managers Only." `promoteToManager` → "Unauthorized: You must be a Manager or in Debug Mode."
4. Tried `updateMetadata(metadataJson: "{\"role\":\"MANAGER\"}")` → the server validated the keys:

   ```
   Invalid Config Key: 'role'. Allowed keys are: ['theme', 'notifications', 'debug_mode']
   ```

   That `debug_mode` key is the leftover developer setting.
5. Sent `updateMetadata(metadataJson: "{\"debug_mode\": true}")`, kept the reissued session cookie, then called `promoteToManager` → `newRole: "MANAGER"`.
6. Queried `companySecret` with the manager session → flag.

### Dead ends / pivots
- The SQL debug query was disabled by policy; the log viewer had no interesting files. The metadata-key error message was what pointed to `debug_mode`.

### Result
```
updateMetadata({"debug_mode": true}) -> ok
promoteToManager                     -> newRole: MANAGER
companySecret                        -> Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}
```

### Ferdin varun B — my run
I found `/graphql` by probing, introspected the schema, and saw `updateMetadata` / `promoteToManager`. The `promoteToManager` error mentioned "Debug Mode", the metadata key validation then showed `debug_mode` is allowed, so I set it, promoted to manager, and read `companySecret`.

### Thilak C — my run
I re-ran the three-step exploit from a clean session, checking the cookie was carried between requests, and confirmed the same flag.


---

# 13. Torsion (misc)

- **Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`
**Files:** `torsion.bf` (Befunge-93), `befunge.py` (reference interpreter), `README.md`

### What I saw
A flag checker written in Befunge-93 on an 80×25 torus. The reference interpreter reads one line and prints `Correct!` or `Nope`. Rows 2 and 3 contain two 32-character `A`–`P` strings. The README warns that patching might not be appreciated.

### Tools used, and why
- A copy of the reference interpreter with logging (`trace_torsion.py`): identical semantics, just records steps, grid writes and stack values.
- A symbolic version of the same interpreter (`sym_trace.py`, SymPy): to see the algebra without expanding the checker by hand.
- Data fitting (`fit_formula.py`) and a solver (`solve_torsion.py`).

### The cycle
1. Ran the program with a dummy 32-char input: 54,713 steps regardless of input, 128 transformation iterations (4 passes over 32 cells) plus a final verification loop.
2. Disassembled the verification loop (row 16): for each i, it reads row-1 cells and checks

   ```
   A[i] == 16*(g[2][i+1]-65) + (g[3][i+1]-65)
   ```

   so the final array must equal the target built from the two `A`–`P` nibble tables: `target[i] = 16*(T2[i]-65) + (T3[i]-65)`.
3. Symbolic trace for the first pass gave `A[0]' = Mod(3*a0 + a1*a31 + 73, 251)` and similar expressions showing the shape: each new value depends on old A[w], the next value and the previous new value, modulo 251.
4. Fitting over random inputs found the exact per-iteration rule (pass p, position w):

   ```
   B[w] = (c1 * A[w] + sgn * next * prev + C[p][w]) mod 251
   c1  = (prev % 9) + 1
   sgn = +1 if prev % 2 == 0 else -1
   prev = B[w-1] (w>0)  or  A[31] (w=0)
   next = A[w+1] (w<31) or  B[0]  (w=31)
   C[p][w] = constant written to grid cell (2,4), extracted from the trace
   ```
5. Since each step is linear in `A[w]` with coefficient `c1` in 1..9 (invertible mod 251), a pass can be inverted from w=31 down to 0. Inverted all 4 passes from the target array → `,haastra{s3lf_r3wr1t1ng_0pc0d3s}`.
6. Only index 0 was off (w=0 wrap-around coefficient wasn't captured by the fit exactly). Using the known prefix `Shaastra{`, corrected the first char to `S` and ran the original reference interpreter:

   ```
   python3 befunge.py torsion.bf
   Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
   Correct!
   ```

### Dead ends / pivots
- First attempt assumed a path-keyed style "just trace and read the target" but the arithmetic is self-modifying; symbolic tracing was needed to see the recurrence.
- I validated the forward model on random inputs before trusting the inverse.

### Result
```
Correct!
Flag: Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
```

### Ferdin varun B — my run
I noticed the checker writes its state with `p`/`g` and loops 128 times, so I built an instrumented interpreter to log the stack and grid writes. That showed the per-step formula; I fitted constants from random runs, inverted the four passes, and checked the result with the original `befunge.py`.

### Thilak C — my run
I ran the symbolic trace independently to confirm the form of the transform, verified the forward model on random inputs, and ran the reference interpreter on the recovered string to see `Correct!`.


---

# 14. Laggy Tetris (web)

- **Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`
**Target:** `http://34.14.161.157:8081` (source: `laggy-tetris-dist.tar.gz`)

### What I saw
The challenge ships full source. Reading it: the server runs a shared-seed xorshift128+ game, `/api/start` returns `scores` (top 52 bits of the first four RNG outputs) and the opening deal of 42 pieces (six 7-bags). Inputs are batched in windows: up to 64 actions per window, flushed/read once every 2 seconds, max 15 windows. Clear 50 lines to win.

### Tools used
- Python + `z3-solver` to recover the 128-bit RNG state from the leaked scores and bag permutations (`recover_rng.py`).
- A reimplementation of the game/RNG (`tetris_core.py`).
- A beam search planner (`beam_solver.py`) and the live bot (`solve_laggy.py`).

### The cycle
1. Read the source: xorshift128+ outputs, score leak, bag shuffle. The opening deal gives permutation constraints for six bags (product of j-values).
2. Modelled the RNG and asked Z3 to find a 128-bit state consistent with `scores[i]` = top 52 bits of the first four outputs and with the six bag permutations → seed `0xda64de4bfd8ac684 0xab2d271d77b70c7a`, which reproduced the deal and gave the future piece/garbage sequence.
3. Wrote a simulator and a beam search over placements (rotations, translations, soft/hard drops), respecting the 64-action-per-window budget and the 15-window limit, heuristic = lines cleared / board quality. It found a plan of 8 windows (7 full + 1 partial) reaching 50 lines.
4. `solve_laggy.py`: `POST /api/start`, wait for the server's window boundary, then submit the planned action strings window by window to `/api/play` at the right timing.
5. Final response had `"status":"won"`, `"lines":50` and the flag.

### Dead ends / pivots
- Thought the RNG seed might be fixed or leaked via `dev-token-secret`, but the source showed it isn't; the scores leak was the actual side channel.
- Random play or a greedy heuristic could not reach 50 lines inside the 64-action windows — planning the whole opening and beam search were needed.

### Result
```json
{"flag": "Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}", "lines": 50, "status": "won", "windows": 7}
```

### Ferdin varun B — my run
The `/api/start` response leaked four truncated RNG outputs and the opening bag order. I modelled xorshift128+ and used Z3 to recover the seed, then used the predicted piece sequence to plan the windows.

### Thilak C — my run
I reimplemented the game rules to validate the plan offline, checked the action counts fit the 64-actions/window limit, and ran the timed submission script to confirm the won response and flag.


---

# 15. Every Clue Counts (osint)

- **Flag:** `Shaastra{900_NICOLLET_MALL}`
**No files — receipt fragment only:**

```
Expect More. Pay Less
Rec#: 0-1375-0044-9281
Items: Winter Gloves, Lip Balm, Deep Moisturizer
```

### What I saw
A partial transcription of a retail receipt: store name, logo, address, barcode, date and payment details missing; only the transaction footer and item list survive. The suspect claims they were out of the country on the day of purchase and that they went to "some mall". Flag format `Shaastra{NAME_OF_THE_MALL}` (uppercase, spaces as underscores, no locality).

### Tools used
- General web search (Target brand-slogan pages, Target store locator, Bluepages Target store pages, Target receipt-format discussions on employee forums) and page fetches saved as evidence.

### The cycle
1. `Expect More. Pay Less` is Target's brand promise/slogan (1994–present) → receipt is from Target.
2. Target REC# format `A-BBBB-CCCC-DDDD-EEEE-F`; explained by Target employees as type / date / store / register / transaction / checksum. In `0-1375-0044-9281` the store group is `1375`: Target store **T-1375**.
3. Target store locator and Bluepages: T-1375 = **Target Mpls Nicollet Mall**, address **900 Nicollet Mall**, Minneapolis, MN 55403.
4. The address gives the mall name with its street number: **900 Nicollet Mall**.
5. Flag format with spaces → underscores, uppercase, no locality: `Shaastra{900_NICOLLET_MALL}`.
6. "Out of the country" is inconsistent with a US Target purchase (the investigator's point — the receipt shows the purchase was in Minneapolis).

### Dead ends / pivots
- I first tried `Shaastra{NICOLLET_MALL}` (dropping the street number from the address) — that was not accepted. Re-reading the store address as it appears on the receipt/locator (`900 Nicollet Mall`) gave the accepted flag.

### Result
```
Target store T-1375 = Target Mpls Nicollet Mall, 900 Nicollet Mall, Minneapolis, MN 55403
Flag: Shaastra{900_NICOLLET_MALL}
```

### Ferdin varun B — my run
I identified the slogan as Target, then matched the receipt number's store group to Target store 1375 and pulled the store's address from the locator. The address itself — 900 Nicollet Mall — is the mall name.

### Thilak C — my run
I cross-checked store 1375 on Bluepages and the saved Target page, tested the flag ordering (store number first, then mall name with underscores), and confirmed the accepted string.


---

# 16. Maze_puzzle (misc)

- **Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
**Target:** `nc 34.14.161.157 5002`

### What I saw
A live text labyrinth: `You wake up inside a dark labyrinth. Navigate using w/s/a/d. Start. (exits: 1) Move>`. Movement replies: `Blocked by a wall.`, `Moved. (exits: N)`, `You're trapped!` (run ends), or `Exit reached! Flag: ...`.

### Tools used
- Python `socket` scripts: `maze_bfs.py` (coordinate BFS explorer) and `verify_path.py` (replay the path).
- `solve_maze.py` (first path-keyed explorer, kept for reference).

### The cycle
1. First approach keyed rooms by the full move path: I replayed paths on fresh connections, trying each direction. That hit loops (the same room reachable by many paths) and the 500-room cap without finding the exit.
2. Realised moves are plain grid deltas: `a/d` change x−1/+1, `w/s` change y−1/+1. Rewrote the explorer to BFS over coordinates `(x, y)` from `(0,0)`, reusing the shortest path for each new room and replaying it on a fresh connection before probing the four directions.
3. Traps recorded and avoided: `(1,12) a`, `(12,5) w`, `(8,0) a`, `(4,7) w`, `(5,6) a`, `(11,8) a`, `(6,0) d`, `(0,3) w`, `(1,2) a`.
4. BFS mapped 86 rooms. From `(12,11)`, moving `s` returned `Exit reached! Flag: ...`.
5. The shortest safe path was 24 moves: `ddssssddddddssddddssssss`. Replayed it on a fresh connection in `verify_path.py` to confirm the flag.

### Dead ends / pivots
- The path-keyed BFS was correct in principle but exploded on loops; switching the state key to coordinates fixed it.
- Trap edges had to be tracked as "do not send" rather than as walls, since walls just block and traps end the run.

### Result
```
Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
Path: ddssssddddddssddddssssss
```

### Ferdin varun B — my run
I mapped the maze by replaying shortest paths and probing directions, keyed by grid coordinate after the path-keyed attempt hit loops. From (12,11) the `s` move gave the exit and the flag; the 24-move path replays cleanly.

### Thilak C — my run
I ran the replay script against the live service to confirm the path `ddssssddddddssddddssssss` reaches the exit and prints the same flag, and checked the trap list so the path avoids every trap.

