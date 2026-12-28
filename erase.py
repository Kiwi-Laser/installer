"""Makes a card or stick FAT32: through udisks on Linux (no password needed for removable cards), as administrator on Windows (wincards.py, fat32.py). ERASES it. Hard disks are never offered."""
import json, os, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import cards
U = 'org.freedesktop.UDisks2'
def disks(j=None):
    """sticks and cards only: removable media, no part of this computer in use on them"""
    if cards.WIN and not j: return cards.wincards.disks()
    j = j or json.loads(subprocess.run(['lsblk', '-J', '-b', '-o', 'NAME,PATH,SIZE,FSTYPE,FSVER,LABEL,MOUNTPOINTS,RM,RO,TYPE,MODEL,SERIAL,TRAN'], capture_output=True, text=True, check=True).stdout)
    out = []
    for d in j['blockdevices']:
        parts = [d]; [parts.extend(p.get('children') or []) for p in parts]; m = [x for p in parts for x in p.get('mountpoints') or [] if x]
        if d['type'] != 'disk' or not d.get('rm') or d.get('ro') or not int(d['size']): continue
        if any(not x.startswith(('/run/media/', '/media/', '/mnt/')) for x in m) or any(p['type'] != 'part' for p in parts[1:]): continue
        out.append({'name': d['name'], 'path': d['path'], 'size': int(d['size']), 'model': (d.get('model') or '').strip(), 'serial': d.get('serial') or '', 'mounts': m, 'parts': [p['path'] for p in parts if p.get('fstype')],
                    'text': ', '.join(' '.join(x for x in (p.get('label'), p.get('fsver') if p.get('fstype') == 'vfat' else p.get('fstype')) if x) for p in parts if p.get('fstype')) or 'nothing readable'})
    return out
def usable(d, original):
    """not the card we read from, not too small, not suspiciously big"""
    return d['size'] >= 10**9 and d['size'] <= 2 * 10**12 and not (original and any(cards.inside(original, m) for m in d['mounts']))
def fat32(d, original, run=subprocess.run, look=disks, wait=30):
    """erases the whole card and makes one FAT32 partition; -> the folder where it is opened"""
    def call(*a):
        r = run(['busctl', 'call', '--timeout=300', U, *a], capture_output=True, text=True)
        if r.returncode: raise cards.CardError('The card could not be formatted: ' + (r.stderr or r.stdout).strip())
    now = [x for x in look() if all(x[k] == d[k] for k in ('path', 'size', 'model', 'serial'))]
    if len(now) != 1 or not usable(now[0], original): raise cards.CardError('The card was changed or taken out. Nothing was erased.')
    if cards.WIN: return windows(d, wait)
    for p in now[0]['parts']:
        if any(now[0]['mounts']): run(['udisksctl', 'unmount', '-b', p, '--no-user-interaction'], capture_output=True, text=True)
    left = [x for x in look() if x['path'] == d['path']]
    if not left or left[0]['mounts']: raise cards.CardError('The card is in use by another program. Close its windows and try again. Nothing was erased.')
    o = '/org/freedesktop/UDisks2/block_devices/' + d['name']
    call(o, U + '.Block', 'Format', 'sa{sv}', 'dos', '0')
    call(o, U + '.PartitionTable', 'CreatePartitionAndFormat', 'ttssa{sv}sa{sv}', '0', '0', '0x0c', '', '0', 'vfat', '1', 'label', 's', 'KIWILASER')
    end = time.time() + wait; asked = False
    while time.time() < end:
        x = [x for x in look() if x['path'] == d['path']]
        if x and x[0]['mounts']: return x[0]['mounts'][0]
        if x and x[0]['parts'] and not asked: asked = True; run(['udisksctl', 'mount', '-b', x[0]['parts'][0], '--no-user-interaction'], capture_output=True, text=True); continue
        time.sleep(0.5)
    raise cards.CardError('The card is formatted, but it was not opened. Take it out, put it back in and start the installer again.')
def windows(d, wait):
    """the part that needs an administrator is this same file, started again; Windows asks for permission"""
    f, log = tempfile.mkstemp(suffix='.txt'); os.close(f)
    try:
        c = cards.wincards.elevated([sys.executable, '-I', os.path.abspath(__file__), json.dumps({k: d[k] for k in ('path', 'size', 'model', 'serial', 'number')}), log]); why = open(log, encoding='utf-8').read().strip()
    finally: os.remove(log)
    if c is None: raise cards.CardError('Windows did not give the permission to format the card. Nothing was erased.')
    if c: raise cards.CardError('The card could not be formatted: ' + (why or f'error {c}'))
    end = time.time() + wait
    while time.time() < end:
        x = cards.wincards.same(d)
        for m in x[0]['mounts'] if x else []:
            if (cards.wincards.volume(m) or ('', ''))[1] == 'FAT32': return m
        time.sleep(0.5)
    raise cards.CardError('The card is formatted, but Windows did not open it. Take it out, put it back in and choose it again.')
if __name__ == '__main__' and cards.WIN:
    try: cards.wincards.erase(json.loads(sys.argv[1]), 'KIWILASER'); sys.exit(0)
    except Exception as e: open(sys.argv[2], 'w', encoding='utf-8').write(str(e) or type(e).__name__); sys.exit(1)
