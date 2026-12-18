# ERROR 404! (pwn)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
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
