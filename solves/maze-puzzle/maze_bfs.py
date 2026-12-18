#!/usr/bin/env python3
"""Coordinate-based BFS solver for maze-puzzle (34.14.161.157:5002).

Moves: a/d/w/s move in grid coordinates; every probe replays the shortest
known path from Start on a fresh connection, then tries one direction.
Records walls, open edges, trap edges ('You're trapped!'), and any flag.
"""
import socket, sys, time, json, re
from collections import deque

HOST, PORT = "34.14.161.157", 5002
DIRS = "wasd"
DELTA = {"a": (-1, 0), "d": (1, 0), "w": (0, -1), "s": (0, 1)}
OPP = {"a": "d", "d": "a", "w": "s", "s": "w"}

def recv_prompt(s, timeout=3.0):
    s.settimeout(timeout)
    data = b""
    while b"Move> " not in data:
        try:
            c = s.recv(4096)
        except socket.timeout:
            break
        if not c:
            break
        data += c
    return data

def path_to(pos, parent):
    p = []
    while parent[pos] is not None:
        prev, d = parent[pos]
        p.append(d)
        pos = prev
    return "".join(reversed(p))

def probe(path, d):
    s = socket.create_connection((HOST, PORT), timeout=10)
    try:
        recv_prompt(s)
        for m in path:
            s.sendall((m + "\n").encode())
            r = recv_prompt(s)
            if b"Move> " not in r:
                return ("abort", r)
        s.sendall((d + "\n").encode())
        r = recv_prompt(s)
        return ("ok", r)
    finally:
        s.close()

def classify(r):
    if b"Shaastra{" in r or b"flag" in r.lower() or b"escape" in r.lower():
        return ("special", r)
    if b"trapped" in r.lower():
        return ("trap", r)
    if b"Blocked" in r:
        return ("wall", r)
    if b"Moved." in r:
        m = re.search(rb"exits:\s*(\d+)", r)
        return ("moved", r)
    if b"Move> " not in r:
        return ("dead", r)
    return ("other", r)

def main():
    start = (0, 0)
    exits = {start: 1}
    parent = {start: None}
    edges = {}          # (pos, dir) -> ("moved", newpos) / ("wall",) / ("trap",) / ("special", raw)
    q = deque([start])
    special = None
    explored = 0
    while q and explored < 4000:
        pos = q.popleft(); explored += 1
        path = path_to(pos, parent)
        known_moves = sum(1 for d in DIRS if edges.get((pos, d), (None,))[0] == "moved")
        # probe all dirs; stop early if room's known exits reached AND all 4 dirs known
        for d in DIRS:
            if (pos, d) in edges:
                continue
            kind, r = classify(probe(path, d)[1])
            npos = (pos[0] + DELTA[d][0], pos[1] + DELTA[d][1])
            if kind == "moved":
                edges[(pos, d)] = ("moved", npos)
                edges[(npos, OPP[d])] = ("moved", pos) if (npos, OPP[d]) not in edges else edges[(npos, OPP[d])]
                if npos not in exits:
                    m = re.search(rb"exits:\s*(\d+)", r)
                    exits[npos] = int(m.group(1)) if m else None
                    parent[npos] = (pos, d)
                    q.append(npos)
                    print(f"[+] {npos} exits={exits[npos]} from {pos} via {d} depth={len(path)+1}", flush=True)
            elif kind == "wall":
                edges[(pos, d)] = ("wall",)
            elif kind == "trap":
                edges[(pos, d)] = ("trap",)
                print(f"[!] trap {pos} {d}: {r!r}", flush=True)
            else:
                edges[(pos, d)] = (kind, r)
                print(f"[?] {kind} {pos} {d}: {r!r}", flush=True)
                if kind == "special":
                    special = (pos, d, r)
        if special:
            break
    print("explored", explored, "rooms", len(exits), "special", special)
    json.dump({"exits": {str(k): v for k, v in exits.items()},
               "edges": {f"{k[0][0]},{k[0][1]},{k[1]}": [e[0]] + ([f"{e[1][0]},{e[1][1]}"] if len(e) > 1 and e[0] == "moved" else []) for k, e in edges.items()},
               "special": None if not special else [str(special[0]), special[1], special[2].decode("utf-8", "replace")]},
              open(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\maze-puzzle\map_coords.json", "w"), indent=1)
    return special

if __name__ == "__main__":
    sp = main()
    if sp:
        print("SPECIAL:", sp[2])
