"""Killer Instinct 1 and 2 (UltraCombo): MAME's ROM set (a zip, or its files unpacked) and the game's disk file (as it is, or in a zip). Both are recognised by
their checksums, so their names and folders do not matter. A card with the finished game has the ROMs unpacked and the disk as a raw file: that will do too.   find.py FROM TO ID,ID (used by build.sh): puts them into TO under the names the builder looks for."""
import contextlib, hashlib, io, os, re, shutil, struct, sys, zipfile, zlib
def game(i, title, script, name, boot, crc, version, other, crcs, sha1, raw, room):
    return {'id': i, 'title': title, 'script': script, 'result': f'ultracombo/run/{i}-code.so', 'name': name, 'version': version, 'roms': dict(zip([boot] + other, [crc] + crcs)), 'sha1': sha1, 'raw': raw, 'room': room}      # raw: size and SHA-1 of the unpacked disk
GAMES = [game('ki1', 'Killer Instinct', 'ultracombo', 'kinst', 'ki-l15d.u98', 0x7b65ca3d, '1.5d', [f'u{n}-l1' for n in (10, 11, 12, 13, 33, 34, 35, 36)],
              [0xb6cc155f, 0x0b5e05df, 0xd05ce6ad, 0x7d0954ea, 0x8bbe4f0c, 0xb2e73603, 0x0aaef4fc, 0x0577bb60], '81d833236e994528d1482979261401b198d1ca53', (131076608, 'a37a2c5e52ea936a715210d237874dd573bb002f'), 250 * 10**6),
         game('ki2', 'Killer Instinct 2', 'ultracombo2', 'kinst2', 'ki2-l14.u98', 0x27d0285e, '1.4', [f'ki2_l1.u{n}' for n in (10, 11, 12, 13, 33, 34, 35, 36)],
              [0xfdf6ed51, 0xf9e70024, 0x2994c199, 0x3fe6327b, 0x6f4dcdcf, 0x5db48206, 0x7245ce69, 0x8920acbb], 'e7c9291b4648eae0012ea0cc230731ed4987d1d5', (457673216, 'ab0242233d2eaf9d907abe246a54e09a8a2561a5'), 550 * 10**6)]
NAME = re.compile(r'(?<![a-z])(?:kinst|killer[ _.-]*instinct)[ _.-]*(2|ii\b)?', re.I)
@contextlib.contextmanager
def opened(p, names):
    """the file p, or what is under these names inside it: a zip, or a zip in a zip"""
    with contextlib.ExitStack() as c:
        f = c.enter_context(open(p, 'rb'))
        for n, name in enumerate(names):
            z = c.enter_context(zipfile.ZipFile(f)); f = c.enter_context(z.open(name))
            if n < len(names) - 1: f = io.BytesIO(f.read())
        yield f
class Files:
    """what lies in the user's folders. roms: {checksum: (file, its names in the zip)}, disks: {'kinst': the same}, notes: {'kinst': [why something is of no use]}"""
    def __init__(self):
        self.roms, self.disks, self.notes = {}, {}, {g['name']: [] for g in GAMES}
        self.wanted = {c for g in GAMES for c in g['roms'].values()}; self.names = {n for g in GAMES for n in g['roms']}
    def note(self, name, text): m = NAME.search(name); m and self.notes['kinst2' if m[1] else 'kinst'].append(text)
    def look(self, p):
        base = os.path.basename(p); n = re.sub(r'^\d{4}-', '', base.lower())      # (the installer puts a number in front when it gathers the files)
        try:
            if n.endswith('.zip'): self.zip(p, (), p, base)
            elif n in self.names and os.path.getsize(p) == 1 << 19:
                with open(p, 'rb') as f: c = zlib.crc32(f.read())
                if c in self.wanted: self.roms.setdefault(c, (p, ()))
            else: self.disk(p, (), n, os.path.getsize(p), base)
        except (OSError, zipfile.BadZipFile) as x: self.note(n, f'{base} could not be read ({x})')
    def zip(self, p, names, f, base):
        with zipfile.ZipFile(f) as a: l = [i for i in a.infolist() if not i.is_dir()]
        for i in l:
            n = os.path.basename(i.filename).lower(); at = names + (i.filename,)
            try:
                if i.CRC in self.wanted: self.roms.setdefault(i.CRC, (p, at))
                elif n.endswith('.zip') and not names and NAME.search(n) and i.file_size < 1 << 28:
                    with opened(p, at) as x: self.zip(p, at, io.BytesIO(x.read()), f'{base}: {n}')
                else: self.disk(p, at, n, i.file_size, f'{base}: {n}')
            except (OSError, zipfile.BadZipFile, zlib.error) as x: self.note(n, f'{n} in {base} could not be read ({x})')
            except (RuntimeError, NotImplementedError): self.note(n, f'{base} has {n} inside, but cannot be opened here (a password, or an unusual way of packing): unpack it first')
    def disk(self, p, names, n, size, base):
        if n.endswith('.chd'):
            with opened(p, names) as f: h = f.read(124)
            if h[:8] != b'MComprHD' or len(h) < 124: self.note(n, f'{base} is not a disk file (a damaged download?)'); return
            at = {3: 80, 4: 48, 5: 84}.get(struct.unpack('>I', h[12:16])[0], 84); sha1 = h[at:at + 20].hex()
            for g in GAMES:
                if sha1 == g['sha1']: self.disks[g['name']] = (p, names); return
            if n[:-4] in self.notes: self.disks.setdefault(n[:-4], (p, names))
        elif n.endswith(('.raw', '.img')):
            for g in GAMES:
                if size == g['raw'][0]: self.disks.setdefault(g['name'], (p, names))
        elif n.endswith(('.7z', '.rar')): self.note(n, f'{base} cannot be looked into: if the arcade game is in it, unpack it first')
    def missing(self, g): return [n for n, c in g['roms'].items() if c not in self.roms]
def scan(folders):
    s = Files()
    for f in folders:
        for d, dirs, names in os.walk(f, onerror=lambda x: s.note('kinst', f'{x.filename} could not be opened')):
            if os.path.relpath(d, f).count(os.sep) >= 3: dirs[:] = []
            for n in sorted(names): s.look(os.path.join(d, n))
    # MAME keeps roms/kinst.zip and roms/kinst/kinst.chd: someone who chose only the folder kinst means both
    for g in GAMES:
        miss = s.missing(g)
        if (len(miss) == len(g['roms'])) == (g['name'] not in s.disks): continue      # all or nothing of it is here
        for f in folders:
            p = os.path.join(os.path.dirname(os.path.abspath(f)), g['name'] + ('.zip' if miss else '.chd'))
            if os.path.isfile(p): s.look(p)
    return s
def find(folders):
    s, ok, notes = scan(folders), [], []
    for g in GAMES:
        miss = s.missing(g); disk = s.disks.get(g['name']); z = g['name'] + '.zip'; boot = next(iter(g['roms'])); have = [s.roms[c][0] for c in g['roms'].values() if c in s.roms]
        if disk and not miss: ok.append({k: g[k] for k in ('id', 'title', 'script', 'result', 'room')} | {'files': sorted({*have, disk[0]})}); continue
        l = []
        if disk and not have: l.append(f"{os.path.basename(disk[0])} is there, but not the ROMs ({z}): add the folder with them too")
        elif miss == [boot]: l.append(f"{os.path.basename(have[0])} has another version of the game: version {g['version']} is needed (the file {boot}, part of a current MAME's {z})")
        elif have and miss: l.append(f"{os.path.basename(have[0])} is not complete ({', '.join(miss[:3])}{' ...' if miss[3:] else ''} missing): a current MAME's {z} is needed")
        if have and not disk: l.append(f"its disk file {g['name']}.chd was not found: add the folder with it too")
        notes += [f"{g['title']}: {x}." for x in l + sorted(set(s.notes[g['name']]))]
    return ok, notes
def collect(source, to, ids):
    s = scan([source])
    for g in GAMES:
        if g['id'] not in ids or s.missing(g) or g['name'] not in s.disks: continue
        with zipfile.ZipFile(os.path.join(to, g['name'] + '.zip'), 'w') as z:
            for n, c in g['roms'].items():
                with opened(*s.roms[c]) as f: z.writestr(n, f.read())
        disk = s.disks[g['name']]; q = os.path.join(to, g['name'] + '.chd')      # (the builder looks into the file: a raw disk is fine under this name)
        with opened(*disk) as f, open(q, 'wb') as o: shutil.copyfileobj(f, o, 1 << 20)
        with open(q, 'rb') as f:
            if f.read(8) == b'MComprHD': continue
            f.seek(0)
            if hashlib.file_digest(f, 'sha1').hexdigest() != g['raw'][1]: sys.exit(f"{g['title']}: {os.path.basename(disk[0])} does not have the game's disk, or it was changed. MAME's {g['name']}.chd is needed.")
if __name__ == '__main__': collect(sys.argv[1], sys.argv[2], sys.argv[3].split(','))
