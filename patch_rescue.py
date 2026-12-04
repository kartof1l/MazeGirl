import io, os, sys, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

# 1. Fix finishEscape to clear runner
old_escape = r'''function finishEscape\(\){
  var g=G\.girl;
  for\(var i=0;i<24;i\+\+\)G\.parts\.push\(\{t:"conf",x:g\.px,y:g\.py-40,
    vx:rn\(-60,60\),vy:rn\(-150,-30\),life:rn\(\.8,1\.4\),max:1\.4,r:rn\(3,6\),
    c:\["#4bf2a1","#ffd94a","#ff4fa3"\]\[ri\(0,2\)\],rot:0,vr:0\}\);
  S\.play\("safe",1\);
  toast\(L\.escaped,false\);
  G\.mode="play";
  G\.path\.length=0;
  G\.den=null;
\}'''

new_escape = '''function finishEscape(){
  if(G.mode!=="run")return;
  var g=G.girl;
  for(var i=0;i<24;i++)G.parts.push({t:"conf",x:g.px,y:g.py-40,
    vx:rn(-60,60),vy:rn(-150,-30),life:rn(.8,1.4),max:1.4,r:rn(3,6),
    c:["#4bf2a1","#ffd94a","#ff4fa3"][ri(0,2)],rot:0,vr:0});
  S.play("safe",1);
  toast(L.escaped,false);
  G.mode="play";
  G.path.length=0;
  G.runner=null;
  G.den=null;
  G.scareT=0;
  $("banner").classList.remove("show");
  $("runBtn").classList.remove("hot");
}'''

s = re.sub(old_escape, new_escape, s)
print("[OK] finishEscape fixed (clears runner and prevents double-call)")

# 2. Add runner cleanup check in update loop
old_update = r'''    if\(R\.x<-G\.cs\*1\.5\){nextLevel\(\);return;\}'''
new_update = '''    if(R.x<-G.cs*1.5||!G.runner){nextLevel();return;}'''
s = re.sub(old_update, new_update, s)
print("[OK] runner cleanup check added")

# 3. Ensure nextLevel properly clears rescue state
old_next = r'''function nextLevel\(\){
  if\(G\.phase!=="rescue"\)return;
  G\.level\+\+;G\.puddle=cl\(G\.puddle\+\.22,0,1\);G\.runner=null;queueState\(\);'''
new_next = '''function nextLevel(){
  if(G.phase!=="rescue")return;
  G.level++;G.puddle=cl(G.puddle+.22,0,1);
  G.runner=null;G.mode="play";G.path.length=0;G.scareT=0;
  $("banner").classList.remove("show");$("runBtn").classList.remove("hot");
  queueState();'''
s = re.sub(old_next, new_next, s)
print("[OK] nextLevel properly clears rescue state")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched with rescue fixes")