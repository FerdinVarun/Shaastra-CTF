# Laggy Tetris (web)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`
- **Target:** `http://34.14.161.157:8081`

## Recon

The challenge ships the full source (`laggy-tetris-dist.tar.gz`). Reading the server/web code shows:

- The server runs a shared-seed game; the RNG is xorshift128+.
- `/api/start` returns the four `scores` (top 52 bits of the first four RNG outputs) and the opening deal (42 pieces = six 7-bags).
- Your inputs are batched in **windows**: the controller can send up to **64 actions per window**, and the server only flushes/reads them once every **2 seconds**, while applying all buffered actions.
- At most **15 windows** are allowed, and the goal is to clear **50 lines** before running out of windows.
- Once the target is reached the server replies with the flag.

## Approach

1. **Model the RNG.** Reimplement the xorshift128+ used by the server (`tetris_core.py`) and the bag-shuffle routine.
2. **Recover the seed.** From the four leaked `scores` (top 52 bits of successive outputs) and the six bag permutations in the opening deal, solve for the 128-bit RNG state with Z3 (`recover_rng.py`). The recovered seed was `0xda64de4bfd8ac684 0xab2d271d77b70c7a`, which reproduced the deal and future pieces.
3. **Predict the future.** With the full piece and garbage sequence known ahead of time, plan a route to 50 lines.
4. **Beam search.** `beam_solver.py` searches over piece placements (rotations/translations/soft/hard drops) respecting the 64-actions-per-window budget, keeping the best boards by heuristic score, and stopping at 50 cleared lines. This produced 7 windows + an 8th partial window of batched actions.
5. **Play.** `solve_laggy.py` calls `/api/start`, waits for the server's window boundary, then submits the planned action string for each window to `/api/play` at the right times so each request lands in its window.
6. The final response had `"status": "won"` and the flag.

## Scripts

- `solves/laggy-tetris/tetris_core.py` — game/RNG/bag model and replay logic.
- `solves/laggy-tetris/recover_rng.py` — Z3 recovery of the xorshift128+ state from scores + deal.
- `solves/laggy-tetris/beam_solver.py` — beam search planner for 50 lines.
- `solves/laggy-tetris/solve_laggy.py` — end-to-end bot: start, plan, time and submit windows.
- `solves/laggy-tetris/check_seed.py` — seed verification helper.
- `solves/laggy-tetris/output.txt` — captured seed, planned windows and winning response.

## Result

```json
{
  "flag": "Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}",
  "lines": 50,
  "status": "won",
  "windows": 7
}
```
