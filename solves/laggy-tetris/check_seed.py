import hmac, hashlib, json, sys

TOKEN = sys.argv[1] if len(sys.argv) > 1 else "bf40db81cf499c40568f861ee0d64767.1797604567002.dfdbf6e7a1192c330c9e8856512085c852384724ac0f06f700b0a7655c527b6f"
DEAL = sys.argv[2] if len(sys.argv) > 2 else "TSZJOLILIJOTZSSLIOTZJOJITZLSOLZTJSISTZIOLJ"
SCORES = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [924089661663898,1033197765937456,4059703466206323,4492022765300315]

PIECES = b"IJLOSTZ"

class Rng:
    def __init__(self, seed):
        a = int.from_bytes(seed[0:8], 'little')
        b = int.from_bytes(seed[8:16], 'little')
        self.s = [a, b]
        if self.s == [0,0]:
            self.s = [1,2]
    def next(self):
        s1 = self.s[0]
        s0 = self.s[1]
        self.s[0] = s0
        s1 ^= (s1 << 23) & 0xFFFFFFFFFFFFFFFF
        self.s[1] = (s1 ^ s0 ^ (s1 >> 18) ^ (s0 >> 5)) & 0xFFFFFFFFFFFFFFFF
        return (self.s[1] + s0) & 0xFFFFFFFFFFFFFFFF
    def below(self, n):
        return ((self.next() >> 11) * n) >> 53

def bag(rng):
    b = [0,1,2,3,4,5,6]
    for i in range(6,0,-1):
        j = rng.below(i+1)
        b[i], b[j] = b[j], b[i]
    return b

def gen(seed):
    r = Rng(seed)
    scores = [r.next() >> 12 for _ in range(4)]
    q = []
    for _ in range(6):
        q.extend(bag(r))
    deal = ''.join(chr(PIECES[k]) for k in q)
    return scores, deal

parts = TOKEN.split('.')
body = parts[0] + '.' + parts[1]
for secret in [b"dev-token-secret", b"", b"secret", b"changeme"]:
    full = hmac.new(secret, ("seed|"+body).encode(), hashlib.sha256).digest()
    seed = full[:16]
    sc, dl = gen(seed)
    print("secret", secret, "seed", seed.hex())
    print("  scores match:", sc == SCORES)
    print("  deal match:", dl == DEAL)
    print("  deal:", dl)
