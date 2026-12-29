#!/usr/bin/env python3
"""Kiwilaser installer.   install.py                                    shows a menu and asks everything
                       install.py --original CARD --new CARD          installs
                       install.py --original CARD --add-games CARD    copies games to a finished kiwilaser card
                       install.py --update-ra CARD                    builds what is newer than on the card (--cores ...: only these emulators)
                       install.py --ra-back CARD                      back to the versions before the last update
                       install.py --store CARD                        the store: newer versions of what is on the card, ports, recomps (kiwilaser or Pandory card)
                       install.py --add-cps2 CARD --roms FOLDER       only the recomps: builds them from your arcade games and adds them
                       install.py --earlier CARD --ports ID           puts the version before the last update back
                       install.py --screen CARD                       normal monitor or CRT TV: changes a finished card
                       install.py --repair CARD                       puts the kiwilaser files back into roms/"""
import argparse, os, pathlib, shutil, sys, time
sys.dont_write_bytecode = True
import builtins, subprocess
import journal, cards, cores, erase, firmware, games, packs, raupdate, updates
def print(*a, **k): builtins.print(*a, **k); journal.write(' '.join(map(str, a)))      # (in the terminal; the window has its own way to the log)
packs_ = packs      # (install() has a number called packs)
H = os.environ.get('KIWILASER_HOME') or os.path.dirname(os.path.abspath(__file__)); BIOS = 'kiwilaser_bios'; SCREEN = 'kiwilaser/screen.txt'; CACHE = packs.CACHE; HIDE = cards.RO | cards.HIDDEN | cards.SYSTEM
def base_files(base):
    out = []
    for d, _, fs in os.walk(base):
        for f in fs: out.append(os.path.relpath(os.path.join(d, f), base).replace(os.sep, '/'))
    return sorted(out)
def plan(base, ra=None, crt=None):
    """-> [(place on the card, file here)]. crt: the folder with the CRT versions, which take the place of the normal ones"""
    d = {f: os.path.join(base, f) for f in base_files(base)}
    if crt:
        if not os.path.isfile(os.path.join(crt, SCREEN)): raise cards.CardError(f'The installer is not complete: {crt} is missing.')
        d.update((f, os.path.join(crt, f)) for f in base_files(crt))
    return sorted((f, q) for f, q in d.items() if cores.wanted(f, ra))
def updates_file(): return os.environ.get('KIWILASER_PARTS') or os.path.join(H, 'parts.json')
def crt_card(card):
    """was this card made for a CRT?"""
    q = os.path.join(card, SCREEN); return os.path.isfile(q) and open(q).read().strip() == 'crt'
def folders(base): return sorted(os.path.relpath(os.path.join(d, s), base) for d, ss, _ in os.walk(base) for s in ss)
def needed(files, packs, copy): return sum((os.path.getsize(q) + 65535) // 32768 * 32768 for _, q in files) + 3 * packs + 16 * 10**6 + games.room(copy)
def install(original, new, base, url, cache, say=print, all_cards=None, copy=(), ra=None, crt=None, patched=False, have=None):
    """have: {id: package} of updates.offers: newer parts take the place of the ones in base (ports are only added later, from the store)"""
    if not os.path.isdir(base): raise cards.CardError(f'The installer is not complete: {base} is missing.')
    say('Looking at the original card (it is only read) ...'); ix = firmware.get_index(url); found = firmware.identify(original, ix, patched)
    say('Known firmware: ' + ', '.join(sorted(found)))
    files = plan(base, ra, crt); have = updates.built_in(updates_file(), files, crt) if have is None else have; use = [e for i, e in sorted(have.items()) if e['kind'] == 'part']; there = dict(files); drop = []; lost = []
    for e in use:
        if 'files' in e: continue
        try: l = updates.get(e, cache, say)
        except (packs_.BuildError, updates.UpdateError, OSError, __import__('zipfile').BadZipFile) as x:
            say(f"NOT included: {e['title']}: {x}"); lost.append(e['id']); continue
        there.update((f, q) for f, q in l if cores.wanted(f, ra)); drop.append(e); say(f"{e['title']}: version {updates.day(e['version'])}.")
    if crt: say('For a CRT TV (alpha versions, not tested on a real CRT): ' + ', '.join(f"{have[i]['title']} {updates.day(have[i]['version'])}" for i in updates.SCREEN_PARTS if i in have) + '.')
    files = sorted(there.items()); packs = sum(e['patched_size'] for e in found.values())
    need = needed(files, packs, copy)
    cards.check_target(new, original, need, all_cards)
    got = {}; dl = progress(packs, say)
    for n, e in sorted(found.items()): say(f'Making the kiwilaser {n} from yours ...'); got[n] = firmware.fetch(e, url, cache, dl)
    t = time.time(); step = progress(sum(os.path.getsize(q) for _, q in files) + 2 * packs + games.size(copy), say)
    say('Versions of MAME 2010 and RetroArch: ' + ('CRT.' if crt else 'normal (VGA or HDMI).')); say('Writing the new card ...')
    for d in folders(base): os.makedirs(os.path.join(new, d), exist_ok=True)
    os.makedirs(os.path.join(new, BIOS), exist_ok=True)
    # the packs in roms/ go last: a card that was not finished never starts half a firmware
    for f, q in files: cards.write(q, os.path.join(new, f), step=step)
    if copy: copy_games(original, new, copy, step, say)
    for n, q in got.items(): cards.write(q, os.path.join(new, BIOS, n), found[n]['patched_md5'], step)
    with open(os.path.join(new, BIOS, 'md5.txt'), 'w', newline='\n') as f: f.writelines(f"{e['patched_md5']} {e['patched_size']} {n}\n" for n, e in sorted(found.items()))
    old = updates.built_in(updates_file(), plan(base, ra, crt), crt) if lost else {}; line = next((e['lock'] for e in drop if e.get('lock')), None); line and updates.lock(new, line)
    updates.save(new, {e['id']: {'version': e['version'], 'main': e['main_sha']} for e in (old.get(e['id']) if e['id'] in lost else e for e in use) if e}); [updates.drop(e, cache) for e in drop]
    put_back(new, step=step); say(f'Done in {time.time() - t:.0f} s: every file was read back from the card.')
    say('Take the ORIGINAL SD card out of the box when you use kiwilaser from USB: the box reads the SD slot first.')
def progress(total, say):
    done = [0, 0]; bar = getattr(say, 'bar', None)      # the window has a real progress bar
    def step(k):
        done[0] += k; p = min(100, done[0] * 100 // max(total, 1))
        if bar: bar(p); return
        if p >= done[1] + 5: done[1] = p - p % 5; say(f'  {done[1]}%')
    return step
def copy_games(original, card, files, step, say):
    n, same, out = games.copy(original, card, files, step); say(f'Games: {n} files copied' + (f', {same} were there already' if same else '') + (f', {len(out)} LEFT OUT:' if out else '.'))
    games.psx_bios(original, card, files, say)
    for f, why in out[:20]: say(f'  {f}: {why}')
    if len(out) > 20: say(f'  ... and {len(out) - 20} more')
    return out
def add_games(original, card, files, say=print, all_cards=None):
    if not os.path.isfile(os.path.join(card, BIOS, 'md5.txt')): raise cards.CardError('This is not a kiwilaser card made by the installer (no kiwilaser_bios/md5.txt).')
    new = [(f, s) for f, s in files if not os.path.exists(os.path.join(card, f))]; cards.check_target(card, original, games.room(new), all_cards, empty=False)
    t = time.time(); copy_games(original, card, files, progress(games.size(files), say), say)
    cards.flush(card); say(f'Done in {time.time() - t:.0f} s: every copied file was read back from the card.')
def add_cps2(kit, roms, ids, card, out, say=print, all_cards=None, original=None, run=None):
    """builds the games and copies them; returns the ids that are on the card. One that fails does not stop the others."""
    if not os.path.isfile(os.path.join(card, BIOS, 'md5.txt')): raise cards.CardError('This is not a kiwilaser card made by the installer (no kiwilaser_bios/md5.txt).')
    cards.check_target(card, original, 0, all_cards, empty=False)
    done = packs.build(kit, roms, ids, out, say=say, **({'run': run} if run else {})); bad = [n for i, n in packs.titles(ids) if i not in done]
    if done:
        l = packs.files(out); cards.check_target(card, original, games.room(l), all_cards, empty=False); say('Copying the recomps to the card ...'); packs.put(out, card, progress(games.size(l), say), done)
        cards.flush(card)
    say(f'{len(done)} recomps are on the card' + (' (in the Ports list).' if done else '.'))
    if bad:
        t = list(getattr(say, 'tail', ())); say('NOT built: ' + ', '.join(bad) + '.' + (' The last lines of the build:\n  ' + '\n  '.join(t[-12:]) if t else ' The reason is above.') + (f'\nMore is in {os.path.join(out, "logs")}.' if os.path.isdir(os.path.join(out, 'logs')) else ''))
    return done
def add_ra(kit, ids, card, work, say=print, all_cards=None, original=None, run=None, ra=True):
    """builds the newest RetroArch (ra) and these cores and puts them on the card; what cannot be built stays as it is. The versions before stay on the card (raupdate.go_back)."""
    if not os.path.isfile(os.path.join(card, BIOS, 'md5.txt')): raise cards.CardError('This is not a kiwilaser card made by the installer (no kiwilaser_bios/md5.txt).')
    want = ['retroarch'] * ra + list(ids)
    if not want: say('RetroArch is up to date.'); return set()
    cards.check_target(card, original, 0, all_cards, empty=False); say('Building ' + ' and '.join(['the newest RetroArch'] * ra + [f"{len(ids)} emulator{'s' * (len(ids) != 1)}"] * bool(ids)) + ' ...')
    l = [(r, p, os.path.getsize(p)) for r, p in cores.build(kit, ids, work, ra=ra, **({'run': run} if run else {}), **({'crt': True} if crt_card(card) else {}))]
    if l:
        cards.check_target(card, original, games.room([(r, n) for r, _, n in l]), all_cards, empty=False); say('Copying them to the card ...')
        raupdate.put([(r, p) for r, p, _ in l], raupdate.read(os.path.join(work, 'out', 'versions.lock')), card, progress(sum(n for _, _, n in l), say))
    done = {os.path.basename(r).removesuffix('_libretro.so') for r, _, _ in l}; bad = [x for x in want if x not in done]
    say(f"{len(l)} newly built program{'s are' if len(l) != 1 else ' is'} on the card."); bad and say('NOT built, the versions on the card stay: ' + ', '.join(bad)); return done
def update_ra(kit, card, work, say=print, ids=None, **k):
    """looks up what is newer than on the card and builds only that; ids: only these cores"""
    say('Looking for newer versions ...'); now, new, l = raupdate.newer(card, ids); up = raupdate.is_newer(now, new)
    say(f"RetroArch on the card: {now}, newest: {new}. {len(l)} emulator{'s have' if len(l) != 1 else ' has'} a newer version."); return add_ra(kit, l, card, work, say, ra=up, **k)
def change_screen(card, to_crt, base, crt_files, cache, say=print, all_cards=None, home=None):
    """makes a finished card one for a CRT TV (alpha), or one for a normal monitor again: MAME 2010 and RetroArch of that kind, and what the card remembers"""
    if updates.card_kind(card) != 'kiwilaser': raise cards.CardError('This is not a kiwilaser card made by the installer (no kiwilaser_bios/md5.txt).')
    if crt_card(card) == to_crt: say('This card is already one for a ' + ('CRT TV.' if to_crt else 'normal monitor.')); return
    kinds = [crt_files if c else None for c in (to_crt, not to_crt)]; plans = [plan(base, None, c) for c in kinds]
    new, old = (updates.offers(updates_file(), l, c, h, say) for l, c, h in zip(plans, kinds, (home, None))); use = []
    for i in updates.SCREEN_PARTS:
        there, was = ({f for f, _ in l if updates.belongs(i, f)} for l in plans)
        use.append(new[i] | {'drop': sorted(was - there), 'settings': {f: new[i]['settings'].get(f, []) + old[i]['settings'].get(f, []) for f in {*new[i]['settings'], *old[i]['settings']}}})
        say(f"{new[i]['title']}{' for CRT TVs (alpha, not tested on a real CRT)' if to_crt else ' for a normal monitor'}: version {updates.day(new[i]['version'])}")
    done = updates.install(use, card, cache, say, all_cards)
    if len(done) != len(use): raise cards.CardError('The change is not finished. Do it again before you use the card in the box.')
    q = os.path.join(card, SCREEN)
    if to_crt:
        with open(q, 'w', newline='\n') as f: f.write('crt\n')
    elif os.path.isfile(q): os.remove(q)
    for i in updates.SCREEN_PARTS: shutil.rmtree(updates.prev(card, i), ignore_errors=True)      # "the version before" is of the other kind now: the way back is this change
    cards.flush(card)
def put_back(card, say=None, step=None):
    b = os.path.join(card, BIOS); m = os.path.join(b, 'md5.txt')
    if not os.path.isfile(m): raise cards.CardError('This is not a kiwilaser card made by the installer (no kiwilaser_bios/md5.txt).')
    r = os.path.join(card, 'roms'); os.makedirs(r, exist_ok=True); L = [l.split() for l in open(m) if l.strip()]
    if any(len(x) != 3 or x[2] not in firmware.NAMES for x in L): raise cards.CardError('kiwilaser_bios/md5.txt is damaged.')
    for h, _, n in L:
        q = os.path.join(r, n); t = q + '.kwnew'
        if os.path.exists(q) and firmware.md5(q) == h: cards.fat_attr(q, HIDE); say and say(f'{n}: fine'); continue
        cards.write(os.path.join(b, n), t, h, step); os.path.exists(q) and cards.fat_attr(q, 0); cards.replace(t, q); cards.fat_attr(q, HIDE); say and say(f'{n}: put back')
    with open(os.path.join(b, 'checked'), 'w', newline='\n') as f: f.writelines(f'{n} new\n' for _, _, n in L)
    cards.flush(card)
HINT = 'To report this: start the installer again and choose "Report a problem", or use --report.'
def answer(q):
    """input() that forgets keys pressed before the question was on the screen"""
    try: import termios; termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except Exception: pass        # not a terminal, or Windows
    x = input(q); journal.write(f'{q.strip()} -> {x}', 'QUESTION: '); return x
def shown(cmd, env=None):
    """a build in the terminal: its lines are seen at once and go into the log"""
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); left = b''
    try:
        while b := os.read(p.stdout.fileno(), 1 << 16):
            sys.stdout.flush(); sys.stdout.buffer.write(b); sys.stdout.buffer.flush(); *l, left = (left + b).split(b'\n'); l and journal.write(b'\n'.join(l).decode('utf-8', 'replace'), '  | ')
        left and journal.write(left.decode('utf-8', 'replace'), '  | '); return p.wait()
    except BaseException: p.terminate(); p.wait(); raise
def main():
    try: os.getcwd()
    except OSError: os.chdir('/')      # the terminal stands in a folder that is gone, e.g. of a card that was taken out
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(line_buffering=True)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--report', action='store_true', help='makes the file for a problem report'); p.add_argument('--cores', help='RetroArch emulators on the new card: all, usual, none, or a list like snes9x,fceumm (asked when left out)')
    p.add_argument('--ra', choices=('ready', 'update', 'build'), help='RetroArch: the ready-made programs, update only RetroArch itself, or also the emulators (asked when left out)'); p.add_argument('--ra-kit', default=os.path.join(H, 'ra-kit'))
    p.add_argument('--crt', choices=('yes', 'no'), help='do you have a CRT machine (CRT TV or 15 kHz arcade monitor)? Chooses the versions of MAME 2010 and RetroArch (asked when left out)'); p.add_argument('--crt-files', default=os.path.join(H, 'crt'))
    p.add_argument('--patched', choices=('yes', 'no'), help='has the original card been patched by Pandory? Then the untouched files are taken from its pandory_backups folder (asked when left out)'); p.add_argument('--original'); p.add_argument('--new'); p.add_argument('--repair'); p.add_argument('--update-ra', metavar='CARD'); p.add_argument('--ra-back', metavar='CARD'); p.add_argument('--add-games', metavar='CARD'); p.add_argument('--games', help="all, none, or a list of: arcade,nes,snes,megadrive,consoles,playstation (asked when left out). The preview videos of the games come along; add novideos to leave them out"); p.add_argument('--add-cps2', metavar='CARD'); p.add_argument('--roms', metavar='FOLDER', action='append', help='arcade games to build the recomps from (may be given more than once)'); p.add_argument('--store', '--update', metavar='CARD'); p.add_argument('--screen', metavar='CARD', help='changes a finished kiwilaser card between normal monitor and CRT TV (with --crt yes|no, else it asks)'); p.add_argument('--earlier', metavar='CARD'); p.add_argument('--ports', help='all, none, or a list like openjazz,sdlpop (asked when left out)'); p.add_argument('--cps2', help='recomps from the store: all, none, updates, or game ids (asked when left out)'); p.add_argument('--kit', default=os.path.join(H, 'packs'), help='the folder of the packs that came with the installer'); p.add_argument('--base', default=os.path.join(H, 'base')); p.add_argument('--url', default=os.environ.get('KIWILASER_URL') or (pathlib.Path(H, 'changes').as_uri() if os.path.isdir(os.path.join(H, 'changes')) else '')); p.add_argument('--cache', default=CACHE); p.add_argument('--yes', action='store_true', help=argparse.SUPPRESS); a = p.parse_args(); journal.start(a.cache, 'terminal', packs.VERSION, os.environ.get('KIWILASER_HOME_VERSION') or packs.VERSION); journal.hooks(); journal.write(' '.join(sys.argv[1:]) or 'none', 'OPTIONS: '); run = None if cards.WIN else shown
    def ask(title, new=False, other=None):
        while True:
            l = [c for c in cards.listing() if c['removable'] and (not new or (c['fs'] == 'vfat' and c['fsver'] == 'FAT32' and c['mount'] != other and not cards.content(c['mount'])))]     # only cards that can really be used
            e = [d for d in erase.disks() if erase.usable(d, other) and not any(c['disk'] == d['path'] for c in l)] if new else []
            if not l and not e: raise cards.CardError('No card or USB stick is plugged in' + (' for the new card' if new else '') + ' (or it is not opened yet: click it in the file manager once).')
            if new and len(l) == 1 and not e:       # nothing to choose; the last question before writing names the card again
                c = l[0]; print(f"\nThe new card: {c['label'] or c['model'] or 'no name'}, {c['size'] / 10**9:.1f} GB, {c['mount']}"); return c['mount']
            print(f'\n{title}')
            for i, c in enumerate(l, 1): print(f"  {i}. {c['label'] or 'no name'}, {c['size'] / 10**9:.1f} GB, {c['fsver'] or c['fs']}, {c['model']}, {c['mount']}")
            for i, d in enumerate(e, len(l) + 1): print(f"  {i}. ERASE and use: {d['model'] or 'no name'}, {d['size'] / 10**9:.1f} GB, now: {d['text']}{', opened as ' + ', '.join(d['mounts']) if d['mounts'] else ''}")
            x = answer('Number (Enter = stop): ').strip()
            if not x: raise KeyboardInterrupt
            if x.isdigit() and 1 <= int(x) <= len(l): return l[int(x) - 1]['mount']
            if x.isdigit() and len(l) < int(x) <= len(l) + len(e):
                d = e[int(x) - len(l) - 1]; print(f"\nEVERYTHING on this card will be erased: {d['model'] or 'no name'}, {d['size'] / 10**9:.1f} GB, {d['text']}.")
                if answer(f"To erase it, type its name, {d['name']}: ").strip() == d['name']: print('Formatting ...'); return erase.fat32(d, other)
                print('Not erased.')
    def yes(q):
        while True:
            x = answer(q + ' (yes/no) ').strip().lower()
            if x in ('y', 'yes', 'n', 'no'): return x[0] == 'y'
            print('  Please type yes or no.')
    def ask_crt():
        """-> the folder with the CRT versions, or None"""
        if a.crt is None:
            print('\nDo you have a CRT machine? That is an old tube TV or a 15 kHz arcade monitor. It decides which MAME 2010 and RetroArch are installed.\n  yes = CRT TV or 15 kHz arcade monitor: ALPHA versions, not tested on a real CRT\n  no  = computer monitor (VGA) or HDMI screen')
            a.crt = 'yes' if yes('CRT machine?') else 'no'
        if a.crt == 'no': return None
        print('  CRT versions: every game gets its own TV resolution. Set the box to 384x224 with the button on its back before you connect the TV.\n  Do not use this card on a computer monitor. TEST VERSION: nobody has seen it on a real CRT yet.'); return a.crt_files
    def ask_games(o):
        if a.games == 'none': return []
        found = games.scan(o, print)
        if a.games is not None: return games.pick(found, a.games)
        if not any(g in found for g, _ in games.GROUPS): print('\nThere are no games on the original card.'); return []
        print('\nWhich games should be copied to the new card? The original stays as it is.'); games.left_behind(o) and print('  ' + games.left_behind(o))
        w = [g for g, title in games.GROUPS if g in found and yes(f"  {title}: {games.text(found[g])}{', and ' + games.text(p) + ' of preview videos' if (p := games.previews(found, [g])) else ''}. Copy?")]
        l = games.pick(found, ','.join(w) or 'none'); print(f'  Chosen: {games.text(l)}'); return l
    def ask_cps2(card):
        """-> (folder with the ROMs, ids)"""
        if a.cps2 == 'none': return None, []
        x = 'yes'
        if a.cps2 is None and not a.add_cps2:
            print('\nCPS-1/CPS-2 and Killer Instinct recomps: arcade games like Final Fight as faster programs of their own, built on this PC from your own games (Killer Instinct also needs its .chd disk file; 2 minutes a game on a fast PC, 10 or more on a slow one).')
            while (x := answer('  Make them? (yes = choose from the list, all, no) ').strip().lower()) not in ('y', 'yes', 'a', 'all', 'n', 'no'): print('  Please type yes, all or no.')
            if x[0] == 'n': return None, []
        want = a.cps2 or ('all' if x[0] == 'a' else None); l = list(a.roms or ([os.path.join(a.original, 'roms')] if a.original and os.path.isdir(os.path.join(a.original, 'roms')) else []))
        for f in l:
            if not os.path.isdir(f): raise cards.CardError(f'That is not a folder: {f}')
        while True:
            h, key, zips = [], [], {}
            print('  Looking for games that can be built (some minutes on a slow disk) ...'); h, said, zips = packs.find(a.kit, l, lambda x: print('  ' + x)); st = packs.status(card)
            give = lambda ids: (packs.gather(zips, ids, os.path.join(a.cache, 'cps2-roms')), ids) if ids else (None, [])
            for n, (i, t) in enumerate(h, 1): print(f'  {n:3}. {t}' + {'update': '   (a newer version is out)', 'on the card': '   (on the card)'}.get(st.get(i), ''))
            if l and not h: said = said + packs.seen(l, said)
            for x in said: print('  ' + x)
            if want == 'updates': w = [i for i, v in st.items() if v == 'update']; print(f'  {len(w)} to update.'); return give(w)
            if want == 'all' and h: print(f'  All {len(h)} will be built.'); return give([i for i, _ in h])
            if want and want != 'all':
                w = [x.strip() for x in want.split(',')]; bad = [x for x in w if x not in dict(h)]
                if bad: raise cards.CardError('Not complete, or not supported: ' + ', '.join(bad))
                return give(w)
            if a.cps2 == 'all': print('  None of the supported games is complete.'); return None, []
            q = '  Which ones? (numbers like 1 3-5, all, Enter for none, or a folder with more arcade games) ' if h else '  No game that can be built was found. A folder with arcade games (Enter = no recomps): '
            while True:
                x = answer(q).strip().strip('\'"'); f = os.path.expanduser(x)
                if x and os.path.isdir(f): l.append(f); break
                if not x: return None, []
                try: return give(packs.choose(x, h))
                except ValueError as e: print(f'  "{e}" is not one of the numbers, and not a folder.' if h else f'  That is not a folder: {x}')
    def ask_ra():
        """-> (cores, None: no update, else the cores to update together with RetroArch)"""
        k = cores.known(); have = cores.ready(a.base); mb = lambda l: f'{sum(have[i] for i in l) // 10**6} MB'; al, us = cores.pick('all', a.base), cores.pick('usual', a.base)
        if a.cores is not None: ids = cores.pick(a.cores, a.base)
        else:
            print(f"\nRetroArch plays most of the games. Which emulators (cores) should it have?\n  1. All {len(al)}, {mb(al)}\n  2. The usual {len(us)}, {mb(us)}: arcade, NES, SNES, Game Boy, Mega Drive, PC Engine, PlayStation, Atari 2600\n  3. Choose from the list")
            while (x := answer('Number (Enter = 1): ').strip() or '1') not in ('1', '2', '3'): pass
            ids = al if x == '1' else us
            if x == '3':
                l = [(i, t) for _, i, t, _ in k if i in have]; g = None; n = {i: q for q, (i, _) in enumerate(l, 1)}
                for grp, i, t, u in k:
                    if i not in have: continue
                    if grp != g: g = grp; print(f'  {grp}')
                    print(f"  {'*' if u else ' '}{n[i]:4}. {t} ({i})")
                while True:
                    try: ids = cores.choose(answer('  Which ones? (numbers like 1 3-5, all, or Enter for the ones with *; + in front = those and yours) '), l, us); break
                    except ValueError as e: print(f'  "{e}" is not one of the numbers.')
        if not ids: return ids, None
        if a.ra: return ids, {'ready': None, 'update': [], 'build': ids}[a.ra]
        if not os.path.isdir(a.ra_kit) or a.cores is not None: return ids, None
        if not yes('  Update RetroArch itself during the install, if a newer version is out? It is built on this PC: some minutes, and it needs the internet.'): return ids, None
        return ids, ids if yes(f'  Also update these {len(ids)} emulators? Only the newer ones are built, but that can take hours.') else []
    def pick_ports(l):
        """l: [package]"""
        if a.ports is not None:
            w = [] if a.ports == 'none' else [e['id'] for e in l] if a.ports == 'all' else [x.strip() for x in a.ports.split(',')]; bad = set(w) - {e['id'] for e in l}
            if bad: raise cards.CardError('Not in the list of ports: ' + ', '.join(sorted(bad)))
            return w
        if not l: return []
        print('\nPorts: games and programs that run without RetroArch. Most need files of your own.')
        for n, e in enumerate(l, 1): print(f"  {n:3}. {e['title']}" + (f"   (needs {e['needs']})" if e['needs'] else ''))
        while True:
            try: return packs.choose(answer('  Which ones? (numbers like 1 3-5, all, Enter for none) '), [(e['id'], '') for e in l])
            except ValueError as e: print(f'  "{e}" is not one of the numbers.')
    def store(card):
        kind = updates.card_kind(card)
        if not kind: raise cards.CardError('This is neither a kiwilaser card nor a card with Pandory on it (no kiwilaser_bios/md5.txt, no pandory and roms_pandory folders).')
        if kind == 'pandory':
            print("This card runs Pandory. Only its folders pandory and roms_pandory are changed, never the box's own files in roms.\nThe versions before are kept in pandory/kiwilaser-installer.")
            if not a.yes and not yes('  Go on?'): return
        crt = a.crt_files if crt_card(card) else None; print('Reading the store ...'); have = updates.offers(updates_file(), plan(a.base, None, crt), crt, a.kit, print, kind); st = updates.look(card, have)
        new = [i for i, (s, _) in st.items() if s == 'update']; n = packs.outdated(card) if kind == 'kiwilaser' else 0
        for i in new: print(f"  {have[i]['title']}: {updates.day(st[i][1])} on the card, {updates.day(have[i]['version'])} is out")
        if not new: print('  Everything on the card is up to date.')
        for i, (s, _) in st.items():
            if s == 'other': print(f"  {have[i]['title']}: a version this installer does not know; it stays as it is")
        if n: print(f'  {n} recomps on the card have a newer version too (they are built again from your games)')
        if new and not a.yes and not yes('  Update them?'): new = []
        add = pick_ports([e for i, e in sorted(have.items(), key=lambda x: x[1]['title'].lower()) if st[i][0] in ('absent', 'switch') and e['kind'] == 'port'])
        w = [have[i] for i in new + add]
        if w: print(f'{len(updates.install(w, card, a.cache))} of {len(w)} are on the card.')
        if kind == 'kiwilaser' and not (a.yes and a.cps2 is None): f, ids = ask_cps2(card); ids and add_cps2(a.kit, f, ids, card, out, run=run)
    out = os.path.join(a.cache, 'cps2')
    def menu():
        print("Kiwilaser Installer\n\n  1. Make a new kiwilaser card   (from your original card and an empty card or USB stick)\n  2. Store                       (add ports and recomps, get newer versions)\n  3. Add games                   (copies more games from the original card)\n  4. Build the newest RetroArch  (compiled on this PC)\n  5. Repair a kiwilaser card     (when the box starts its old menu again)\n  6. Normal monitor or CRT TV    (changes a finished card; the CRT versions are ALPHA, not tested on a real CRT)\n  7. Report a problem")
        while True:
            x = answer('Number (Enter = stop): ').strip()
            if not x: raise KeyboardInterrupt
            if x in ('1', '2', '3', '4', '5', '6', '7'): break
            print('  Please type a number from 1 to 7.')
        if x == '7': a.report = True
        elif x != '1': setattr(a, {'2': 'store', '3': 'add_games', '4': 'update_ra', '5': 'repair', '6': 'screen'}[x], ask('Which one is your kiwilaser card?' if x != '2' else 'Which one is your card? (kiwilaser or Pandory)'))
    try:
        if len(sys.argv) == 1: menu()
        if a.report: print(f'This file says what the installer did and what it told you. Your user name is not in it; names of folders, games and cards are:\n  {journal.report()}\nNothing was sent. Please attach it to a report on this public page, and say what went wrong:\n  {journal.ISSUES}'); return 0
        if a.store: store(a.store); return 0
        if a.earlier:
            for i in (a.ports or '').split(','): updates.go_back(i, a.earlier)
            return 0
        if a.screen:
            print('This card is now for a ' + ('CRT TV.' if crt_card(a.screen) else 'normal monitor.')); c = ask_crt(); change_screen(a.screen, bool(c), a.base, a.crt_files, a.cache, home=a.kit); print('Done.'); return 0
        if a.repair: put_back(a.repair, print); print('The card is repaired.'); return 0
        if a.ra_back: raupdate.go_back(a.ra_back); return 0
        if a.update_ra: update_ra(a.ra_kit, a.update_ra, os.path.join(a.cache, 'retroarch'), ids=None if a.cores in (None, 'all') else a.cores.split(','), run=run); return 0
        if a.add_cps2:
            f, ids = ask_cps2(a.add_cps2); ids and add_cps2(a.kit, f, ids, a.add_cps2, out, run=run); return 0
        if a.add_games:
            o = a.original or ask('Which one is the ORIGINAL card of your box? (it is only read)'); add_games(o, a.add_games, ask_games(o)); return 0
        if a.patched is None:
            print('\nHas the original card of your box already been patched by Pandory?\n  yes = Pandory was installed on it: the untouched files are taken from its pandory_backups folder\n  no  = it is as it came with the box')
            a.patched = 'yes' if yes('Patched by Pandory?') else 'no'
        patched = a.patched == 'yes'
        o = a.original or ask('Which one is the ORIGINAL card of your box? (it is only read)'); n = a.new or ask('Which one is the NEW, empty card for kiwilaser?', True, o)
        c = cards.card_of(n); cards.check_target(n, o, 0)                  # refuse a wrong card before all the questions, not after
        if not a.url: raise firmware.FirmwareError(f'The installer is not complete: {os.path.join(H, "changes")} is missing.')
        print('Looking at the original card (it is only read) ...'); print('Known firmware: ' + ', '.join(sorted(firmware.identify(o, firmware.get_index(a.url), patched))))
        crt = ask_crt(); copy = ask_games(o); ra, newest = ask_ra(); have = updates.offers(updates_file(), plan(a.base, ra, crt), crt, a.kit, print)
        while not a.yes:
            x = answer(f"\nWrite kiwilaser to {c['label'] or c['model'] or 'no name'}, {c['size'] / 10**9:.1f} GB, {c['mount']}? (yes/no) ").strip().lower()
            if x in ('y', 'yes'): break
            if x in ('n', 'no'): raise KeyboardInterrupt
            print('  Please type yes or no.')
        install(o, n, a.base, a.url, a.cache, copy=copy, ra=ra, crt=crt, patched=patched, have=have)
        if newest is not None: update_ra(a.ra_kit, n, os.path.join(a.cache, 'retroarch'), ids=newest, original=o, run=run)
        print('Ports and recomps: "Store" in the menu adds them, now or later.'); return 0
    except (cards.CardError, firmware.FirmwareError, packs.BuildError, cores.BuildError) as e: print(f'\nSTOPPED: {e}'); print(HINT); return 1
    except OSError as e: print(f'\nSTOPPED: the card could not be read or written: {e}'); print(HINT); return 1
    except (KeyboardInterrupt, EOFError): print('\nStopped. The original card was not changed.'); return 130
    except Exception as e: journal.error(*sys.exc_info()); print(f'\nAn error in the installer: {type(e).__name__}: {e}'); print(HINT); return 1
if __name__ == '__main__': sys.exit(main())
