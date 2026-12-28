"""Killer Instinct 1 and 2 (UltraCombo): the MAME zip and its disk file."""
import os, zipfile
def game(i, title, script, boot, crc, other, crcs, disk, room):
    return {'id': i, 'title': title, 'script': script, 'result': f'ultracombo/run/{i}-code.so', 'roms': dict(zip([boot] + other, [crc] + crcs)), 'disk': disk, 'room': room}
GAMES = [game('ki1', 'Killer Instinct', 'ultracombo', 'ki-l15d.u98', 0x7b65ca3d, [f'u{n}-l1' for n in (10, 11, 12, 13, 33, 34, 35, 36)],
              [0xb6cc155f, 0x0b5e05df, 0xd05ce6ad, 0x7d0954ea, 0x8bbe4f0c, 0xb2e73603, 0x0aaef4fc, 0x0577bb60], 'kinst.chd', 250 * 10**6),
         game('ki2', 'Killer Instinct 2', 'ultracombo2', 'ki2-l14.u98', 0x27d0285e, [f'ki2_l1.u{n}' for n in (10, 11, 12, 13, 33, 34, 35, 36)],
              [0xfdf6ed51, 0xf9e70024, 0x2994c199, 0x3fe6327b, 0x6f4dcdcf, 0x5db48206, 0x7245ce69, 0x8920acbb], 'kinst2.chd', 550 * 10**6)]
def find(folders):
    zips, disks = [], {}
    for f in folders:
        for d, dirs, names in os.walk(f):
            if os.path.relpath(d, f).count(os.sep) >= 3: dirs[:] = []
            for n in names:
                if n.lower().endswith('.zip'): zips.append(os.path.join(d, n))
                elif n.lower().endswith('.chd'): disks.setdefault(n.lower(), os.path.join(d, n))
    ok, notes, have = [], [], {}
    for z in zips:
        try:
            with zipfile.ZipFile(z) as a: l = {i.filename: i.CRC for i in a.infolist()}
        except (OSError, zipfile.BadZipFile): continue
        for g in GAMES:
            boot = next(iter(g['roms']))
            if l.get(boot) == g['roms'][boot]: have.setdefault(g['id'], (z, l))
    for g in GAMES:
        if g['id'] not in have: continue
        z, l = have[g['id']]; miss = [n for n, c in g['roms'].items() if l.get(n) != c]
        if miss: notes.append(f"{g['title']}: {os.path.basename(z)} is not the complete set of a current MAME (missing {miss[0]}).")
        elif g['disk'] not in disks: notes.append(f"{g['title']}: its disk file {g['disk']} is missing (put it in the same folder as the zip, or below it).")
        else: ok.append({k: g[k] for k in ('id', 'title', 'script', 'result', 'room')} | {'files': [z, disks[g['disk']]]})
    return ok, notes
