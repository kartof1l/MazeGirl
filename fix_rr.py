import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

anchor = "function rn(a,b){return a+Math.random()*(b-a);}"
if anchor not in s:
    print("[FATAL] rn() not found"); raise SystemExit(2)

replacement = anchor + "\nfunction rr(a,b){return rn(a,b);}"
if "function rr(" in s:
    print("[OK] rr already defined")
else:
    s = s.replace(anchor, replacement, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("[OK] added rr(a,b) as alias for rn(a,b)")