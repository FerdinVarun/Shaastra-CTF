# Judgment Day / dave (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{end.of.the.world.secret}`

## Recon

The attached `resume.pdf` is for **Dave Synthmort**, a distributed-systems engineer born **29 Aug 1997**, with GitHub account `github.com/Dave-Synthmort`.

The resume says he is the backend lead for **Project TECHCOM** (internal, unreleased, details under NDA) — the "project he can't talk about". In line with the challenge scope, we only looked at the attached resume and the public accounts it links to.

## Approach

1. Read the resume PDF to get the GitHub username, employer context, and date of birth (29 Aug 1997).
2. Looked at Dave's public GitHub repositories. The `scheduler-utils` README mentioned it was extracted from the job runner of an internal project called **TECHCOM**.
3. Found his `genesis` repository, whose README says: "Formerly **TECHCOM** (internal codename). Renamed before the public README. Mostly." The README FAQ also points to `genesis/vault.py` for sealed release keys.
4. `genesis/config.py` contained `DAY_ZERO = "1997-08-29T02:14:00"` — the date matches Dave's birthday.
5. In the repository history/PRs, a `.env` file had been committed by mistake and later removed:
   - PR #1 added `.env.example` and `genesis/settings.py`.
   - Commit `7932ddb` added `.env` with `TECHCOM_RELEASE_KEY=sealed:1997082902140000d2a6c0de...` and comments: "TECHCOM release key, sealed with genesis.vault. key is the usual (the day it all started)."
   - Commit `55a22ca` removed `.env`, but it remains visible in history.
6. `genesis/vault.py` derives the unseal key with PBKDF2-HMAC-SHA256 (salt `genesis/techcom`, 200,000 rounds) and its docstring states the key format is a date `DDMMYYYY`.
7. Dave's birthday `29 Aug 1997` gives key `29081997`. Running `unseal()` on the recovered sealed blob with that key returned the flag.

## Scripts

- `solves/dave/unseal_dave.py` — calls `genesis.vault.unseal` with candidate date keys; `29081997` succeeds.
- `solves/dave/genesis_repo/` — recovered repository source (`genesis/vault.py`, `config.py`, etc.).
- `solves/dave/scheduler-utils_repo/` — Dave's public repo that led to the TECHCOM connection.
- `solves/dave/pr_data/` — captured PR/commit/tree data showing the leaked `.env` and sealed key.

## Result

```
29081997 => 'Shaastra{end.of.the.world.secret}'
```

## AI usage

Solved during the event with AI assistance; all scripts and captured outputs are included in this repository.
