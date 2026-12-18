# Shaastra CTF Prelims Round 2 — Simple Writeup
## Team Cyber Knights — Ferdin varun B & Thilak C

**Event:** Shaastra CTF Prelims Round 2

**Repository:** https://github.com/FerdinVarun/Shaastra-CTF

**AI usage disclosure:** Solved with AI assistant assistance during the event (chat link submitted separately); scripts and outputs are in the repository.

---

## Overview of all 16 challenges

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
| 10 | Judgment Day (`dave`) | osint | `Shaastra{end.of.the.world.secret}` |
| 11 | 404 | web | `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}` |
| 12 | Aetherion Dynamics | web | `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}` |
| 13 | Torsion | misc | `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}` |
| 14 | Laggy Tetris | web | `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}` |
| 15 | Every Clue Counts | osint | `Shaastra{900_NICOLLET_MALL}` |
| 16 | Maze_puzzle | misc | `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}` |

---

# 1. ERROR 404! (pwn)

- **Flag:** `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}`
- **Target:** `nc 34.14.161.157 5001` (binary `err`)

**Recon:** The service asks for a username. `strings`/`objdump` on `err` show a stack buffer `char username[0x50]` at `rbp-0x50`, an `int access_level` at `rbp-0x04`, and an unbounded `scanf("%s", username)`.

**Approach:**
1. Compute the offset from the buffer to `access_level`: `0x50 - 0x04 = 76`.
2. Send 76 filler bytes followed by `1337` (`0x539`) as little-endian 32-bit, then newline.
3. The overwritten `access_level` takes the admin branch and prints the flag.

**Scripts:** `solves/err404/exploit_err404.py`, `output.txt`

```
y0u'v3 g0t 1t ! Fl@g: Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}
```

---

# 2. DYnasty (pwn)

- **Flag:** `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`
- **Target:** `nc 34.14.161.157 5000` (binary `DYnasty`)

**Recon:** The service echoes the first input (`printf(buf)` format-string bug), then reads a second input with an unbounded `scanf("%s", buf)`. Binary is PIE, no canary. `pf()` calls `system("cat D_A_flag.txt")`.

**Approach:**
1. Leak PIE: send `%15$p` → saved return address = `main+9` = `PIE+0x120c`; base = leak − `0x120c`.
2. Overflow the saved RIP (offset 72 from `buf`) with the low 6 bytes of `pf()+1` (`PIE+0x116a`) — skipping `push rbp` keeps the stack aligned for `system()`.
3. Retry connections when the target address contains whitespace/NUL bytes (`%s` would stop early).

**Scripts:** `solves/dynasty/exploit_dynasty.py`, `leak_local.py`, `output.txt`

```
leak=0x586c47cf820c base=0x586c47cf7000 pf=0x586c47cf816a
Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}
```

---

# 3. Time Capsule (crypto)

- **Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`

**Recon:** `capsule.py` derives the AES-128-CBC key as `sha256(str(moment_ms)).digest()[:16]` with the IV prepended to `capsule.bin`. The note says the capsule was sealed 28 Nov 2026, 11:47 PM, Chennai.

**Approach:**
1. Convert the note's time to IST (UTC+5:30): 2026-11-28 23:47:00 +05:30.
2. For every millisecond in that minute, compute the key, decrypt, and validate PKCS#7 padding + printable plaintext.
3. Hit at `ms = 1795889870721` (23:47:50.721 IST) → plaintext with the flag.

**Scripts:** `solves/time-capsule/solve_timecapsule.py`, `output.txt`

```
Shaastra{time.is.not.a.secret.key.2b9f}
```

---

# 4. Constant Time (crypto)

- **Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

**Recon:** `ctaes.py`'s S-box is computed with bit operations and omits the GF(2^8) inverse — it is only the AES affine transform. So the whole cipher (including key schedule) is affine in the key bits.

**Approach:**
1. For a fixed known plaintext block `P` (first block of padded `memo.txt`): `E(P,K) = E(P,0) XOR M·K` over GF(2).
2. Compute `E(P,0)` and `E(P, e_i)` for each of 128 single-bit keys `e_i`; XOR differences give the 128 columns of `M`.
3. Solve `M·K = C XOR E(P,0)` by Gaussian elimination → key `76bba2c68c5ad5edb0aa0eef76413e46`.
4. Re-encrypt the full memo to verify, then decrypt `vault.txt.enc`.

**Scripts:** `solves/constant-time/solve_constant_time.py`, `output.txt`

```
key: 76bba2c68c5ad5edb0aa0eef76413e46
VAULT: ... Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
```

---

# 5. Quorum (crypto)

- **Flag:** `Shaastra{never.zero.is.never.random.c58e}`

**Recon:** Degree-2 Shamir secret sharing over GF(2^8), 3-of-5, shares re-dealt hourly. We have all shares from Meera (x=2) and Kabir (x=5) for 1080 hours. Bug: `deal()` forces both coefficients nonzero (`1 + secrets.randbelow(255)`). Vault is AES-GCM.

**Approach:**
1. For each byte position and candidate key byte `k`, solve the 2×2 system from `a = k + 2c1 + 4c2`, `b = k + 5c1 + 17c2` (det `0x36`).
2. Keep `k` only if `c1 != 0` and `c2 != 0` for all 1080 hours → exactly one `k` per byte.
3. Key = `26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23`; decrypt `vault.enc` with AES-GCM (tag verified).

**Scripts:** `solves/quorum/solve_quorum.py`, `analyze_quorum.py`, `output.txt`

```
PRIZE VAULT // release code
code: Shaastra{never.zero.is.never.random.c58e}
```

---

# 6. bananino (misc)

- **Flag:** `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`

**Recon:** `bananino` is a stripped ELF64 license checker. Disassembly: key must be 12 chars `[A-Z0-9]`; for `i=0..10`: `(3*key[i] + key[i+1]) mod 256 == T1[i]` with `T1 = 29ef35eb492ce61bea3124`; XOR of all 12 bytes == `0x09`; reward `reward[j] = T2[j] ^ key[j%12] ^ (j*7)` with `T2` at `.rodata 0x2040`.

**Approach:**
1. Brute-force only `key[0]` (0..255); propagate `key[i+1] = T1[i] - 3*key[i] mod 256`.
2. Filter by allowed charset and XOR checksum → unique key `R3V3RS3M4NGO`.
3. Compute reward in Python; verify in WSL: `printf 'R3V3RS3M4NGO\n' | ./bananino`.

**Scripts:** `solves/bananino/solve_bananino.py`, `disasm.txt`, `rodata.txt`, `output.txt`

```
Shaastra{k3y_g3n_m4k3s_m3_d1zzy}
```

---

# 7. Php Login (web)

- **Flag:** `Shaastra{w0w_u_g03_y03r_a45w3r}`
- **Target:** `http://34.14.161.157:8084`

**Recon:** PHP login form whose status banner says authentication uses MD5. That is the classic loose-comparison (`==`) type-juggling setup with `0e...` magic hashes.

**Approach:**
1. Find a password whose MD5 starts with `0e` and is all digits: `240610708` → `0e462097431906509019562988736854`.
2. Submit `password=240610708`. PHP treats both `0e...` digests as numeric 0 → check passes.
3. Response: "Access Granted! Welcome back." + flag. (`QNKCDZO`, `s878926199a`, … also work.)

**Scripts:** `solves/php-login/login_probe.py`, `recon_probe.py`, `output.txt`

```
Shaastra{w0w_u_g03_y03r_a45w3r}
```

---

# 8. Git World (osint)

- **Flag:** `Shaastra{m@ster_!n_g1t_commit}`

**Recon:** A small git repo `gitquestion` with `msg.txt` and two branches (`master`, `side`). The challenge says the history hides more than the working tree.

**Approach:**
1. `git log --all -p`: the 8th commit (`a97a1c8`) added `Here is the flag for you: Shaastra{m@` (removed in the next commit).
2. The 4th commit (`5f1fc36`) said it helps with the 2nd part; its author is `ster_!n` → second part `ster_!n`.
3. On branch `side`, commit `f1d52f5` adds `flag.txt`: `And here is the last part: _g1t_commit}`.
4. Join: `Shaastra{m@` + `ster_!n` + `_g1t_commit}`.

**Scripts:** `solves/git-world/output.txt` (git command evidence)

```
Shaastra{m@ster_!n_g1t_commit}
```

---

# 9. Scan Mania (osint)

- **Flag:** `Shaastra{Th!s_1s_the_fl@g}`

**Recon:** `diskkkk.img` (100 MB) is an MBR disk with an ext4 filesystem at sector 2048. It has a home directory with Desktop, Documents, Music, Pictures.

**Approach:**
1. Parse ext4 directly with `parse_ext4.py` (superblock, group descriptors, inodes, extents) and extract the files.
2. `Pictures/flag` image shows handwritten text: `_the_fl@g}`.
3. `Pictures/window.png` MakerNote has a Base64 string; decode it 5 times: `Vm14U1My...` → … → `U2hhYXN0cmF7VGghc18xcw==` → `Shaastra{Th!s_1s`.
4. Join: `Shaastra{Th!s_1s` + `_the_fl@g}`.

**Scripts:** `solves/scan-mania/parse_ext4.py`, `convert_heic.py`, `decode_makernote.py`, `inspect_heic.py`, `qr_scan.py`, `parse_ext4_out.txt`

```
Shaastra{Th!s_1s_the_fl@g}
```

---

# 10. Judgment Day / dave (osint)

- **Flag:** `Shaastra{end.of.the.world.secret}`

**Recon:** `resume.pdf` — Dave Synthmort, born 29 Aug 1997, GitHub `Dave-Synthmort`, backend lead for "Project TECHCOM". Scope: resume + linked accounts only.

**Approach:**
1. Public repos: `scheduler-utils` README says extracted from internal project TECHCOM; `genesis` README says "Formerly TECHCOM" and points to `genesis/vault.py` for sealed release keys. `genesis/config.py` has `DAY_ZERO = "1997-08-29T02:14:00"`.
2. History/PRs of `genesis`: commit `7932ddb` added `.env` containing `TECHCOM_RELEASE_KEY=sealed:1997082902140000d2a6c0de...` ("key is the usual (the day it all started)"); commit `55a22ca` removed it from HEAD but it stays in history.
3. `genesis/vault.py`: PBKDF2-HMAC-SHA256 (salt `genesis/techcom`, 200000 rounds); docstring says key is a date `DDMMYYYY`.
4. Use Dave's birthday `29081997` → `unseal(blob, "29081997")` → flag.

**Scripts:** `solves/dave/unseal_dave.py`, `genesis_repo/`, `scheduler-utils_repo/`, `pr_data/`

```
29081997 => 'Shaastra{end.of.the.world.secret}'
```

---

# 11. 404 (web)

- **Flag:** `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`
- **Target:** `http://34.14.161.157:8082`

**Recon:** 404 page with a "Report this broken link" form. Its JS posts `{message}` to `/api/report` with `X-Team-Token` (team invite token from the rCTF profile) and `X-Vault` read from `localStorage.nf_vault`. A comment says "tickets are filed as JSON". `/static/triage.js` is the staff vault UI.

**Approach:**
1. Get the accepted `X-Team-Token`: rCTF Profile → Team Invite → Reveal → token from the login URL.
2. The server builds the ticket JSON by concatenating `message`. Inject a duplicate key: `{"message":"x\", \"visibility\":\"internal"}` → ticket JSON gains a second `visibility":"internal"` → response `"status":"escalated"` plus `"staff":{"app":"/static/triage.js","vault":"<token>"}`.
3. Use that `X-Vault` token on `/api/vault/me` and `/api/vault/snapshot` (`self_ruin_allowed: true`).
4. `POST /api/vault/ruin {"target":"<our own team id>"}` → `"result":"self_ruined"` with the `flag` in the response.

**Scripts:** `solves/404/probe_404.py`, `selfruin.py`, `snapshot.json`, `me.json`, `writeup.md`

```
Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}
```

---

# 12. Aetherion Dynamics (web)

- **Flag:** `Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}`
- **Target:** `http://34.14.161.157:8083`

**Recon:** Flask marketing site; probing found `/graphql`. Introspection lists queries `me`, `companySecret`, `debugSqlQuery`, `internalLogViewer`, `adminPanelConfig`, … and mutations `updateMetadata`, `promoteToManager`, `resetPassword`, `uploadAvatar`, `legacyLogin`.

**Approach:**
1. `me` → role `EMPLOYEE`, metadata `{"theme":"light","notifications":true}`. `promoteToManager` → "must be a Manager or in Debug Mode."
2. `updateMetadata(metadataJson:"{\"role\":\"MANAGER\"}")` → error lists allowed keys: `['theme','notifications','debug_mode']`.
3. Set `debug_mode: true` via `updateMetadata`; keep the reissued Flask session cookie.
4. `promoteToManager` → `newRole: MANAGER`; then `companySecret` returns the flag.

**Scripts:** `solves/aetherion-dynamics/gql_introspect.py`, `gql_probe.py`, `gql_exploit.py`, `introspection.json`

```
Shaastra{Wh1ch_D3v_L3ft_D3bug_M0d3_F1r3_H1m}
```

---

# 13. Torsion (misc)

- **Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`

**Recon:** Befunge-93 flag checker `torsion.bf` on an 80×25 torus, reference interpreter `befunge.py`. 32-char input; rows 2–3 hold two 32-char strings of letters `A`–`P`.

**Approach:**
1. Instrumented interpreter (`trace_torsion.py`) shows 54,713 steps, 128 transform iterations (4 passes over 32 cells) + a verification loop. The check is `A[i] == 16*(T2[i]-65) + (T3[i]-65)` for all 32 `i` — the target array built from the two nibble tables.
2. Symbolic trace + fitting of per-iteration values (`fit_formula.py`) gives, per pass `p` and position `w`: `B[w] = (c1*A[w] + sgn*next*prev + C[p][w]) mod 251`, with `c1 = prev%9 + 1`, `sgn = +1 if prev even else -1`, `prev = B[w-1]` (`A[31]` for w=0), `next = A[w+1]` (`B[0]` for w=31), `C[p][w]` = constant written to grid cell `(2,4)`.
3. Invert each pass from w=31 down to 0, four times, from the target array → `,haastra{s3lf_r3wr1t1ng_0pc0d3s}`. Fix first char to `S` using the known prefix.
4. Verify with untouched reference: `python3 befunge.py torsion.bf` → `Correct!`

**Scripts:** `solves/torsion/trace_torsion.py`, `sym_trace.py`, `fit_formula.py`, `solve_torsion.py`, `solution.json`

```
Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
```

---

# 14. Laggy Tetris (web)

- **Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`
- **Target:** `http://34.14.161.157:8081` (source `laggy-tetris-dist.tar.gz`)

**Recon:** Shared-seed xorshift128+ game. `/api/start` leaks `scores` (top 52 bits of the first four RNG outputs) and the opening 42-piece deal (six 7-bags). Inputs batched: up to 64 actions per window, read every 2 s, max 15 windows. Goal: 50 lines.

**Approach:**
1. Model the RNG and bag shuffle (`tetris_core.py`).
2. Use Z3 (`recover_rng.py`) with the four truncated score outputs + six bag permutation constraints to recover the 128-bit state `0xda64de4bfd8ac684 0xab2d271d77b70c7a`.
3. Beam search (`beam_solver.py`) over piece placements within the 64-actions/window limit → plan of 8 windows (7 full + 1 partial) clearing 50 lines.
4. `solve_laggy.py`: `/api/start`, wait for the server's window boundary, submit the planned strings to `/api/play` → response `status: won` with the flag.

**Scripts:** `solves/laggy-tetris/solve_laggy.py`, `recover_rng.py`, `beam_solver.py`, `tetris_core.py`, `check_seed.py`, `output.txt`

```
Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}
```

---

# 15. Every Clue Counts (osint)

- **Flag:** `Shaastra{900_NICOLLET_MALL}`

**Recon:** Receipt fragment: footer `Expect More. Pay Less`, `Rec#: 0-1375-0044-9281`, items `Winter Gloves, Lip Balm, Deep Moisturizer`. Store name/logo/address/date/barcode/payment missing. Suspect claims out of the country and went to "some mall".

**Approach:**
1. `Expect More. Pay Less` is Target's brand promise/slogan → Target receipt.
2. Target REC# format `A-BBBB-CCCC-DDDD-EEEE-F`; the store group is `1375` → Target store **T-1375**.
3. Target store locator / Bluepages: T-1375 = **Target Mpls Nicollet Mall**, address **900 Nicollet Mall**, Minneapolis, MN 55403.
4. The address itself is the mall name (street number included): `900 Nicollet Mall` → `Shaastra{900_NICOLLET_MALL}`. (The "out of the country" claim contradicts a US Target purchase.)

**Scripts:** `solves/every-clue-counts/output.txt`, `target_store_1375.html`

```
Shaastra{900_NICOLLET_MALL}
```

---

# 16. Maze_puzzle (misc)

- **Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
- **Target:** `nc 34.14.161.157 5002`

**Recon:** Live text maze. Moves `w/a/s/d`; responses: `Blocked by a wall.`, `Moved. (exits: N)`, `You're trapped!` (run ends), `Exit reached! Flag: ...`. Movement is a plain grid: `a/d` = x−1/+1, `w/s` = y−1/+1.

**Approach:**
1. First path-keyed explorer (`solve_maze.py`) hit loops; switch to BFS over coordinates `(x, y)` from `(0,0)` (`maze_bfs.py`), replaying the shortest path per room on a fresh connection and probing all four directions.
2. Record walls, open edges and traps (e.g. `(1,12) a`, `(12,5) w`, `(8,0) a`, `(4,7) w`, `(5,6) a`, `(11,8) a`, `(6,0) d`, `(0,3) w`, `(1,2) a`).
3. BFS mapped 86 rooms.
4. The exit is reached from room `(12,11)` via `s`; the shortest safe path is 24 moves: `ddssssddddddssddddssssss`.

**Scripts:** `solves/maze-puzzle/maze_bfs.py`, `bfs_out.txt`, `solve_maze.py`, `path.txt`, `verify_path.py`

```
Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
```
