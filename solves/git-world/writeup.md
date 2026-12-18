# Git World (osint)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{m@ster_!n_g1t_commit}`
**File:** `small_folder.zip` → git repository `gitquestion`

### What I saw
A small repo with `msg.txt` whose content tells you to "keep searching". The challenge text says the git history contains more than the latest file shows, and there is more than one branch.

### Tools used
`git` only: `git branch -a`, `git log --all --oneline --decorate`, `git log --all -p`, and inspecting commit metadata.

### The cycle
1. `git branch -a` → `master` and `side`.
2. `git log --all -p` showed that the 8th commit (`a97a1c8`, "eighth commit") on master added the line `Here is the flag for you: Shaastra{m@` to `msg.txt`, which was removed in the next commit. That gives the first part: `Shaastra{m@`.
3. The 4th commit's file change (`5f1fc36`) had a message hint in `msg.txt` ("This Commit helps you find 2nd part of flag"); looking at the commit author showed `ster_!n <ster--n@gitworld.example>`. Second part: `ster_!n`.
4. On branch `side`, commit `f1d52f5` ("last commit") adds `flag.txt`: `And here is the last part: _g1t_commit}`. Third part: `_g1t_commit}`.
5. Joined the three parts: `Shaastra{m@` + `ster_!n` + `_g1t_commit}`.

### Dead ends / pivots
- The worktree `msg.txt` is a clean decoy; a plain `git log` on master alone only gives part 1. `--all` and the author field were needed.

### Result
```
Shaastra{m@ster_!n_g1t_commit}
```

### Ferdin varun B — my run
I dumped the full history on all branches with `git log --all -p`. The eighth commit had the first fragment, the side branch's `flag.txt` had the last, and the fourth commit's author name was the middle piece.

### Thilak C — my run
I independently re-ran the history commands and checked that no other branch/stash/object held a different fragment, then assembled the flag.
