import os, io
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "build_launcher.py")
s = io.open(p, "r", encoding="utf-8").read()

old = 'ns = {}; exec(compile(text, OUT, "exec"), ns)'
new = 'ns = {"__file__": OUT}; exec(compile(text, OUT, "exec"), ns)'

if old in s:
    s = s.replace(old, new, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("[OK] patched build_launcher.py: added __file__ to exec context")
else:
    print("[OK] build_launcher.py already patched")