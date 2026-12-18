# Torsion (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`
**Files:** `torsion.bf` (Befunge-93), `befunge.py` (reference interpreter), `README.md`

### What I saw
A flag checker written in Befunge-93 on an 80×25 torus. The reference interpreter reads one line and prints `Correct!` or `Nope`. Rows 2 and 3 contain two 32-character `A`–`P` strings. The README warns that patching might not be appreciated.

### Tools used, and why
- A copy of the reference interpreter with logging (`trace_torsion.py`): identical semantics, just records steps, grid writes and stack values.
- A symbolic version of the same interpreter (`sym_trace.py`, SymPy): to see the algebra without expanding the checker by hand.
- Data fitting (`fit_formula.py`) and a solver (`solve_torsion.py`).

### The cycle
1. Ran the program with a dummy 32-char input: 54,713 steps regardless of input, 128 transformation iterations (4 passes over 32 cells) plus a final verification loop.
2. Disassembled the verification loop (row 16): for each i, it reads row-1 cells and checks

   ```
   A[i] == 16*(g[2][i+1]-65) + (g[3][i+1]-65)
   ```

   so the final array must equal the target built from the two `A`–`P` nibble tables: `target[i] = 16*(T2[i]-65) + (T3[i]-65)`.
3. Symbolic trace for the first pass gave `A[0]' = Mod(3*a0 + a1*a31 + 73, 251)` and similar expressions showing the shape: each new value depends on old A[w], the next value and the previous new value, modulo 251.
4. Fitting over random inputs found the exact per-iteration rule (pass p, position w):

   ```
   B[w] = (c1 * A[w] + sgn * next * prev + C[p][w]) mod 251
   c1  = (prev % 9) + 1
   sgn = +1 if prev % 2 == 0 else -1
   prev = B[w-1] (w>0)  or  A[31] (w=0)
   next = A[w+1] (w<31) or  B[0]  (w=31)
   C[p][w] = constant written to grid cell (2,4), extracted from the trace
   ```
5. Since each step is linear in `A[w]` with coefficient `c1` in 1..9 (invertible mod 251), a pass can be inverted from w=31 down to 0. Inverted all 4 passes from the target array → `,haastra{s3lf_r3wr1t1ng_0pc0d3s}`.
6. Only index 0 was off (w=0 wrap-around coefficient wasn't captured by the fit exactly). Using the known prefix `Shaastra{`, corrected the first char to `S` and ran the original reference interpreter:

   ```
   python3 befunge.py torsion.bf
   Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
   Correct!
   ```

### Dead ends / pivots
- First attempt assumed a path-keyed style "just trace and read the target" but the arithmetic is self-modifying; symbolic tracing was needed to see the recurrence.
- I validated the forward model on random inputs before trusting the inverse.

### Result
```
Correct!
Flag: Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
```

### Ferdin varun B — my run
I noticed the checker writes its state with `p`/`g` and loops 128 times, so I built an instrumented interpreter to log the stack and grid writes. That showed the per-step formula; I fitted constants from random runs, inverted the four passes, and checked the result with the original `befunge.py`.

### Thilak C — my run
I ran the symbolic trace independently to confirm the form of the transform, verified the forward model on random inputs, and ran the reference interpreter on the recovered string to see `Correct!`.
