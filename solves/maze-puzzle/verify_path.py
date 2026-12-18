import socket, time, pathlib
path=pathlib.Path(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\maze-puzzle\path.txt").read_text().strip()
print("path",path,len(path))
s=socket.create_connection(("34.14.161.157",5002),timeout=10)
buf=b""
def recv():
    global buf
    s.settimeout(3); d=b""
    while b"Move> " not in d:
        try:
            c=s.recv(4096)
        except socket.timeout: break
        if not c: break
        d+=c
    return d
recv()
out=b""
for ch in path:
    s.sendall((ch+"\n").encode())
    out=recv()
print(out.decode("utf-8","replace"))
s.close()
