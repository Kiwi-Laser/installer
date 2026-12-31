"""videos.py ES-FOLDER: the lists in roms_kiwilaser/* play the videos in movies/ too. A line that already says videos=yes or videos=no is left alone; Ports play videos anyway."""
import sys
p = sys.argv[1] + '/systems.txt'; out = []; n = 0
for l in open(p, encoding='utf-8').read().split('\n'):
    f = [x.strip() for x in l.split(';')]
    if not l.lstrip().startswith('#') and len(f) == 6 and f[2].startswith('roms_kiwilaser/') and f[2] != 'roms_kiwilaser/scripts' and not any(o.startswith('videos=') for o in f[5].split()): l = l.rstrip() + ' videos=yes'; n += 1
    out.append(l)
open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out)); print(f'videos on for {n} lists')
def one(f, a, b):
    q = f'{sys.argv[1]}/{f}'; s = open(q, encoding='utf-8').read(); assert s.count(a) == 1, (f, s.count(a), a); open(q, 'w', encoding='utf-8', newline='\n').write(s.replace(a, b))
if n:      # the guides say the same
    one('systems.txt', 'default yes, but no for the roms_kiwilaser/* emulator lists, except Ports)', 'every list here has yes; write no to turn a list off)')
    i = 'look for previews in movies/ for this system (default yes; no for the roms_kiwilaser/* emulator\n   lists except Ports).  OpenBOR has videos=yes.'
    one('HOW-IT-WORKS.txt', i, 'look for previews in movies/ for this system (every list has them on;\n   without the option a roms_kiwilaser/* emulator list has none).')
