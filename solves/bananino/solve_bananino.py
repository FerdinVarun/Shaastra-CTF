# Solve bananino license checker.
# Checker logic (from disassembly):
#  - input line length must be 12
#  - every char must be 'A'-'Z' or '0'-'9'
#  - for i in 0..10: (3*key[i] + key[i+1]) & 0xff == t1[i]
#  - XOR of all 12 bytes == 0x09
#  - reward[j] = t2[j] ^ key[j % 12] ^ (j*7)  for j in 0..31

T1 = bytes.fromhex('29ef35eb492ce61bea3124')   # 11 bytes from 0x2020
T2 = bytes.fromhex('015c39473d046b1d771a327b590f07347d4979a38bae8283c9c384bfece298e9')  # 32 bytes from 0x2040

def allowed(c):
    return (0x41 <= c <= 0x5A) or (0x30 <= c <= 0x39)

sols = []
for x0 in range(256):
    key = [x0]
    ok = True
    for i in range(11):
        nxt = (T1[i] - 3 * key[i]) & 0xff
        key.append(nxt)
    if all(allowed(c) for c in key):
        x = 0
        for c in key: x ^= c
        if x == 0x09:
            sols.append(bytes(key))

print('solutions:', [s for s in sols])
for key in sols:
    reward = bytes((T2[j] ^ key[j % 12] ^ ((j*7) & 0xff)) & 0xff for j in range(32))
    print('key =', key.decode())
    print('reward =', reward)
    try:
        print('reward decoded =', reward.decode())
    except Exception as e:
        print('decode err', e)
