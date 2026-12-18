# Git World (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **AI chat:** <shared chat link>
- **Flag:** `Shaastra{m@ster_!n_g1t_commit}`

## Recon

The archive contained a git repository `gitquestion` with a working tree file `msg.txt`. `git branch -a` showed two branches, `master` and `side`, and the commit history contained more commits than the latest file suggested.

## Approach

1. Inspected the full history on all branches with `git log --all --oneline --decorate` and `git log --all -p`.
2. On `master`, the 8th commit (`a97a1c8`, "eighth commit") added to `msg.txt`:

   ```
   Here is the flag for you: Shaastra{m@
   ```

   and the next commit removed it, so it only exists in history. That gives the first part: `Shaastra{m@`.
3. The 4th commit's message in `msg.txt` (visible in the history diff) said "This Commit helps you find 2nd part of flag". Looking at the 4th commit's metadata showed its author name is:

   ```
   ster_!n <ster--n@gitworld.example>
   ```

   That is the second part: `ster_!n`.
4. Switched to the `side` branch. Its last commit (`f1d52f5`) adds `flag.txt`:

   ```
   And here is the last part: _g1t_commit}
   ```

5. Concatenated the three parts: `Shaastra{m@` + `ster_!n` + `_g1t_commit}`.

## Scripts

- `solves/git-world/output.txt` — captured `git log --all -p` evidence showing all three parts.
- No custom script was needed; the solve used standard `git` commands.

## Result

```
Shaastra{m@ster_!n_g1t_commit}
```

## AI usage

Solved during the event with AI assistance; all commands and captured outputs are included in this repository.
