"""The FAT32 the Windows installer writes, checked with fsck.fat, on sparse files of 1 GB to 2 TB."""
import hashlib, os, random, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import fat32
D = tempfile.mkdtemp(dir='/opt/pandorydx/ports/cfw/build'); f = D + '/part'; OFF = fat32.START * 512; bad = 0
def make(size, change=None):
    mbr = b''; old = b'\xAA' * 4096
    with open(f, 'wb') as h:
        h.truncate(size - OFF)
        for at in (0, 32 * 512, OFF): h.seek(at); h.write(old)        # rubbish of an older file system
        last = -1
        for at, b in fat32.layout(size, serial=1):
            assert at % 512 == 0 and len(b) % 512 == 0 and 0 <= at and at + len(b) <= size
            if at < OFF: mbr = b if at == 0 else mbr; assert at + len(b) <= OFF; continue
            if change: b = change(at - OFF, b)
            h.seek(at - OFF); h.write(b)
    return mbr
def check():
    r = subprocess.run(['fsck.fat', '-n', '-v', f], capture_output=True, text=True); return r.returncode, r.stdout
for g in (1, 2, 4, 8, 15.9, 16, 32, 64, 128, 256, 512, 1000, 2000):
    size = int(g * 10 ** 9) // 512 * 512; mbr = make(size); c, t = check()
    a, n = struct.unpack_from('<II', mbr, 454); k = [l.strip() for l in t.split('\n') if 'per cluster' in l][0]
    data = int([l for l in t.split('\n') if 'Data area starts at byte' in l][0].split()[5])
    ok = c == 0 and a == 8192 and (a + n) * 512 <= size and mbr[450] == 0x0C and mbr[510:512] == b'\x55\xAA' and (data + OFF) % (4 << 20) == 0
    print('ok  ' if ok else 'FAIL', g, 'GB', k); bad += not ok
make(8 * 10 ** 9, lambda at, b: b[:4] + b'\0\0\0\0' + b[8:] if at and b[:4] == b'\xF8\xFF\xFF\x0F' else b); c, t = check(); print('ok   a damaged table is noticed' if c else 'FAIL a damaged table is not noticed'); bad += not c
os.remove(f)
os.rmdir(D); print('FAT32:', 'all good' if not bad else f'{bad} FAILED'); sys.exit(bad > 0)
