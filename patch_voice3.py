import os, io, re, sys
BASE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(BASE, "game_source.py")
if not os.path.isfile(src):
    print("[FATAL] game_source.py not found"); sys.exit(2)
s = io.open(src, encoding="utf-8").read()

# ??????????? HTML-??????? (????? r"""...""" ??? """...""")
m = re.search(r'HTML\s*=\s*r?"""(.*?)"""', s, re.S)
if not m:
    print("[FATAL] HTML literal not found"); sys.exit(3)
H = m.group(1)
changes = 0

def sub(old, new, tag):
    global H, changes
    if old in H:
        H = H.replace(old, new, 1); changes += 1
        print("[OK] " + tag)
        return True
    print("[--] " + tag + " (not found)")
    return False

def rxsub(pat, repl, tag):
    global H, changes
    H2, n = re.subn(pat, repl, H, count=1)
    if n:
        H = H2; changes += 1; print("[OK] " + tag)
    else:
        print("[--] " + tag + " (pattern miss)")

# 1) cmdQueue ? ????????? G
rxsub(r'G=\{phase:"start"',
      r'G={cmdQueue:[],walkDir:null,phase:"start"',
      "G.cmdQueue state")

# 2) wall fwd uses lastDir  (????? ??????? G.walkDir=DIRI[q.c] ??? ???????)
rxsub(r'if\(\s*q\.wall\s*\)\s*\{\s*G\.walkDir\s*=\s*[^;]+;',
      r'if(q.wall){G.walkDir=(q.c==="fwd"?G.lastDir:DIRI[q.c]);',
      "wall fwd uses lastDir")

# 3) pumpQueue + arrive ???????? ???
rxsub(r'function arrive\(\)\s*\{',
      r'var DIRI={up:0,right:1,down:2,left:3};\n'
      r'function pumpQueue(){\n'
      r'  if(!G.cmdQueue.length||G.girl.mv)return;\n'
      r'  var top=G.cmdQueue[0];\n'
      r'  var d=(top.c==="fwd"?G.lastDir:(DIRI[top.c]!=null?DIRI[top.c]:G.lastDir));\n'
      r'  if(top.wall){\n'
      r'    if(step(d,{silent:true})){/* next frame pumpQueue again */}\n'
      r'    else G.cmdQueue.shift();\n'
      r'    return;\n'
      r'  }\n'
      r'  var ok=step(d);\n'
      r'  if(!ok){G.cmdQueue.shift();return;}\n'
      r'  top.n--; if(top.n<=0)G.cmdQueue.shift();\n'
      r'}\n'
      r'function arrive(){',
      "pumpQueue injected")

# arrive -> ??????? pumpQueue ? ?????
rxsub(r'function arrive\(\)\s*\{([^}]*?)\}',
      lambda m: 'function arrive(){'+m.group(1)+' pumpQueue();}',
      "arrive -> pumpQueue")

# 4) ? update() ???????? pumpQueue
rxsub(r'if\(!G\.girl\.mv&&G\.phase==="play"&&G\.mode==="play"\)\s*Listen\.auto\(\);',
      r'if(!G.girl.mv&&G.phase==="play"){pumpQueue();if(G.mode!=="listen")Listen.auto();}',
      "update pumpQueue tick")

# 5) crash-proof frame: ???????? update/render ? try/catch
rxsub(r'function frame\(now\)\s*\{\s*var dt=([^\n]+)\n\s*update\(dt\);\s*render\(\s*([^)]+)\s*\);\s*requestAnimationFrame\(frame\);\s*\}',
      r'function frame(now){var dt=\1\n'
      r'  try{update(dt);}catch(e){if(!window.__uf){window.__uf=1;console.error(e);__boot("UPDATE: "+(e.stack||e));}}\n'
      r'  try{render(\2);}catch(e){if(!window.__ur){window.__ur=1;console.error(e);__boot("RENDER: "+(e.stack||e));}}\n'
      r'  requestAnimationFrame(frame);\n}',
      "crash-proof frame")

# 6) matchAll: ????????? ????? + "?? ?????"
rxsub(r'var best=null;\s*\n\s*var thr=S\.strict',
      r'''var match=(function(){
  var NUM={"\\u043e\\u0434\\u0438\\u043d":1,"\\u043e\\u0434\\u043d\\u0430":1,"\\u0434\\u0432\\u0430":2,"\\u0434\\u0432\\u0435":2,
           "\\u0442\\u0440\\u0438":3,"\\u0447\\u0435\\u0442\\u044b\\u0440\\u0435":4,"\\u043f\\u044f\\u0442\\u044c":5,
           "\\u0448\\u0435\\u0441\\u0442\\u044c":6,"\\u0441\\u0435\\u043c\\u044c":7,"\\u0432\\u043e\\u0441\\u0435\\u043c\\u044c":8,
           "\\u0434\\u0435\\u0432\\u044f\\u0442\\u044c":9,"\\u0434\\u0435\\u0441\\u044f\\u0442\\u044c":10};
  var PRAISE={"\\u043c\\u043e\\u043b\\u043e\\u0434\\u0435\\u0446":1,"\\u0443\\u043c\\u043d\\u0438\\u0446\\u0430":1,
              "\\u0441\\u043f\\u0430\\u0441\\u0438\\u0431\\u043e":1,"\\u0431\\u043b\\u0430\\u0433\\u043e\\u0434\\u0430\\u0440\\u044e":1,
              "\\u0445\\u043e\\u0440\\u043e\\u0448\\u043e":1,"\\u043e\\u0442\\u043b\\u0438\\u0447\\u043d\\u043e":1};
  var DIRW={"\\u0432\\u043b\\u0435\\u0432\\u043e":"left","\\u043d\\u0430\\u043b\\u0435\\u0432\\u043e":"left",
            "\\u0432\\u043f\\u0440\\u0430\\u0432\\u043e":"right","\\u043d\\u0430\\u043f\\u0440\\u0430\\u0432\\u043e":"right",
            "\\u0432\\u0432\\u0435\\u0440\\u0445":"up","\\u0432\\u043d\\u0438\\u0437":"down",
            "\\u0434\\u0430\\u043b\\u044c\\u0448\\u0435":"fwd","\\u0432\\u043f\\u0435\\u0440\\u0435\\u0434":"fwd",
            "\\u043d\\u0430\\u0437\\u0430\\u0434":"back","\\u0432\\u0435\\u0440\\u043d\\u0438\\u0441\\u044c":"back"};
  return function(txt){
    var toks=norm(txt).split(/\\s+/).filter(Boolean);
    var out=[],pend=1,wall=false,pr=false;
    for(var i=0;i<toks.length;i++){
      var t=toks[i];
      if(t==="\\u0434\\u043e"||t==="\\u043a\\u043e\\u043d\\u0446\\u0430"||t==="\\u0434\\u043e\\u043a\\u043e\\u043d\\u0446\\u0430"){wall=true;continue;}
      if(t==="\\u0440\\u0430\\u0437"||t==="\\u0440\\u0430\\u0437\\u0430"||t==="\\u0448\\u0430\\u0433\\u0430"||t==="\\u0448\\u0430\\u0433\\u043e\\u0432"){continue;}
      if(PRAISE[t]){pr=true;continue;}
      if(NUM[t]!==undefined){pend=NUM[t];continue;}
      if(/^\\d+$/.test(t)){pend=Math.max(1,Math.min(10,parseInt(t,10)));continue;}
      if(DIRW[t]){out.push({c:DIRW[t],n:pend,wall:wall});pend=1;wall=false;}
    }
    if(wall&&out.length)out[out.length-1].wall=true;
    return {cmds:out,praise:pr};
  };
})();
var best=null;\n  var thr=S.strict''',
      "matchAll with numbers + do-konca + praise")

# 7) verdict: ?????????? cmds ? ??????? + ???????
rxsub(r'if\(best\.ok\)\{\s*this\.fails=0;\s*setLine\([^)]+\);\s*logHeard\([^)]+\);\s*(?:var\s+wasAuto[^;]+;)?\s*acceptWord\(\);\s*(?:if\(wasAuto\)Listen\.end\(\);)?\}',
      r'''if(best.ok){this.fails=0;setLine(best.text,"ok",L.tagOk);
    logHeard(best.text,target,true,"");var wasAuto=Listen.mode==="auto";
    acceptWord();if(wasAuto)Listen.end();}
  var mm=match(txt);
  if(mm.cmds.length){for(var qi=0;qi<mm.cmds.length;qi++){if(G.cmdQueue.length<20)G.cmdQueue.push(mm.cmds[qi]);}}
  if(mm.praise){toast(L.wellDone,false);Snd.full();}''',
      "verdict -> enqueue movement cmds + praise")

if not changes:
    print("[FATAL] nothing patched - source layout unexpected"); sys.exit(4)

# ?????????? ???????
s2 = s[:m.start(1)] + H + s[m.end(1):]
io.open(src, "w", encoding="utf-8", newline="\n").write(s2)
print("[OK] game_source.py rewritten (%d changes)" % changes)