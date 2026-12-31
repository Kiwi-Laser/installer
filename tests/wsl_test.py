"""wsl.setup: when WSL2 cannot start (virtualization off) and WSL1 is used, the user is told what it costs and how to fix it."""
import io, os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import wsl

def run(v2_ok):
    calls = []; said = []
    d = tempfile.mkdtemp(); wsl.HOME = d
    class R(io.BytesIO):
        def __enter__(s): return s
        def __exit__(s, *a): pass
    wsl.urllib.request.urlopen = lambda *a, **k: R(b'x')
    wsl.SHA = __import__('hashlib').sha256(b'x').hexdigest()
    def fake(*a):
        calls.append(a)
        if a[0] == '--import': return (0, 'ok') if (a[-1] == '1' and not v2_ok) or (a[-1] == '2' and v2_ok) else (1, 'WSL2 is unable to start since virtualization is not enabled')
        return 0, ''
    wsl.wsl = fake; wsl.ready = lambda: False; wsl.there = lambda: True; wsl.names = lambda: []; wsl.script = lambda say, *a: 0
    wsl.setup(said.append)
    return calls, said

c, s = run(False)
assert [x[-1] for x in c if x[0] == '--import'] == ['2', '1'], c
assert any(m.startswith('NOTE') and 'wsl --unregister kiwilaser-build' in m for m in s), s
c, s = run(True)
assert [x[-1] for x in c if x[0] == '--import'] == ['2'], c
assert not any(m.startswith('NOTE') for m in s), s
print('wsl_test: OK')
