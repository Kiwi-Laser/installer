#!/usr/bin/env python3
"""The kiwilaser installer as a window (Windows; it also runs on Linux). It only asks and shows: the work is done by install.py and its parts, like in the terminal."""
import os, queue, sys, threading, time, traceback
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); HOME = os.environ.get('KIWILASER_HOME') or H      # H: this program, HOME: the unpacked installer with the large files
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pathlib
import journal, cards, cores, erase, firmware, games, packs, raupdate, selfupdate, updates, install as I
if cards.WIN: import wsl
KNOWN = (cards.CardError, firmware.FirmwareError, packs.BuildError, cores.BuildError)
ART = os.environ.get('KIWILASER_ART') or os.path.join(HOME, 'art'); GREEN, DARK, LIGHT, GREY = '#4fc41f', '#000000', '#f5f8f3', '#566052'
class Stopped(Exception): pass
class Say:
    """what the installer's parts call to report: text, percent, and the last line of a long build"""
    def __init__(self, app): self.app = app; self.tail = __import__('collections').deque(maxlen=40)
    def __call__(self, t): self.alive(); self.app.q.put(('say', t))
    def bar(self, p): self.alive(); self.app.q.put(('bar', p))
    def detail(self, t): self.alive(); self.tail.append(t); self.app.q.put(('detail', t))
    def alive(self):
        if self.app.stop: raise Stopped
def text(l): return f"{len(l)} file{'s' * (len(l) != 1)}, {gb(games.size(l))}"
def gb(n): return f'{n / 1e9:.1f} GB' if n >= 1e9 else f'{max(n, 1) // 10**6} MB'
class Checks(ttk.Frame):
    """a list with check marks. rows: [(id, text, second column, on)], or (None, heading)"""
    def __init__(self, up, columns, changed=None, height=11):
        super().__init__(up); self.changed = changed; self.on = {}; self.names = {}
        self.t = ttk.Treeview(self, columns=('b',), show='tree headings', height=height, selectmode='browse'); s = ttk.Scrollbar(self, command=self.t.yview); self.t.configure(yscrollcommand=s.set)
        self.t.heading('#0', text=columns[0], anchor='w'); self.t.heading('b', text=columns[1], anchor='w'); self.t.column('#0', width=430); self.t.column('b', width=170, stretch=False)
        self.t.tag_configure('head', font=('TkDefaultFont', 10, 'bold')); s.pack(side='right', fill='y'); self.t.pack(side='left', fill='both', expand=True)
        self.t.bind('<Button-1>', lambda e: self.flip(self.t.identify_row(e.y)) if self.t.identify_region(e.x, e.y) in ('tree', 'cell') else None); self.t.bind('<space>', lambda e: self.flip(self.t.focus()))
    def fill(self, rows):
        self.t.delete(*self.t.get_children()); self.on = {}; self.names = {}
        for r in rows:
            if r[0] is None: self.t.insert('', 'end', text=r[1], tags=('head',)); continue
            self.names[r[0]] = r[1]; self.t.insert('', 'end', iid=r[0], values=(r[2],)); self.set(r[0], r[3])
    def set(self, i, v): self.on[i] = v; self.t.item(i, text=('  \u2611  ' if v else '  \u2610  ') + self.names[i])
    def flip(self, i):
        if i in self.on: self.set(i, not self.on[i]); self.changed and self.changed()
    def every(self, v): [self.set(i, v) for i in self.on]; self.changed and self.changed()
    def chosen(self): return [i for i, v in self.on.items() if v]
class App(tk.Tk):
    STEPS = {'new': ('cards', 'crt', 'games', 'cores', 'check', 'work'), 'games': ('cards', 'games', 'work'), 'store': ('cards', 'store', 'recomps', 'work'), 'update': ('cards', 'update', 'work'), 'repair': ('cards', 'work'), 'screen': ('cards', 'crt', 'work')}
    TITLES = {'start': 'Welcome', 'cards': 'Cards', 'crt': 'Screen', 'games': 'Games', 'cores': 'RetroArch', 'store': 'Store', 'recomps': 'Your games', 'update': 'Update', 'check': 'Check', 'work': 'Writing'}
    def __init__(self, base, kit, ra_kit, url, crt_files=None):
        super().__init__(); self.base, self.kit, self.ra_kit, self.url = base, kit, ra_kit, url; self.crt_files = crt_files or os.path.join(HOME, 'crt')
        self.q = queue.Queue(); self.stop = False; self.busy = False; self.closing = False; self.job = 'new'; self.at = 'start'; journal.start(I.CACHE, 'window', packs.VERSION, selfupdate.home_version()); journal.hooks(); self.log = journal.FILE[0]; self.reset()
        self.title('Kiwilaser Installer'); self.configure(bg=LIGHT); k = self.winfo_fpixels('1i') / 96 if cards.WIN else 1; self.tk.call('tk', 'scaling', self.winfo_fpixels('1i') / 72 if cards.WIN else 1.33)
        self.k = k; w, h = int(820 * k), int(600 * k); self.geometry(f'{w}x{h}'); self.minsize(int(760 * k), int(560 * k)); self.style()
        try: self.iconphoto(True, tk.PhotoImage(file=os.path.join(ART, 'icon.png')))
        except tk.TclError: pass
        top = tk.Frame(self, bg=DARK); top.pack(fill='x'); self.top = top; self.bird = tk.PhotoImage(file=os.path.join(ART, 'bar.png')); self.bird = self.bird if self.k >= 1.75 else self.bird.subsample(2); tk.Label(top, image=self.bird, bg=DARK).pack(side='left', padx=(12, 0), pady=5); [tk.Label(top, text=t, bg=DARK, fg=c, font=('TkDefaultFont', 14)).pack(side='left', padx=(0, 12)) for t, c in (('K I W I', '#6dfb3f'), ('L A S E R', 'white'))]; self.trail = tk.Label(top, bg=DARK, fg='#9fd68a'); self.trail.pack(side='right', padx=18)
        foot = ttk.Frame(self, padding=(16, 10)); foot.pack(side='bottom', fill='x'); self.next = ttk.Button(foot, text='Next', command=self.forward, style='Go.TButton'); self.next.pack(side='right'); self.back = ttk.Button(foot, text='Back', command=self.backward); self.back.pack(side='right', padx=8)
        ttk.Button(foot, text='Report a problem', command=self.problem).pack(side='left', padx=(0, 12)); ttk.Button(foot, text='Preview videos', command=self.videos_guide).pack(side='left', padx=(0, 12)); self.note = ttk.Label(foot, foreground=GREY, wraplength=int(370 * k), justify='left'); self.note.pack(side='left'); self.wheel = ttk.Progressbar(foot, length=int(150 * k), mode='indeterminate')
        self.body = ttk.Frame(self, padding=(18, 12)); self.body.pack(fill='both', expand=True); self.protocol('WM_DELETE_WINDOW', self.close); self.after(50, self.pump); self.newer = None; self.show('start'); self.after(1000, selfupdate.opened); threading.Thread(target=self.ask_newer, daemon=True).start()
    def reset(self): self.have = None; self.states = {}; self.marked = None; self.wanted = []; self.make = []; self.patched = None; self.crt = None; self.original = self.target = None; self.found = None; self.known = None; self.pack = None; self.copy = []; self.ra = None; self.build_ra = None; self.news = None; self.ids = []; self.folders = None; self.recomps = None; self.said = []; self.zips = {}
    def style(self):
        s = ttk.Style(self); cards.WIN or s.theme_use('clam'); [s.configure(x, background=LIGHT) for x in ('TFrame', 'TLabel', 'TRadiobutton', 'TCheckbutton')]
        s.configure('Horizontal.TProgressbar', background=GREEN, troughcolor='#dfe6d3', bordercolor='#c5cfb5', lightcolor=GREEN, darkcolor=GREEN); s.configure('H.TLabel', font=('TkDefaultFont', 15, 'bold'), foreground=DARK); s.configure('Go.TButton', font=('TkDefaultFont', 10, 'bold')); s.configure('Big.TButton', padding=(12, 7), anchor='w'); s.configure('Treeview', rowheight=int(24 * self.k)); s.configure('Red.TLabel', foreground='#a32020')
    # ---- work in the background: the window never stands still
    def run(self, f, done, failed=None, text='', stoppable=False):
        if self.busy: return
        self.busy = True; self.stop = False; self.note.configure(text=text); self.next.state(['disabled']); self.back.state(['disabled'])
        if not stoppable: self.wheel.pack(side='left', padx=10); self.wheel.start(12)
        def work():
            try: r = f(Say(self)); self.q.put(('done', done, r))
            except Stopped: self.q.put(('failed', failed, None))
            except KNOWN as e: self.q.put(('failed', failed, str(e)))
            except OSError as e: self.q.put(('failed', failed, f'The card could not be read or written: {e}'))
            except Exception: self.q.put(('failed', failed, 'An error in the installer:\n' + traceback.format_exc()))
        self.thread = threading.Thread(target=work, daemon=True); self.thread.start()
    def pump(self):
        try:
            for _ in range(200):
                m = self.q.get_nowait()
                if m[0] in ('done', 'failed'):
                    self.busy = False; self.wheel.stop(); self.wheel.pack_forget(); self.note.configure(text=''); self.next.state(['!disabled']); self.back.state(['!disabled'])
                    if self.closing: self.destroy(); return
                    if m[0] == 'done': m[1](m[2])
                    elif m[1]: m[1](m[2])
                    elif m[2]: self.tell(m[2])
                elif m[0] == 'cards': self.cards_seen(*m[1])
                elif m[0] == 'newer': self.newer = m[1]; self.at == 'start' and self.show('start')
                else: self.report(*m)
        except queue.Empty: pass
        self.after(50, self.pump)
    def tell(self, t): journal.write(t, 'MESSAGE: '); messagebox.showerror('Kiwilaser Installer', t, parent=self)
    def ask(self, t, how=None, title='Kiwilaser Installer', **k): r = (how or messagebox.askyesno)(title, t, parent=self, **k); journal.write(t, 'QUESTION: '); journal.write('yes' if r else 'no', 'ANSWER: '); return r
    def report_callback_exception(self, *e):
        """an error behind a button: without this nobody would see it"""
        journal.error(*e); self.tell(f'An error in the installer: {e[1] or e[0].__name__}\n\nPlease click "Report a problem" at the bottom of the window.')
    def problem(self):
        if not self.ask(f'This puts a file on your desktop, {journal.NAME}, and opens the page for problem reports in your browser. Drag the file into the page and say what went wrong.\n\nNothing is sent by itself. The file says what the installer did and what it told you. Your user name is not in it; names of folders, games and cards are. The page is public, and GitHub asks you to sign in (a free account).\n\nGo on?', messagebox.askokcancel, 'Report a problem'): return
        try: q = journal.report()
        except OSError as e: return self.tell(str(e))
        if not __import__('webbrowser').open(journal.address()): messagebox.showinfo('Report a problem', f'The file is ready: {q}\n\nThe page for reports is {journal.ISSUES}', parent=self)
    def videos_guide(self):
        u = 'https://github.com/Kiwi-Laser/installer/blob/main/SCRAPING.md'
        if not __import__('webbrowser').open(u): messagebox.showinfo('Preview videos', f'The guide for preview videos (scraping with Skraper) is at:\n\n{u}', parent=self)
    def report(self, what, t):
        if what in ('say', 'detail'):
            journal.write(t, '  | ' if what == 'detail' else '')
        if self.at != 'work': self.note.configure(text=f'{t}%' if what == 'bar' else t.strip()[:90]) if what != 'detail' else None; return
        if what == 'bar': self.bar.stop(); self.bar.configure(mode='determinate', value=t); self.percent.configure(text=f'{t}%')
        elif what == 'detail': self.line.configure(text=t[-100:])
        else:
            self.text.configure(state='normal'); self.text.insert('end', t + '\n'); self.text.see('end'); self.text.configure(state='disabled'); self.line.configure(text='')
            if t.endswith('...'): self.head.configure(text=t); self.percent.configure(text=''); self.bar.configure(mode='indeterminate'); self.bar.start(12)
    def close(self):
        if self.busy and self.at == 'work':
            if not self.ask('The card is not finished yet. Stop anyway?', default='no'): return
            self.closing = self.stop = True; self.note.configure(text='Stopping ...'); return
        self.destroy()
    # ---- pages
    def show(self, name):
        self.at = name; journal.write(f'{name} ({self.job})' if name != 'start' else name, 'PAGE: '); self.note.configure(text=''); [c.destroy() for c in self.body.winfo_children()]; s = ('start',) + self.STEPS[self.job]
        name == 'start' and self.top.pack_forget() or name != 'start' and self.top.pack(fill='x', before=self.body); self.body.configure(padding=(18, 12)); self.trail.configure(text='' if name == 'start' else '   '.join(('\u25cf ' if x == name else '') + self.TITLES[x] for x in s[1:]))
        self.next.configure(text='Next', command=self.forward); self.back.configure(text='Back', command=self.backward); [b.state(['!disabled']) for b in (self.next, self.back)]
        self.next.pack_forget(); self.back.pack_forget(); name == 'start' or (self.next.pack(side='right'), self.back.pack(side='right', padx=8)); getattr(self, 'page_' + name)()
    def title_(self, t, sub=''):
        ttk.Label(self.body, text=t, style='H.TLabel').pack(anchor='w')
        if sub: ttk.Label(self.body, text=sub, foreground=GREY, wraplength=int(760 * self.k), justify='left').pack(anchor='w', pady=(2, 8))
    def permission(self, go):
        """before something is built on Windows: says what will be set up and what Windows is going to ask, before it asks"""
        if not cards.WIN: return go()
        self.run(lambda say: wsl.plan(), lambda t: (not t or self.ask(t, messagebox.askokcancel, 'Before the games can be built')) and go(), text='Looking for the building tools ...')
    def forward(self): getattr(self, 'leave_' + self.at)()
    def go(self, d=1): s = ('start',) + self.STEPS[self.job]; self.show(s[s.index(self.at) + d])
    def backward(self): self.go(-1)
    def page_start(self):
        self.body.configure(padding=0); self.neon = tk.PhotoImage(file=os.path.join(ART, 'banner.png')); self.neon = self.neon if self.k >= 1.5 else self.neon.subsample(2)
        tk.Label(self.body, image=self.neon, bg=DARK).pack(fill='x'); f = ttk.Frame(self.body, padding=(18, 6)); f.pack(fill='both', expand=True); f.columnconfigure((0, 1), weight=1, uniform='a'); n = 0
        for j, t, sub in (('new', 'Make a new kiwilaser card', 'from your original card and an empty card or USB stick'), ('store', 'Store', 'add ports and recomps, get newer versions'), ('games', 'Add games to a kiwilaser card', 'copies more games from the original card'), ('update', 'Build the newest RetroArch', 'compiled on this PC, newer than the ready-made one'), ('repair', 'Repair a kiwilaser card', 'when the box starts its old menu again'), ('screen', 'Normal monitor or CRT TV', 'changes a finished card (CRT: alpha, not tested)')):
            ttk.Button(f, text=f'{t}\n{sub}', style='Big.TButton', command=lambda j=j: self.begin(j)).grid(row=n // 2, column=n % 2, sticky='nsew', padx=5, pady=4); n += 1
        self.note.configure(text='Your original card is only read, never changed.')
        if self.newer:      # in the bottom bar: there is no room below the buttons
            k, t, _ = self.newer; self.note.configure(text=('A newer version of this installer is out' + (f': {t[:60]}' if t else '.')) if k == 'app' else 'A newer installer is out: it has to be downloaded again.')
            self.next.configure(text='Update this installer' if k == 'app' else 'Open the download page', command=self.renew); self.next.pack(side='right')
    # ---- a newer installer
    def ask_newer(self):
        try: n = selfupdate.offer(packs.read_index())
        except Exception: return
        if n: self.q.put(('newer', n))
    def renew(self):
        kind, t, e = self.newer
        if kind == 'full': __import__('webbrowser').open(t if t.startswith('https://') else 'https://github.com/Kiwi-Laser/installer/releases'); return
        def f(say):      # the download is short, but the program in use must not change under a job
            v = selfupdate.get(e, say); say('Starting it ...')
            if not selfupdate.took_over(selfupdate.launch(v), v): raise packs.BuildError('The new version does not start on this PC. This one goes on.')
        self.run(f, lambda r: self.destroy(), text='Getting the new installer ...')
    def begin(self, j): self.job = j; self.reset(); self.show('cards')
    def table(self, height, title):
        ttk.Label(self.body, text=title, font=('TkDefaultFont', 10, 'bold')).pack(anchor='w', pady=(8, 2)); t = ttk.Treeview(self.body, columns=('size', 'kind', 'state'), height=height, selectmode='browse')
        for c, n, w in (('#0', 'Card', 270), ('size', 'Size', 80), ('kind', 'Kind', 90), ('state', '', 300)): t.heading(c, text=n, anchor='w'); t.column(c, width=int(w * self.k), stretch=c == 'state')
        t.pack(fill='both', expand=True); return t
    def page_cards(self):
        self.title_({'new': 'Choose the two cards', 'games': 'Choose the two cards', 'update': 'Choose the kiwilaser card', 'store': 'Choose your card', 'screen': 'Choose the kiwilaser card', 'repair': 'Choose the kiwilaser card'}[self.job], ('Put them into this PC. They appear' if self.job in ('new', 'games') else 'Put it into this PC. It appears') + ' here without doing anything else.'); self.seen = None; self.src = None
        if self.job == 'new':      # before everything else: where the untouched firmware files are
            ttk.Label(self.body, text='Has your original card already been patched by Pandory?').pack(anchor='w'); b = ttk.Frame(self.body); b.pack(anchor='w', pady=(0, 6)); self.was = tk.StringVar(value={None: '', True: 'yes', False: 'no'}[self.patched])
            for v, t in (('no', 'No, it is as it came with the box'), ('yes', 'Yes (the originals are taken from its pandory_backups folder)')): ttk.Radiobutton(b, text=t, value=v, variable=self.was).pack(side='left', padx=(0, 16))
        if self.job in ('new', 'games'):
            self.src = self.table(4, 'The ORIGINAL card of your box (only read)'); ttk.Button(self.body, text='My original card is a folder on this PC ...', command=self.browse).pack(anchor='w', pady=3); self.folder = getattr(self, 'folder', None)
        self.dst = self.table(4, 'The NEW card for kiwilaser' if self.job == 'new' else 'The kiwilaser or Pandory card' if self.job == 'store' else 'The kiwilaser card'); self.look()
    def browse(self):
        d = filedialog.askdirectory(parent=self, title='The folder with the files of your original card', mustexist=True)
        if d: self.folder = os.path.normpath(d); self.seen = None; self.original = self.folder; self.look(False)
    def look(self, again=True):
        def f():
            try: self.q.put(('cards', (cards.listing(), erase.disks())))
            except Exception as e: self.q.put(('cards', ([], [], str(e))))
        if self.at == 'cards': self.busy or threading.Thread(target=f, daemon=True).start(); again and self.after(3000, self.look)
    def cards_seen(self, l, e, why=''):
        if self.at != 'cards': return
        if why: self.note.configure(text=f'The cards could not be listed: {why}'[:180])
        if (l, e) == self.seen: return
        journal.write('; '.join(f"{c['label'] or 'no name'} {gb(c['size'])} {c['fsver'] or c['fs']} {c['mount']}{'' if c['removable'] else ' (inside this PC)'}" for c in l) or 'none', 'CARDS: '); e and journal.write('; '.join(f"{d['name']} {gb(d['size'])} {d['text']}" for d in e), 'CAN BE ERASED: '); why and journal.write(why, 'CARDS NOT LISTED: ')
        self.seen = l, e; mine = lambda c: os.path.isfile(os.path.join(c['mount'], I.BIOS, 'md5.txt')); l = [c for c in l if c['removable']]; self.pick = {}
        def fill(t, rows, was):
            t.delete(*t.get_children())
            for n, (key, a, b, c, d) in enumerate(rows): self.pick[str(t), str(n)] = key; t.insert('', 'end', iid=str(n), text=a, values=(b, c, d)); key == was and t.selection_set(str(n))
            if len(rows) == 1 and rows[0][0][0] == 'card' and not t.selection(): t.selection_set('0')
        name = lambda c: f"{c['label'] or c['model'] or 'no name'}  ({c['mount'].rstrip(os.sep) or c['mount']})"; kind = lambda c: c['fsver'] or c['fs']
        if self.src:
            rows = [(('card', c['mount']), name(c), gb(c['size']), kind(c), 'original card' if self.stock(c['mount']) else 'not an original card') for c in l if not mine(c)]; rows.sort(key=lambda r: r[4] != 'original card')
            if self.folder: rows.insert(0, (('card', self.folder), self.folder, '', 'folder', 'original card' if self.stock(self.folder) else 'not an original card'))
            fill(self.src, rows, ('card', self.original) if self.original else next((r[0] for r in rows if r[4] == 'original card'), None))
        if self.job == 'store': fill(self.dst, [(('card', c['mount']), name(c), gb(c['size']), kind(c), {'kiwilaser': 'kiwilaser card', 'pandory': 'Pandory card'}[k]) for c in l if (k := updates.card_kind(c['mount']))], self.target); return
        if self.job != 'new': fill(self.dst, [(('card', c['mount']), name(c), gb(c['size']), kind(c), 'kiwilaser card') for c in l if mine(c)], self.target); return
        rows = []; free = set()
        for c in l:
            if c['fs'] == 'vfat' and c['fsver'] == 'FAT32' and not cards.content(c['mount']) and not self.stock(c['mount']): rows.append((('card', c['mount']), name(c), gb(c['size']), 'FAT32', 'empty, ready to use')); free.add(c['disk'])
        for d in e:
            if d['path'] not in free and erase.usable(d, None): rows.append((('erase', d['name']), f"{d['model'] or 'no name'}  ({', '.join(m.rstrip(os.sep) for m in d['mounts']) or d['name']})", gb(d['size']), d['text'][:14], 'ORIGINAL CARD?' if any(self.stock(m) for m in d['mounts']) else 'will be ERASED first'))
        fill(self.dst, rows, self.target)
    def stock(self, d):
        try: return bool(firmware.stock_files(d)) and not os.path.isdir(os.path.join(d, I.BIOS))
        except (firmware.FirmwareError, OSError): return False
    def leave_cards(self):
        s = lambda t: self.pick.get((str(t), t.selection()[0])) if t and t.selection() else None; a, b = s(self.src), s(self.dst); L, E = self.seen or ([], [])
        if self.job == 'new':
            if not self.was.get(): return self.tell('Please answer Yes or No: has the original card been patched by Pandory?')
            self.patched = self.was.get() == 'yes'
        if self.src and not a: return self.tell('Please choose the original card of your box.')
        if not b: return self.tell('Please choose the ' + ('new card.' if self.job == 'new' else 'card.' if self.job == 'store' else 'kiwilaser card.'))
        self.original = a[1] if a else None; self.target = b; self.disk = next((d for d in E if b == ('erase', d['name'])), None); self.card = None if self.disk else next(c for c in L if c['mount'] == b[1]); room = self.disk['size'] - 16 * 10**6 if self.disk else 0
        journal.write(f"original: {self.original}; card: {b[1]}{' (to be erased)' if self.disk else ''}; patched by Pandory: {self.patched}", 'CHOSEN: ')
        if self.disk and not erase.usable(self.disk, self.original): return self.tell('The new card and the original card are the same one. The original must stay as it is.')
        if self.disk and any(self.stock(m) for m in self.disk['mounts']) and not self.ask('The card you chose as the NEW card looks like an original card of a box. It would be erased completely. Is it really the right one?', icon='warning', default='no'): return
        if self.job == 'store' and updates.card_kind(self.target[1]) == 'pandory' and not self.ask("This card runs Pandory. Only its folders pandory and roms_pandory are changed, never the box's own files in roms. The versions before are kept in pandory/kiwilaser-installer.\n\nGo on?", default='no'): return
        def f(say):
            if self.card: cards.check_target(self.card['mount'], self.original, 0, empty=self.job == 'new')
            if self.job == 'new': say('Reading the firmware of the original card ...'); self.pack = firmware.identify(self.original, firmware.get_index(self.url), self.patched)
            if self.job == 'store': self.offer(say); return
            if self.job == 'update': say('Looking for newer versions ...'); self.news = raupdate.newer(self.card['mount']); return
            if self.src and self.found is None or self.known != self.original: self.found = games.scan(self.original, say) if self.src else {}; self.known = self.original
        self.run(f, lambda r: self.go() if self.job != 'repair' else self.start(), text='Looking at the cards ...')
    def page_crt(self):
        self.title_('Do you have a CRT machine?', 'A CRT is an old tube TV or a 15 kHz arcade monitor. The answer decides which versions of MAME 2010 and RetroArch are installed.' + (f" This card is for a {'CRT TV' if I.crt_card(self.card['mount']) else 'normal monitor'} now." if self.job == 'screen' else ' It can be changed later.'))
        self.screen = tk.StringVar(value={None: '', True: 'yes', False: 'no'}[I.crt_card(self.card['mount']) if self.job == 'screen' and self.crt is None else self.crt])
        for v, t in (('yes', 'Yes, a CRT TV or a 15 kHz arcade monitor (ALPHA versions, not tested on a real CRT)'), ('no', 'No, a computer monitor (VGA) or an HDMI screen')): ttk.Radiobutton(self.body, text=t, value=v, variable=self.screen, command=self.crt_text).pack(anchor='w', pady=5)
        self.about = ttk.Label(self.body, wraplength=int(740 * self.k), justify='left'); self.about.pack(anchor='w', pady=16); self.crt_text()
    def crt_text(self):
        v = self.screen.get(); self.about.configure(style='Red.TLabel' if v == 'yes' else 'TLabel', text={'': '', 'no': 'The normal versions are installed. Do not use this card on a CRT TV.', 'yes': 'The CRT versions (alpha) are installed: every game gets its own TV resolution.\n\nSet the box to 384x224 with the button on its back before you connect the TV. Do not use this card on a computer monitor.\n\nThis is a test version: nobody has seen it on a real CRT yet. If a picture rolls or stays black, quit the game or switch the box off, then start "CRT REPORT" in the Ports list. It writes crt-report.txt on the card for a bug report.'}[v])
    def leave_crt(self):
        if not self.screen.get(): return self.tell('Please choose Yes or No.')
        journal.write(f'CRT: {self.screen.get()}', 'CHOSEN: ')
        if self.job == 'screen':
            self.crt = self.screen.get() == 'yes'
            return self.tell('This card is already like that. Nothing has to be changed.') if self.crt == I.crt_card(self.card['mount']) else self.start()
        was = self.crt; self.crt = self.screen.get() == 'yes'; self.have = self.have if was == self.crt else None; self.go()      # CRT cards get other versions
    def page_games(self):
        self.title_('Which games should be copied?', 'They are copied from the original card. Click a line to turn it on or off.'); rows = [(g, t, text(self.found[g]), True) for g, t in games.GROUPS if g in self.found]
        if not rows: ttk.Label(self.body, text='There are no games on the original card.').pack(anchor='w', pady=20)
        t = games.left_behind(self.original); t and ttk.Label(self.body, text=t, wraplength=int(740 * self.k), justify='left').pack(anchor='w', pady=(0, 6))
        self.glist = Checks(self.body, ('Games', 'Size'), self.count, 7); self.glist.fill(rows); self.glist.pack(fill='both', expand=True); self.films = tk.BooleanVar(value=True); p = games.previews(self.found, [r[0] for r in rows])
        if p: ttk.Checkbutton(self.body, text=f'Also the preview videos of these games ({gb(games.size(p))})', variable=self.films, command=self.count).pack(anchor='w', pady=6)
        self.sum = ttk.Label(self.body); self.sum.pack(anchor='w', pady=4); self.count()
    def picked(self): w = self.glist.chosen(); return games.pick(self.found, ','.join(w + ([] if self.films.get() else [games.NOVIDEOS]))) if w else []
    def count(self): l = self.picked(); self.sum.configure(text=f"Chosen: {text(l) if l else 'nothing'}")
    def leave_games(self):
        self.copy = self.picked(); journal.write(', '.join(self.glist.chosen()) + f': {text(self.copy)}' if self.copy else 'no games', 'CHOSEN: ')
        if self.job == 'games' and not self.copy: return self.tell('No games are chosen.')
        self.go() if self.job == 'new' else self.start_page()
    def page_cores(self):
        have = cores.ready(self.base); al, us = cores.pick('all', self.base), cores.pick('usual', self.base); mb = lambda l: gb(sum(have[i] for i in l)); self.which = tk.StringVar(value='all'); self.title_('Which emulators should RetroArch have?', 'RetroArch plays most of the games. An emulator in it is called a core.')
        for v, t in (('all', f'All {len(al)} ({mb(al)})'), ('usual', f'The usual {len(us)} ({mb(us)}): arcade, NES, SNES, Game Boy, Mega Drive, PC Engine, PlayStation, Atari 2600'), ('own', 'Only the ones marked here:')): ttk.Radiobutton(self.body, text=t, value=v, variable=self.which).pack(anchor='w', pady=1)
        rows = []; g = None
        for grp, i, t, u in cores.known():
            if i not in have: continue
            if grp != g: g = grp; rows.append((None, grp))
            rows.append((i, t, i, u))
        self.clist = Checks(self.body, ('Emulator', 'Core'), lambda: self.which.set('own'), 9); self.clist.fill(rows); self.clist.pack(fill='both', expand=True, pady=6); self.newest = tk.BooleanVar(value=False); self.newc = tk.BooleanVar(value=False)
        if os.path.isdir(self.ra_kit):
            ttk.Checkbutton(self.body, text='Update RetroArch during the install, if a newer version is out (built on this PC, some minutes)', variable=self.newest, command=lambda: self.newest.get() or self.newc.set(False)).pack(anchor='w')
            ttk.Checkbutton(self.body, text='Also update these emulators (only the newer ones are built, but that can take hours)', variable=self.newc, command=lambda: self.newc.get() and self.newest.set(True)).pack(anchor='w')
    def leave_cores(self):
        w = self.which.get(); self.ra = self.clist.chosen() if w == 'own' else cores.pick(w, self.base); self.build_ra = (self.ra if self.newc.get() else []) if self.newest.get() else None
        if not self.ra: return self.tell('Please mark at least one emulator.')
        journal.write(f"{len(self.ra)} emulators, {'ready-made' if self.build_ra is None else 'build the newest RetroArch' + (' and emulators' if self.build_ra else '')}", 'CHOSEN: ')
        self.go() if self.build_ra is None else self.permission(self.go)
    # ---- the store: what is published (ports, newer versions of everything on the card) and the recomps, which are built from the user's own games
    BUILD = 'build:'      # in front of the id of a recomp pack in the list
    def offer(self, say):
        t = self.card['mount'] if self.job == 'store' else None; crt = (self.crt_files if I.crt_card(t) else None) if t else self.crt_files if self.crt else None
        say('Reading the store ...' if t else 'Looking for newer versions ...'); self.have = updates.offers(I.updates_file(), I.plan(self.base, None, crt), crt, self.kit, say, (t and updates.card_kind(t)) or 'kiwilaser')
        self.states = updates.look(t, self.have) if t else {}; self.back_to = updates.earlier(t) if t else {}; self.packs = packs.builders(t) if t and updates.card_kind(t) == 'kiwilaser' else []
    def needs(self, ids):
        l = [f"{self.have[i]['title']}: needs {self.have[i]['needs']}" for i in ids if self.have[i]['needs']]; return ''.join('\n' + x for x in l[:4]) + (f'\n... and {len(l) - 4} more; the last page lists all' if len(l) > 4 else '')
    def page_store(self):
        st = self.states; name = lambda i: self.have[i]['title']; v = lambda i: updates.day(self.have[i]['version']); was = lambda i: updates.day(st[i][1]) if st[i][1] else 'your own?'
        up = [i for i in self.have if st[i][0] == 'update']; rest = [i for i in self.have if st[i][0] in ('current', 'other')]; n = len(up) + sum(k > 0 for _, k in self.packs)
        self.title_('Store', (f"{n} newer version{'s are' if n != 1 else ' is'} out for this card." if n else 'Everything on this card is up to date.' if packs.ONLINE else 'Nothing newer came with this installer.') + ('' if packs.ONLINE else ' The store could not be read, so there may be more. Is the internet connected?') + ' What you mark goes on the card. Your games, saves and settings stay, and the version before is kept on the card.')
        rows = [(None, 'Newer versions')] * bool(up) + [(i, f'{name(i)}   (on the card: {was(i)})', v(i), True) for i in up]; new = sorted((e for e in self.have.values() if e['kind'] == 'port' and st[e['id']][0] in ('absent', 'switch')), key=lambda e: e['title'].lower())
        for g in sorted({e['section'] for e in new}): rows += [(None, g)] + [(e['id'], e['title'], v(e['id']), False) for e in new if e['section'] == g]
        if self.packs: rows += [(None, 'Recomps: arcade games as fast programs, built on this PC from your own ROMs')] + [(self.BUILD + e['id'], e['title'] + (f'   ({k} on the card can be renewed)' if k else ''), updates.day(e['version']), False) for e, k in self.packs]
        rows += [(None, 'On the card')] * bool(rest) + [(i, name(i), 'not known here' if st[i][0] == 'other' else v(i), False) for i in rest]
        if self.marked is not None: rows = [x if x[0] is None else (*x[:3], x[0] in self.marked) for x in rows]      # back from the next page
        self.usum = ttk.Label(self.body, wraplength=int(740 * self.k), justify='left'); self.usum.pack(side='bottom', anchor='w')      # packed before the list: a message is never cut off, the list gets smaller
        b = ttk.Frame(self.body); b.pack(side='bottom', fill='x', pady=6); self.ulist = Checks(self.body, ('Package', 'Version'), self.store_sum, 10); self.ulist.fill(rows); self.ulist.pack(fill='both', expand=True); self.undoing = False
        if self.back_to: ttk.Button(b, text='Put the version before back (for the marked ones)', command=self.undo_packages).pack(side='left')
        self.store_sum()
    def store_sum(self):
        l = self.ulist.chosen(); b = [x for x in l if x.startswith(self.BUILD)]; self.next.configure(text='Next' if b else 'Copy to the card')
        self.usum.configure(text=f'{len(l)} chosen' + self.needs([i for i in l if i not in b and self.states[i][0] == 'absent']) + ('\nThe next page asks for the folder with your arcade games.' if b else ''))
    def undo_packages(self):
        self.wanted = [i for i in self.ulist.chosen() if i in self.back_to]
        if not self.wanted: return self.tell('Mark something that was updated before: ' + ', '.join(self.have[i]['title'] if i in self.have else i for i in self.back_to))
        if self.ask('Put the version before the last update back?\n\n' + '\n'.join(self.have[i]['title'] for i in self.wanted)): self.undoing = True; self.start()
    def leave_store(self):
        self.marked = self.ulist.chosen(); make = [i.removeprefix(self.BUILD) for i in self.marked if i.startswith(self.BUILD)]; self.wanted = [i for i in self.marked if not i.startswith(self.BUILD)]
        if not self.marked: return self.tell('Nothing is marked.')
        journal.write(', '.join(self.marked), 'CHOSEN: ')
        if make != self.make: self.make = make; self.recomps = None; self.ids = []
        self.go() if make else self.start()
    def page_recomps(self):
        e = [e for e, _ in self.packs if e['id'] in self.make]
        self.title_('Where are your arcade games?', 'The recomps are built on this PC from your own files, about 2 minutes a game on a fast PC, 10 or more on a slow one.' + (' Building needs WSL, the Linux part of Windows. If it is not there yet, the installer explains each step and what Windows will ask, before it starts.' if cards.WIN else '') + ''.join(f"\n{x['title']}: {x['needs']}" for x in e if x.get('needs')))
        self.rsum = ttk.Label(self.body, wraplength=int(740 * self.k), justify='left'); self.rsum.pack(side='bottom', anchor='w'); b = ttk.Frame(self.body); b.pack(side='bottom', fill='x', pady=6)
        self.rlist = Checks(self.body, ('Game', ''), self.rcount, 10); self.rlist.pack(fill='both', expand=True)
        self.rbuttons = [ttk.Button(b, text=t, command=c) for t, c in (('Add a folder with arcade games ...', self.more), ('All', lambda: self.rlist.every(True)), ('None', lambda: self.rlist.every(False)))]; [x.pack(side='left', padx=(0, 6)) for x in self.rbuttons]
        self.rfill() if self.recomps is not None else self.rsum.configure(text='Add the folder your arcade games are in. Folders inside it are searched too.')
    def rcount(self): n = len(self.rlist.chosen()); self.rsum.configure(text='\n'.join([f'{n} chosen' if n else f'{len(self.recomps)} found. Mark the ones you want.'] * bool(self.recomps) + self.said))
    def rfill(self):
        st = packs.status(self.card['mount']); word = {'update': 'newer version', 'on the card': 'on the card'}
        self.rlist.fill([(i, t, word.get(st.get(i), ''), i in self.ids or st.get(i) == 'update') for i, t in self.recomps]); self.rcount()
    def more(self):
        d = filedialog.askdirectory(parent=self, title='The folder with your arcade games (a folder window shows no files: that is normal)', mustexist=True)
        if d: self.folders = (self.folders or []) + [os.path.normpath(d)]; self.search(self.folders[-1])
    def search(self, added):
        """looks through all folders again; says what the added one brought, or why nothing in it can be used"""
        before = {i for i, _ in self.recomps or []}; self.ids = self.rlist.chosen(); [b.state(['disabled']) for b in self.rbuttons]
        def ready(): [b.state(['!disabled']) for b in self.rbuttons]
        def done(r):
            ready(); self.recomps, self.said, self.zips = r
            if not {i for i, _ in self.recomps} - before: self.said = [f'No {"more " if before else ""}game that can be built was found in {added}.'] + self.said + packs.seen([added], self.said)
            journal.write(', '.join(t for _, t in self.recomps) or 'nothing', f'FOUND in {added}: '); journal.write('\n'.join(self.said), 'SAID: '); self.rfill()
        self.run(lambda say: packs.find(self.kit, self.folders, say, self.make), done, lambda why: (ready(), why and self.tell(why)), 'Looking for games that can be built (some minutes on a slow card) ...')
    def leave_recomps(self):
        self.ids = self.rlist.chosen()
        if not self.ids: return self.tell('No games are marked yet. Click the ones you want in the list.' if self.recomps else 'Add the folder with your arcade games first, or go back and take the mark off the recomps.')
        journal.write(', '.join(self.ids), 'CHOSEN: '); free = __import__('shutil').disk_usage(self.card['mount']).free; need = packs.room(self.zips, self.ids) + sum(self.have[i]['room'] for i in self.wanted)
        if need > free: return self.tell(f'The card is too full: about {gb(need)} are needed and {gb(free)} are free. Mark fewer games, or make room on the card.')
        self.permission(self.start)
    def page_update(self):
        now, new, l = self.news; up = raupdate.is_newer(now, new); t = {i: n for _, i, n, _ in cores.known()}; card = self.card['mount']; back = raupdate.can_go_back(card)
        self.title_('Update RetroArch', (f'RetroArch {new} is out, the card has {now}.' if up else f'RetroArch itself is up to date ({now}).') + ((' 1 emulator has a newer version.' if len(l) == 1 else f' {len(l)} emulators have a newer version.') if l else ' The emulators are up to date.') + ' What you mark is built on this PC: RetroArch takes some minutes, an emulator one minute or much more. Newer is not always faster on the box, so the versions on the card now are kept there and you can go back.')
        self.ulist = Checks(self.body, ('Newer versions', ''), lambda: self.usum.configure(text=f'{len(self.ulist.chosen())} chosen'), 9); self.usum = ttk.Label(self.body); self.ulist.fill(([('retroarch', f'RetroArch {new}', 'the program itself', True)] if up else []) + [(i, t.get(i, i), i, False) for i in l]); self.ulist.pack(fill='both', expand=True); b = ttk.Frame(self.body); b.pack(fill='x', pady=6); self.back_ra = False
        for x, c in (('All', lambda: self.ulist.every(True)), ('None', lambda: self.ulist.every(False))): ttk.Button(b, text=x, command=c).pack(side='left', padx=(0, 6))
        if back: ttk.Button(b, text='Go back to the versions before the last update', command=self.undo).pack(side='left', padx=(14, 0))
        self.usum.pack(anchor='w'); self.ulist.changed(); self.next.configure(text='Update')
    def undo(self):
        if self.ask('Put the RetroArch versions from before the last update back on the card?'): self.back_ra = True; self.start()
    def leave_update(self):
        self.ids = self.ulist.chosen()
        if not self.ids: return self.tell('Nothing is marked.')
        self.permission(self.start)
    def page_check(self):
        self.title_('Is this right?', 'Nothing has been written yet.'); files = I.plan(self.base, self.ra, self.crt_files if self.crt else None); need = I.needed(files, sum(e['patched_size'] for e in self.pack.values()), self.copy); have = self.disk['size'] - 16 * 10**6 if self.disk else __import__('shutil').disk_usage(self.card['mount']).free
        g = ttk.Frame(self.body); g.pack(fill='x', pady=8); d = self.disk; where = f"{d['model'] or 'no name'}, {gb(d['size'])}, {', '.join(d['mounts']) or d['name']}" if d else f"{self.card['label'] or self.card['model'] or 'no name'}, {gb(self.card['size'])}, {self.card['mount']}"
        for n, (a, b) in enumerate((('Original card', self.original), ('New card', where), ('Firmware', ', '.join(sorted(self.pack)) + ' (known)'), ('Screen', 'CRT TV or 15 kHz monitor: CRT versions of MAME 2010 and RetroArch' if self.crt else 'VGA monitor or HDMI: normal MAME 2010 and RetroArch'), ('Games', text(self.copy) if self.copy else 'none'), ('RetroArch', f"{len(self.ra)} emulator{'s' * (len(self.ra) != 1)}, {'ready-made' if self.build_ra is None else 'RetroArch and the emulators are updated' if self.build_ra else 'RetroArch itself is updated'}"), ('Space', f'{gb(need)} needed, {gb(have)} there'))):
            ttk.Label(g, text=a, font=('TkDefaultFont', 10, 'bold')).grid(row=n, column=0, sticky='nw', pady=4, padx=(0, 20)); ttk.Label(g, text=b, wraplength=int(580 * self.k), justify='left').grid(row=n, column=1, sticky='w', pady=4)
        self.typed = tk.StringVar(); self.next.configure(text='Write the card')
        if need > have: ttk.Label(self.body, text='The new card is too small. Go back and choose fewer games, or a bigger card.', style='Red.TLabel').pack(anchor='w', pady=8); self.next.state(['disabled'])
        elif d:
            if cards.WIN: ttk.Label(self.body, text='After "Write the card", Windows asks once if this app may make changes to your device. The app is python.exe, a part of this installer (publisher: unknown). Windows only lets an administrator format a card. Click Yes. If you click No, nothing is erased.', wraplength=int(740 * self.k), justify='left').pack(anchor='w', pady=(6, 0))
            f = ttk.Frame(self.body); f.pack(anchor='w', pady=10); ttk.Label(f, text=f"EVERYTHING on the new card will be erased. To allow that, type its name, {d['name']}:", style='Red.TLabel').pack(side='left'); ttk.Entry(f, textvariable=self.typed, width=12).pack(side='left', padx=8)
            t = lambda *a: self.next.state(['!disabled' if self.typed.get().strip().lower() == d['name'].lower() else 'disabled']); self.typed.trace_add('write', t); t()
    def leave_check(self): self.start()
    def start_page(self): self.start()
    def page_work(self):
        self.title_({'new': 'Making the kiwilaser card', 'games': 'Copying the games', 'update': 'Updating RetroArch', 'store': 'Bringing the card up to date', 'repair': 'Repairing the card', 'screen': 'Changing the card'}[self.job]); self.head = ttk.Label(self.body, text='Starting ...'); self.head.pack(anchor='w', pady=(8, 2)); f = ttk.Frame(self.body); f.pack(fill='x'); self.bar = ttk.Progressbar(f, maximum=100, mode='indeterminate'); self.bar.pack(side='left', fill='x', expand=True); self.percent = ttk.Label(f, width=6, anchor='e'); self.percent.pack(side='right'); self.bar.start(12)
        self.line = ttk.Label(self.body, foreground=GREY); self.line.pack(anchor='w', pady=2); f = ttk.Frame(self.body); f.pack(fill='both', expand=True, pady=6); s = ttk.Scrollbar(f); s.pack(side='right', fill='y'); self.text = tk.Text(f, height=10, wrap='word', state='disabled', relief='flat', bg='white', yscrollcommand=s.set); s.configure(command=self.text.yview); self.text.pack(fill='both', expand=True)
        self.next.pack_forget(); self.back.configure(text='Stop', command=self.halt)
    def halt(self):
        if self.ask('Stop now? The card will not be finished.', default='no'): self.stop = True; self.back.state(['disabled']); self.head.configure(text='Stopping ...'); cards.WIN and threading.Thread(target=wsl.stop, daemon=True).start()
    def start(self):
        self.show('work'); self.good = False; self.left = []; cache = I.CACHE
        def f(say):
            t = self.card['mount'] if self.card else None; o = self.original
            if self.job == 'repair': I.put_back(t, say); return 'The card is repaired.'
            if self.job == 'screen': I.change_screen(t, self.crt, self.base, self.crt_files, cache, say, home=self.kit); return 'The card is now for a ' + ('CRT TV (alpha versions).' if self.crt else 'normal monitor.')
            if self.job == 'games': I.add_games(o, t, self.copy, say); return 'The games are on the card.'
            if self.job == 'store' and self.undoing: [updates.go_back(i, t, say) for i in self.wanted]; return 'The earlier versions are back.'
            run = wsl.runner(say) if cards.WIN else self.linux(say); work = os.path.join(cache, 'retroarch')
            if self.job == 'store':
                done = updates.install([self.have[i] for i in self.wanted], t, cache, say) if self.wanted else []; self.left += [self.have[i]['title'] for i in self.wanted if i not in done]
                if self.ids:
                    try: made = I.add_cps2(self.kit, packs.gather(self.zips, self.ids, os.path.join(cache, 'cps2-roms')), self.ids, t, os.path.join(cache, 'cps2'), say, run=run); self.left += [n for i, n in packs.titles(self.ids) if i not in made]; done += made
                    except (*KNOWN, OSError) as e:      # what was copied before is fine without them
                        if not done: raise
                        say(f'NOT built (recomps): {e}'); self.left.append('recomps')
                if not done: raise cards.CardError('Nothing could be put on the card. It is unchanged.')
                return 'The card is up to date.'
            if self.job == 'new':
                if not t: say('Formatting the card ...'); t = erase.fat32(self.disk, o)
                if self.have is None: self.offer(say)      # the newest menu, RetroArch, MAME ... go on a new card at once
                I.install(o, t, self.base, self.url, cache, say, copy=self.copy, ra=self.ra, crt=self.crt_files if self.crt else None, patched=self.patched, have=self.have); self.good = True
            if self.job == 'update' and self.back_ra: raupdate.go_back(t, say); return 'The earlier versions are back.'
            if self.job == 'update':
                l = [i for i in self.ids if i != 'retroarch']; done = I.add_ra(self.ra_kit, l, t, work, say, run=run, ra='retroarch' in self.ids); bad = [i for i in self.ids if i not in done]
                if not done: raise cards.CardError('Nothing could be built. The card is unchanged.')
                self.left += bad; return 'RetroArch is updated.'
            if self.build_ra is not None:
                try: I.update_ra(self.ra_kit, t, work, say, ids=self.build_ra, original=o, run=run)
                except (*KNOWN, OSError) as e: say(f'NOT built (RetroArch): {e}'); self.left.append('RetroArch')      # the card itself is fine without it
            return 'The kiwilaser card is ready.'
        self.run(f, self.finished, self.broken, stoppable=True); self.back.state(['!disabled'])
    def linux(self, say):
        import subprocess
        def run(cmd, env=None):
            p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, errors='replace', start_new_session=True)
            try: [say.detail(l.strip()) for l in p.stdout if l.strip()]; return p.wait()
            except BaseException: os.killpg(p.pid, 15); raise
        return run
    def ended(self, t, colour): self.bar.stop(); self.head.configure(text=t, foreground=colour, font=('TkDefaultFont', 12, 'bold')); self.line.configure(text=''); self.back.configure(text='Back to the start', command=lambda: self.show('start')); self.next.configure(text='Close', command=self.destroy); self.back.pack_forget(); self.next.pack(side='right'); self.back.pack(side='right', padx=8)
    def finished(self, t):
        self.bar.configure(mode='determinate', value=100); self.percent.configure(text='100%'); self.ended(t + (' Without: ' + ', '.join(self.left) + ' (the reason is below).' if self.left else ''), '#3d7a12')
        if self.job == 'new': self.report('say', 'Take the card out of this PC with "Eject" first.\nPorts and recomps: "Store" on the first page adds them, now or later.\nPreview videos in the menu: click "Preview videos" at the bottom left.')
    def broken(self, why):
        self.bar.configure(mode='determinate', value=0); self.percent.configure(text='')
        t = 'The card is ready, but not everything was built.' if self.good else 'Stopped. The card is not finished.' if self.job == 'new' else 'Stopped.'; self.ended(t, '#a32020'); why and self.report('say', '\n' + why); self.report('say', 'To report this, click "Report a problem" at the bottom of the window.')
def main():
    if cards.WIN:
        import ctypes
        try: ctypes.windll.shcore.SetProcessDpiAwareness(1); ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('kiwilaser.installer')
        except Exception: pass
    c = os.path.join(HOME, 'changes'); e = os.environ.get; url = e('KIWILASER_URL') or (pathlib.Path(c).as_uri() if os.path.isdir(c) else '')
    a = App(e('KIWILASER_BASE') or os.path.join(HOME, 'base'), e('KIWILASER_CPS2') or os.path.join(HOME, 'packs'), e('KIWILASER_RA') or os.path.join(HOME, 'ra-kit'), url, e('KIWILASER_CRT'))
    if not os.path.isdir(a.base) or not os.path.isdir(a.crt_files) or not url: a.withdraw(); a.tell('The installer is not complete. Please unpack the whole zip file into a folder first, then start it from there.'); return 1
    a.mainloop(); return 0
if __name__ == '__main__':
    v = selfupdate.best()
    if v and not os.environ.get('KIWILASER_RUNS'):
        try: new = selfupdate.took_over(selfupdate.launch(v), v)
        except OSError: new = False
        if new: sys.exit(0)      # otherwise this version, at once
    sys.exit(main())
