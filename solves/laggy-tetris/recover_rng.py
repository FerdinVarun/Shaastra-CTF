import sys, json, time, itertools
from z3 import *

MASK = (1 << 64) - 1
PIECES = b"IJLOSTZ"

SCORES = [1777359218944706, 339292757326531, 934384042502076, 540626023202573]
DEAL = "LIOZSJTTLJZSIOOSTJIZLOZSIJLTSOIJZTLLSZJOTI"

# recover j sequences for each bag in deal
def all_j_sequences():
    m = {}
    for js in itertools.product(*[range(i+1) for i in range(6,0,-1)]):
        b = list(range(7))
        for idx, i in enumerate(range(6,0,-1)):
            j = js[idx]
            b[i], b[j] = b[j], b[i]
        m[tuple(b)] = js
    return m

def bag_output_intervals(j, n):
    # top53 in [ceil(j*2^53/n), ceil((j+1)*2^53/n)-1]
    lo = (j * (1 << 53) + n - 1) // n
    hi = ((j + 1) * (1 << 53) + n - 1) // n - 1
    return lo, hi

def solve(use_bags=6, timeout_ms=0):
    jmap = all_j_sequences()
    deal_kinds = [PIECES.index(ord(c)) for c in DEAL]
    # extract bag j sequences per bag
    jseq = []
    for bi in range(6):
        perm = tuple(deal_kinds[bi*7:(bi+1)*7])
        jseq.append(jmap[perm])

    a = BitVec('a', 64)
    b = BitVec('b', 64)
    s = Solver()
    if timeout_ms:
        s.set('timeout', timeout_ms)
    # avoid zero seed
    s.add(Or(a != 0, b != 0))
    s0, s1 = a, b
    outs = []
    for k in range(4 + 7 * use_bags):
        t = s0 ^ (s0 << 23)
        ns1 = t ^ s1 ^ LShR(t, 18) ^ LShR(s1, 5)
        out = ns1 + s1
        outs.append(out)
        s0, s1 = s1, ns1

    # score constraints
    for k, sc in enumerate(SCORES):
        lo = sc << 12
        hi = lo | 0xFFF
        s.add(UGE(outs[k], BitVecVal(lo, 64)), ULE(outs[k], BitVecVal(hi, 64)))
    # bag constraints
    idx = 4
    for bi in range(use_bags):
        js = jseq[bi]
        for k, i in enumerate(range(6, 0, -1)):
            n = i + 1
            lo53, hi53 = bag_output_intervals(js[k], n)
            lo = lo53 << 11
            hi = ((hi53 + 1) << 11) - 1
            s.add(UGE(outs[idx], BitVecVal(lo, 64)), ULE(outs[idx], BitVecVal(hi, 64)))
            idx += 1

    print(f"solving with {use_bags} bags, {4+7*use_bags} outputs...")
    t0 = time.time()
    r = s.check()
    print("result", r, "time", time.time() - t0)
    if r == sat:
        m = s.model()
        av = m.eval(a).as_long()
        bv = m.eval(b).as_long()
        print("a=", hex(av), "b=", hex(bv))
        # verify uniqueness? check another solution
        s.add(Or(a != av, b != bv))
        t0 = time.time()
        r2 = s.check()
        print("second solution check:", r2, "time", time.time() - t0)
        return av, bv
    return None

if __name__ == '__main__':
    ub = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    tm = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    solve(ub, tm)
