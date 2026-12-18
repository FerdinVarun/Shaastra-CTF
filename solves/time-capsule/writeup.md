# Time Capsule (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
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
