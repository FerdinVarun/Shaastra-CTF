# DYnasty (pwn)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`
- **Live service:** `nc 34.14.161.157 5000`

## Recon

The service echoes back the first input, asks for one more input, and then closes. The binary `DYnasty` is PIE, not stripped, with no stack canary. Disassembly shows the vulnerable function has:

```c
char buf[0x40];
scanf("%s", buf);      // first input
printf(buf);           // format-string bug
...
scanf("%s", buf);      // second input, unbounded stack overflow
return;
```

It also contains a `pf()` function that calls `system("cat D_A_flag.txt")`.

## Approach

1. **Leak PIE base:** Send `%15$p`. Positional argument 15 is the saved return address of the vulnerable function, which points to `main+9` at `PIE + 0x120c`. Subtracting `0x120c` gives the PIE base.
2. **Find target:** `pf()` is at `PIE + 0x1169`; the exploit returns to `pf()+1` (`PIE + 0x116a`) to skip `push rbp` and keep `rsp` 16-byte aligned for `system()`.
3. **Overflow saved RIP:** The saved return address sits at offset `0x48` (72 bytes) from the start of `buf`. Send 72 filler bytes + the low 6 bytes of the `pf()+1` address.
4. Because the leaked PIE base is ASLR-randomized, the exploit retries new connections until the target address contains no whitespace/NUL bytes (which `%s` would stop on).
5. On a successful connection, the redirected return executes `system("cat D_A_flag.txt")` and prints the flag.

## Scripts

- `solves/dynasty/exploit_dynasty.py` — leak + ret2win exploit (supports live and `--local` PTY test).
- `solves/dynasty/leak_local.py` — local helper for verifying the format-string leak.
- `solves/dynasty/output.txt` — captured live exploit output.

## Result

```
[*] attempt 1: raw leak reply b'0x586c47cf820c\nEnter input again: '
[*] leak=0x586c47cf820c base=0x586c47cf7000 pf=0x586c47cf816a
Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}

[+] SUCCESS
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
