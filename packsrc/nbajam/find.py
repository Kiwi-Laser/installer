"""NBA Jam, Tournament Edition, T.E. Special Edition, Hangtime and Maximum Hangtime: the files are recognised by their checksums, so names and folders do not
matter: a MAME set (also split between two zips), its files unpacked, a zip in a zip, or the source repositories' zips.
find.py FROM TO ID,ID (used by build.sh): puts each game into TO/<game>/<game>.zip with exactly the files it needs."""
import contextlib, io, os, re, sys, zipfile, zlib
def pairs(names, crcs): return list(zip(names.split(), crcs.split()))
TG = 'ug14 uj14 ug19 uj19 ug16 uj16 ug20 uj20 ug17 uj17 ug22 uj22 ug18 uj18 ug23 uj23'
TE_SND = pairs('u3 u12 u13', 'd4551195 4fac97bc 6f27b202'); SE_SND = pairs('u3 u12 u13', 'd4551195 7be1622b f939bfcb')
HT = pairs('u133 u132 u131 u130 u129 u128 u127 u126 u125 u124 u123 u122 u121 u120 u119 u118 u113 u112 u111 u110 u2 u3 u4 u5',
           '3163feed 428eaf44 5f7c5111 c7c0c514 b3d0daa0 3704ee69 4ea64d5a 0c5c19b7 46c43d67 ed495156 b48aa5da b18cd181 5acb267a 28e05f86 b4f604ea a257b973 d712a779 644e1bca 10d3b768 8575aeb2 3f0b0d0a ec1db988 c7f847a3 ef19316a')
# game: title, the version that is needed, its zip, then groups of files; of each group one of the choices has to be there completely (the same table as the game's own, src/app/games.cpp)
GAMES = {
    'nbajam': ('NBA Jam', 'revision 3.01', 'nbajam.zip', [[pairs('uj12 ug12', 'b93e271c 407d3390')], [pairs('snd-u3 snd-u12 snd-u13', '3a3ea480 b94847f1 b6fe24bd')],
               [pairs(TG, '04bb9f64 b34b7af3 a8f22fbb 8130a8a2 8591c572 d2e554f1 44fd6221 f9cebbb6 6f921886 b2e14981 ab05ed89 59a95878 5162d3d6 fdee0037 7b934c7a 427d2eee')]]),
    'nbajamte': ('NBA Jam Tournament Edition', 'revision 4.0', 'nbajamte.zip', [[pairs('uj12 ug12', 'd7c21bc4 7ad49229')], [TE_SND, SE_SND],
                 [pairs(TG, '04bb9f64 b34b7af3 a8f22fbb 8130a8a2 c7ce74d0 905ad88b 8a48728c bf263d61 9401be62 8a852b9e 3b05133b 39791051 6fd08f57 4eb73c26 854f73bc f8c30998'),
                  pairs('BB.IRW BB2.IRW BB3.IRW BBMUG.IRW', 'bc4487c4 7d49d40f 33a4e464 1289e1a2')]]),
    'nbajamse': ('NBA Jam T.E. Special Edition', 'revision 5.02', 'the zip of the nba-jam-tournament-edition-SE repository', [[pairs('uj12 ug12', 'be473944 688cffc4')], [SE_SND],
                 [pairs(TG, '04bb9f64 b34b7af3 a8f22fbb 8130a8a2 c8da980e 205c5fb7 9cd4f985 7a47f364 1b7ddbe9 cb08465f 5427ca82 569b1ae5 a182457b ed6b08a5 7755db95 a659b604')]]),
    'nbahangt': ('NBA Hangtime', 'version L1.3 or L1.1', 'nbahangt.zip', [[pairs('u54 u63', 'fd9ccca2 57de886f'), pairs('u54 u63', 'c2875d98 6f4728c3')], [HT]]),
    'nbamht': ('NBA Maximum Hangtime', 'version 1.3 or 1.03', 'nbamht.zip together with nbahangt.zip', [[pairs('u54 u63', '3ee3a9f4 42e6aeca'), pairs('u54 u63', '21b0d9e1 c6fdbb97')], [HT]])}
WANTED = {int(c, 16) for g in GAMES.values() for group in g[3] for choice in group for _, c in choice}
NAME = re.compile(r'nba|jam|hangt|mht', re.I); LOOSE = {0x20000, 0x80000, 0x100000, 0x200000}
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
    """roms: {checksum: (file, its names in the zip)}; notes: why something that looks like one of these games is of no use"""
    def __init__(self): self.roms, self.notes, self.sets = {}, [], []
    def look(self, p):
        base = os.path.basename(p); n = re.sub(r'^\d{4}-', '', base.lower())      # (the installer puts a number in front when it gathers the files)
        try:
            if n.endswith('.zip'): self.zip(p, (), p, base)
            elif n.endswith(('.7z', '.rar')): NAME.search(n) and self.notes.append(f'{base} cannot be looked into: unpack it first, or pack it as a zip')
            elif os.path.getsize(p) in LOOSE or n.endswith('.irw') and os.path.getsize(p) < 1 << 24:
                with open(p, 'rb') as f: c = zlib.crc32(f.read())
                if c in WANTED: self.roms.setdefault(c, (p, ()))
        except (OSError, zipfile.BadZipFile) as x: NAME.search(n) and self.notes.append(f'{base} could not be read, a damaged download? ({x})')
    def zip(self, p, names, f, base):
        with zipfile.ZipFile(f) as a: l = [i for i in a.infolist() if not i.is_dir()]
        good = 0
        for i in l:
            n = os.path.basename(i.filename).lower(); at = names + (i.filename,)
            if i.CRC in WANTED:
                good += 1
                if i.flag_bits & 1: self.notes.append(f'{base} is locked with a password: unpack it first'); return
                self.roms.setdefault(i.CRC, (p, at))
            elif n.endswith('.zip') and not names and NAME.search(n) and i.file_size < 1 << 28:
                try:
                    with opened(p, at) as x: self.zip(p, at, io.BytesIO(x.read()), f'{base}: {n}')
                except (OSError, zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError) as x: self.notes.append(f'{n} in {base} could not be read ({x})')
        if not good and re.search(r'nba_?(jam|hangt|mht)', base, re.I) and any(i.file_size in LOOSE for i in l): self.sets.append(base)
    def choice(self, group): return min(group, key=lambda c: sum(int(x, 16) not in self.roms for _, x in c))      # the choice of which least is missing
    def missing(self, g): return [n for group in GAMES[g][3] for n, c in self.choice(group) if int(c, 16) not in self.roms]
def scan(folders):
    s = Files()
    for f in folders:
        for d, dirs, names in os.walk(f, onerror=lambda x: s.notes.append(f'{x.filename} could not be opened')):
            if os.path.relpath(d, f).count(os.sep) >= 3: dirs[:] = []
            for n in sorted(names): s.look(os.path.join(d, n))
    return s
def need(g, s): return [(n, int(c, 16)) for group in GAMES[g][3] for n, c in s.choice(group)]
def find(folders):
    s, ok, notes = scan(folders), [], []
    # files that say nothing about a game that is not complete: the ones several games have, and the ones a complete game needs
    shared = {int(c, 16) for c in 'd4551195 04bb9f64 b34b7af3 a8f22fbb 8130a8a2'.split()} | {c for g in GAMES if not s.missing(g) for _, c in need(g, s)}
    for g, (title, version, name, _) in GAMES.items():
        miss = s.missing(g); l = need(g, s); own = [c for _, c in l if c in s.roms and c not in shared]; prog = [c for n, c in l[:2] if c in s.roms]
        if not miss:
            size = sum(zipsize(*s.roms[c]) for _, c in l)
            ok.append({'id': g + '-recomp', 'title': title, 'files': sorted({s.roms[c][0] for _, c in l}), 'room': size + 12 * 10**6, 'script': g, 'result': f'nbajam/recomp/{g}.so'})
        elif g == 'nbamht' and not prog: continue      # (its other files are Hangtime's)
        elif own:
            p = os.path.basename(s.roms[own[0]][0])
            if len(prog) < 2: notes.append(f"{title}: {p} has another version of the game's program: {version} is needed, as in a current MAME's {name}.")
            else: notes.append(f"{title}: files are missing ({', '.join(miss[:4])}{' ...' if miss[4:] else ''}) beside {p}: {name} of a current MAME has them all.")
    for b in s.sets: notes.append(f'{b}: none of the files the games need is in it (another version, or changed files). A current MAME\'s set is needed.')
    return ok, notes + sorted({x + '.' for x in s.notes})
def zipsize(p, names):
    if not names: return os.path.getsize(p)
    if len(names) > 1: return 1 << 20
    with zipfile.ZipFile(p) as z: return z.getinfo(names[0]).file_size
def collect(source, to, ids):
    s = scan([source])
    for g in GAMES:
        if g + '-recomp' not in ids: continue
        if s.missing(g): sys.exit(f'{GAMES[g][0]}: files are missing: ' + ', '.join(s.missing(g)))
        os.makedirs(os.path.join(to, g))
        with zipfile.ZipFile(os.path.join(to, g, g + '.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
            for n, c in need(g, s):
                with opened(*s.roms[c]) as f: b = f.read()
                if zlib.crc32(b) != c: sys.exit(f'{GAMES[g][0]}: {n} is damaged in {os.path.basename(s.roms[c][0])}')
                z.writestr(n, b)
if __name__ == '__main__': collect(sys.argv[1], sys.argv[2], sys.argv[3].split(','))
