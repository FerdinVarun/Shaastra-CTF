import sys, math, sympy as sp
W,H=80,25
src=open(r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\torsion\torsion_extracted\torsion.bf").read()
def symrun(inp, n_writes_stop=None):
    g=[[ (32,None) for _ in range(W)] for _ in range(H)]
    for y,line in enumerate(src.split("\n")[:H]):
        for x,c in enumerate(line[:W]): g[y][x]=(ord(c),None)
    inp=list(inp.encode()); st=[]; x=y=0; dx,dy=1,0; sm=False
    syms=[sp.Symbol(f"a{i}") for i in range(32)]
    idx_read=0
    popsym=lambda: st.pop() if st else (0,None)
    writes=[]
    def s(v):
        return v[1]
    for step in range(2_000_000):
        c,csym=g[y][x]
        if sm:
            if c==34: sm=False
            else: st.append((c,None))
        else:
            ch=chr(c) if 0<=c<0x110000 else ' '
            if ch.isdigit(): st.append((c-48,None))
            elif ch in '+-*':
                (b,bs),(a,as_)=popsym(),popsym()
                if bs is None and as_ is None:
                    v={'+':a+b,'-':a-b,'*':a*b}[ch]; st.append((v,None))
                else:
                    ea=as_ if as_ is not None else sp.Integer(a); eb=bs if bs is not None else sp.Integer(b)
                    e=sp.expand(ea+eb) if ch=='+' else (sp.expand(ea-eb) if ch=='-' else sp.expand(ea*eb))
                    v={'+':a+b,'-':a-b,'*':a*b}[ch]; st.append((v,e))
            elif ch=='/':
                (b,bs),(a,as_)=popsym(),popsym()
                v=int(a/b) if b else 0
                st.append((v, sp.floor(as_/bs) if (as_ is not None or bs is not None) else None))
            elif ch=='%':
                (b,bs),(a,as_)=popsym(),popsym()
                v=int(math.fmod(a,b)) if b else 0
                if as_ is None and bs is None: st.append((v,None))
                else:
                    ea=as_ if as_ is not None else sp.Integer(a); eb=bs if bs is not None else sp.Integer(b)
                    st.append((v, sp.Mod(ea,eb)))
            elif ch=='!':
                a,as_=popsym(); st.append((int(a==0), sp.Eq(as_,0) if as_ is not None else None))
            elif ch=='`':
                (b,bs),(a,as_)=popsym(),popsym(); st.append((int(a>b), None))
            elif ch in '><^v': dx,dy={'v':(0,1),'>':(1,0),'^':(0,-1),'<':(-1,0)}[ch]
            elif ch=='_':
                a,as_=popsym(); dx,dy=((1,0) if a==0 else (-1,0))
            elif ch=='|':
                a,as_=popsym(); dx,dy=((0,1) if a==0 else (0,-1))
            elif ch=='"': sm=True
            elif ch==':':
                a=st.pop() if st else (0,None); st += [a,a]
            elif ch=='\\':
                (b,bs),(a,as_)=popsym(),popsym(); st += [(b,bs),(a,as_)]
            elif ch=='$': popsym()
            elif ch=='.': popsym()
            elif ch==',': popsym()
            elif ch=='#': x,y=(x+dx)%W,(y+dy)%H
            elif ch=='g':
                (yy,ys),(xx,xs)=popsym(),popsym(); st.append(g[yy][xx] if 0<=xx<W and 0<=yy<H else (0,None))
            elif ch=='p':
                (yy,ys),(xx,xs),(v,vs)=popsym(),popsym(),popsym()
                if 0<=xx<W and 0<=yy<H:
                    g[yy][xx]=(v,vs)
                    if yy==1 and 1<=xx<=32 and vs is not None:
                        writes.append((xx-1,v,sp.simplify(vs)))
                        if n_writes_stop and len(writes)>=n_writes_stop:
                            return writes
            elif ch=='&':
                s_=''
                while inp and chr(inp[0]).isspace(): inp.pop(0)
                while inp and chr(inp[0]).isdigit(): s_+=chr(inp.pop(0))
                st.append((int(s_) if s_ else -1,None))
            elif ch=='~':
                v=inp.pop(0) if inp else -1
                st.append((v, syms[idx_read] if idx_read<32 else None)); idx_read+=1
            elif ch=='@':
                return writes
        x,y=(x+dx)%W,(y+dy)%H
    return writes

inp=sys.argv[1] if len(sys.argv)>1 else "0123456789abcdef0123456789abcdef"
ws=symrun(inp, n_writes_stop=int(sys.argv[2]) if len(sys.argv)>2 else 36)
for w in ws:
    print("A[%d] = %d"%(w[0],w[1]))
    print("   sym:", str(w[2])[:1500])



