# Time Capsule (crypto)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`

## Recon

The archive contained `capsule.py`, `capsule.bin`, and `note.txt`. Reading the code showed:

- `key = hashlib.sha256(str(moment_ms).encode()).digest()[:16]`
- AES-128-CBC with the IV prepended to `capsule.bin`

The note on Arjun's desk said the capsule was sealed right after the Shaastra closing ceremony: **28 Nov 2026, 11:47 PM** in Chennai.

## Approach

1. Converted the note's local time to IST (UTC+5:30) → `2026-11-28 23:47:00 +05:30`.
2. Since the key is the Unix millisecond timestamp of sealing, brute-forced every millisecond in that minute (widening to the hour/day if needed).
3. For each candidate, derived the 16-byte AES key as `sha256(str(ms))[:16]`, decrypted the CBC ciphertext, and accepted a candidate when the PKCS#7 padding was valid and the plaintext was printable.
4. Hit at `ms = 1795889870721` (2026-11-28 23:47:50.721 IST), recovering the plaintext and flag.

## Scripts

- `solves/time-capsule/solve_timecapsule.py` — millisecond brute force with padding validation.
- `solves/time-capsule/output.txt` — recovered result.

## Result

```
FOUND ms = 1795889870721
Shaastra{time.is.not.a.secret.key.2b9f}
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
