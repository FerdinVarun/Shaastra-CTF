# Laggy Tetris (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`
**Target:** `http://34.14.161.157:8081` (source: `laggy-tetris-dist.tar.gz`)

### What I saw
The challenge ships full source. Reading it: the server runs a shared-seed xorshift128+ game, `/api/start` returns `scores` (top 52 bits of the first four RNG outputs) and the opening deal of 42 pieces (six 7-bags). Inputs are batched in windows: up to 64 actions per window, flushed/read once every 2 seconds, max 15 windows. Clear 50 lines to win.

### Tools used
- Python + `z3-solver` to recover the 128-bit RNG state from the leaked scores and bag permutations (`recover_rng.py`).
- A reimplementation of the game/RNG (`tetris_core.py`).
- A beam search planner (`beam_solver.py`) and the live bot (`solve_laggy.py`).

### The cycle
1. Read the source: xorshift128+ outputs, score leak, bag shuffle. The opening deal gives permutation constraints for six bags (product of j-values).
2. Modelled the RNG and asked Z3 to find a 128-bit state consistent with `scores[i]` = top 52 bits of the first four outputs and with the six bag permutations → seed `0xda64de4bfd8ac684 0xab2d271d77b70c7a`, which reproduced the deal and gave the future piece/garbage sequence.
3. Wrote a simulator and a beam search over placements (rotations, translations, soft/hard drops), respecting the 64-action-per-window budget and the 15-window limit, heuristic = lines cleared / board quality. It found a plan of 8 windows (7 full + 1 partial) reaching 50 lines.
4. `solve_laggy.py`: `POST /api/start`, wait for the server's window boundary, then submit the planned action strings window by window to `/api/play` at the right timing.
5. Final response had `"status":"won"`, `"lines":50` and the flag.

### Dead ends / pivots
- Thought the RNG seed might be fixed or leaked via `dev-token-secret`, but the source showed it isn't; the scores leak was the actual side channel.
- Random play or a greedy heuristic could not reach 50 lines inside the 64-action windows — planning the whole opening and beam search were needed.

### Result
```json
{"flag": "Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}", "lines": 50, "status": "won", "windows": 7}
```

### Ferdin varun B — my run
The `/api/start` response leaked four truncated RNG outputs and the opening bag order. I modelled xorshift128+ and used Z3 to recover the seed, then used the predicted piece sequence to plan the windows.

### Thilak C — my run
I reimplemented the game rules to validate the plan offline, checked the action counts fit the 64-actions/window limit, and ran the timed submission script to confirm the won response and flag.
