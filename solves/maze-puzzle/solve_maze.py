#!/usr/bin/env python3
"""Explore the maze-puzzle service (34.14.161.157:5002).

Approach: treat every room as reachable by a path of moves from Start.
For each known room, open a fresh connection, replay the path, then probe
each direction (w/s/a/d) to discover walls, neighbours, and any exit/flag.
"""
import socket, sys, time, json
from collections import deque

HOST, PORT = "34.14.161.157", 5002
DIRS = "wasd"
OPP = {"w": "s", "s": "w", "a": "d", "d": "a"}

def recv_until_prompt(s, timeout=3.0):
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

def connect():
    s = socket.create_connection((HOST, PORT), timeout=10)
    banner = recv_until_prompt(s)
    return s, banner

def send(s, m):
    s.sendall((m + "\n").encode())
    return recv_until_prompt(s)

def parse_room(text):
    """Return (kind, exits) where kind is moved/blocked/dead/other."""
    if b"Blocked" in text:
        return ("blocked", None)
    if b"Moved." in text:
        # Moved. (exits: N)
        import re
        m = re.search(rb"exits:\s*(\d+)", text)
        return ("moved", int(m.group(1)) if m else None)
    if b"Shaastra{" in text:
        return ("flag", text)
    if b"Move> " not in text:
        return ("dead", text)
    return ("other", text)

def explore():
    # nodes: path tuple -> {"exits": n, "edges": {dir: (kind, child_path or None)}}
    nodes = {(): {"exits": 1, "edges": {}}}
    queue = deque([()])
    flag = None
    dead_edges = 0
    while queue and len(nodes) < 500:
        path = queue.popleft()
        node = nodes[path]
        for d in DIRS:
            if d in node["edges"]:
                continue
            # replay path + d on a fresh connection
            try:
                s, banner = connect()
                ok = True
                cur = ()
                for step in path:
                    r = send(s, step)
                    k, v = parse_room(r)
                    if k != "moved":
                        ok = False
                        break
                if not ok:
                    s.close(); continue
                r = send(s, d)
                k, v = parse_room(r)
                s.close()
            except Exception as e:
                print("conn error", e, file=sys.stderr)
                raise
            if k == "blocked":
                node["edges"][d] = ("blocked", None)
            elif k == "moved":
                child = path + (d,)
                node["edges"][d] = ("moved", child)
                if child not in nodes:
                    nodes[child] = {"exits": v, "edges": {}}
                    queue.append(child)
                    print(f"[+] room {len(nodes)} path={''.join(child)} exits={v} depth={len(child)}", flush=True)
                else:
                    print(f"[=] edge {''.join(path)} {d} -> existing", flush=True)
            elif k == "flag":
                print("[FLAG]", v, flush=True)
                flag = v
                node["edges"][d] = ("flag", None)
                return nodes, flag
            elif k == "dead":
                print(f"[!] DEAD edge {''.join(path)} {d}: {v!r}", flush=True)
                node["edges"][d] = ("dead", None)
                dead_edges += 1
            else:
                print(f"[?] other {''.join(path)} {d}: {v!r}", flush=True)
                node["edges"][d] = ("other", None)
        # stop expanding if all moves from this room are known and full
        if node["exits"] is not None:
            moves_known = sum(1 for d in DIRS if d in node["edges"] and node["edges"][d][0] == "moved")
            if moves_known >= node["exits"] and len(node["edges"]) == 4:
                pass
    return nodes, flag

if __name__ == "__main__":
    nodes, flag = explore()
    out = {
        "n_nodes": len(nodes),
        "flag": flag.decode("utf-8", "replace") if flag else None,
        "paths": sorted(["".join(p) for p in nodes], key=lambda x: (len(x), x)),
    }
    print(json.dumps(out, indent=1)[:2000])
    with open(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\maze-puzzle\map.json", "w", encoding="utf-8") as f:
        json.dump({ "".join(k): {"exits": v["exits"], "edges": {d: e[0] for d, e in v["edges"].items()}} for k, v in nodes.items() }, f, indent=1)
