# Judgment Day (dave) (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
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
