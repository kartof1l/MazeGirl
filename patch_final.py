import io, os, re, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()
done = []

def block(name):
    i = s.find("function %s(){" % name)
    if i < 0: return None
    j = s.find("\nfunction ", i + 12)
    if j < 0: j = len(s)
    return i, j

# 1) levelWin: portal instead of win
b = block("levelWin")
if b:
    i, j = b; seg = s[i:j]
    seg2 = seg.replace('S.play("win",1)', 'S.play("portal",1)', 1)
    if seg2 != seg: s = s[:i] + seg2 + s[j:]; done.append("levelWin -> portal")

# 2) finale: win only
b = block("finale")
if b:
    i, j = b; seg = s[i:j]
    seg2 = re.sub(r'if\(!S\.play\("praise",1\)\)S\.play\("win",\.9\);', 'S.play("win",1);', seg)
    if seg2 == seg:
        seg2 = re.sub(r'S\.play\("praise"[^;]*;', 'S.play("win",1);', seg, count=1)
    if seg2 != seg: s = s[:i] + seg2 + s[j:]; done.append("finale -> win only")

# 3) praise.mp3 only on molodets/spasibo
new_pr = 'if(r.praise){if(!S.play("praise",1))S.play("thanks",.8);heartsBurst();}'
s2 = re.sub(r'if\(r\.praise\)\{if\(!S\.play\("thanks",1\)\)S\.play\("praise",\.8\);heartsBurst\(\);\}', new_pr, s, count=1)
if s2 != s: s = s2; done.append("praise on molodets")

# 4) scare timer 3-4 s per level
newLV = ('var LV=[{c:9,r:11,w:2,t:4.0},{c:11,r:13,w:2,t:3.8},{c:13,r:15,w:3,t:3.5},'
         '{c:15,r:17,w:4,t:3.2},{c:17,r:19,w:5,t:3.0}];')
s2 = re.sub(r'var LV=\[.*?\];', newLV, s, count=1, flags=re.S)
if s2 != s: s = s2; done.append("scare timer 3-4s")

# 5) "do konca" only if the phrase really contains do/konca
old_wall = 'if(o.wall){execWall(o.c);pushed++;continue;}'
new_wall = ('if(o.wall){if(/\\u0434\\u043e|\\u043a\\u043e\\u043d\\u0446\\u0430/.test(t)){execWall(o.c);pushed++;continue;}'
            'for(var ww=0;ww<o.n;ww++){exec(o.c,"voice");pushed++;}continue;}')
if old_wall in s:
    s = s.replace(old_wall, new_wall, 1); done.append("wall only with real do-konca")

# 6) easy mode: glowing breadcrumb path to the exit
helpers = '''function bfsPath(){
  if(G.diff!=="easy"||!G.cells.length){G.solPath=null;return;}
  var sx=G.girl.x,sy=G.girl.y,ex=G.exit.x,ey=G.exit.y;
  if(sx===ex&&sy===ey){G.solPath=[];return;}
  var prev=new Int32Array(G.cols*G.rows);for(var z=0;z<prev.length;z++)prev[z]=-1;
  var q=[sy*G.cols+sx];prev[q[0]]=q[0];var head=0,found=false;
  while(head<q.length){
    var cur=q[head++],cx=cur%G.cols,cy=(cur/G.cols)|0;
    if(cx===ex&&cy===ey){found=true;break;}
    for(var d=0;d<4;d++){
      if(wall(cx,cy,d))continue;
      var nx=cx+DX[d],ny=cy+DY[d],ni=ny*G.cols+nx;
      if(prev[ni]!==-1)continue;
      prev[ni]=cur;q.push(ni);
    }
  }
  if(!found){G.solPath=null;return;}
  var path=[],c2=ey*G.cols+ex;
  while(c2!==(sy*G.cols+sx)){path.push(c2);c2=prev[c2];}
  path.reverse();G.solPath=path;
}
function drawHintPath(t){
  if(!G.solPath||!G.solPath.length)return;
  var pulse=.30+.22*Math.sin(t*.004);
  for(var i=0;i<G.solPath.length;i++){
    var c=G.solPath[i],cx=c%G.cols,cy=(c/G.cols)|0;
    ctx.fillStyle="rgba(255,217,74,"+(pulse*(1-i/G.solPath.length*.55))+")";
    ctx.beginPath();ctx.arc(cellX(cx),cellY(cy),G.cs*.085,0,TAU);ctx.fill();
  }
  ctx.fillStyle="rgba(255,217,74,"+Math.min(1,pulse+.25)+")";
  ctx.beginPath();ctx.arc(cellX(G.exit.x),cellY(G.exit.y),G.cs*.15,0,TAU);ctx.fill();
}
'''
anchor = "function render(t){"
if anchor in s and "bfsPath" not in s:
    s = s.replace(anchor, helpers + anchor, 1); done.append("bfs + hint path added")
old_pump = "    else pumpQueue();\n  }"
new_pump = "    else pumpQueue();\n    if(G.diff===\"easy\")bfsPath();\n  }"
if old_pump in s and "bfsPath();" not in s.split("function bfsPath")[0] if "function bfsPath" in s else True:
    if old_pump in s:
        s = s.replace(old_pump, new_pump, 1); done.append("recompute path each idle frame")
old_draw = "if(G.cells.length){drawMaze(t);drawGates(t);}"
new_draw = "if(G.cells.length){drawMaze(t);drawHintPath(t);drawGates(t);}"
if old_draw in s:
    s = s.replace(old_draw, new_draw, 1); done.append("draw hint path")

if not done:
    print("[FATAL] nothing applied"); sys.exit(2)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] applied: " + "; ".join(done))