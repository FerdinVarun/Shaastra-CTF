"""Solve Laggy Tetris: recover xorshift128+ seed from leaked scores + opening deal,
plan a 50-line run with beam search, then submit the windows at the right time."""
import sys, json, time, itertools, urllib.request, urllib.error
from z3 import *

from tetris_core import (MASK64, W, H, PIECES, TARGET_LINES, MAX_WINDOWS,
                         MAX_ACTIONS, WINDOW_MS, Rng, precompute_outputs,
                         bag_from_outputs, Game, replay, below_out)
from beam_solver import solve, DEFAULT_W

BASE_URL = 'http://34.14.161.157:8081'

def http_post_json(url, obj, timeout=20):
    data = json.dumps(obj).encode()
    req = urllib.request.Request(url, data=data, method='POST',
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {'raw': body}

def bag_j_sequences(deal):
    # map final permutation of each bag to the 6 j-values used (i=6..1)
    jmap = {}
    for js in itertools.product(*[range(i + 1) for i in range(6, 0, -1)]):
        b = list(range(7))
        for idx, i in enumerate(range(6, 0, -1)):
            j = js[idx]
            b[i], b[j] = b[j], b[i]
        jmap[tuple(b)] = js
    kinds = [PIECES.index(ord(c)) for c in deal]
    return [jmap[tuple(kinds[bi * 7:(bi + 1) * 7])] for bi in range(6)]

def recover_state(scores, deal, use_bags=6, timeout_ms=15000):
    jseq = bag_j_sequences(deal)
    a = BitVec('a', 64)
    b = BitVec('b', 64)
    s = Solver()
    if timeout_ms:
        s.set('timeout', timeout_ms)
    s.add(Or(a != 0, b != 0))
    s0, s1 = a, b
    outs = []
    for k in range(4 + 7 * use_bags):
        t = s0 ^ (s0 << 23)
        ns1 = t ^ s1 ^ LShR(t, 18) ^ LShR(s1, 5)
        out = ns1 + s1
        outs.append(out)
        s0, s1 = s1, ns1
    for k, sc in enumerate(scores):
        lo = sc << 12
        hi = lo | 0xFFF
        s.add(UGE(outs[k], BitVecVal(lo, 64)), ULE(outs[k], BitVecVal(hi, 64)))
    idx = 4
    for bi in range(use_bags):
        js = jseq[bi]
        for k, i in enumerate(range(6, 0, -1)):
            n = i + 1
            j = js[k]
            lo53 = (j * (1 << 53) + n - 1) // n
            hi53 = ((j + 1) * (1 << 53) + n - 1) // n - 1
            lo = lo53 << 11
            hi = ((hi53 + 1) << 11) - 1
            s.add(UGE(outs[idx], BitVecVal(lo, 64)), ULE(outs[idx], BitVecVal(hi, 64)))
            idx += 1
    r = s.check()
    if r != sat:
        raise RuntimeError(f'z3 failed: {r}')
    m = s.model()
    av = m.eval(a).as_long()
    bv = m.eval(b).as_long()
    # Verify recovered state reproduces full scores+deal
    outs_full = precompute_outputs(av, bv, 200)
    got_scores = [outs_full[i] >> 12 for i in range(4)]
    q = []
    mm = 4
    for _ in range(6):
        bag, mm = bag_from_outputs(outs_full, mm)
        q.extend(bag)
    got_deal = ''.join(chr(PIECES[k]) for k in q)
    if got_scores != list(scores) or got_deal != deal:
        raise RuntimeError('recovered state verification failed')
    return av, bv

def main():
    t_start = time.time()
    print('[*] POST /api/start')
    status, st = http_post_json(BASE_URL + '/api/start', {})
    print('[*] start status', status)
    if status != 200:
        print(st); return
    token = st['token']; scores = st['scores']; deal = st['deal']
    parts = token.split('.')
    issued_ms = int(parts[1])
    print('[*] issued_ms', issued_ms, 'scores', scores)
    print('[*] deal', deal)

    t0 = time.time()
    a, b = recover_state(scores, deal, use_bags=6, timeout_ms=20000)
    print(f'[+] recovered seed state a={a:#x} b={b:#x} in {time.time()-t0:.2f}s')

    # Solve plan; try increasing beam widths within time budget
    windows = None
    for bw, tl in [(30, 25.0), (80, 35.0), (200, 40.0)]:
        print(f'[*] planning beam={bw}')
        res = solve(a, b, beam_width=bw, verbose=True, time_limit=tl)
        if res:
            windows, lines, dt = res
            break
    if windows is None:
        print('[-] no plan found'); return
    # trim trailing empty windows
    while windows and windows[-1] == '':
        windows.pop()
    print(f'[+] plan uses {len(windows)} windows, total actions {sum(len(w) for w in windows)}')

    # Validate exact replay locally
    outs = precompute_outputs(a, b, 5000)
    g = replay(outs, windows)
    print('[+] local replay:', g.status, 'lines', g.lines, 'windows', g.windows, g.reason)
    if g.status != 'won':
        print('[-] local replay did not win'); return

    # Wait until server will accept len(windows) windows: elapsed >= len*2000 - 500
    need_ms = len(windows) * WINDOW_MS
    target_elapsed = max(0.0, (need_ms - 500) / 1000.0 + 0.25)
    target_local = t_start + target_elapsed
    now = time.time()
    if now < target_local:
        wait = target_local - now
        print(f'[*] waiting {wait:.2f}s before submission')
        time.sleep(wait)

    # Submit, retry on 425 too_early
    while True:
        elapsed_local = time.time() - t_start
        if elapsed_local > 43.0:
            print('[-] approaching expiry, abort'); return
        status, resp = http_post_json(BASE_URL + '/api/play',
                                      {'token': token, 'windows': windows}, timeout=20)
        print('[*] play status', status, 'local elapsed %.2f' % (time.time() - t_start))
        if status == 425:
            print('[*] too early:', resp.get('error'))
            time.sleep(0.3)
            continue
        break

    print('[+] response:')
    print(json.dumps(resp, indent=2))
    with open('output.txt', 'w', encoding='utf-8') as f:
        f.write('token: ' + token + '\n')
        f.write('scores: ' + json.dumps(scores) + '\n')
        f.write('deal: ' + deal + '\n')
        f.write('seed: %#x %#x\n' % (a, b))
        f.write('windows:\n')
        for i, w in enumerate(windows):
            f.write(f'{i+1} ({len(w)}): {w}\n')
        f.write('response:\n' + json.dumps(resp, indent=2) + '\n')
    if resp.get('status') == 'won' and 'flag' in resp:
        print('FLAG:', resp['flag'])
    else:
        print('[-] did not win:', resp.get('error'), resp.get('reason'))

if __name__ == '__main__':
    main()
