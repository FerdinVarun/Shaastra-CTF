"""Laggy Tetris engine replica + precomputed RNG stream + placement generator."""
MASK64 = (1 << 64) - 1
W, H = 10, 20
PIECES = b"IJLOSTZ"
TARGET_LINES = 50
MAX_WINDOWS = 15
MAX_ACTIONS = 64
WINDOW_MS = 2000

BASE = {
    0: ([(0,1),(1,1),(2,1),(3,1)], 4),
    1: ([(0,0),(0,1),(1,1),(2,1)], 3),
    2: ([(2,0),(0,1),(1,1),(2,1)], 3),
    3: ([(1,0),(2,0),(1,1),(2,1)], 4),
    4: ([(1,0),(2,0),(0,1),(1,1)], 3),
    5: ([(1,0),(0,1),(1,1),(2,1)], 3),
    6: ([(0,0),(1,0),(1,1),(2,1)], 3),
}

def cells(kind, rot):
    base, n = BASE[kind]
    c = list(base)
    if kind == 3:
        return c
    for _ in range(rot % 4):
        c = [(n - 1 - y, x) for (x, y) in c]
    return c

CELLS = {(k, r): tuple(cells(k, r)) for k in range(7) for r in range(4)}
# row masks per kind,rot: tuple of (dy, mask at x=0)
SHAPE_ROWS = {}
for k in range(7):
    for r in range(4):
        rows = {}
        for (x, y) in CELLS[(k, r)]:
            rows[y] = rows.get(y, 0) | (1 << x)
        SHAPE_ROWS[(k, r)] = tuple(sorted(rows.items()))

KICK_JLSTZ = [
    [(0,0),(-1,0),(-1,1),(0,-2),(-1,-2)],
    [(0,0),(1,0),(1,1),(0,-2),(1,-2)],
    [(0,0),(1,0),(1,-1),(0,2),(1,2)],
    [(0,0),(1,0),(1,-1),(0,2),(1,2)],
    [(0,0),(1,0),(1,1),(0,-2),(1,-2)],
    [(0,0),(-1,0),(-1,1),(0,-2),(-1,-2)],
    [(0,0),(-1,0),(-1,-1),(0,2),(-1,2)],
    [(0,0),(-1,0),(-1,-1),(0,2),(-1,2)],
]
KICK_I = [
    [(0,0),(-2,0),(1,0),(-2,-1),(1,2)],
    [(0,0),(-1,0),(2,0),(-1,2),(2,-1)],
    [(0,0),(-1,0),(2,0),(-1,2),(2,-1)],
    [(0,0),(2,0),(-1,0),(2,1),(-1,-2)],
    [(0,0),(2,0),(-1,0),(2,1),(-1,-2)],
    [(0,0),(1,0),(-2,0),(1,-2),(-2,1)],
    [(0,0),(1,0),(-2,0),(1,-2),(-2,1)],
    [(0,0),(-2,0),(1,0),(-2,-1),(1,2)],
]
KICKS = {0: KICK_I, 1: KICK_JLSTZ, 2: KICK_JLSTZ, 3: KICK_JLSTZ, 4: KICK_JLSTZ, 5: KICK_JLSTZ, 6: KICK_JLSTZ}

class Rng:
    def __init__(self, a, b):
        self.s = [a, b]
        if self.s == [0, 0]:
            self.s = [1, 2]
    def next(self):
        s1 = self.s[0]
        s0 = self.s[1]
        self.s[0] = s0
        s1 ^= (s1 << 23) & MASK64
        self.s[1] = (s1 ^ s0 ^ (s1 >> 18) ^ (s0 >> 5)) & MASK64
        return (self.s[1] + s0) & MASK64
    def below(self, n):
        return ((self.next() >> 11) * n) >> 53

def precompute_outputs(a, b, count=4000):
    r = Rng(a, b)
    return [r.next() for _ in range(count)]

def bag_from_outputs(outs, m):
    """Consume 6 outputs from outs[m:] and return (bag list, new m)."""
    b = [0,1,2,3,4,5,6]
    for i in range(6, 0, -1):
        out = outs[m]; m += 1
        j = ((out >> 11) * (i + 1)) >> 53
        b[i], b[j] = b[j], b[i]
    return b, m

def below_out(out, n):
    return ((out >> 11) * n) >> 53

def fits(board, kind, rot, x, y):
    for (dy, mask) in SHAPE_ROWS[(kind, rot)]:
        yy = y + dy
        if yy < 0 or yy >= H:
            return False
        if x < 0 or (mask << x) >= (1 << W):
            return False
        if board[yy] & (mask << x):
            return False
    return True

def rotate_piece(board, kind, rot, x, y, cw=True):
    if kind == 3:
        return (kind, rot, x, y)
    frm = rot
    to = (rot + 1) % 4 if cw else (rot + 3) % 4
    idx = frm * 2 + (0 if cw else 1)
    table = KICKS[kind][idx]
    for (kx, ky) in table:
        nx, ny = x + kx, y - ky
        if fits(board, kind, to, nx, ny):
            return (kind, to, nx, ny)
    return None

def lock_board(board, kind, rot, x, y):
    nb = list(board)
    for (cx, cy) in CELLS[(kind, rot)]:
        nb[y + cy] |= 1 << (x + cx)
    cleared = 0
    # remove full rows
    out = []
    for row in nb:
        if row == (1 << W) - 1:
            cleared += 1
        else:
            out.append(row)
    if cleared:
        out = [0] * cleared + out
    return tuple(out), cleared

def hard_drop(board, kind, rot, x, y):
    while fits(board, kind, rot, x, y + 1):
        y += 1
    return y

class Game:
    """Exact occupancy replica. outs precomputed from seed. Cur always maintained."""
    def __init__(self, outs, bag_count=6, queue=None, m=4, cur=None, board=None, lines=0, windows=0, status='playing', reason='', locked=0, garbage=0):
        self.outs = outs
        self.board = tuple([0] * H) if board is None else tuple(board)
        self.lines = lines
        self.windows = windows
        self.status = status
        self.reason = reason
        self.locked = locked
        self.garbage = garbage
        if queue is None:
            q = []
            mm = m
            for _ in range(bag_count):
                bag, mm = bag_from_outputs(outs, mm)
                q.extend(bag)
            self.queue = tuple(q)
            self.m = mm
        else:
            self.queue = tuple(queue)
            self.m = m
        if cur is None:
            self.cur, self.queue, self.m = self.spawn()
        else:
            self.cur = cur

    def clone_with_cur(self, cur, board=None, lines=None, windows=None, queue=None, m=None, locked=None, garbage=None):
        g = Game.__new__(Game)
        g.outs = self.outs
        g.board = self.board if board is None else board
        g.lines = self.lines if lines is None else lines
        g.windows = self.windows if windows is None else windows
        g.status = 'playing'
        g.reason = ''
        g.locked = self.locked if locked is None else locked
        g.garbage = self.garbage if garbage is None else garbage
        g.queue = self.queue if queue is None else queue
        g.m = self.m if m is None else m
        g.cur = cur
        return g

    def spawn(self):
        """Return (new_cur, queue, m); may set status lost externally."""
        q = list(self.queue)
        m = self.m
        if not q:
            bag, m = bag_from_outputs(self.outs, m)
            q = bag
        kind = q.pop(0)
        cur = (kind, 0, 3, 0)
        if not fits(self.board, *cur):
            self.status = 'lost'
            self.reason = 'top-out: no room for the next piece to spawn'
        return cur, tuple(q), m

    def lock_cur(self, cur=None):
        if cur is None:
            cur = self.cur
        kind, rot, x, y = cur
        self.board, cleared = lock_board(self.board, kind, rot, x, y)
        self.lines += cleared
        self.locked += 1
        if self.lines >= TARGET_LINES:
            self.status = 'won'
            return
        cur2, q2, m2 = self.spawn()
        self.cur = cur2; self.queue = q2; self.m = m2

    def add_garbage(self):
        if self.board[0] != 0:
            self.status = 'lost'; self.reason = 'top-out: garbage pushed over top'; return
        hole = below_out(self.outs[self.m], W); self.m += 1
        row = ((1 << W) - 1) ^ (1 << hole)
        self.board = tuple(self.board[1:]) + (row,)
        self.garbage += 1
        kind, rot, x, y = self.cur
        if not fits(self.board, kind, rot, x, y):
            if fits(self.board, kind, rot, x, y - 1):
                self.cur = (kind, rot, x, y - 1)
            else:
                self.status = 'lost'; self.reason = 'top-out: garbage crushed active piece'

    def end_window(self):
        if self.status != 'playing':
            return
        cur = self.cur
        kind, rot, x, y = cur
        if fits(self.board, kind, rot, x, y + 1):
            self.cur = (kind, rot, x, y + 1)
        else:
            self.lock_cur(cur)
            if self.status != 'playing':
                return
        self.windows += 1
        if self.windows % 2 == 0:
            self.add_garbage()
            if self.status != 'playing':
                return
        if self.windows >= MAX_WINDOWS:
            self.status = 'lost'; self.reason = 'timeout'

    def act(self, ch):
        if self.status != 'playing':
            return
        kind, rot, x, y = self.cur
        if ch == 'L':
            if fits(self.board, kind, rot, x - 1, y):
                self.cur = (kind, rot, x - 1, y)
        elif ch == 'R':
            if fits(self.board, kind, rot, x + 1, y):
                self.cur = (kind, rot, x + 1, y)
        elif ch == 'X':
            np = rotate_piece(self.board, kind, rot, x, y, True)
            if np: self.cur = np
        elif ch == 'Z':
            np = rotate_piece(self.board, kind, rot, x, y, False)
            if np: self.cur = np
        elif ch == 'D':
            if fits(self.board, kind, rot, x, y + 1):
                self.cur = (kind, rot, x, y + 1)
        elif ch == 'H':
            yy = hard_drop(self.board, kind, rot, x, y)
            self.cur = (kind, rot, x, yy)
            self.lock_cur(self.cur)

    def apply_window(self, actions):
        for ch in actions:
            self.act(ch)
            if self.status != 'playing':
                return
        self.end_window()

    def state_key(self):
        return (self.board, self.cur, self.queue, self.m, self.windows, self.lines)

def replay(outs, windows):
    g = Game(outs)
    for w in windows:
        g.apply_window(w)
        if g.status != 'playing':
            break
    return g
