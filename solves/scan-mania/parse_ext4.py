import struct, os, sys
IMG = 'diskkkk_extracted/diskkkk.img'
PART = 2048*512
f = open(IMG, 'rb')
data = f.read()
sb = data[PART+1024:PART+2048]
def u16(o): return struct.unpack_from('<H', sb, o)[0]
def u32(o): return struct.unpack_from('<I', sb, o)[0]
BS = 1024 << u32(0x18)
FIRST = u32(0x14)
INODES_COUNT = u32(0)
INODES_PER_GROUP = u32(0x28)
INODE_SIZE = u16(0x58)
DESC_SIZE = u16(0xfe) or 32
BLOCKS_PER_GROUP = u32(0x20)
GROUPS = (INODES_COUNT + INODES_PER_GROUP - 1)//INODES_PER_GROUP
print('BS',BS,'FIRST',FIRST,'inodes',INODES_COUNT,'ipg',INODES_PER_GROUP,'isize',INODE_SIZE,'desc',DESC_SIZE,'groups',GROUPS)
GD_OFF = (FIRST+1)*BS
# read group descriptors
inode_tables=[]
for g in range(GROUPS):
    gd = data[PART+GD_OFF+g*DESC_SIZE: PART+GD_OFF+(g+1)*DESC_SIZE]
    it = struct.unpack_from('<I',gd,8)[0] | (struct.unpack_from('<I',gd,0x28)[0]<<32) if DESC_SIZE>=64 else struct.unpack_from('<I',gd,8)[0]
    inode_tables.append(it)
print('inode_tables',inode_tables)

def inode(n):
    g = (n-1)//INODES_PER_GROUP
    idx = (n-1)%INODES_PER_GROUP
    off = PART + inode_tables[g]*BS + idx*INODE_SIZE
    return data[off:off+INODE_SIZE]

def parse_extents(buf, depth=0):
    # returns list of (logical, physical, length) in blocks
    if len(buf) < 12: return []
    magic, entries, maximum, d = struct.unpack_from('<HHHH', buf, 0)
    if magic != 0xf30a: return []
    out=[]
    for i in range(entries):
        o = 12 + i*12
        if d == 0:
            ee_block, ee_len, hi, lo = struct.unpack_from('<IHHI', buf, o)
            if ee_len > 32768: ee_len -= 32768
            out.append((ee_block, (hi<<32)|lo, ee_len))
        else:
            ei_block, leaf_lo, leaf_hi = struct.unpack_from('<IIH', buf, o)
            child = (leaf_hi<<32)|leaf_lo
            cb = data[PART+child*BS: PART+(child+1)*BS]
            out.extend(parse_extents(cb, depth+1))
    return out

def file_blocks(n):
    b = inode(n)
    flags = struct.unpack_from('<I', b, 0x20)[0]
    if flags & 0x80000:
        return parse_extents(b[0x28:0x28+60])
    # indirect legacy
    out=[]
    ptrs = struct.unpack_from('<15I', b, 0x28)
    for i,p in enumerate(ptrs):
        if i<12 and p: out.append((i,p,1))
    # ignore deeper for now
    return out

def read_inode(n):
    b = inode(n)
    mode = struct.unpack_from('<H',b,0)[0]
    size = struct.unpack_from('<I',b,4)[0] | (struct.unpack_from('<I',b,0x6c)[0]<<32)
    out = bytearray()
    for lb, pb, ln in file_blocks(n):
        if lb*BS > size+BS*4: continue
        out.extend(data[PART+pb*BS: PART+(pb+ln)*BS])
    return bytes(out[:size]), mode, size

# build directory tree
visited=set()
def walk(ino, path, depth=0):
    if ino in visited or depth>20: return
    visited.add(ino)
    raw, mode, size = read_inode(ino)
    if (mode & 0o170000) != 0o040000: return
    off=0
    entries=[]
    while off+8 <= len(raw):
        e_ino, rec_len, name_len, ftype = struct.unpack_from('<IHBB', raw, off)
        if rec_len == 0 or rec_len > len(raw)-off: break
        if e_ino != 0 and name_len>0:
            name = raw[off+8:off+8+name_len].decode('utf-8','replace')
            entries.append((e_ino, name, ftype))
        off += rec_len
    for e_ino, name, ftype in entries:
        if name in ('.','..'): continue
        p = path + '/' + name
        print(f'DIR {path} -> {name} inode={e_ino} type={ftype}')
        if ftype == 2 or (struct.unpack_from('<H', inode(e_ino), 0)[0] & 0o170000)==0o040000:
            walk(e_ino, p, depth+1)
        elif ftype == 1 or (struct.unpack_from('<H', inode(e_ino), 0)[0] & 0o170000)==0o100000:
            content, m, s = read_inode(e_ino)
            safe = p.strip('/').replace('/','_')
            os.makedirs('extracted', exist_ok=True)
            open('extracted/'+safe,'wb').write(content)
            print('  FILE', p, 'inode', e_ino, 'size', s, 'mode', oct(m))
walk(2, '')
