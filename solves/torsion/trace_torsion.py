#!/usr/bin/env python3
"""Instrumented Befunge-93 interpreter for torsion.bf.

Same semantics as the reference befunge.py, but records an execution trace
and lets us inspect the program's algorithm without patching the bf file.
"""
import sys, math, random, json

W, H = 80, 25

def load(src):
    g = [[32]*W for _ in range(H)]
    for y, line in enumerate(src.split('\n')[:H]):
        for x, c in enumerate(line[:W]): g[y][x] = ord(c)
    return g

def run(src, inp, maxsteps=2_000_000, trace=None, collect=None):
    g = load(src); st = []; x = y = 0; dx, dy = 1, 0; sm = False
    inp = list(inp.encode()); out = []
    pop = lambda: st.pop() if st else 0
    steps = 0
    for steps in range(maxsteps):
        c = g[y][x]
        ch = chr(c) if 0 <= c < 0x110000 else ' '
        if trace is not None or collect is not None:
            ev = None
        if sm:
            if c == 34: sm = False
            else: st.append(c)
        else:
            if ch.isdigit(): st.append(c-48)
            elif ch == '+': b,a=pop(),pop(); st.append(a+b)
            elif ch == '-': b,a=pop(),pop(); st.append(a-b)
            elif ch == '*': b,a=pop(),pop(); st.append(a*b)
            elif ch == '/': b,a=pop(),pop(); st.append(int(a/b) if b else 0)
            elif ch == '%': b,a=pop(),pop(); st.append(int(math.fmod(a,b)) if b else 0)
            elif ch == '!': st.append(int(pop()==0))
            elif ch == '`': b,a=pop(),pop(); st.append(int(a>b))
            elif ch in '><^v?':
                if ch == '?': ch = random.choice('><^v')
                dx,dy = {'>':(1,0),'<':(-1,0),'^':(0,-1),'v':(0,1)}[ch]
            elif ch == '_': dx,dy = ((1,0) if pop()==0 else (-1,0))
            elif ch == '|': dx,dy = ((0,1) if pop()==0 else (0,-1))
            elif ch == '"': sm = True
            elif ch == ':': v=pop(); st += [v,v]
            elif ch == '\\': b,a=pop(),pop(); st += [b,a]
            elif ch == '$': pop()
            elif ch == '.': out.append(str(pop())+' ')
            elif ch == ',': out.append(chr(pop()%0x110000))
            elif ch == '#': x,y=(x+dx)%W,(y+dy)%H
            elif ch == 'g':
                yy,xx=pop(),pop(); st.append(g[yy][xx] if 0<=xx<W and 0<=yy<H else 0)
            elif ch == 'p':
                yy,xx,v=pop(),pop(),pop()
                if 0<=xx<W and 0<=yy<H:
                    if collect is not None: collect.setdefault("p", []).append((steps, xx, yy, v))
                    g[yy][xx]=v
            elif ch == '&':
                s=''
                while inp and chr(inp[0]).isspace(): inp.pop(0)
                while inp and chr(inp[0]).isdigit(): s+=chr(inp.pop(0))
                st.append(int(s) if s else -1)
            elif ch == '~':
                v = inp.pop(0) if inp else -1
                st.append(v)
                if collect is not None: collect.setdefault("tilde", []).append((steps, x, y, v))
            elif ch == '@':
                if collect is not None: collect["steps"] = steps; collect["out"] = ''.join(out)
                return ''.join(out)
        if collect is not None:
            collect.setdefault("cells", {}).setdefault((x,y), 0)
            collect["cells"][(x,y)] += 1
        x,y=(x+dx)%W,(y+dy)%H
    if collect is not None: collect["steps"] = maxsteps
    raise RuntimeError('step limit')

if __name__ == '__main__':
    src = open(sys.argv[1]).read()
    inp = sys.argv[2] if len(sys.argv) > 2 else 'A'*32
    col = {}
    try:
        out = run(src, inp, collect=col)
        print("OUT:", repr(out))
    except Exception as e:
        print("ERR:", e)
    print("steps:", col.get("steps"))
    print("p writes:", len(col.get("p", [])))
    for t in col.get("p", [])[:60]:
        print("  p", t)
    print("tilde reads:", col.get("tilde", [])[:10], "...count", len(col.get("tilde", [])))
    cells = col.get("cells", {})
    top = sorted(cells.items(), key=lambda kv: -kv[1])[:30]
    for (x, y), n in top:
        print(f"  cell ({x},{y}) {chr(g_chr:=ord(src.split(chr(10))[y][x]) if y < len(src.split(chr(10))) and x < len(src.split(chr(10))[y]) else 32)!r}: {n}")
