"""Cards: list, check, write, read back (Linux here, Windows in wincards.py). Standard library only. Never writes to the original card."""
import hashlib, json, os, shutil, struct, subprocess, time
WIN = os.name == 'nt'
if WIN: import wincards
else: import fcntl
class CardError(Exception): pass
class SourceError(CardError): pass   # the file to copy cannot be read; the new card is fine
RO, HIDDEN, SYSTEM = 1, 2, 4
def listing():
    if WIN: return wincards.listing()
    j = json.loads(subprocess.run(['lsblk', '-J', '-b', '-o', 'NAME,PATH,PKNAME,SIZE,FSTYPE,FSVER,LABEL,MOUNTPOINT,RM,HOTPLUG,TYPE,MODEL'], capture_output=True, text=True, check=True).stdout)
    out = []
    def walk(l, top):
        for d in l:
            t = top or d
            if d.get('mountpoint') and d.get('fstype'): out.append({'dev': d['path'], 'disk': t['path'], 'mount': d['mountpoint'], 'fs': d['fstype'], 'fsver': d.get('fsver') or '', 'label': d.get('label') or '', 'size': int(d['size']), 'model': (t.get('model') or '').strip(), 'removable': bool(t.get('rm') or t.get('hotplug') or t['type'] == 'loop')})
            walk(d.get('children') or [], t)
    walk(j['blockdevices'], None); return out
def inside(p, folder):
    p, f = (os.path.normcase(os.path.realpath(x)) for x in (p, folder)); return p == f or p.startswith(f.rstrip(os.sep) + os.sep)
def same(a, b): return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))
def flush(card):
    """everything really on the card (every file was already written through; this is for the folders)"""
    if not WIN: fd = os.open(card, os.O_RDONLY); os.fsync(fd); os.close(fd); os.sync()
def replace(a, b):
    for n in range(20):
        try: return os.replace(a, b)
        except PermissionError:       # Windows: a virus scanner is still looking at the new file
            if not WIN or n == 19: raise
            time.sleep(0.25)
def card_of(folder, cards=None):
    folder = os.path.realpath(folder)
    for c in cards if cards is not None else listing():
        if same(c['mount'], folder): return c
    raise CardError(f'{folder} is not the top folder of a card or USB stick.')
IGNORE = {'system volume information', '.trash-1000', '.trashes', '.fseventsd', '.spotlight-v100', '$recycle.bin', 'lost+found'}
def content(d): return [n for n in os.listdir(d) if n.lower() not in IGNORE]
def check_target(folder, source, need, cards=None, empty=True):
    cards = cards if cards is not None else listing(); c = card_of(folder, cards); s = os.path.realpath(source) if source else None
    if s and inside(s, folder): raise CardError('The new card and the original card are the same one.')
    if s and any(same(x['mount'], s) and x['disk'] == c['disk'] for x in cards): raise CardError('The new card and the original card are on the same device.')
    if not c['removable']: raise CardError('That is a disk inside this computer, not a card or USB stick.')
    if c['fs'] != 'vfat' or c['fsver'] != 'FAT32': raise CardError(f"The {'new ' if empty else ''}card must be FAT32. This one is {c['fsver'] or c['fs']}.")
    if empty and content(folder): raise CardError('The new card is not empty. Nothing was written.')
    free = shutil.disk_usage(folder).free
    if free < need: raise CardError(f'The new card is too small: {need // 10**6} MB needed, {free // 10**6} MB free.' if empty else f'There is not enough room on the card: {need // 10**6} MB needed, {free // 10**6} MB free. Nothing was changed.')
    return c
def fat_attr(path, bits=None):
    """read (bits=None) or set the FAT attributes; False when the file is not on a FAT card."""
    if WIN: return wincards.fat_attr(path, bits)
    fd = os.open(path, os.O_RDONLY)
    try:
        cur = struct.unpack('<I', fcntl.ioctl(fd, 0x80047210, b'\0' * 4))[0]
        if bits is None: return cur
        fcntl.ioctl(fd, 0x40047211, struct.pack('<I', cur & ~7 | bits)); return True
    except OSError: return False
    finally: os.close(fd)
def read_back(path):
    """from the card, not from this computer's memory"""
    if WIN: yield from wincards.read_back(path); return
    fd = os.open(path, os.O_RDONLY)
    try:
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        while x := os.read(fd, 1 << 20): yield x
    finally: os.close(fd)
def write(src, dst, md5=None, step=None):
    """copy one file, then read it back from the card itself; returns its MD5."""
    os.makedirs(os.path.dirname(dst), exist_ok=True); h = hashlib.md5()
    def get(f, *a):
        try: return f(*a)
        except OSError as e: raise SourceError(e.strerror or str(e)) from e
    with get(open, src, 'rb') as a, open(dst, 'wb') as b:
        while x := get(a.read, 1 << 20):
            b.write(x); h.update(x)
            if step: step(len(x))
        b.flush(); os.fsync(b.fileno())
    if WIN: t = os.stat(src); os.utime(dst, ns=(t.st_atime_ns, t.st_mtime_ns))       # (not the read-only mark, which would block replacing it)
    elif not os.path.islink(src): shutil.copystat(src, dst)
    if md5 and h.hexdigest() != md5: raise CardError(f'{os.path.basename(src)} is damaged on this computer.')
    k = hashlib.md5()
    for x in read_back(dst): k.update(x)
    if k.digest() != h.digest(): raise CardError(f'{dst} reads back wrong. The card or the reader is faulty.')
    return h.hexdigest()
