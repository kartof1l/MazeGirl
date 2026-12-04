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
    s = s.replace(old, new, 1)
    print("[OK] " + tag)

def splice(start, end, new, tag):
    global s
    i = s.find(start); j = s.find(end)
    if i < 0 or j < 0 or j <= i:
        fails.append(tag + " anchors"); return
    s = s[:i] + new + s[j:]
    print("[OK] " + tag)

# 1) bigger mazes, more wolves
rep('var LV=[{c:7,r:9,w:1,t:7.5},{c:9,r:11,w:2,t:7},{c:11,r:13,w:2,t:6.5},{c:13,r:15,w:3,t:6},{c:15,r:17,w:4,t:5.5}];',
    'var LV=[{c:9,r:11,w:2,t:7.5},{c:11,r:13,w:2,t:7},{c:13,r:15,w:3,t:6.5},{c:15,r:17,w:4,t:6},{c:17,r:19,w:5,t:5.5}];',
    "bigger LV")

# 2) allow smaller cells so big mazes still fit
rep('G.cs=cl(Math.min(aw/G.cols,ah/G.rows),16,60);',
    'G.cs=cl(Math.min(aw/G.cols,ah/G.rows),12,60);',
    "cell size min 12")

# 3) voice: no double fire (partials only display + urgent run)
rep('  if(now-G.cmdAt<330)return;', '  if(now-G.cmdAt<180)return;', "exec cooldown")

splice('function setHeard(txt,final){', 'function lev1(a,b){',
r'''function setHeard(txt,final){
  var t=String(txt||"").trim();if(!t)return;
  G.heard=t;$("hTxt").textContent=t;
  var all=matchAll(t);
  if(!all.length)return;
  var now=performance.now();
  if(!final){
    if(all[all.length-1]==="run"&&G.mode==="scare"&&now-V.lock>340){V.lock=now;exec("run","voice");}
    return;
  }
  if(now-V.lock<240)return;
  V.lock=now;
  for(var i=0;i<all.length;i++)(function(c,k){setTimeout(function(){exec(c,"voice");},k*240);})(all[i],i);
}
function matchAll(t){
  var s=t.toLowerCase().replace(/\u0451/g,"\u0435").replace(/[^\u0430-\u044fa-z0-9 ]/g," ").replace(/\s+/g," ").trim();
  if(!s)return [];
  var ws=s.split(" ");
  var map=[["run",["\u0431\u0435\u0433\u0438","\u0431\u0435\u0436\u0430\u0442\u044c","\u0443\u0431\u0435\u0433\u0430\u0439","\u0431\u0435\u0433\u0438\u0442\u0435","\u0431\u044b\u0441\u0442\u0440\u0435\u0435"]],
    ["back",["\u043d\u0430\u0437\u0430\u0434","\u0432\u0435\u0440\u043d\u0438\u0441\u044c","\u0432\u0435\u0440\u043d\u0443\u0442\u044c\u0441\u044f","\u043e\u0431\u0440\u0430\u0442\u043d\u043e"]],
    ["fwd",["\u0434\u0430\u043b\u044c\u0448\u0435","\u0432\u043f\u0435\u0440\u0435\u0434","\u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0430\u0439","\u0438\u0434\u0438"]],
    ["left",["\u0432\u043b\u0435\u0432\u043e","\u043d\u0430\u043b\u0435\u0432\u043e","\u043b\u0435\u0432\u0435\u0435"]],
    ["right",["\u0432\u043f\u0440\u0430\u0432\u043e","\u043d\u0430\u043f\u0440\u0430\u0432\u043e","\u043f\u0440\u0430\u0432\u0435\u0435"]],
    ["up",["\u0432\u0432\u0435\u0440\u0445","\u0432\u044b\u0448\u0435"]],
    ["down",["\u0432\u043d\u0438\u0437","\u043d\u0438\u0436\u0435"]]];
  var out=[];
  for(var i=0;i<ws.length;i++){
    for(var j=0;j<map.length;j++){
      var arr=map[j][1],hit=false;
      for(var k=0;k<arr.length;k++){
        var w=arr[k];
        if(ws[i]===w){hit=true;break;}
        if(w.length>=4&&Math.abs(ws[i].length-w.length)<=1&&lev1(ws[i],w)){hit=true;break;}
      }
      if(hit){if(out[out.length-1]!==map[j][0])out.push(map[j][0]);break;}
    }
  }
  return out;
}
''', "voice dedupe + multi-command")

# 4) wolves re-arm after a cooldown instead of staying cleared forever
rep('terr:terr,cleared:false,', 'terr:terr,coolUntil:0,', "den coolUntil")
rep('if(den&&!den.cleared)triggerScare(den);',
    'if(den&&performance.now()>den.coolUntil)triggerScare(den);', "scare re-arm check")
rep('if(den){den.cleared=true;}', 'if(den){den.coolUntil=performance.now()+6000;}', "escape sets cooldown")

# 5) territory floor reads as danger zone
splice('    if(terr&&den&&!den.cleared){', '    ctx.fillStyle=g;ctx.fillRect(px,py,cs+.5,cs+.5);',
r'''    if(terr&&den){
      if(performance.now()>den.coolUntil){g.addColorStop(0,"#93505c");g.addColorStop(1,"#6f3848");}
      else{g.addColorStop(0,"#c9c2a6");g.addColorStop(1,"#aea78d");}
    }
    else{g.addColorStop(0,"#f4dcae");g.addColorStop(1,"#e6c996");}
''', "danger floor tint")

# 6) paw prints, thorns, den mound with glowing eyes on every territory cell
splice('    var den2=G.terr[key(x2,y2)];', '  var w=cs*.17;',
r'''    var den2=G.terr[key(x2,y2)];
    if(!den2)continue;
    var armed2=performance.now()>den2.coolUntil;
    var cx2=cellX(x2),cy2=cellY(y2);
    ctx.fillStyle=armed2?"rgba(38,14,20,.55)":"rgba(70,70,58,.35)";
    for(var b2=0;b2<2;b2++){
      var ox2=(b2?.18:-.16)*cs, oy2=(b2?.1:.26)*cs;
      ctx.beginPath();ctx.ellipse(cx2+ox2,cy2+oy2,cs*.055,cs*.042,0,0,TAU);ctx.fill();
      for(var toe2=0;toe2<3;toe2++){ctx.beginPath();
        ctx.arc(cx2+ox2+(toe2-1)*cs*.035,cy2+oy2-cs*.05,cs*.02,0,TAU);ctx.fill();}
    }
    if(armed2){
      ctx.strokeStyle="rgba(122,40,54,.85)";ctx.lineWidth=Math.max(1,cs*.05);ctx.lineCap="round";
      for(var th2=0;th2<3;th2++){
        var ax2=cx2+(th2-1)*cs*.26, ay2=cy2-cs*.3;
        ctx.beginPath();ctx.moveTo(ax2,ay2+cs*.16);ctx.lineTo(ax2-cs*.06,ay2);
        ctx.moveTo(ax2,ay2+cs*.16);ctx.lineTo(ax2+cs*.07,ay2-cs*.02);ctx.stroke();
      }
    }
    if(x2===den2.x&&y2===den2.y){
      ctx.fillStyle="#5b4636";ctx.beginPath();ctx.ellipse(cx2,cy2+cs*.1,cs*.34,cs*.22,0,Math.PI,TAU);ctx.fill();
      ctx.fillStyle="#241610";ctx.beginPath();ctx.ellipse(cx2,cy2+cs*.12,cs*.2,cs*.13,0,Math.PI,TAU);ctx.fill();
      ctx.fillStyle="#e8dcc8";
      ctx.beginPath();ctx.ellipse(cx2-cs*.3,cy2+cs*.3,cs*.09,cs*.035,-.4,0,TAU);ctx.fill();
      ctx.beginPath();ctx.ellipse(cx2+cs*.3,cy2+cs*.32,cs*.08,cs*.03,.5,0,TAU);ctx.fill();
      if(armed2){
        var gl2=.5+.5*Math.sin(t*.006+x2);
        ctx.fillStyle="rgba(255,82,82,"+(.45+gl2*.45)+")";
        ctx.beginPath();ctx.arc(cx2-cs*.06,cy2+cs*.07,cs*.035,0,TAU);ctx.fill();
        ctx.beginPath();ctx.arc(cx2+cs*.06,cy2+cs*.07,cs*.035,0,TAU);ctx.fill();
      }
    }
  }
''', "territory markers")

# 7) wolves: armed pacing / hunting / sleeping states
rep('''  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    for(var j=0;j<d.wolves.length;j++)drawWolf(d.wolves[j],!d.cleared&&(G.mode==="scare"||G.mode==="run")&&G.den===d,t,G.cs);}''',
    '''  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    var armed=performance.now()>d.coolUntil;
    var hunting=armed&&G.den===d&&(G.mode==="scare"||G.mode==="run");
    for(var j=0;j<d.wolves.length;j++)drawWolf(d.wolves[j],hunting,!armed,t,G.cs);}''',
    "wolf states in render")

splice('function drawWolf(w,hunt,t,cs){', 'function drawGirl(t){',
r'''function drawWolf(w,hunt,sleep,t,cs){
  var x=w.px,y=w.py,s=cs/44;
  var bob=sleep?0:Math.sin(t*.006+w.ph)*(hunt?2.2:1.4);
  ctx.save();ctx.translate(x,y+bob+(sleep?3:0));ctx.scale(s,s*(sleep?.9:1));
  ctx.fillStyle="rgba(3,12,13,.4)";ctx.beginPath();ctx.ellipse(0,15,17,5,0,0,TAU);ctx.fill();
  var face=(G.girl.px>x)?1:-1;ctx.scale(face,1);
  ctx.strokeStyle="#4a5a63";ctx.lineWidth=6;ctx.lineCap="round";
  ctx.beginPath();ctx.moveTo(-13,2);ctx.quadraticCurveTo(-24,-2,-22,-11+Math.sin(t*.01+w.ph)*(sleep?1:3));ctx.stroke();
  ctx.fillStyle=sleep?"#4e5f69":"#5b6d78";ctx.beginPath();ctx.ellipse(0,3,16,11,0,0,TAU);ctx.fill();
  ctx.fillStyle="#43535c";
  ctx.beginPath();ctx.ellipse(-6,12,4,4,0,0,TAU);ctx.fill();
  ctx.beginPath();ctx.ellipse(7,12,4,4,0,0,TAU);ctx.fill();
  ctx.fillStyle=sleep?"#5b6d78":"#6b7f8a";ctx.beginPath();ctx.ellipse(11,-6,10,9,0,0,TAU);ctx.fill();
  ctx.fillStyle="#4a5a63";
  ctx.beginPath();ctx.moveTo(5,-13);ctx.lineTo(7,-23);ctx.lineTo(13,-14);ctx.closePath();ctx.fill();
  ctx.beginPath();ctx.moveTo(15,-14);ctx.lineTo(19,-23);ctx.lineTo(21,-12);ctx.closePath();ctx.fill();
  ctx.fillStyle="#8b9ea8";ctx.beginPath();ctx.ellipse(19,-2,7,5,0,0,TAU);ctx.fill();
  ctx.fillStyle="#22303a";ctx.beginPath();ctx.arc(24,-3,2.1,0,TAU);ctx.fill();
  if(hunt){
    ctx.fillStyle="#ff5252";
    ctx.beginPath();ctx.ellipse(12,-8,2.6,2.2,0,0,TAU);ctx.fill();
    ctx.beginPath();ctx.ellipse(18,-8,2.2,2,0,0,TAU);ctx.fill();
    ctx.fillStyle="rgba(255,82,82,.35)";ctx.beginPath();ctx.arc(13,-8,5.5,0,TAU);ctx.fill();
    ctx.fillStyle="#fff6e6";
    ctx.beginPath();ctx.moveTo(16,2);ctx.lineTo(18,6);ctx.lineTo(20,2);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(21,2);ctx.lineTo(23,6);ctx.lineTo(25,2);ctx.closePath();ctx.fill();
  }else if(sleep){
    ctx.strokeStyle="#22303a";ctx.lineWidth=1.6;
    ctx.beginPath();ctx.arc(12,-8,2.4,.15*Math.PI,.85*Math.PI);ctx.stroke();
    ctx.beginPath();ctx.arc(18,-8,2.2,.15*Math.PI,.85*Math.PI);ctx.stroke();
  }else{
    ctx.fillStyle="#ffb020";
    ctx.beginPath();ctx.ellipse(12,-8,2.3,2,0,0,TAU);ctx.fill();
    ctx.beginPath();ctx.ellipse(18,-8,2,1.8,0,0,TAU);ctx.fill();
    ctx.fillStyle="#22303a";
    ctx.beginPath();ctx.arc(12.4,-8,1,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(18.3,-8,.9,0,TAU);ctx.fill();
  }
  ctx.restore();
  if(sleep){
    ctx.fillStyle="rgba(157,196,182,"+(.4+.3*Math.sin(t*.004+w.ph))+")";
    ctx.font="900 "+Math.max(8,cs*.2)+"px Nunito,sans-serif";ctx.textAlign="center";
    ctx.fillText("z",x+cs*.28,y-cs*.3-Math.sin(t*.002+w.ph)*3);
  }
}
''', "drawWolf rewrite")

if fails:
    print("[FATAL] not applied: " + "; ".join(fails)); sys.exit(2)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched: bigger maze, no voice dupes, visible wolf territory, re-arming wolves")