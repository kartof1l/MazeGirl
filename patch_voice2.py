import io, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()
fails = []

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        fails.append("%s (found %d)" % (tag, n)); return
    s = s.replace(old, new, 1); print("[OK] " + tag)

def splice(start, end, new, tag):
    global s
    i = s.find(start); j = s.find(end)
    if i < 0 or j < 0 or j <= i:
        fails.append(tag + " anchors"); return
    s = s[:i] + new + s[j:]; print("[OK] " + tag)

# --- new voice lines in the sound pool ---
rep('["help",["girl_help.mp3","girl_alt.mp3"]],["praise",["praise.mp3"]]],',
    '["help",["girl_help.mp3","girl_alt.mp3"]],["praise",["praise.mp3"]],\n'
    '["understand",["understand.mp3","understand.wav"]],["thanks",["thanks.mp3","thanks.wav"]]],',
    "understand/thanks sounds")

# --- command queue state ---
rep('hist:[],lastDir:0,mode:"play",',
    'hist:[],lastDir:0,cmdQueue:[],walkDir:null,mode:"play",',
    "queue state")
rep('G.hist=[];G.lastDir=0;G.mode="play";G.den=null;G.path=[];G.wolves=[];',
    'G.hist=[];G.lastDir=0;G.mode="play";G.den=null;G.path=[];G.wolves=[];\n'
    '  G.cmdQueue.length=0;G.walkDir=null;',
    "queue reset on new maze")
rep('G.mode="scare";G.den=den;G.scareT=G.scareMax;G.girl.scared=1;',
    'G.mode="scare";G.den=den;G.scareT=G.scareMax;G.girl.scared=1;\n  G.walkDir=null;G.cmdQueue.length=0;',
    "scare clears queue")
rep('G.mode="run";G.girl.scared=0;G.girl.runT=1;G.girl.sad=penalty?1:0;',
    'G.mode="run";G.girl.scared=0;G.girl.runT=1;G.girl.sad=penalty?1:0;\n  G.walkDir=null;G.cmdQueue.length=0;',
    "run clears queue")

# --- longer wolf sleep so a child can cross safely ---
rep('if(den){den.coolUntil=performance.now()+6000;}',
    'if(den){den.coolUntil=performance.now()+rn(10000,15000);}',
    "wolf cooldown 10-15s")

# --- exec becomes a queue feeder (no dropped repeats) ---
splice('function exec(cmd,src){', 'function flash(cmd){',
r'''var DIRI={up:0,right:1,down:2,left:3};
function exec(cmd,src){
  if(G.phase!=="play")return;
  var now=performance.now();
  if(cmd==="run"){if(G.mode==="scare"&&now-G.cmdAt>200){G.cmdAt=now;doRun(false);}return;}
  G.walkDir=null;flash(cmd);
  if(G.cmdQueue.length<14)G.cmdQueue.push({c:cmd,wall:false});
}
function execWall(cmd){
  if(G.phase!=="play")return;
  G.walkDir=null;flash(cmd);
  if(G.cmdQueue.length<14)G.cmdQueue.push({c:cmd,wall:true});
}
function pumpQueue(){
  if(G.phase!=="play"||G.mode!=="play"||G.girl.mv)return;
  var q=G.cmdQueue.shift();
  if(!q)return;
  if(q.wall){G.walkDir=DIRI[q.c];return;}
  if(q.c==="back")goBack();
  else if(q.c==="fwd")step(G.lastDir,{});
  else step(DIRI[q.c],{});
}
function heartsBurst(){
  for(var i=0;i<10;i++)G.parts.push({t:"heart",x:G.girl.px,y:G.girl.py-G.cs*.2,
    vx:rr(-70,70),vy:rr(-150,-50),life:1.1,max:1.1,r:rr(4,8)});
}
''', "exec/queue pump")

# --- step returns success, supports silent ---
splice('function step(d,back){', 'function goBack(){',
r'''function step(d,o){
  o=o||{};
  if(d==null)return false;
  var x=G.girl.x,y=G.girl.y;
  if(!inb(x+DX[d],y+DY[d])||wall(x,y,d)){
    G.girl.dir=d;G.shake=Math.max(G.shake,3);S.play("bump",.6);
    if(!o.silent)toast(L.wall,true);
    for(var i=0;i<6;i++)G.parts.push({t:"leaf",x:cellX(x)+DX[d]*G.cs*.42,y:cellY(y)+DY[d]*G.cs*.42,
      vx:rr(-40,40)-DX[d]*50,vy:rr(-60,10)-DY[d]*50,life:.5,max:.5,r:rr(2,4)});
    return false;
  }
  var nx=x+DX[d],ny=y+DY[d];
  G.girl.dir=d;G.lastDir=d;
  G.girl.mv={fx:cellX(x),fy:cellY(y),tx:cellX(nx),ty:cellY(ny),t:0,dur:.2,nx:nx,ny:ny,back:!!o.back};
  S.play("step",.55);
  for(var j=0;j<4;j++)G.parts.push({t:"dust",x:cellX(x),y:cellY(y)+G.cs*.2,vx:rr(-24,24),vy:rr(-16,4),life:.35,max:.35,r:rr(1.5,3.4)});
  return true;
}
''', "step rewrite")

rep('  step(d,true);\n}', '  step(d,{back:true});\n}', "goBack opts")

# --- drain queue / autowalk every frame ---
rep('  if(G.mode==="scare"){\n    G.scareT-=dt;',
    '  if(!G.girl.mv&&G.phase==="play"&&G.mode==="play"){\n'
    '    if(G.walkDir!=null){if(!step(G.walkDir,{silent:true}))G.walkDir=null;}\n'
    '    else pumpQueue();\n  }\n'
    '  if(G.mode==="scare"){\n    G.scareT-=dt;',
    "queue pump in update")

# --- voice parser: repeats, counts, "do konca", praise, one "ponyala" per phrase ---
splice('function setHeard(txt,final){', 'function lev1(a,b){',
r'''function setHeard(txt,final){
  var t=String(txt||"").trim();if(!t)return;
  G.heard=t;$("hTxt").textContent=t;
  var r=matchAll(t);
  var now=performance.now();
  if(!final){
    var lc=r.cmds.length?r.cmds[r.cmds.length-1]:null;
    if(lc&&lc.c==="run"&&G.mode==="scare"&&now-V.lock>340){V.lock=now;exec("run","voice");}
    return;
  }
  if(now-V.lock<240)return;
  V.lock=now;
  var pushed=0;
  for(var i=0;i<r.cmds.length;i++){
    var o=r.cmds[i];
    if(o.c==="run"){exec("run","voice");pushed++;continue;}
    if(o.wall){execWall(o.c);pushed++;continue;}
    for(var k=0;k<o.n;k++){exec(o.c,"voice");pushed++;}
  }
  if(r.praise){if(!S.play("thanks",1))S.play("praise",.8);heartsBurst();}
  if(pushed)setTimeout(function(){if(!S.play("understand",1))S.play("safe",.5);},140);
}
var NUMW={};
NUMW["\u043e\u0434\u0438\u043d"]=1;NUMW["\u043e\u0434\u043d\u0430"]=1;NUMW["\u043e\u0434\u043d\u043e"]=1;
NUMW["\u0434\u0432\u0430"]=2;NUMW["\u0434\u0432\u0435"]=2;NUMW["\u043f\u0430\u0440\u0430"]=2;
NUMW["\u0442\u0440\u0438"]=3;NUMW["\u0447\u0435\u0442\u044b\u0440\u0435"]=4;NUMW["\u043f\u044f\u0442\u044c"]=5;
NUMW["\u0448\u0435\u0441\u0442\u044c"]=6;NUMW["\u0441\u0435\u043c\u044c"]=7;NUMW["\u0432\u043e\u0441\u0435\u043c\u044c"]=8;
NUMW["\u0434\u0435\u0432\u044f\u0442\u044c"]=9;NUMW["\u0434\u0435\u0441\u044f\u0442\u044c"]=10;
var PRAISEW={};
PRAISEW["\u043c\u043e\u043b\u043e\u0434\u0435\u0446"]=1;PRAISEW["\u0441\u043f\u0430\u0441\u0438\u0431\u043e"]=1;
PRAISEW["\u0443\u043c\u043d\u0438\u0446\u0430"]=1;PRAISEW["\u0431\u043b\u0430\u0433\u043e\u0434\u0430\u0440\u044e"]=1;
PRAISEW["\u0445\u043e\u0440\u043e\u0448\u0430\u044f"]=1;
var SKIPW={};
SKIPW["\u0440\u0430\u0437"]=1;SKIPW["\u0440\u0430\u0437\u0430"]=1;SKIPW["\u0440\u0430\u0437\u044b"]=1;
SKIPW["\u0448\u0430\u0433\u0430"]=1;SKIPW["\u0448\u0430\u0433\u043e\u0432"]=1;SKIPW["\u043a\u043b\u0435\u0442\u043a\u0438"]=1;
SKIPW["\u043a\u043b\u0435\u0442\u043e\u043a"]=1;
function numOf(w){
  if(/^\d+$/.test(w))return cl(parseInt(w,10),1,10);
  return NUMW[w]||0;
}
function cmdOf(w){
  var map=[["run",["\u0431\u0435\u0433\u0438","\u0431\u0435\u0436\u0430\u0442\u044c","\u0443\u0431\u0435\u0433\u0430\u0439","\u0431\u0435\u0433\u0438\u0442\u0435","\u0431\u044b\u0441\u0442\u0440\u0435\u0435"]],
    ["back",["\u043d\u0430\u0437\u0430\u0434","\u0432\u0435\u0440\u043d\u0438\u0441\u044c","\u0432\u0435\u0440\u043d\u0443\u0442\u044c\u0441\u044f","\u043e\u0431\u0440\u0430\u0442\u043d\u043e"]],
    ["fwd",["\u0434\u0430\u043b\u044c\u0448\u0435","\u0432\u043f\u0435\u0440\u0435\u0434","\u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0430\u0439","\u0438\u0434\u0438"]],
    ["left",["\u0432\u043b\u0435\u0432\u043e","\u043d\u0430\u043b\u0435\u0432\u043e","\u043b\u0435\u0432\u0435\u0435"]],
    ["right",["\u0432\u043f\u0440\u0430\u0432\u043e","\u043d\u0430\u043f\u0440\u0430\u0432\u043e","\u043f\u0440\u0430\u0432\u0435\u0435"]],
    ["up",["\u0432\u0432\u0435\u0440\u0445","\u0432\u044b\u0448\u0435"]],
    ["down",["\u0432\u043d\u0438\u0437","\u043d\u0438\u0436\u0435"]]];
  for(var j=0;j<map.length;j++){
    var arr=map[j][1];
    for(var k=0;k<arr.length;k++){
      var w2=arr[k];
      if(w===w2)return map[j][0];
      if(w2.length>=4&&Math.abs(w.length-w2.length)<=1&&lev1(w,w2))return map[j][0];
    }
  }
  return null;
}
function matchAll(t){
  var s=t.toLowerCase().replace(/\u0451/g,"\u0435").replace(/[^\u0430-\u044fa-z0-9 ]/g," ").replace(/\s+/g," ").trim();
  var res={cmds:[],praise:false};
  if(!s)return res;
  var ws=s.split(" ");
  var pend=0,wall=false;
  for(var i=0;i<ws.length;i++){
    var w=ws[i];
    if(PRAISEW[w]){res.praise=true;continue;}
    if(w==="\u0434\u043e"||w==="\u043a\u043e\u043d\u0446\u0430"||w==="\u0434\u043e\u043a\u043e\u043d\u0446\u0430"){wall=true;continue;}
    if(SKIPW[w])continue;
    var n=numOf(w);
    if(n){pend=n;continue;}
    var c=cmdOf(w);
    if(!c)continue;
    var cnt=0;
    if(pend){cnt=pend;pend=0;}
    else{
      var j=i+1;
      if(j<ws.length&&SKIPW[ws[j]])j++;
      if(j<ws.length){var m2=numOf(ws[j]);if(m2){cnt=m2;i=j;}}
    }
    if(!cnt)cnt=1;
    cnt=cl(cnt,1,10);
    if(wall){res.cmds.push({c:c,n:1,wall:true});wall=false;}
    else res.cmds.push({c:c,n:cnt,wall:false});
  }
  if(wall&&res.cmds.length)res.cmds[res.cmds.length-1].wall=true;
  return res;
}
''', "voice parser v2")

if fails:
    print("[FATAL] not applied: " + "; ".join(fails)); sys.exit(2)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched")