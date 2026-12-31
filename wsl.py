"""Windows: the building is done in a small Ubuntu of our own inside WSL (Windows' own Linux). Nobody has to choose a user name or password, other Linuxes on the PC are not touched, and it can be taken away again."""
import hashlib, os, shutil, subprocess, sys, threading, urllib.request
sys.dont_write_bytecode = True
import cards, journal
NAME = 'kiwilaser-build'; H = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~/.cache'), 'Kiwilaser')
ROOT = 'https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/ubuntu-base-24.04.5-base-amd64.tar.gz'; SHA = 'e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86'
HIDDEN = {'creationflags': 0x08000000} if cards.WIN else {}
WSL1_WARNING = ('NOTE: virtualization is switched off on this PC (BIOS/UEFI: Intel VT-x or AMD SVM), so Windows can only use its older Linux layer, WSL1. '
                'Building works with it, but it is slower and not every program runs. If a game fails to build, switch virtualization on in the BIOS/UEFI, restart, '
                'type  wsl --unregister kiwilaser-build  in a command window, and run this installer again.')
class WslError(cards.CardError): pass
class Restart(WslError): pass
def decode(b):
    """wsl.exe itself speaks UTF-16, the programs in it UTF-8"""
    return (b.decode('utf-16-le', 'replace') if b.count(0) * 3 > len(b) else b.decode('utf-8', 'replace')).replace('\0', '').replace('\r', '')
def wsl(*a): 
    try: r = subprocess.run(['wsl.exe', *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=os.environ | {'WSL_UTF8': '1'}, **HIDDEN)
    except FileNotFoundError: journal.write(f"{' '.join(a)} -> there is no wsl.exe", 'WSL: '); return 127, ''
    t = decode(r.stdout).strip(); journal.write(f"{' '.join(a)} -> {r.returncode} {' / '.join(t.splitlines())[:300]}", 'WSL: '); return r.returncode, t
def names(): c, t = wsl('-l', '-q'); return [l.strip() for l in t.split('\n') if l.strip()] if c == 0 else []
def ready(): return NAME in names() and wsl('-d', NAME, '-u', 'root', '-e', 'test', '-e', '/root/tools-ok')[0] == 0
def there(): return wsl('--status')[0] == 0
def show(cmd, say):
    """runs it and gives every line to say; -> exit code"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=os.environ | {'WSL_UTF8': '1'}, **HIDDEN)
    try:
        for l in p.stdout:
            t = decode(l).rstrip('\n').split('\r')[-1].rstrip()
            if t: getattr(say, 'detail', say)(t)
        return p.wait()
    except BaseException: stop(); p.kill(); raise
def stop(): wsl('--terminate', NAME)
def remove(): return wsl('--unregister', NAME)[0] == 0 if NAME in names() else True     # only ever our own one
def plan():
    """what setup() is going to do and what Windows will ask, in plain words, to show before anything happens; '' when all is there"""
    if ready(): return ''
    w = there(); new = NAME not in names()
    return ('To build games on this PC, the installer needs Linux programs. Windows has a part of its own for that, made by Microsoft: WSL, "Windows Subsystem for Linux". This is done once:\n\n'
            + ('' if w else '1. WSL is turned on. For this, Windows shows ONE window that asks if this app may make changes to your device. The app is "Windows Subsystem for Linux" (wsl.exe) from Microsoft. Click Yes. '
               'If you click No, nothing is changed and no games are built; your card is not affected.\n    Windows may have to restart after that. Then start this installer again and choose the same games.\n\n')
            + ('' if not new else f'{1 if w else 2}. A small Ubuntu Linux is downloaded from ubuntu.com (30 MB), only for this installer. No permission is needed.\n\n')
            + f'{1 + (not w) + new}. The building tools are installed inside it (about 1 GB from the internet, some minutes). No permission is needed.\n\n'
            'The small Linux only builds the games. It starts nothing by itself, and you can remove it at any time: type  wsl --unregister ' + NAME + '  in a command window.\n\nGo on?')
def setup(say=print):
    if ready(): return
    if not there():
        say('Turning on WSL (Windows Subsystem for Linux, from Microsoft). Windows now asks if this app may make changes: click Yes ...')
        c = cards.wincards.elevated(['wsl.exe', '--install', '--no-distribution']); journal.write(f"--install -> {'refused' if c is None else c}", 'WSL: ')
        if c is None: raise WslError('WSL was not turned on, because Windows got a "No" or no answer to its question. Nothing was changed. Games can only be built with it; everything else in this installer works without.')
        if not there(): raise Restart('WSL is installed now. Please restart Windows and start this installer again to build the games. The card itself is finished and can be used.')
    if NAME not in names():
        os.makedirs(HOME, exist_ok=True); q = os.path.join(HOME, 'ubuntu.tar.gz'); say('Getting the small Linux for the building (30 MB) ...'); h = hashlib.sha256()
        try:
            with urllib.request.urlopen(ROOT, timeout=60) as r, open(q, 'wb') as f:
                while b := r.read(1 << 20): f.write(b); h.update(b); getattr(say, 'alive', bool)()
        except OSError as e: raise WslError(f'The small Linux could not be downloaded: {e}') from e
        if h.hexdigest() != SHA: os.remove(q); raise WslError('The download of the small Linux is damaged. Please try again.')
        d = os.path.join(HOME, 'linux'); os.makedirs(d, exist_ok=True); c, t = wsl('--import', NAME, d, q, '--version', '2')
        if c:      # a PC without virtualization: WSL1 builds most things, but cannot run every program (Killer Instinct's game reader)
            c, t = wsl('--import', NAME, d, q, '--version', '1')
            if c == 0: say(WSL1_WARNING)
        os.remove(q)
        if c: raise WslError('Windows could not start the small Linux: ' + t[-400:])
    say('Installing the building tools in it (about 1 GB, once) ...')
    if script(say, 'tools'): raise WslError('The building tools could not be installed. Is the internet connected?')
def path(p):
    c, t = wsl('-d', NAME, '-u', 'root', '-e', 'wslpath', '-a', os.path.abspath(p).replace('\\', '/'))
    if c: raise WslError(f'The Linux part of Windows cannot open {p}')
    return t.split('\n')[-1]
def script(say, *a): return show(['wsl.exe', '-d', NAME, '-u', 'root', '-e', 'bash', path(os.path.join(H, 'win-build.sh')), *a], say)
def runner(say=print):
    """stands in for subprocess.run in packs.build and cores.build"""
    def run(cmd, env=None):
        setup(say)
        if cmd[1].endswith('pack-build.sh'):
            _, _, pack, out, roms, ids, *tools = cmd
            return script(say, 'pack', path(pack), path(out), path(roms), ids, *[f"{t.split('=', 1)[0]}={path(t.split('=', 1)[1])}" for t in tools])
        kit = os.path.dirname(os.path.dirname(cmd[1])); return script(say, 'retroarch', path(os.path.join(kit, 'kit.tar.gz')), path(env['OUT']), *cmd[2:])
    return run
