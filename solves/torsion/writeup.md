# Torsion (misc)

- **Team:** Cyber Knights
- **Members:** Ferdin varun B, Thilak C
- **Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`

## Recon

`torsion.bf` is a Befunge-93 program running on the 80x25 torus using the reference `befunge.py`. It reads one line of input and prints `Correct!` or `Nope`.

Reading the grid layout:

- Row 1 (0-based) is where the 32 input bytes are stored.
- Rows 2 and 3 hold two 32-character strings of letters `A`–`P` (nibbles 0–15):

  ```
  T2 = AJMFMOAMLMAEDGNHBACOFPPBKMJCENFJ
  T3 = MMENLGNMMBAAHMIIIGBPBDBMNLHLKDMN
  ```

- The program first reads the 32 input characters into row 1, then runs **4 passes** over the 32 cells (128 iterations), then verifies the final row-1 array.

Executing the program under an instrumented copy of the reference interpreter (same semantics, just logging) gave:

- 128 transformation iterations, independent of the input (fixed step count 54713).
- After the passes, a verification loop over the 32 cells. Disassembling row 16 gives:

  ```
  A[i] == 16*(g[2][i+1]-65) + (g[3][i+1]-65)   (must hold for all 32 i)
  ```

  i.e. the final array must equal the target derived from the two nibble tables:
  `target[i] = 16*(T2[i]-65) + (T3[i]-65)`.
- `Correct!` is printed only if the accumulated mismatch counter is zero for all 32 positions.

## Recovering the per-pass transformation

For each iteration the interpreter writes a few scratch cells. Collecting the written values `(3,4) = new value`, `(2,4) = u`, `(4,4)`, `(5,4)` for many random inputs and fitting gave the exact rule for pass `p`, position `w`:

```
B[w] = (c1 * A[w] + sgn * next * prev + C[p][w]) mod 251

c1  = (prev % 9) + 1
sgn = +1 if prev is even else -1
prev = B[w-1]  (w > 0)   |  A[31] (w = 0)
next = A[w+1]  (w < 31)  |  B[0]  (w = 31)
C[p][w] = the constant written to grid cell (2,4) for that pass/position
```

(`C[p][w]` was extracted from the trace and checked constant across inputs.)

The forward model was verified against the reference interpreter for random inputs.

## Inverting

Each pass is invertible in reverse order of `w`:

- For `w = 31`: `next = B[0]` and `prev = B[30]` are already known → solve `A[31]` mod 251 (multiply by `c1⁻¹ mod 251`).
- Then for `w = 30, 29, ..., 0`: `prev = B[w-1]` and `next = A[w+1]` are known → solve `A[w]`.

Inverting all 4 passes from the target array produced:

```
,haastra{s3lf_r3wr1t1ng_0pc0d3s}
```

Only the first character was off (the fitted model does not reproduce the exact wrap-around coefficient at index 0). Using the known flag prefix `Shaastra{`, the first character is `S`, giving:

```
Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
```

Feeding that to the unmodified reference interpreter:

```
$ python3 befunge.py torsion.bf
Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
Correct!
```

## Scripts

- `solves/torsion/trace_torsion.py` — instrumented Befunge-93 interpreter (semantics identical to `befunge.py`).
- `solves/torsion/sym_trace.py` — symbolic tracer that revealed the transformation's algebraic form.
- `solves/torsion/fit_formula.py` — collects per-iteration data and fits the per-pass rule.
- `solves/torsion/solve_torsion.py` — forward/inverse implementation and flag recovery.
- `solves/torsion/solution.json` — constants, target array and recovered input.

## Result

```
Correct!
Flag: Shaastra{s3lf_r3wr1t1ng_0pc0d3s}
```
