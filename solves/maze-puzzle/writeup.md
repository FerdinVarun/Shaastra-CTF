# Maze_puzzle (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
**Target:** `nc 34.14.161.157 5002`

### What I saw
A live text labyrinth: `You wake up inside a dark labyrinth. Navigate using w/s/a/d. Start. (exits: 1) Move>`. Movement replies: `Blocked by a wall.`, `Moved. (exits: N)`, `You're trapped!` (run ends), or `Exit reached! Flag: ...`.

### Tools used
- Python `socket` scripts: `maze_bfs.py` (coordinate BFS explorer) and `verify_path.py` (replay the path).
- `solve_maze.py` (first path-keyed explorer, kept for reference).

### The cycle
1. First approach keyed rooms by the full move path: I replayed paths on fresh connections, trying each direction. That hit loops (the same room reachable by many paths) and the 500-room cap without finding the exit.
2. Realised moves are plain grid deltas: `a/d` change x−1/+1, `w/s` change y−1/+1. Rewrote the explorer to BFS over coordinates `(x, y)` from `(0,0)`, reusing the shortest path for each new room and replaying it on a fresh connection before probing the four directions.
3. Traps recorded and avoided: `(1,12) a`, `(12,5) w`, `(8,0) a`, `(4,7) w`, `(5,6) a`, `(11,8) a`, `(6,0) d`, `(0,3) w`, `(1,2) a`.
4. BFS mapped 86 rooms. From `(12,11)`, moving `s` returned `Exit reached! Flag: ...`.
5. The shortest safe path was 24 moves: `ddssssddddddssddddssssss`. Replayed it on a fresh connection in `verify_path.py` to confirm the flag.

### Dead ends / pivots
- The path-keyed BFS was correct in principle but exploded on loops; switching the state key to coordinates fixed it.
- Trap edges had to be tracked as "do not send" rather than as walls, since walls just block and traps end the run.

### Result
```
Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
Path: ddssssddddddssddddssssss
```

### Ferdin varun B — my run
I mapped the maze by replaying shortest paths and probing directions, keyed by grid coordinate after the path-keyed attempt hit loops. From (12,11) the `s` move gave the exit and the flag; the 24-move path replays cleanly.

### Thilak C — my run
I ran the replay script against the live service to confirm the path `ddssssddddddssddddssssss` reaches the exit and prints the same flag, and checked the trap list so the path avoids every trap.
