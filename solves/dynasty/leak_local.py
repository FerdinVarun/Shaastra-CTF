import subprocess, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
idxs = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [1,2,3,4,5,14,15]
fmt = b'|'.join(('%'+str(i)+'$p').encode() for i in idxs)
print('fmt len', len(fmt), fmt)
p = fmt + b'\n' + b'BBBB\n'
r = subprocess.run(['./DYnasty'], input=p, capture_output=True)
print(r.stdout.decode(errors='replace'))
print('RC', r.returncode)
