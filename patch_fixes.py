import io, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()
fails = []

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        fails.append("%s (x%d)" % (tag, n)); return
    s = s.replace(old, new, 1); print("[OK] " + tag)

# 1) exec ?????????? walkDir ? ????????? ??????? = ???? ???
rep('G.cmdAt=now;flash(cmd);\n  if(cmd==="back"){goBack();}',
    'G.cmdAt=now;flash(cmd);G.walkDir=null;\n  if(cmd==="back"){goBack();}',
    "exec clears walkDir")

# 2) ?????? "????" ? 3-4 ??????? ?????? 5-7.5
rep('var LV=[{c:9,r:11,w:2,t:7.5},{c:11,r:13,w:2,t:7},{c:13,r:15,w:3,t:6.5},{c:15,r:17,w:4,t:6},{c:17,r:19,w:5,t:5.5}];',
    'var LV=[{c:9,r:11,w:2,t:4.0},{c:11,r:13,w:2,t:3.8},{c:13,r:15,w:3,t:3.5},{c:15,r:17,w:4,t:3.2},{c:17,r:19,w:5,t:3.0}];',
    "scare timer 3-4s")

# 3) levelWin ?????? portal.mp3, ?? win.mp3
rep('G.phase="win";G.winT=0;S.play("win",1);',
    'G.phase="win";G.winT=0;S.play("portal",1);',
    "levelWin -> portal")

# 4) finale ?????? ?????? win.mp3 (?? praise)
rep('if(!S.play("praise",1))S.play("win",.9);',
    'S.play("win",1);',
    "finale -> win only")

if fails:
    print("[FATAL] " + "; ".join(fails)); sys.exit(2)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] patched")