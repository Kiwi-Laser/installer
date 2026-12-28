"""Windows: the building is done in a small Ubuntu of our own inside WSL (Windows' own Linux). Nobody has to choose a user name or password, other Linuxes on the PC are not touched, and it can be taken away again."""
import hashlib, os, shutil, subprocess, sys, threading, urllib.request
sys.dont_write_bytecode = True
import cards
NAME = 'kiwilaser-build'; H = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~/.cache'), 'Kiwilaser')
ROOT = 'https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/ubuntu-base-24.04.5-base-amd64.tar.gz'; SHA = 'e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86'
HIDDEN = {'creationflags': 0x08000000} if cards.WIN else {}
class WslError(cards.CardError): pass
class Restart(WslError): pass
def decode(b):
    """wsl.exe itself speaks UTF-16, the programs in it UTF-8"""
    return (b.decode('utf-16-le', 'replace') if b.count(0) * 3 > len(b) else b.decode('utf-8', 'replace')).replace('\0', '').replace('\r', '')
def wsl(*a): 
    try: r = subprocess.run(['wsl.exe', *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=os.environ | {'WSL_UTF8': '1'}, **HIDDEN)
    except FileNotFoundError: return 127, ''
    return r.returncode, decode(r.stdout).strip()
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
def setup(say=print):
    if ready(): return
    if not there():
        say('Turning on WSL, the part of Windows that runs Linux programs. Windows asks for permission ...')
        c = cards.wincards.elevated(['wsl.exe', '--install', '--no-distribution'])
        if c is None: raise WslError('Windows did not give the permission to turn on WSL. Building needs it.')
        if not there(): raise Restart('WSL is installed now. Please restart Windows and start this installer again to build the games. The card itself is finished and can be used.')
    if NAME not in names():
        os.makedirs(HOME, exist_ok=True); q = os.path.join(HOME, 'ubuntu.tar.gz'); say('Getting the small Linux for the building (30 MB) ...'); h = hashlib.sha256()
        try:
            with urllib.request.urlopen(ROOT, timeout=60) as r, open(q, 'wb') as f:
                while b := r.read(1 << 20): f.write(b); h.update(b); getattr(say, 'alive', bool)()
        except OSError as e: raise WslError(f'The small Linux could not be downloaded: {e}') from e
        if h.hexdigest() != SHA: os.remove(q); raise WslError('The download of the small Linux is damaged. Please try again.')
        d = os.path.join(HOME, 'linux'); os.makedirs(d, exist_ok=True); c, t = wsl('--import', NAME, d, q, '--version', '2')
        if c: c, t = wsl('--import', NAME, d, q, '--version', '1')      # a PC without virtualization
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
