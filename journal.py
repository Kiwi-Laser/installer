"""The log: what the installer did and everything it told the user, so that a problem can be looked into later. One file, installer.log, in the installer's own
folder on this PC. report() puts the last runs into a file on the desktop. Nothing is ever sent, and the user's name is taken out of every line."""
import os, platform, re, shutil, sys, threading, time, traceback, urllib.parse
sys.dont_write_bytecode = True
ISSUES = 'https://github.com/Kiwi-Laser/installer/issues'; NAME = 'kiwilaser-report.txt'
MOST, KEEP = 4 * 10**6, 2 * 10**6      # a log larger than MOST loses its oldest part; a report has at most the last MOST // 8 bytes
RUN = '======== '; FILE = ['']; LOCK = threading.Lock()
def people(): return sorted({n for n in (os.environ.get('USERNAME'), os.environ.get('USER'), os.path.basename(os.path.expanduser('~'))) if n and n.lower() not in ('root', '~')}, key=len, reverse=True)
def clean(t):
    """without the user's name: in folder names like C:\\Users\\NAME, /home/NAME, /run/media/NAME"""
    for n in people(): t = re.sub(r'(?i)\b(users|home|media)([\\/]+)' + re.escape(n) + r'(?![\w~])', r'\1\2<you>', t)
    return re.sub(r'(?i)\b(users|home)([\\/]+)(?!<you>)[^\\/\r\n"\'<>|:*?]+(?=[\\/])', r'\1\2<you>', t)      # other people of this PC, and Windows' short names (NAME~1)
def write(t, mark=''):
    """never an error: a full disk must not stop the work"""
    if not FILE[0]: return
    now = time.strftime('%H:%M:%S ')
    try:
        with LOCK, open(FILE[0], 'a', encoding='utf-8', errors='replace') as f: f.write(''.join(f'{now}{mark}{l}\n' for l in clean(str(t)).splitlines() if l.strip()))
    except OSError: pass
def system():
    if os.name == 'nt': w = platform.win32_ver(); return f'Windows {w[0]} {platform.win32_edition() or ""} ({w[1]})'
    try: n = platform.freedesktop_os_release().get('PRETTY_NAME')
    except OSError: n = ''
    return f'{n or "Linux"} (kernel {platform.release()})'
def start(folder, kind, version, files):
    """a new run begins; files: the version of the unpacked installer"""
    try:
        os.makedirs(folder, exist_ok=True); FILE[0] = os.path.join(folder, 'installer.log')
        if os.path.isfile(FILE[0]) and os.path.getsize(FILE[0]) > MOST:
            b = tail(FILE[0], KEEP)
            with open(FILE[0], 'w', encoding='utf-8') as f: f.write(b)
        with open(FILE[0], 'a', encoding='utf-8') as f: f.write(f'\n{RUN}{time.strftime("%Y-%m-%d %H:%M:%S")}  Kiwilaser Installer {version} ({kind}), files of {files}\n')
        write(f'{system()}, Python {platform.python_version()}, {platform.machine()}, {shutil.disk_usage(folder).free // 10**9} GB free on this PC')
    except OSError: FILE[0] = ''
def tail(path, most):
    """the last runs, beginning with a whole one where that is possible"""
    with open(path, 'rb') as f: f.seek(0, 2); n = f.tell(); f.seek(max(0, n - most)); t = f.read().decode('utf-8', 'replace').replace('\r\n', '\n')
    if n > most: i = t.find('\n' + RUN); t = '(older lines are left out)\n' + (t[i + 1:] if i >= 0 else t.split('\n', 1)[-1])
    return t
def error(kind, value, trace):
    t = ''.join(traceback.format_exception(kind, value, trace)); write('ERROR in the installer:\n' + t); return t
def hooks():
    """errors that nobody catches go into the log too"""
    sys.excepthook = lambda *e: (error(*e), sys.__stderr__ and sys.__excepthook__(*e)); threading.excepthook = lambda a: error(a.exc_type, a.exc_value, a.exc_traceback)
def desktop():
    if os.name == 'nt':
        try:
            import winreg      # not always in the user's folder: OneDrive moves it
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as k: return os.path.expandvars(winreg.QueryValueEx(k, 'Desktop')[0])
        except OSError: return os.path.join(os.path.expanduser('~'), 'Desktop')
    try:
        with open(os.path.join(os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config'), 'user-dirs.dirs'), encoding='utf-8') as f: return re.search(r'^XDG_DESKTOP_DIR="(.+)"', f.read(), re.M)[1].replace('$HOME', os.path.expanduser('~'))
    except (OSError, TypeError): return os.path.expanduser('~')
def report():
    """writes the file for a problem report; -> where it is"""
    t = clean(tail(FILE[0], MOST // 8)) if FILE[0] and os.path.isfile(FILE[0]) else 'There is no log.\n'      # (clean again: older versions wrote the name)
    head = 'Problem report of the Kiwilaser Installer. Please attach this file to your report: ' + ISSUES + '\nIt says what the installer did and what it told you. Your user name is not in it; names of folders, games and cards are.\n\n'
    for d in (desktop(), os.path.dirname(FILE[0]) or os.path.expanduser('~')):
        q = os.path.join(d, NAME)
        try:
            if not os.path.isdir(d): continue
            with open(q, 'w', encoding='utf-8') as f: f.write(head + t)
            return q
        except OSError: pass
    raise OSError('the file for the report could not be written')
def address():
    """the page for a new report with the questions already in it; nothing about this PC is in the address"""
    return ISSUES + '/new?' + urllib.parse.urlencode({'body': f'**What did you want to do?**\n\n\n**What happened instead?**\n\n\n**Which box do you have?**\n\n\n**Please drag the file {NAME} from your desktop into this field.**\n'})
