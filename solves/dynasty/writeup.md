# DYnasty (pwn)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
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
