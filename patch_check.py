import os, io
BASE = os.path.dirname(os.path.abspath(__file__))
build = os.path.join(BASE, "build_launcher.py")
s = io.open(build, "r", encoding="utf-8").read()
old = 'try:\n    exec(code, {"__name__": "__main__"})\n    print("[OK] launcher.py syntax valid")\nexcept Exception as e:\n    print("[FATAL] launcher.py:", e); sys.exit(2)'
new = 'try:\n    exec(code, {"__name__": "__check__", "__file__": "launcher.py"})\n    print("[OK] launcher.py syntax valid")\nexcept Exception as e:\n    print("[FATAL] launcher.py:", e); sys.exit(2)'
if old in s:
    s = s.replace(old, new, 1)
    io.open(build, "w", encoding="utf-8").write(s)
    print("[OK] patched build_launcher.py")
else:
    print("[--] build_launcher.py already patched or structure changed")