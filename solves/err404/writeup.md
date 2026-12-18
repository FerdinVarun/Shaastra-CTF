# ERROR 404! (pwn)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}`
- **Live service:** `nc 34.14.161.157 5001`

## Recon

We downloaded the binary `err` and inspected it with strings/objdump. The login routine reads a username with an unbounded `%s` scan into a stack buffer and then checks an `access_level` variable; only `access_level == 1337` opens the admin path that prints the flag.

## Approach

1. Disassembled the vulnerable function. The stack layout is:
   - `char username[0x50]` at `rbp-0x50`
   - `int access_level = 0` at `rbp-0x04`
   - `scanf("%s", username)` with no width limit
2. Distance from the start of `username` to `access_level` is `0x50 - 0x04 = 76` bytes.
3. Sent 76 filler bytes followed by `1337` (`0x539`) as a little-endian 32-bit value to overwrite `access_level`, then a newline.
4. The service took the admin branch and printed the flag.

## Scripts

- `solves/err404/exploit_err404.py` — connects to the live service and sends the 76-byte overflow payload.
- `solves/err404/test_local.py` — local test helper.
- `solves/err404/output.txt` — captured live output.

## Result

```
[prompt] b'Enter your username: '
y0u'v3 g0t 1t ! Fl@g: Shaastra{th3_c4k3_w4s_4_l13_but_th3_0v3rfl0w_w4s_r34l}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
