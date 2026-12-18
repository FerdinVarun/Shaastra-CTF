# Php Login (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{w0w_u_g03_y03r_a45w3r}`
- **Target:** `http://34.14.161.157:8084`

## Recon

The login page's status banner said the system uses **MD5** for its password check. The form posts a `password` field. We probed the login handler with normal credentials and PHP magic-hash payloads.

## Approach

1. Identified a classic PHP type-juggling weakness: comparing an MD5 digest to another digest with loose `==` and a `0e...` hash treats both as numeric `0`.
2. Submitted the password `240610708`, whose MD5 is:

   ```
   0e462097431906509019562988736854
   ```

   Other magic hashes (`QNKCDZO`, `s878926199a`, `s155964671a`, `aabg7XSs`, etc.) work the same way.
3. The application accepted the password and returned "Access Granted! Welcome back." along with the flag.

## Scripts

- `solves/php-login/login_probe.py` — submits the magic-hash password (and other test inputs) and extracts the response/flag.
- `solves/php-login/recon_probe.py` — simple HTTP probe helper.
- `solves/php-login/output.txt` — captured confirmation and flag.

## Result

```
Access Granted! Welcome back.
Flag: Shaastra{w0w_u_g03_y03r_a45w3r}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
