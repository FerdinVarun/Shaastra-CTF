# Php Login (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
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
