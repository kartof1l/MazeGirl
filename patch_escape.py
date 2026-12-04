import io, os, sys, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

# 1) Add missing finishEscape function after rescue function
anchor = 'function rescue(){\n  if(G.phase!=="play")return;'
if anchor not in s:
    print("[FATAL] cannot find rescue function anchor")
    sys.exit(2)

finish_escape = '''function finishEscape(){
  G.phase="play";
  G.den=null;
  G.wolves=[];
  G.girl.scared=0;
  G.girl.runT=0;
  G.girl.sad=0;
  nextLevel();
}

'''

# Find where to insert (after rescue function closes)
i = s.find(anchor)
j = s.find('\n}\n', i)
if j < 0:
    print("[FATAL] cannot find end of rescue function")
    sys.exit(2)

s = s[:j+3] + finish_escape + s[j+3:]
print("[OK] added finishEscape function")

# 2) Wrap frame loop in try-catch to prevent black screen on errors
old_frame = '''function frame(now){var dt=Math.min(.05,(now-last)/1000);last=now;
  update(dt);render(now/1000);requestAnimationFrame(frame);}'''

new_frame = '''function frame(now){var dt=Math.min(.05,(now-last)/1000);last=now;
  try{update(dt);}catch(e){console.error("[update]",e);}
  try{render(now/1000);}catch(e){console.error("[render]",e);}
  requestAnimationFrame(frame);}'''

if old_frame in s:
    s = s.replace(old_frame, new_frame, 1)
    print("[OK] wrapped frame loop in try-catch")
else:
    print("[WARN] frame loop pattern not found, skipping")

# 3) Ensure rn function is available (it should be, but let's verify)
if 'function rn(a,b){return a+Math.random()*(b-a);}' not in s:
    print("[WARN] rn function not found, adding it")
    # Add it near other math helpers
    anchor2 = 'function cl(v,a,b){return v<a?a:v>b?b:v;}'
    if anchor2 in s:
        s = s.replace(anchor2, anchor2 + '\nfunction rn(a,b){return a+Math.random()*(b-a);}', 1)
        print("[OK] added rn function")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched")