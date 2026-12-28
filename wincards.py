"""Cards on Windows: the same functions as the Linux half of cards.py and erase.py, through the Windows API. Standard library only."""
import ctypes, mmap, os, string, struct, sys
from ctypes import wintypes as W
K = ctypes.WinDLL('kernel32', use_last_error=True); BAD = ctypes.c_void_p(-1).value
K.CreateFileW.restype = W.HANDLE; K.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
K.DeviceIoControl.argtypes = [W.HANDLE, W.DWORD, ctypes.c_void_p, W.DWORD, ctypes.c_void_p, W.DWORD, ctypes.POINTER(W.DWORD), ctypes.c_void_p]
K.CloseHandle.argtypes = [W.HANDLE]; K.FindVolumeClose.argtypes = [W.HANDLE]; K.FindFirstVolumeW.restype = W.HANDLE; K.FindNextVolumeW.argtypes = [W.HANDLE, W.LPWSTR, W.DWORD]
K.ReadFile.argtypes = K.WriteFile.argtypes = [W.HANDLE, ctypes.c_void_p, W.DWORD, ctypes.POINTER(W.DWORD), ctypes.c_void_p]
K.SetFilePointerEx.argtypes = [W.HANDLE, ctypes.c_longlong, ctypes.c_void_p, W.DWORD]; K.FlushFileBuffers.argtypes = [W.HANDLE]; K.GetFileAttributesW.restype = W.DWORD
K.SetErrorMode(1)       # no "please insert a disk" windows for empty card readers
READ, WRITE, SHARE = 0x80000000, 0x40000000, 3
USB, SD, MMC = 7, 12, 13
def error(): return ctypes.WinError(ctypes.get_last_error())
class Dev:
    """an open file, volume or disk; access 0 only asks questions and needs no administrator"""
    def __init__(self, path, access=0, flags=0):
        self.h = K.CreateFileW(path, access, SHARE, None, 3, flags, None)
        if self.h in (None, BAD): raise error()
    def __enter__(self): return self
    def __exit__(self, *a): K.CloseHandle(self.h)
    def ask(self, code, data=b'', room=1024):
        out = ctypes.create_string_buffer(room); n = W.DWORD()
        if not K.DeviceIoControl(self.h, code, data or None, len(data), out, room, ctypes.byref(n), None): raise error()
        return out.raw[:n.value]
    def write(self, at, data):
        if not K.SetFilePointerEx(self.h, at, None, 0): raise error()
        n = W.DWORD()
        if not K.WriteFile(self.h, data, len(data), ctypes.byref(n), None) or n.value != len(data): raise error()
    def flush(self): K.FlushFileBuffers(self.h)
def number(path):
    """the disk a drive letter or volume is on"""
    with Dev(path) as d: return struct.unpack_from('<III', d.ask(0x2D1080))[1]
def about(n):
    with Dev(rf'\\.\PhysicalDrive{n}') as d:
        b = d.ask(0x2D1400, struct.pack('<III', 0, 0, 0)); g = d.ask(0x700A0, room=4096)
        t = lambda o: b[o:].split(b'\0', 1)[0].decode('latin-1').strip() if 0 < o < len(b) else ''
        v, p, _, s, bus = struct.unpack_from('<5I', b, 12)
        try: d.ask(0x70024); ro = False
        except OSError as e: ro = e.winerror == 19
        return {'path': rf'\\.\PhysicalDrive{n}', 'name': f'Disk {n}', 'number': n, 'model': ' '.join(x for x in (t(v), t(p)) if x), 'serial': t(s), 'media': bool(b[10]), 'bus': bus, 'size': struct.unpack_from('<q', g, 24)[0], 'sector': struct.unpack_from('<I', g, 20)[0], 'ro': ro}
def volume(root):
    label, fs = ctypes.create_unicode_buffer(261), ctypes.create_unicode_buffer(261)
    return (label.value, fs.value) if K.GetVolumeInformationW(root, label, 261, None, None, None, fs, 261) else None
def letters():
    m = K.GetLogicalDrives(); return [c + ':' for i, c in enumerate(string.ascii_uppercase) if m >> i & 1]
def listing():
    out = []
    for l in letters():
        t = K.GetDriveTypeW(l + '\\')
        if t not in (2, 3): continue        # network, CD and RAM drives are no cards
        v = volume(l + '\\')
        if not v: continue
        try: d = about(number('\\\\.\\' + l))
        except OSError: d = {'path': l, 'model': '', 'bus': 0, 'size': 0}
        s = W.ULARGE_INTEGER(); K.GetDiskFreeSpaceExW(l + '\\', None, ctypes.byref(s), None); f = v[1].upper()
        out.append({'dev': l, 'disk': d['path'], 'mount': l + '\\', 'fs': 'vfat' if f.startswith('FAT') else f.lower(), 'fsver': v[1] if f.startswith('FAT') else '', 'label': v[0], 'size': s.value, 'model': d['model'], 'removable': t == 2 or d['bus'] in (USB, SD, MMC)})
    return out
def fat_attr(path, bits=None):
    a = K.GetFileAttributesW(path)
    if a == 0xFFFFFFFF: return False
    if bits is None: return a
    return bool(K.SetFileAttributesW(path, (a & ~7 | bits) & 0x27 or 0x80))
def read_back(path):
    """the pieces of a file as they come from the card, not from Windows' memory"""
    m = mmap.mmap(-1, 1 << 20); buf = (ctypes.c_char * (1 << 20)).from_buffer(m); n = W.DWORD()
    try:
        with Dev(path, READ, 0x20000000) as d:
            while True:
                if not K.ReadFile(d.h, buf, 1 << 20, ctypes.byref(n), None): raise error()
                if not n.value: return
                yield m[:n.value]
    finally: del buf; m.close()
def volumes(n):
    """every volume on disk n, also those without a drive letter"""
    b = ctypes.create_unicode_buffer(261); h = K.FindFirstVolumeW(b, 261); out = []
    if h in (None, BAD): return out
    while True:
        p = b.value.rstrip('\\')
        try:
            if number(p) == n: out.append(p)
        except OSError: pass
        if not K.FindNextVolumeW(h, b, 261): break
    K.FindVolumeClose(h); return out
def disks():
    """sticks and cards only: removable media, never the disk Windows is on"""
    at = {}
    for l in letters():
        try: at.setdefault(number('\\\\.\\' + l), []).append(l)
        except OSError: pass
    system = os.environ.get('SystemDrive', 'C:').upper(); out = []
    for n in range(64):
        try: d = about(n)
        except OSError: continue
        m = at.get(n, [])
        if not (d['media'] or d['bus'] in (SD, MMC)) or d['ro'] or not d['size'] or system in m: continue
        v = [volume(l + '\\') for l in m]; d['mounts'] = [l + '\\' for l in m]; d['parts'] = m
        d['text'] = ', '.join(' '.join(x for x in y if x) for y in v if y) or 'nothing readable'; out.append(d)
    return out
def same(d): return [x for x in disks() if all(x[k] == d[k] for k in ('path', 'size', 'model', 'serial'))]
def elevated(args):
    """runs this program again as administrator (Windows asks the user); -> its exit code, or None when the user said no"""
    import subprocess
    class Info(ctypes.Structure): _fields_ = [('cbSize', W.DWORD), ('fMask', W.ULONG), ('hwnd', W.HWND), ('lpVerb', W.LPCWSTR), ('lpFile', W.LPCWSTR), ('lpParameters', W.LPCWSTR), ('lpDirectory', W.LPCWSTR), ('nShow', ctypes.c_int), ('hInstApp', W.HINSTANCE), ('lpIDList', ctypes.c_void_p), ('lpClass', W.LPCWSTR), ('hkeyClass', W.HKEY), ('dwHotKey', W.DWORD), ('hIcon', W.HANDLE), ('hProcess', W.HANDLE)]
    i = Info(cbSize=ctypes.sizeof(Info), fMask=0x40, lpVerb='runas', lpFile=args[0], lpParameters=subprocess.list2cmdline(args[1:]), nShow=0)
    if not ctypes.WinDLL('shell32', use_last_error=True).ShellExecuteExW(ctypes.byref(i)): return None
    K.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]; K.GetExitCodeProcess.argtypes = [W.HANDLE, ctypes.POINTER(W.DWORD)]
    K.WaitForSingleObject(i.hProcess, 0xFFFFFFFF); c = W.DWORD(); K.GetExitCodeProcess(i.hProcess, ctypes.byref(c)); K.CloseHandle(i.hProcess); return c.value
def erase(d, label):
    """as administrator: takes the disk from Windows, writes one FAT32 partition over it and lets Windows look again"""
    import fat32
    if len(same(d)) != 1: raise OSError('the card was changed or taken out; nothing was erased')
    held = []
    try:
        for v in volumes(d['number']):
            x = Dev(v, READ | WRITE); held.append(x)
            try: x.ask(0x90018)
            except OSError: raise OSError('the card is in use by another program; close its windows and try again. Nothing was erased')
        for x in held: x.ask(0x90020)
        with Dev(d['path'], READ | WRITE) as p:
            for at, b in fat32.layout(d['size'], label): p.write(at, b)
            p.flush(); p.ask(0x70140)
    finally:
        for x in held: K.CloseHandle(x.h)
