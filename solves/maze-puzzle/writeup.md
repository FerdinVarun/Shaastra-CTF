# Maze_puzzle (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
- **Service:** `nc 34.14.161.157 5002`

## Recon

Connecting to the service shows a text maze:

```
You wake up inside a dark labyrinth. Navigate using w/s/a/d.
Start. (exits: 1)
Move>
```

Each move returns one of:

- `Blocked by a wall.` — wall
- `Moved. (exits: N)` — entered a room with N open exits
- `You're trapped!` — a trap; the run ends (connection closes)
- `Exit reached! Flag: Shaastra{...}` — success

Movement is a plain grid: `a`/`d` move x−1/x+1 and `w`/`s` move y−1/y+1. A first path-keyed exploration showed loops and traps but was too slow because the same coordinate was re-explored via different paths.

## Approach

1. Wrote `maze_bfs.py`: BFS over **grid coordinates** `(x, y)` starting from `(0, 0)`.
   - For each new room, the shortest path from Start is replayed on a fresh connection, then each of the four directions is probed.
   - Probe results are classified as wall / moved / trap / special (flag).
   - Traps are recorded and avoided (e.g. `(1,12) a`, `(12,5) w`, `(8,0) a`, `(4,7) w`, `(5,6) a`, `(11,8) a`, `(6,0) d`, `(0,3) w`, `(1,2) a`).
2. BFS mapped 86 rooms. From room `(12, 11)`, moving `s` returned:

   ```
   Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
   ```

3. The shortest safe path to the exit is 24 moves:

   ```
   ddssssddddddssddddssssss
   ```

   Replaying it on a fresh connection confirmed the flag.

## Scripts

- `solves/maze-puzzle/maze_bfs.py` — coordinate-based BFS explorer.
- `solves/maze-puzzle/bfs_out.txt` — discovery log (rooms, traps, exit).
- `solves/maze-puzzle/solve_maze.py` — first path-keyed exploration attempt (kept for reference).
- `solves/maze-puzzle/path.txt` — the 24-move path to the exit.
- `solves/maze-puzzle/verify_path.py` — replays the path and prints the flag.

## Result

```
Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
Path: ddssssddddddssddddssssss
```
