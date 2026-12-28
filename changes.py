"""The difference between a stock firmware file and its kiwilaser version: which pieces of the user's own file are kept, and the new pieces between them.
The files stay encrypted all the time: no key is needed to put them together, and none is in here. Standard library only."""
import lzma, struct
MAGIC = b'KWCHANG1'; B = 16; W = 64; STEP = 256; NEW = 2 ** 32 - 1; BIG = 1 << 16
class Damaged(Exception): pass
def make(old, new):
    """-> the change file. Encryption works in blocks of 16 bytes, so equal pieces always lie on 16-byte lines."""
    at = {}
    for i in range(0, len(old) - W + 1, STEP): at.setdefault(old[i:i + W], i)
    ops = []; data = bytearray(); i = start = 0; near = 0
    def same(a, b):
        n = 0
        while old[a + n:a + n + BIG] == new[b + n:b + n + BIG] and b + n < len(new) and a + n < len(old): n += BIG
        n = min(n, len(old) - a, len(new) - b); s = BIG
        while s >= B:
            if n + s <= min(len(old) - a, len(new) - b) and old[a + n:a + n + s] == new[b + n:b + n + s]: n += s
            else: s //= 2
        return n
    while i < len(new):
        w = new[i:i + W]; a = i + near if 0 <= i + near and old[i + near:i + near + W] == w and len(w) == W else at.get(w); n = same(a, i) if a is not None else 0
        if n < W: i += B; continue
        while a >= B and i - B >= start and old[a - B:a] == new[i - B:i]: a -= B; i -= B; n += B
        if i > start: ops.append((NEW, i - start)); data += new[start:i]
        ops.append((a, n)); near = a - i; i += n; start = i
    if start < len(new): ops.append((NEW, len(new) - start)); data += new[start:]
    return MAGIC + lzma.compress(struct.pack('<I', len(ops)) + b''.join(struct.pack('<II', *o) for o in ops) + data, preset=9)
def apply(change, old):
    """yields the pieces of the new file; old is the user's own file, opened for reading"""
    if change[:8] != MAGIC: raise Damaged
    try:
        b = lzma.decompress(change[8:]); k, = struct.unpack_from('<I', b); p = 4 + 8 * k; ops = [struct.unpack_from('<II', b, 4 + 8 * j) for j in range(k)]
    except (lzma.LZMAError, struct.error): raise Damaged
    for a, n in ops:
        if a == NEW:
            if p + n > len(b): raise Damaged
            yield b[p:p + n]; p += n; continue
        old.seek(a)
        while n:
            x = old.read(min(n, 1 << 20))
            if not x: raise Damaged
            yield x; n -= len(x)
