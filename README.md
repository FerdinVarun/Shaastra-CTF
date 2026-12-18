# Shaastra CTF — Team Working Directory

Team: <team name>
Members: <name1>, <name2>

## Structure

```
solves/<challenge-name>/
  solve.py        # exact script(s) used, as produced in the AI chat
  output.txt      # exact outputs that were pasted into the chat
  writeup.md      # writeup for this challenge
scripts/          # shared helper scripts used across challenges
templates/
  disclosure-header.txt
  writeup-template.md
```

## Rules we follow

- Every AI chat starts with `templates/disclosure-header.txt`.
- Scripts are committed as they are produced in the chat; filenames match the chat.
- Writeups only describe steps that appear in the disclosed chat.
- Last commit is made before the submission form closes.
