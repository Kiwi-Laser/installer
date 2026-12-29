#!/usr/bin/env python3
"""make-home.py APP_FOLDER: remembers what the published full installer has inside (APP_FOLDER = its app/ folder): home-changes.txt (stock files it knows) and
home-parts.json (versions of the parts of the card). publish-catalog.py compares with them. Run it after a new full installer was published, and raise HOME there."""
import json, os, sys
A, H = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); k = json.load(open(A + '/changes/index.json'))['files']; p = json.load(open(A + '/parts.json'))
with open(H + '/home-changes.txt', 'w') as f: f.write('# The stock files (MD5) that the published full installer knows (make-home.py). The small update brings the changes for all newer ones.\n' + ''.join(m + '\n' for m in sorted(k)))
with open(H + '/home-parts.json', 'w') as f: json.dump({i: {kind: e['version'] for kind, e in d.items()} for i, d in p.items()}, f, indent=1)
print(len(k), 'stock files,', len(p), 'parts')
