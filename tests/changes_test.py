"""changes.py: random files put together again exactly; damaged change files never give a wrong file without the caller's MD5 noticing"""
import io, os, random, sys; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import changes as C
R = random.Random(7); n = 0
for t in range(400):
    old = b''.join(R.choice((R.randbytes(16 * R.randrange(1, 900)), R.randbytes(16) * R.randrange(1, 900))) for _ in range(R.randrange(0, 8))); new = bytearray(old)
    for _ in range(R.randrange(0, 7)):
        a = 16 * R.randrange(len(new) // 16 + 1); k = 16 * R.randrange(300); what = R.randrange(4)
        if what == 0: new[a:a] = R.randbytes(k)
        elif what == 1: del new[a:a + k]
        elif what == 2: new[a:a + k] = R.randbytes(k)
        else: b = 16 * R.randrange(len(new) // 16 + 1); new[a:a] = new[b:b + k]
    if R.random() < .2: new += R.randbytes(R.randrange(1, 40))
    new = bytes(new); c = C.make(old, new); assert b''.join(C.apply(c, io.BytesIO(old))) == new, t
    x = bytearray(c); x[R.randrange(len(x))] ^= 1 << R.randrange(8)
    try: n += b''.join(C.apply(bytes(x), io.BytesIO(old))) != new
    except C.Damaged: n += 1
print('ok   400 random pairs exact;', n, 'of 400 damaged change files noticed or different'); assert n > 380; print('changes ALL OK')
