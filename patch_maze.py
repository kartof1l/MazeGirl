import io, os, sys, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()
fails = []

def smart_rep(pattern, replacement, tag, flags=0):
    global s
    matches = list(re.finditer(pattern, s, flags))
    if len(matches) != 1:
        fails.append("%s (found %d)" % (tag, len(matches)))
        return
    m = matches[0]
    result = re.sub(pattern, replacement, s, count=1, flags=flags)
    s = result
    print("[OK] " + tag)

# 1. exec ?????????? walkDir (????? ?? ????????? ???????)
if "G.walkDir=null;" not in s or s.count("G.walkDir=null;") < 3:
    # ????????? walkDir=null ? exec ??? ??????? ??????
    smart_rep(
        r'(function exec\(cmd,src\)\{[^}]*?if\(cmd==="run"\)\{[^}]*?\}return;\})',
        r'\1\n  G.walkDir=null;',
        "exec resets walkDir",
        re.DOTALL
    )

# 2. ?????? ?????? 3-4 ???????
smart_rep(
    r'var LV=\[\{c:\d+,r:\d+,w:\d+,t:([0-9.]+)\}',
    lambda m: 'var LV=[{c:9,r:11,w:2,t:3.5}',
    "level 1 timer 3.5s"
)

# 3. levelWin ?????? portal, ?? win
if 'G.phase="win";G.winT=0;S.play("win"' in s:
    s = s.replace(
        'G.phase="win";G.winT=0;S.play("win"',
        'G.phase="win";G.winT=0;S.play("portal"',
        1
    )
    print("[OK] levelWin -> portal")
else:
    print("[--] skip levelWin (already patched or different)")

# 4. finale ?????? win (?? praise)
if 'S.play("praise"' in s and 'finale' in s.lower():
    # ???? ? ??????? win ??? finale
    s = re.sub(
        r'(function (?:win|finale)\([^)]*\)\{[^}]*?)S\.play\("praise"',
        r'\1S.play("win"',
        s,
        count=1,
        flags=re.DOTALL
    )
    print("[OK] finale -> win")
else:
    print("[--] skip finale sound")

# 5. praise ?????? ?? "???????" (????????? ??? understand/thanks ????)
if "understand" not in s:
    fails.append("understand sound missing")
if "thanks" not in s:
    fails.append("thanks sound missing")

# 6. ????? ???? 10-15 ?????? ????? ??????
smart_rep(
    r'den\.coolUntil=performance\.now\(\)\+\d+;',
    'den.coolUntil=performance.now()+rn(10000,15000);',
    "wolf sleep 10-15s"
)

# 7. ????????? ??? finishEscape ??????????
if "function finishEscape()" not in s:
    fails.append("finishEscape function missing")
else:
    print("[OK] finishEscape exists")

# 8. ????????? ??? ??? ???????????? ?????? (partial ?? ???????? exec)
if "if(!final)" in s and "exec(" in s:
    # ?????????? ??? partial ?????? ?????????? ?????
    if re.search(r'if\(!final\)\{[^}]*exec\(', s, re.DOTALL):
        fails.append("partial calls exec (should not)")
    else:
        print("[OK] partial does not call exec")

if fails:
    print("[FATAL] " + "; ".join(fails))
    sys.exit(2)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched")