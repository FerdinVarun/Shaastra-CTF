import time, sys
import numpy as np
from tetris_core import *

# cache placement shape x-ranges
XRANGE = {}
for k in range(7):
    for r in range(4):
        xs = [x for x, y in CELLS[(k, r)]]
        XRANGE[(k, r)] = (min(xs), max(xs))

class Node:
    __slots__ = ('board','lines','windows','actions_left','cur','queue','m','parent','edge_win','edge_act','score')
    def __init__(self, board, lines, windows, actions_left, cur, queue, m, parent=None, edge_win=-1, edge_act=''):
        self.board = board
        self.lines = lines
        self.windows = windows
        self.actions_left = actions_left
        self.cur = cur
        self.queue = queue
        self.m = m
        self.parent = parent
        self.edge_win = edge_win
        self.edge_act = edge_act

def gen_placements(board, kind, y0):
    """Return list of (cost, actstr, rot, tx, yf, final_board, cleared)."""
    res = {}
    if kind == 3:
        rot_candidates = [('', 0)]
    else:
        rot_candidates = []
        for target in range(4):
            if target == 0:
                rot_candidates.append(('', 0))
                continue
            cw = target
            ccw = 4 - target
            if cw <= ccw:
                seqs = [('X' * cw, cw), ('Z' * ccw, ccw)]
            else:
                seqs = [('Z' * ccw, ccw), ('X' * cw, cw)]
            rot_candidates.append((seqs[0][0], target, seqs[1][0]))
    for rc in rot_candidates:
        if kind == 3:
            target = 0
            seqs = ['']
        else:
            target = rc[1]
            seqs = [rc[0]]
            if len(rc) > 2:
                seqs.append(rc[2])
        got = None
        for seq in seqs:
            cur = (kind, 0, 3, y0)
            ok = True
            for ch in seq:
                if ch == 'X':
                    npc = rotate_piece(board, *cur, True)
                else:
                    npc = rotate_piece(board, *cur, False)
                if npc is None:
                    ok = False; break
                cur = npc
            if ok and cur[1] == target:
                got = (cur, seq)
                break
        if got is None:
            continue
        (_, rrot, rx, ry), rseq = got
        minx, maxx = XRANGE[(kind, rrot)]
        for tx in range(-minx, W - maxx):
            x = rx
            moves = []
            ok = True
            while x < tx:
                if not fits(board, kind, rrot, x + 1, ry):
                    ok = False; break
                x += 1; moves.append('R')
            if not ok:
                continue
            while x > tx:
                if not fits(board, kind, rrot, x - 1, ry):
                    ok = False; break
                x -= 1; moves.append('L')
            if not ok:
                continue
            yf = hard_drop(board, kind, rrot, tx, ry)
            act = rseq + ''.join(moves) + 'H'
            key = (rrot, tx, yf)
            old = res.get(key)
            if old is None or len(act) < old[0]:
                res[key] = (len(act), act, rrot, tx, yf)
    out = []
    for (cost, act, rrot, tx, yf) in res.values():
        nb, cleared = lock_board(board, kind, rrot, tx, yf)
        out.append((cost, act, rrot, tx, yf, nb, cleared))
    return out

def transition(node, p, outs):
    cost, act, rrot, tx, yf, newboard, cleared = p
    if cost > node.actions_left:
        return None, None
    newlines = node.lines + cleared
    edge_win = node.windows
    if newlines >= TARGET_LINES:
        return 'WIN', (newlines, edge_win, act)
    # spawn next piece
    q = list(node.queue)
    m = node.m
    if not q:
        bag, m = bag_from_outputs(outs, m)
        q = bag
    nk = q.pop(0)
    ncur = (nk, 0, 3, 0)
    if not fits(newboard, *ncur):
        return None, None
    rem = node.actions_left - cost
    nw = node.windows
    if rem > 0:
        child = Node(newboard, newlines, nw, rem, ncur, tuple(q), m, node, edge_win, act)
        return 'OK', child
    # end window
    board2 = newboard
    lines2 = newlines
    gcur = ncur
    kind, rot, x, y = gcur
    if fits(board2, kind, rot, x, y + 1):
        gcur = (kind, rot, x, y + 1)
    else:
        board2, cl = lock_board(board2, kind, rot, x, y)
        lines2 += cl
        if lines2 >= TARGET_LINES:
            return 'WIN', (lines2, edge_win, act)
        if not q:
            bag, m = bag_from_outputs(outs, m)
            q = bag
        nk2 = q.pop(0)
        gcur = (nk2, 0, 3, 0)
        if not fits(board2, *gcur):
            return None, None
    nw += 1
    if nw % 2 == 0:
        if board2[0] != 0:
            return None, None
        hole = below_out(outs[m], W); m += 1
        row = ((1 << W) - 1) ^ (1 << hole)
        board2 = tuple(board2[1:]) + (row,)
        kind, rot, x, y = gcur
        if not fits(board2, kind, rot, x, y):
            if fits(board2, kind, rot, x, y - 1):
                gcur = (kind, rot, x, y - 1)
            else:
                return None, None
    if nw >= MAX_WINDOWS:
        return None, None
    child = Node(board2, lines2, nw, MAX_ACTIONS, gcur, tuple(q), m, node, edge_win, act)
    return 'OK', child

def score_boards(boards, lines, remaining, weights):
    arr = np.array(boards, dtype=np.uint16)
    bits = ((arr[:, :, None] >> np.arange(W, dtype=np.uint16)[None, None, :]) & 1).astype(np.int8)
    y_top = np.argmax(bits, axis=1)  # N,10
    any_occ = bits.any(axis=1)
    height = np.where(any_occ, H - y_top, 0).astype(np.float32)
    holes = np.where(any_occ, height - bits.sum(axis=1), 0).astype(np.float32).sum(axis=1)
    agg = height.sum(axis=1)
    bump = np.abs(np.diff(height, axis=1)).sum(axis=1)
    maxh = height.max(axis=1)
    w = weights
    score = (w['lines'] * np.array(lines, dtype=np.float32)
             - w['agg'] * agg
             - w['holes'] * holes
             - w['bump'] * bump
             - w['maxh'] * np.maximum(0, maxh - w['maxh_thresh'])
             + w['rem'] * np.array(remaining, dtype=np.float32))
    return score

DEFAULT_W = dict(lines=30.0, agg=0.6, holes=3.0, bump=0.3, maxh=3.0, maxh_thresh=12.0, rem=0.2)

def solve(a, b, beam_width=80, max_depth=400, weights=None, verbose=True, time_limit=None):
    if weights is None: weights = DEFAULT_W
    t0 = time.time()
    outs = precompute_outputs(a, b, 5000)
    g = Game(outs)
    root = Node(g.board, 0, 0, MAX_ACTIONS, g.cur, g.queue, g.m)
    beam = [root]
    seen_best_depth = 0
    for depth in range(max_depth):
        if time_limit and time.time() - t0 > time_limit:
            if verbose: print(f"time limit at depth {depth}, best lines {max(n.lines for n in beam)}")
            return None
        candidates = []
        notes = []
        for node in beam:
            kind = node.cur[0]
            y0 = node.cur[3]
            # cur rot should be 0 and x=3 except maybe after gravity lock? yes
            pls = gen_placements(node.board, kind, y0)
            for p in pls:
                cost = p[0]
                if cost > node.actions_left:
                    continue
                status, val = transition(node, p, outs)
                if status == 'WIN':
                    lines2, edge_win, act = val
                    wins = [(edge_win, act)]
                    cur = node
                    while cur.parent is not None:
                        wins.append((cur.edge_win, cur.edge_act))
                        cur = cur.parent
                    wins.reverse()
                    windows = [''] * MAX_WINDOWS
                    for wi, ac in wins:
                        windows[wi] += ac
                    if verbose:
                        print(f"WIN at depth {depth+1} lines {lines2} time {time.time()-t0:.2f}s")
                    return windows, lines2, time.time() - t0
                if status == 'OK':
                    candidates.append(val)
        if not candidates:
            if verbose: print(f"no candidates at depth {depth}")
            return None
        # dedup
        uniq = {}
        for ch in candidates:
            key = (ch.board, ch.cur, ch.queue, ch.m, ch.windows, ch.actions_left, ch.lines)
            old = uniq.get(key)
            if old is None:
                uniq[key] = ch
        cands = list(uniq.values())
        boards = [c.board for c in cands]
        lines = [c.lines for c in cands]
        rem = [c.actions_left + (MAX_WINDOWS - c.windows) * MAX_ACTIONS for c in cands]
        scores = score_boards(boards, lines, rem, weights)
        order = np.argsort(-scores)[:beam_width]
        beam = []
        for idx in order:
            ch = cands[int(idx)]
            ch.score = float(scores[int(idx)])
            beam.append(ch)
        if verbose and (depth < 5 or depth % 10 == 9 or depth % 20 == 19):
            best = beam[0]
            print(f"d={depth+1} cands={len(cands)} beam={len(beam)} bestlines={best.lines} win={best.windows} rem={best.actions_left} score={best.score:.1f} maxlines={max(lines)} t={time.time()-t0:.2f}s")
        if best_max := max(lines):
            seen_best_depth = max(seen_best_depth, best_max)
    if verbose: print("max depth reached")
    return None

if __name__ == '__main__':
    a = 0xb2c2e1c1eb700863
    b = 0x5a17f4b1d24f9186
    bw = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    res = solve(a, b, beam_width=bw, verbose=True)
    if res:
        windows, lines, dt = res
        print("WINDOWS:")
        for i, w in enumerate(windows):
            print(i+1, len(w), w)
        # validate exact replay
        outs = precompute_outputs(a, b, 5000)
        g = replay(outs, windows)
        print("validate:", g.status, g.lines, g.windows, g.reason)
