import os, io
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "game_source.py")

# ???? ???????? ????????? ? ????? ??????? ??????:
# - ??????? ????????, 5 ???????
# - 3 ???? ????? / ?? ????? / ??????? / ?????? ???? ???
# - ????? ???? 10-15 ??? ????? ?????? (? ?? ???????? ????????)
# - ??? ?????????: try/catch ? update+render, queue ??? ??????
# - ?????: portal ?? ???????, win ?? ?????, praise ?? ???????, understand ?? ??????

HTML = r'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>MazeGirl</title>
<script>
(function(){
  var P=8786,H=location.hostname||"127.0.0.1";
  try{var x=new XMLHttpRequest();x.open("GET","config.json",false);x.send(null);
    if(x.status>=200&&x.status<300){var c=JSON.parse(x.responseText);if(c&&c.wsPort)P=c.wsPort;}}catch(e){}
  var N=window.WebSocket;
  function W(u,p){var s=String(u);
    if(s.indexOf("ws://")===0||s.indexOf("wss://")===0){s="ws://"+H+":"+P+"/";}
    return (p===undefined)?new N(s):new N(s,p);}
  W.prototype=N.prototype;W.CONNECTING=0;W.OPEN=1;W.CLOSING=2;W.CLOSED=3;
  window.WebSocket=W;
})();
window.addEventListener("error",function(ev){try{console.error("[MazeGirl]",ev.message,ev.filename,ev.lineno);}catch(e){}});
</script>
<style>
:root{
--night:#06171a;--deep:#0b262a;--grove:#123a34;--surface:#16463c;--overlay:#0e2f2c;
--hedge:#2f7d4f;--hedge-lit:#57bd77;--sand:#f4dcae;--sand-dark:#dcbf8c;
--berry:#ff4fa3;--amber:#ffb020;--gold:#ffd94a;--danger:#ff5252;--mint:#4bf2a1;--sky:#46d8ff;
--warm:#fff6e6;--cool:#9dc4b6;--line:rgba(120,214,180,.22);
--sh:0 16px 40px rgba(2,10,10,.6);--footH:150px}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%}
body{background:var(--night);color:var(--warm);overflow:hidden;display:flex;flex-direction:column;
font-family:"Nunito","Segoe UI",system-ui,sans-serif;font-weight:800;letter-spacing:.2px}
button{font-family:inherit;font-weight:900;cursor:pointer;border:0;color:inherit}
.hud{display:flex;gap:9px;align-items:center;flex-wrap:wrap;padding:9px 12px;
background:linear-gradient(180deg,rgba(18,58,52,.96),rgba(6,23,26,.9));border-bottom:1px solid var(--line);z-index:20}
.brand{display:flex;align-items:center;gap:9px;padding:7px 14px 7px 10px;border-radius:999px;
background:linear-gradient(135deg,rgba(255,79,163,.26),rgba(255,176,32,.18)),var(--overlay);border:1px solid var(--line)}
.brand svg{width:28px;height:28px;filter:drop-shadow(0 0 7px rgba(255,79,163,.6))}
.brand b{display:block;font-size:14px;letter-spacing:.8px;line-height:1.1}
.brand i{font-style:normal;font-size:9px;color:var(--cool)}
.chips{display:flex;gap:7px;flex:1;min-width:200px;flex-wrap:wrap}
.chip{display:flex;align-items:center;gap:7px;padding:7px 12px;border-radius:13px;
background:var(--overlay);border:1px solid var(--line);font-size:10px;letter-spacing:1px;
text-transform:uppercase;color:var(--cool)}
.chip b{font-size:14px;letter-spacing:0;color:var(--warm);font-variant-numeric:tabular-nums}
.chip.warn{border-color:rgba(255,176,32,.55);box-shadow:0 0 14px rgba(255,176,32,.25)}
.hearts{display:flex;gap:3px}
.hp{width:13px;height:13px;background:var(--berry);clip-path:polygon(50% 100%,0 45%,0 20%,25% 0,50% 18%,75% 0,100% 20%,100% 45%);
filter:drop-shadow(0 0 5px rgba(255,79,163,.7));transition:.2s}
.hp.off{background:#2c4b45;filter:none;opacity:.6}
.tools{display:flex;gap:6px}
.tb{width:40px;height:40px;border-radius:12px;background:var(--overlay);border:1px solid var(--line);
display:grid;place-items:center;font-size:17px;transition:.15s}
.tb:hover{border-color:var(--mint);background:#1a5245;transform:translateY(-2px)}
.tb.on{border-color:var(--mint);box-shadow:0 0 13px rgba(75,242,161,.35)}
.tb.off{opacity:.5}
.tb.w{width:auto;padding:0 13px;font-size:12px;gap:6px}
.stage{position:relative;flex:1;min-height:0;overflow:hidden}
#stage{position:absolute;inset:0;display:block;touch-action:none}
.banner{position:absolute;left:50%;top:14px;transform:translate(-50%,-24px);z-index:12;
display:flex;align-items:center;gap:13px;padding:12px 20px;border-radius:19px;opacity:0;pointer-events:none;
background:linear-gradient(135deg,var(--danger),#c81f4a);color:#fff;box-shadow:0 16px 40px rgba(255,82,82,.45);
transition:.28s cubic-bezier(.2,1.4,.4,1);max-width:min(94%,560px)}
.banner.show{opacity:1;transform:translate(-50%,0)}
.banner .txt{font-size:clamp(15px,3.4vw,23px);letter-spacing:1px;line-height:1.15}
.banner .txt small{display:block;font-size:10px;letter-spacing:1.4px;opacity:.85;font-weight:800}
.ring{width:44px;height:44px;flex:0 0 auto;position:relative}
.ring svg{transform:rotate(-90deg)}
.ring b{position:absolute;inset:0;display:grid;place-items:center;font-size:14px}
.toast{position:absolute;left:50%;bottom:14px;transform:translate(-50%,14px);z-index:11;padding:9px 18px;
border-radius:14px;background:linear-gradient(135deg,var(--mint),var(--sky));color:#05201c;font-size:14px;
opacity:0;pointer-events:none;transition:.26s;box-shadow:0 12px 30px rgba(75,242,161,.35);text-align:center}
.toast.show{opacity:1;transform:translate(-50%,0)}
.toast.bad{background:linear-gradient(135deg,var(--amber),var(--danger));color:#2a0d02}
.foot{display:flex;gap:10px;align-items:stretch;padding:10px 12px;flex-wrap:wrap;
background:linear-gradient(0deg,rgba(18,58,52,.97),rgba(6,23,26,.9));border-top:1px solid var(--line);z-index:20}
.hear{width:236px;flex:0 0 auto;padding:9px 11px;border-radius:15px;background:#08211f;border:1px solid var(--line);
display:flex;flex-direction:column;gap:5px;transition:.2s}
.hear.live{border-color:var(--mint);box-shadow:0 0 15px rgba(75,242,161,.22)}
.hear .top{display:flex;align-items:center;gap:7px;font-size:9px;letter-spacing:1.1px;text-transform:uppercase;color:var(--cool)}
.dot{width:8px;height:8px;border-radius:50%;background:#3d6b60;flex:0 0 auto}
.dot.live{background:var(--mint);box-shadow:0 0 8px var(--mint);animation:bl 1.1s infinite}
@keyframes bl{50%{opacity:.35}}
.hear .txt{font-size:15px;color:var(--warm);min-height:20px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hear .cmd{font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--gold);min-height:14px}
.pad{flex:1;min-width:280px;display:grid;grid-template-columns:repeat(6,1fr);gap:7px}
.cb{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:9px 4px;
border-radius:15px;font-size:11.5px;letter-spacing:.4px;color:#06231d;transition:.13s;
background:linear-gradient(160deg,var(--gold),var(--amber));box-shadow:0 7px 18px rgba(255,176,32,.3)}
.cb u{font-style:normal;text-decoration:none;font-size:19px;line-height:1}
.cb:hover{filter:brightness(1.1);transform:translateY(-2px)}
.cb:active{transform:scale(.95)}
.cb.hit{animation:hit .4s}
@keyframes hit{0%{box-shadow:0 0 0 0 rgba(255,255,255,.85)}100%{box-shadow:0 0 0 16px rgba(255,255,255,0)}}
.cb.b1{background:linear-gradient(160deg,#7ef0c0,var(--mint));box-shadow:0 7px 18px rgba(75,242,161,.3)}
.cb.b2{background:linear-gradient(160deg,#8fe4ff,var(--sky));box-shadow:0 7px 18px rgba(70,216,255,.3)}
.run{width:170px;flex:0 0 auto;border-radius:16px;font-size:19px;letter-spacing:1.2px;color:#fff;
background:linear-gradient(160deg,#5a6f6a,#39514c);box-shadow:none;opacity:.55;transition:.16s}
.run.hot{background:linear-gradient(160deg,var(--danger),#b8143f);opacity:1;
box-shadow:0 0 30px rgba(255,82,82,.65);animation:rp .55s infinite}
@keyframes rp{50%{transform:scale(1.05)}}
.run.hot:hover{filter:brightness(1.12)}
.veil{position:fixed;inset:0;z-index:40;display:none;place-items:center;padding:16px;
background:radial-gradient(90% 80% at 50% 16%,rgba(18,58,52,.9),rgba(3,12,13,.96));backdrop-filter:blur(7px)}
.veil.show{display:grid}
.pnl{width:min(660px,100%);max-height:92vh;overflow:auto;padding:24px;border-radius:26px;
background:linear-gradient(160deg,rgba(22,70,60,.98),rgba(8,30,28,.98));border:1px solid var(--line);
box-shadow:0 30px 80px rgba(0,0,0,.7)}
.pnl h1{font-size:clamp(23px,4.6vw,33px);line-height:1.1;margin-bottom:8px;
background:linear-gradient(92deg,var(--gold),var(--berry) 55%,var(--sky));
-webkit-background-clip:text;background-clip:text;color:transparent}
.pnl p{font-size:13.5px;line-height:1.55;color:var(--cool);margin-bottom:13px}
.pnl p b{color:var(--warm)}
.steps{display:grid;gap:9px;margin-bottom:15px}
.st{display:flex;gap:11px;padding:11px 13px;border-radius:15px;background:#0c2b28;border:1px solid var(--line)}
.st i{flex:0 0 auto;width:29px;height:29px;border-radius:9px;display:grid;place-items:center;font-style:normal;
font-size:14px;background:linear-gradient(135deg,var(--berry),var(--amber));color:#2a0d02}
.st div{font-size:12.5px;line-height:1.45;color:var(--cool)}
.st div b{display:block;font-size:13.5px;color:var(--warm);margin-bottom:1px}
.diffs{display:flex;gap:7px;margin-bottom:15px;flex-wrap:wrap}
.diffs button{flex:1;min-width:100px;padding:10px;border-radius:13px;background:#0c2b28;color:var(--cool);
border:1px solid var(--line);font-size:12px}
.diffs button.on{background:linear-gradient(135deg,var(--mint),var(--sky));color:#05201c;border-color:transparent}
.rw{display:flex;gap:9px;flex-wrap:wrap}
.bb{flex:1;min-width:150px;padding:12px 10px;border-radius:15px;font-size:14px;color:#2a0d02;
background:linear-gradient(135deg,var(--gold),var(--amber));box-shadow:0 9px 22px rgba(255,176,32,.32)}
.bb:hover{filter:brightness(1.1);transform:translateY(-2px)}
.bb.pink{background:linear-gradient(135deg,var(--berry),#c81f7a);color:#fff;box-shadow:0 9px 22px rgba(255,79,163,.34)}
.bb.gh{background:#0c2b28;color:var(--warm);border:1px solid var(--line);box-shadow:none}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:15px}
.stat{padding:12px;border-radius:15px;background:#0c2b28;border:1px solid var(--line);text-align:center}
.stat b{display:block;font-size:23px;color:var(--gold);font-variant-numeric:tabular-nums}
.stat span{font-size:9px;letter-spacing:.9px;text-transform:uppercase;color:var(--cool)}
.medals{display:flex;gap:7px;justify-content:center;margin-bottom:14px;flex-wrap:wrap}
.med{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;font-size:21px;
border:1px solid rgba(255,217,74,.5);background:linear-gradient(135deg,rgba(255,217,74,.22),rgba(255,176,32,.06));
animation:pp .5s backwards}
@keyframes pp{from{transform:scale(0) rotate(-25deg);opacity:0}}
.pnl::-webkit-scrollbar{width:9px}
.pnl::-webkit-scrollbar-track{background:#071c1a;border-radius:9px}
.pnl::-webkit-scrollbar-thumb{border-radius:9px;border:2px solid #071c1a;background:linear-gradient(180deg,var(--mint),var(--berry))}
.pnl{scrollbar-width:thin;scrollbar-color:var(--mint) #071c1a}
@media (max-width:860px){
.hear{width:100%;order:3}.pad{grid-template-columns:repeat(3,1fr);order:1;min-width:0;width:100%}
.run{width:100%;order:2;padding:12px}.brand i{display:none}}
@media (max-width:520px){
.chip{padding:6px 9px;font-size:9px}.chip b{font-size:12px}
.tb.w span{display:none}.tb.w{width:40px;padding:0}}
</style>
</head>
<body>
<div class="hud">
  <div class="brand">
    <svg viewBox="0 0 32 32" aria-hidden="true">
      <defs><linearGradient id="bg1" x1="0" y1="0" x2="32" y2="32">
        <stop offset="0" stop-color="#ffd94a"/><stop offset=".55" stop-color="#ff4fa3"/><stop offset="1" stop-color="#46d8ff"/>
      </linearGradient></defs>
      <path d="M3 29V6h26v23" fill="none" stroke="url(#bg1)" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M9 29V13h7v8h7V10" fill="none" stroke="#57bd77" stroke-width="2.4" stroke-linecap="round"/>
      <circle cx="16" cy="25" r="3.4" fill="#ff4fa3"/><circle cx="15" cy="24.3" r=".8" fill="#fff6e6"/>
      <path d="M13 4l3-3 3 3" fill="none" stroke="#ffd94a" stroke-width="2.2" stroke-linecap="round"/>
    </svg>
    <div><b data-t="brand"></b><i data-t="tag"></i></div>
  </div>
  <div class="chips">
    <div class="chip"><span data-t="level"></span><b id="cLevel">1/5</b></div>
    <div class="chip"><span data-t="steps"></span><b id="cSteps">0</b></div>
    <div class="chip"><span data-t="time"></span><b id="cTime">0:00</b></div>
    <div class="chip" id="cHpWrap"><span data-t="hearts"></span><div class="hearts" id="cHp"></div></div>
  </div>
  <div class="tools">
    <button class="tb on" id="sndBtn" title="sound">&#128266;</button>
    <button class="tb off" id="micBtn" title="mic">&#127908;</button>
    <button class="tb w" id="newBtn">&#127793; <span data-t="newMaze"></span></button>
  </div>
</div>

<div class="stage" id="stageWrap">
  <canvas id="stage"></canvas>
  <div class="banner" id="banner">
    <div class="ring">
      <svg width="44" height="44"><circle cx="22" cy="22" r="18" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="5"/>
      <circle id="ringArc" cx="22" cy="22" r="18" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"
        stroke-dasharray="113" stroke-dashoffset="0"/></svg>
      <b id="ringNum">6</b>
    </div>
    <div class="txt"><small data-t="wolves"></small><span data-t="sayRun"></span></div>
  </div>
  <div class="toast" id="toast"></div>
</div>

<div class="foot">
  <div class="hear" id="hear">
    <div class="top"><span class="dot" id="hDot"></span><span id="hState" data-t="micOff"></span></div>
    <div class="txt" id="hTxt">&mdash;</div>
    <div class="cmd" id="hCmd"></div>
  </div>
  <div class="pad" id="pad">
    <button class="cb" data-c="left"><u>&#9664;</u><span data-t="left"></span></button>
    <button class="cb" data-c="up"><u>&#9650;</u><span data-t="up"></span></button>
    <button class="cb" data-c="down"><u>&#9660;</u><span data-t="down"></span></button>
    <button class="cb" data-c="right"><u>&#9654;</u><span data-t="right"></span></button>
    <button class="cb b1" data-c="back"><u>&#8617;</u><span data-t="back"></span></button>
    <button class="cb b2" data-c="fwd"><u>&#10145;</u><span data-t="fwd"></span></button>
  </div>
  <button class="run" id="runBtn" data-t="run"></button>
</div>

<div class="veil show" id="startVeil">
  <div class="pnl">
    <h1 data-t="sTitle"></h1>
    <p data-t="sLead"></p>
    <div class="steps">
      <div class="st"><i>1</i><div><b data-t="s1t"></b><span data-t="s1d"></span></div></div>
      <div class="st"><i>2</i><div><b data-t="s2t"></b><span data-t="s2d"></span></div></div>
      <div class="st"><i>3</i><div><b data-t="s3t"></b><span data-t="s3d"></span></div></div>
    </div>
    <div class="diffs" id="diffs">
      <button data-d="easy" data-t="easy"></button>
      <button class="on" data-d="normal" data-t="normal"></button>
      <button data-d="brave" data-t="brave"></button>
    </div>
    <div class="rw">
      <button class="bb pink" id="goMic"></button>
      <button class="bb gh" id="goNo"></button>
    </div>
  </div>
</div>

<div class="veil" id="winVeil">
  <div class="pnl" style="text-align:center">
    <h1 data-t="winTitle"></h1>
    <div class="medals" id="winMed"></div>
    <div class="stats">
      <div class="stat"><b id="wSteps">0</b><span data-t="steps"></span></div>
      <div class="stat"><b id="wTime">0:00</b><span data-t="time"></span></div>
      <div class="stat"><b id="wBrave">0</b><span data-t="bravery"></span></div>
    </div>
    <div class="rw"><button class="bb" id="nextBtn"></button><button class="bb gh" id="winNew"></button></div>
  </div>
</div>

<div class="veil" id="endVeil">
  <div class="pnl" style="text-align:center">
    <h1 data-t="finalTitle"></h1>
    <p data-t="finalLead"></p>
    <div class="medals" id="endMed"></div>
    <div class="stats">
      <div class="stat"><b id="eSteps">0</b><span data-t="steps"></span></div>
      <div class="stat"><b id="eTime">0:00</b><span data-t="time"></span></div>
      <div class="stat"><b id="eBrave">0</b><span data-t="bravery"></span></div>
    </div>
    <div class="rw"><button class="bb pink" id="againBtn"></button></div>
  </div>
</div>

<div class="veil" id="loseVeil">
  <div class="pnl" style="text-align:center">
    <h1 data-t="loseTitle"></h1>
    <p data-t="loseLead"></p>
    <div class="rw"><button class="bb" id="retryBtn"></button></div>
  </div>
</div>

<script>
"use strict";
var L={
brand:"\u041b\u0410\u0411\u0418\u0420\u0418\u041d\u0422",
tag:"\u043f\u043e\u043c\u043e\u0433\u0438 \u0434\u0435\u0432\u043e\u0447\u043a\u0435 \u0433\u043e\u043b\u043e\u0441\u043e\u043c",
level:"\u0423\u0440\u043e\u0432\u0435\u043d\u044c",steps:"\u0428\u0430\u0433\u0438",
time:"\u0412\u0440\u0435\u043c\u044f",hearts:"\u0421\u043c\u0435\u043b\u043e\u0441\u0442\u044c",
bravery:"\u0425\u0440\u0430\u0431\u0440\u043e\u0441\u0442\u044c",
newMaze:"\u041d\u043e\u0432\u044b\u0439",
left:"\u0412\u043b\u0435\u0432\u043e",right:"\u0412\u043f\u0440\u0430\u0432\u043e",
up:"\u0412\u0432\u0435\u0440\u0445",down:"\u0412\u043d\u0438\u0437",
back:"\u041d\u0430\u0437\u0430\u0434",fwd:"\u0414\u0430\u043b\u044c\u0448\u0435",
run:"\u0411\u0415\u0413\u0418!",
wolves:"\u0412\u041e\u041b\u041a\u0418!",
sayRun:"\u0421\u041a\u0410\u0416\u0418 \u0415\u0419: \u0411\u0415\u0413\u0418!",
exitL:"\u0412\u042b\u0425\u041e\u0414",enterL:"\u0412\u0425\u041e\u0414",
micOff:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u0432\u044b\u043a\u043b",
listen:"\u0421\u043b\u0443\u0448\u0430\u044e",noSrv:"\u041d\u0435\u0442 \u0441\u0432\u044f\u0437\u0438 \u0441 \u0441\u0435\u0440\u0432\u0435\u0440\u043e\u043c",
noModel:"\u041c\u043e\u0434\u0435\u043b\u044c \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430",
micNo:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u0435\u043d",
micOn:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u0432\u043a\u043b\u044e\u0447\u0451\u043d",
cmd:"\u041a\u043e\u043c\u0430\u043d\u0434\u0430: ",
sTitle:"\u0412\u044b\u0432\u0435\u0434\u0438 \u0434\u0435\u0432\u043e\u0447\u043a\u0443 \u0438\u0437 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u0430",
sLead:"\u0414\u0435\u0432\u043e\u0447\u043a\u0430 \u0432\u043e\u0448\u043b\u0430 \u0432 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0432\u043d\u0438\u0437\u0443 \u0438 \u043d\u0435 \u0437\u043d\u0430\u0435\u0442, \u043a\u0443\u0434\u0430 \u0438\u0434\u0442\u0438. \u0412\u044b\u0445\u043e\u0434 \u2014 \u043d\u0430\u0432\u0435\u0440\u0445\u0443. \u041b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0438 \u0432\u043e\u043b\u043a\u0438 \u043a\u0430\u0436\u0434\u044b\u0439 \u0440\u0430\u0437 \u043d\u043e\u0432\u044b\u0435.",
s1t:"\u0413\u043e\u0432\u043e\u0440\u0438 \u043d\u0430\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u0435",
s1d:"\u00ab\u0412\u043b\u0435\u0432\u043e\u00bb, \u00ab\u0432\u043f\u0440\u0430\u0432\u043e\u00bb, \u00ab\u0432\u0432\u0435\u0440\u0445\u00bb, \u00ab\u0432\u043d\u0438\u0437\u00bb \u2014 \u0438\u043b\u0438 \u043d\u0430\u0436\u043c\u0438 \u043a\u043d\u043e\u043f\u043a\u0443.",
s2t:"\u00ab\u0414\u0430\u043b\u044c\u0448\u0435\u00bb \u0438 \u00ab\u043d\u0430\u0437\u0430\u0434\u00bb",
s2d:"\u0414\u0430\u043b\u044c\u0448\u0435 \u2014 \u0448\u0430\u0433 \u0432 \u0442\u0443 \u0436\u0435 \u0441\u0442\u043e\u0440\u043e\u043d\u0443. \u041d\u0430\u0437\u0430\u0434 \u2014 \u0432\u0435\u0440\u043d\u0443\u0442\u044c\u0441\u044f \u043d\u0430 \u043f\u0440\u043e\u0448\u043b\u043e\u0435 \u043c\u0435\u0441\u0442\u043e.",
s3t:"\u0412\u043e\u043b\u043a\u0438 \u2014 \u043a\u0440\u0438\u0447\u0438 \u00ab\u0411\u0435\u0433\u0438!\u00bb",
s3d:"\u0417\u0430\u0439\u0434\u0451\u0442 \u043a \u0432\u043e\u043b\u043a\u0430\u043c \u2014 \u0438\u0441\u043f\u0443\u0433\u0430\u0435\u0442\u0441\u044f. \u0421\u043a\u0430\u0436\u0438 \u00ab\u0411\u0435\u0433\u0438!\u00bb, \u0438 \u043e\u043d\u0430 \u0443\u0431\u0435\u0436\u0438\u0442, \u0430 \u0432\u043e\u043b\u043a\u0438 \u043f\u043e\u0431\u0435\u0433\u0443\u0442 \u0437\u0430 \u043d\u0435\u0439.",
easy:"\u041b\u0435\u0433\u043a\u043e",normal:"\u041e\u0431\u044b\u0447\u043d\u043e",brave:"\u0421\u043c\u0435\u043b\u043e",
goMic:"\ud83c\udfa4 \u0418\u0433\u0440\u0430\u0442\u044c \u0441 \u043c\u0438\u043a\u0440\u043e\u0444\u043e\u043d\u043e\u043c",
goNo:"\u0411\u0435\u0437 \u043c\u0438\u043a\u0440\u043e\u0444\u043e\u043d\u0430",
winTitle:"\u0412\u044b\u0445\u043e\u0434 \u043d\u0430\u0439\u0434\u0435\u043d!",
next:"\u0421\u043b\u0435\u0434\u0443\u044e\u0449\u0438\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
winNew:"\u0414\u0440\u0443\u0433\u043e\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
finalTitle:"\u0414\u0435\u0432\u043e\u0447\u043a\u0430 \u0434\u043e\u043c\u0430!",
finalLead:"\u0412\u0441\u0435 \u043f\u044f\u0442\u044c \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u043e\u0432 \u043f\u0440\u043e\u0439\u0434\u0435\u043d\u044b, \u0432\u043e\u043b\u043a\u0438 \u043e\u0441\u0442\u0430\u043b\u0438\u0441\u044c \u043f\u043e\u0437\u0430\u0434\u0438. \u0422\u044b \u043e\u0442\u043b\u0438\u0447\u043d\u044b\u0439 \u043f\u043e\u043c\u043e\u0449\u043d\u0438\u043a!",
again:"\u0418\u0433\u0440\u0430\u0442\u044c \u0441\u043d\u043e\u0432\u0430",
loseTitle:"\u0412\u043e\u043b\u043a\u0438 \u043d\u0430\u043f\u0443\u0433\u0430\u043b\u0438",
loseLead:"\u0414\u0435\u0432\u043e\u0447\u043a\u0430 \u0438\u0441\u043f\u0443\u0433\u0430\u043b\u0430\u0441\u044c \u0438 \u0443\u0431\u0435\u0436\u0430\u043b\u0430 \u0438\u0437 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u0430. \u041f\u043e\u043f\u0440\u043e\u0431\u0443\u0435\u043c \u0435\u0449\u0451 \u0440\u0430\u0437 \u2014 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0431\u0443\u0434\u0435\u0442 \u043d\u043e\u0432\u044b\u0439!",
retry:"\u041f\u043e\u043f\u0440\u043e\u0431\u043e\u0432\u0430\u0442\u044c \u0441\u043d\u043e\u0432\u0430",
wall:"\u0422\u0430\u043c \u043a\u0443\u0441\u0442!",
escaped:"\u0423\u0431\u0435\u0436\u0430\u043b\u0430! \u0412\u043e\u043b\u043a\u0438 \u0437\u0430\u0441\u043d\u0443\u043b\u0438",
tooLate:"\u041e\u0439! \u041d\u0430\u0434\u043e \u0431\u044b\u043b\u043e \u0441\u043a\u0430\u0437\u0430\u0442\u044c \u00ab\u0411\u0435\u0433\u0438!\u00bb",
start:"\u041f\u043e\u043c\u043e\u0433\u0438 \u043c\u043d\u0435 \u0432\u044b\u0439\u0442\u0438!",
fresh:"\u041d\u043e\u0432\u044b\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0433\u043e\u0442\u043e\u0432",
noWay:"\u0422\u0443\u0434\u0430 \u043d\u0435\u043b\u044c\u0437\u044f",
sayWord:"\u0421\u043a\u0430\u0436\u0438 \u043a\u043e\u043c\u0430\u043d\u0434\u0443"
};
var CMDNAME={left:L.left,right:L.right,up:L.up,down:L.down,back:L.back,fwd:L.fwd,run:L.run};
function $(i){return document.getElementById(i);}
function cl(v,a,b){return v<a?a:v>b?b:v;}
function lp(a,b,t){return a+(b-a)*t;}
function rn(a,b){return a+Math.random()*(b-a);}
function ri(a,b){return Math.floor(rn(a,b+1));}
var TAU=Math.PI*2;
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};}
var rng=mulberry(Date.now()&0xffffffff);

/* ---------- sound ---------- */
var S={on:true,lvl:.85,pool:{},ok:{},amb:null,
keys:[["step",["step.wav","step.mp3"]],["bump",["bump.wav"]],["click",["click.wav"]],
["growl",["growl.wav","growl.mp3"]],["bark",["bark.wav"]],["scare",["scare.wav"]],
["run",["run.wav"]],["safe",["safe.wav"]],["portal",["portal.wav"]],
["win",["win.mp3","win.wav"]],["lose",["lose.wav"]],
["help",["girl_help.mp3","girl_alt.mp3"]],["praise",["praise.mp3"]],
["understand",["understand.mp3","understand.wav"]],["thanks",["thanks.mp3","thanks.wav"]]],
load:function(){var s=this;this.keys.forEach(function(k){s.try(k,0);});
  var a=new Audio("assets/ambience.wav");a.loop=true;a.preload="auto";a.volume=0;
  a.addEventListener("loadeddata",function(){s.amb=a;s.applyVol();
    if(s.on){var q=a.play();if(q&&q.catch)q.catch(function(){});}});
  try{a.load();}catch(e){}},
try:function(k,i){var s=this;if(i>=k[1].length)return;
  var a=new Audio();a.preload="auto";a.volume=s.on?s.lvl:0;
  a.addEventListener("loadeddata",function(){if(s.pool[k[0]])return;s.pool[k[0]]=a;s.ok[k[0]]=1;});
  a.addEventListener("error",function(){s.try(k,i+1);});
  a.src="assets/"+k[1][i];try{a.load();}catch(e){}},
play:function(k,v){if(!this.on)return;var a=this.pool[k];if(!a)return;
  try{var c=a.cloneNode(true);c.volume=cl(this.lvl*(v==null?1:v),0,1);
    var p=c.play();if(p&&p.catch)p.catch(function(){});}catch(e){}},
startAmb:function(){if(!this.amb)return;try{this.amb.currentTime=0;var p=this.amb.play();
  if(p&&p.catch)p.catch(function(){});}catch(e){}this.applyVol();},
applyVol:function(){var v=this.on?this.lvl:0;
  if(this.amb)this.amb.volume=cl(v*.22,0,1);
  var s=this;Object.keys(this.pool).forEach(function(k){s.pool[k].volume=cl(v,0,1);});}};

/* ---------- maze ---------- */
var DX=[0,1,0,-1],DY=[-1,0,1,0];
var LV=[{c:9,r:11,w:2,t:4.0},{c:11,r:13,w:2,t:3.8},{c:13,r:15,w:3,t:3.5},{c:15,r:17,w:4,t:3.2},{c:17,r:19,w:5,t:3.0}];
var DIFF={easy:{w:-1,t:1.5,sc:.92},normal:{w:0,t:1,sc:1},brave:{w:1,t:.72,sc:1.06}};
var G={phase:"start",diff:"normal",level:0,steps:0,total:0,hearts:3,brave:0,
t0:0,elapsed:0,cols:0,rows:0,cells:[],cs:40,ox:0,oy:0,
entry:{x:0,y:0},exit:{x:0,y:0},dens:[],terr:{},deco:[],
girl:{x:0,y:0,px:0,py:0,dir:0,mv:null,scared:0,runT:0,sad:0},
hist:[],lastDir:0,cmdQueue:[],walkDir:null,mode:"play",scareT:0,scareMax:7,den:null,path:[],pathBack:false,
wolves:[],parts:[],pollen:[],shake:0,winT:0,cmdAt:0,heard:"",heardCmd:"",
mic:false,srv:false,seed:0};

function idx(x,y){return y*G.cols+x;}
function inb(x,y){return x>=0&&y>=0&&x<G.cols&&y<G.rows;}
function wall(x,y,d){return G.cells[idx(x,y)].w[d];}
function key(x,y){return x+","+y;}
function inTerr(x,y){return !!G.terr[key(x,y)];}

function genMaze(){
  var cfg=LV[Math.min(G.level,LV.length-1)],df=DIFF[G.diff];
  G.cols=Math.max(5,Math.round(cfg.c*df.sc));G.rows=Math.max(7,Math.round(cfg.r*df.sc));
  if(G.cols%2===0)G.cols++;
  G.cells=[];for(var i=0;i<G.cols*G.rows;i++)G.cells.push({w:[true,true,true,true],v:false});
  G.entry={x:Math.floor(G.cols/2),y:G.rows-1};
  G.exit={x:Math.floor(G.cols/2),y:0};
  var st=[[G.entry.x,G.entry.y]];G.cells[idx(st[0][0],st[0][1])].v=true;
  while(st.length){
    var c=st[st.length-1],x=c[0],y=c[1],op=[];
    for(var d=0;d<4;d++){var nx=x+DX[d],ny=y+DY[d];
      if(inb(nx,ny)&&!G.cells[idx(nx,ny)].v)op.push(d);}
    if(!op.length){st.pop();continue;}
    var d=op[Math.floor(rng()*op.length)],nx=x+DX[d],ny=y+DY[d];
    G.cells[idx(x,y)].w[d]=false;G.cells[idx(nx,ny)].w[(d+2)%4]=false;
    G.cells[idx(nx,ny)].v=true;st.push([nx,ny]);
  }
  for(var q=0;q<3;q++){
    var ax=ri(0,G.cols-1),ay=ri(1,G.rows-2),ad=ri(0,3);
    if(inb(ax+DX[ad],ay+DY[ad])){G.cells[idx(ax,ay)].w[ad]=false;G.cells[idx(ax+DX[ad],ay+DY[ad])].w[(ad+2)%4]=false;}
  }
  G.cells[idx(G.entry.x,G.entry.y)].w[2]=false;
  G.cells[idx(G.exit.x,G.exit.y)].w[0]=false;

  var want=Math.max(1,cfg.w+df.w),cand=[];
  for(var y=0;y<G.rows;y++)for(var x=0;x<G.cols;x++){
    var de=Math.abs(x-G.entry.x)+Math.abs(y-G.entry.y);
    var dx2=Math.abs(x-G.exit.x)+Math.abs(y-G.exit.y);
    if(de>=4&&dx2>=2)cand.push({x:x,y:y});
  }
  G.dens=[];G.terr={};
  var guard=0;
  while(G.dens.length<want&&cand.length&&guard++<600){
    var p=cand.splice(Math.floor(rng()*cand.length),1)[0],ok=true;
    for(var i2=0;i2<G.dens.length;i2++){
      var o=G.dens[i2];if(Math.abs(o.x-p.x)+Math.abs(o.y-p.y)<4){ok=false;break;}}
    if(!ok)continue;
    var terr=[key(p.x,p.y)];
    for(var d2=0;d2<4;d2++){
      var tx=p.x+DX[d2],ty=p.y+DY[d2];
      if(inb(tx,ty)&&!wall(p.x,p.y,d2)&&!(tx===G.exit.x&&ty===G.exit.y)&&!(tx===G.entry.x&&ty===G.entry.y))
        terr.push(key(tx,ty));
    }
    var den={x:p.x,y:p.y,terr:terr,coolUntil:0,
      wolves:[{ox:-.22,oy:.1,px:0,py:0,hx:0,hy:0,ph:rng()*TAU},
              {ox:.24,oy:-.08,px:0,py:0,hx:0,hy:0,ph:rng()*TAU}]};
    G.dens.push(den);
    for(var t2=0;t2<terr.length;t2++)G.terr[terr[t2]]=den;
  }
  G.deco=[];
  for(var y2=0;y2<G.rows;y2++)for(var x2=0;x2<G.cols;x2++){
    if((x2===G.entry.x&&y2===G.entry.y)||(x2===G.exit.x&&y2===G.exit.y))continue;
    if(inTerr(x2,y2))continue;
    if(rng()<.34)G.deco.push({x:x2,y:y2,t:ri(0,3),dx:rr(-.26,.26),dy:rr(-.26,.26),s:rr(.7,1.2),h:rng()});
  }
  G.girl.x=G.entry.x;G.girl.y=G.entry.y;G.girl.dir=0;G.girl.mv=null;
  G.girl.scared=0;G.girl.runT=0;G.girl.sad=0;
  G.hist=[];G.lastDir=0;G.mode="play";G.den=null;G.path=[];G.wolves=[];
  G.steps=0;G.hearts=3;G.scareMax=cfg.t*df.t;G.scareT=0;
  G.parts.length=0;G.winT=0;G.shake=0;
  G.cmdQueue.length=0;G.walkDir=null;
  layout();placeWolves(true);
  G.girl.px=cellX(G.girl.x);G.girl.py=cellY(G.girl.y);
  G.t0=performance.now();G.elapsed=0;
  syncHud();
}
function placeWolves(snap){
  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    for(var j=0;j<d.wolves.length;j++){var w=d.wolves[j];
      w.hx=cellX(d.x)+w.ox*G.cs;w.hy=cellY(d.y)+w.oy*G.cs;
      if(snap){w.px=w.hx;w.py=w.hy;}}}}

var cvs=$("stage"),ctx=cvs.getContext("2d",{alpha:false}),W=0,H=0,DPR=1;
function layout(){
  var pad=18,topLab=26,botLab=24;
  var aw=Math.max(120,W-pad*2),ah=Math.max(120,H-topLab-botLab-pad);
  G.cs=cl(Math.min(aw/G.cols,ah/G.rows),12,60);
  G.ox=(W-G.cols*G.cs)/2;
  G.oy=topLab+(H-topLab-botLab-G.rows*G.cs)/2;
  placeWolves(false);
  if(!G.girl.mv){G.girl.px=cellX(G.girl.x);G.girl.py=cellY(G.girl.y);}
}
function cellX(x){return G.ox+(x+.5)*G.cs;}
function cellY(y){return G.oy+(y+.5)*G.cs;}
function resize(){
  var r=$("stageWrap").getBoundingClientRect();
  DPR=Math.min(2,window.devicePixelRatio||1);
  W=Math.max(200,Math.floor(r.width));H=Math.max(200,Math.floor(r.height));
  cvs.width=Math.floor(W*DPR);cvs.height=Math.floor(H*DPR);
  cvs.style.width=W+"px";cvs.style.height=H+"px";
  ctx.setTransform(DPR,0,0,DPR,0,0);
  layout();seedPollen();
}
function seedPollen(){G.pollen.length=0;
  for(var i=0;i<46;i++)G.pollen.push({x:rng()*W,y:rng()*H,r:rr(.7,2.4),v:rr(6,20),sw:rr(0,TAU),a:rr(.18,.6)});}

/* ---------- movement + queue ---------- */
var DIRI={up:0,right:1,down:2,left:3};
function exec(cmd,src){
  if(G.phase!=="play")return;
  var now=performance.now();
  if(now-G.cmdAt<180)return;
  if(cmd==="run"){if(G.mode==="scare"){G.cmdAt=now;doRun(false);}return;}
  if(G.mode!=="play"||G.girl.mv)return;
  G.cmdAt=now;flash(cmd);G.walkDir=null;
  if(G.cmdQueue.length<14)G.cmdQueue.push({c:cmd,wall:false});
}
function execWall(cmd){
  if(G.phase!=="play")return;
  flash(cmd);G.walkDir=null;
  if(G.cmdQueue.length<14)G.cmdQueue.push({c:cmd,wall:true});
}
function pumpQueue(){
  if(G.phase!=="play"||G.mode!=="play"||G.girl.mv)return;
  var q=G.cmdQueue.shift();
  if(!q)return;
  if(q.wall){G.walkDir=(q.c==="fwd"?G.lastDir:DIRI[q.c]);return;}
  if(q.c==="back")goBack();
  else if(q.c==="fwd")step(G.lastDir,{});
  else step(DIRI[q.c],{});
}
function heartsBurst(){
  for(var i=0;i<10;i++)G.parts.push({t:"heart",x:G.girl.px,y:G.girl.py-G.cs*.2,
    vx:rr(-70,70),vy:rr(-150,-50),life:1.1,max:1.1,r:rr(4,8)});
}
function flash(cmd){
  var b=document.querySelector('.cb[data-c="'+cmd+'"]');
  if(b){b.classList.remove("hit");void b.offsetWidth;b.classList.add("hit");}
  if(cmd==="run"){var r=$("runBtn");r.classList.remove("hit");void r.offsetWidth;}
  G.heardCmd=CMDNAME[cmd]||"";$("hCmd").textContent=G.heardCmd?L.cmd+G.heardCmd:"";
}
function step(d,o){
  o=o||{};
  if(d==null||d===undefined)return false;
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
function goBack(){
  if(!G.hist.length){toast(L.noWay,true);S.play("bump",.5);return;}
  var p=G.hist[G.hist.length-1];
  var d=-1;for(var i=0;i<4;i++)if(G.girl.x+DX[i]===p.x&&G.girl.y+DY[i]===p.y)d=i;
  if(d<0){G.hist.pop();return;}
  step(d,{back:true});
}
function arrive(){
  var mv=G.girl.mv;G.girl.mv=null;
  var ox=G.girl.x,oy=G.girl.y;
  G.girl.x=mv.nx;G.girl.y=mv.ny;
  G.girl.px=cellX(mv.nx);G.girl.py=cellY(mv.ny);
  if(mv.back){if(G.hist.length)G.hist.pop();}
  else G.hist.push({x:ox,y:oy});
  G.steps++;G.total++;syncHud();
  if(G.mode==="run"){
    if(G.path.length){nextPathCell();return;}
    finishEscape();return;
  }
  if(G.girl.x===G.exit.x&&G.girl.y===G.exit.y){levelWin();return;}
  var den=G.terr[key(G.girl.x,G.girl.y)];
  if(den&&performance.now()>den.coolUntil)triggerScare(den);
}
function triggerScare(den){
  G.mode="scare";G.den=den;G.scareT=G.scareMax;G.girl.scared=1;
  G.walkDir=null;G.cmdQueue.length=0;
  G.shake=11;S.play("growl",1);S.play("bark",.8);S.play("scare",.9);
  G.wolves=den.wolves;
  $("banner").classList.add("show");$("runBtn").classList.add("hot");
  for(var i=0;i<16;i++)G.parts.push({t:"spark",x:G.girl.px,y:G.girl.py-G.cs*.2,
    vx:rr(-90,90),vy:rr(-130,-30),life:.6,max:.6,r:rr(2,4),c:"#ff5252"});
}
function doRun(penalty){
  $("banner").classList.remove("show");$("runBtn").classList.remove("hot");
  G.mode="run";G.girl.scared=0;G.girl.runT=1;G.girl.sad=penalty?1:0;
  G.walkDir=null;G.cmdQueue.length=0;
  S.play("run",.9);
  var cur={x:G.girl.x,y:G.girl.y},h=G.hist.slice(),path=[];
  while(inTerr(cur.x,cur.y)&&h.length){var p=h.pop();path.push(p);cur=p;}
  if(inTerr(cur.x,cur.y)){
    for(var d=0;d<4;d++){var nx=cur.x+DX[d],ny=cur.y+DY[d];
      if(inb(nx,ny)&&!wall(cur.x,cur.y,d)&&!inTerr(nx,ny)){path.push({x:nx,y:ny});cur={x:nx,y:ny};break;}}
  }
  if(!path.length){finishEscape();return;}
  G.path=path;G.pathPenalty=!!penalty;
  nextPathCell();
}
function nextPathCell(){
  var t=G.path.shift();
  var d=0;for(var i=0;i<4;i++)if(G.girl.x+DX[i]===t.x&&G.girl.y+DY[i]===t.y)d=i;
  G.girl.dir=d;
  G.girl.mv={fx:G.girl.px,fy:G.girl.py,tx:cellX(t.x),ty:cellY(t.y),t:0,
    dur:G.pathPenalty?.19:.13,nx:t.x,ny:t.y,back:true,run:true};
  for(var j=0;j<6;j++)G.parts.push({t:"dust",x:G.girl.px,y:G.girl.py+G.cs*.2,
    vx:rr(-50,50),vy:rr(-30,6),life:.4,max:.4,r:rr(2,4.5)});
}
function finishEscape(){
  if(G.mode!=="run")return;
  var den=G.den;
  if(den){den.coolUntil=performance.now()+rn(10000,15000);}
  G.den=null;G.wolves=[];G.mode="play";G.girl.runT=0;G.girl.sad=0;
  var pen=G.pathPenalty;G.pathPenalty=false;G.path.length=0;
  if(!pen){G.brave++;S.play("safe",.9);toast(L.escaped,false);
    for(var i=0;i<18;i++)G.parts.push({t:"heart",x:G.girl.px,y:G.girl.py,
      vx:rr(-60,60),vy:rr(-120,-40),life:1.1,max:1.1,r:rr(4,8)});
  }else{toast(L.tooLate,true);}
  syncHud();
}
function scareTimeout(){
  G.hearts--;syncHud();
  if(G.hearts<=0){$("banner").classList.remove("show");$("runBtn").classList.remove("hot");lose();return;}
  doRun(true);
}
function levelWin(){
  G.phase="win";G.winT=0;G.shake=8;
  S.play("portal",.9);S.play("win",.75);
  for(var i=0;i<120;i++)G.parts.push({t:"conf",x:cellX(G.exit.x),y:cellY(G.exit.y),
    vx:rr(-260,260),vy:rr(-340,-60),life:rr(1.1,2.2),max:2.2,r:rr(2.5,6),
    c:["#ffd94a","#ff4fa3","#4bf2a1","#46d8ff","#ffb020"][ri(0,4)],rot:rng()*TAU,vr:rr(-8,8)});
  $("wSteps").textContent=G.steps;
  $("wTime").textContent=fmt(G.elapsed);
  $("wBrave").textContent=G.brave;
  var m=$("winMed");m.innerHTML="";
  var n=Math.min(5,1+G.brave+(G.hearts>=3?1:0));
  for(var j=0;j<n;j++){var d=document.createElement("div");d.className="med";
    d.style.animationDelay=(j*.08)+"s";d.textContent="\u2b50";m.appendChild(d);}
  $("nextBtn").textContent=G.level>=LV.length-1?L.again:L.next;
  setTimeout(function(){$("winVeil").classList.add("show");},780);
}
function finale(){
  G.phase="end";S.play("win",1);
  $("eSteps").textContent=G.total;$("eTime").textContent=fmt(G.elapsedAll||G.elapsed);
  $("eBrave").textContent=G.brave;
  var m=$("endMed");m.innerHTML="";
  for(var j=0;j<5;j++){var d=document.createElement("div");d.className="med";
    d.style.animationDelay=(j*.09)+"s";d.textContent=["\ud83c\udf3f","\ud83d\udc15","\u2b50","\ud83c\udfc6","\ud83d\udc96"][j];m.appendChild(d);}
  $("endVeil").classList.add("show");
}
function lose(){
  G.phase="lose";S.play("lose",.9);
  setTimeout(function(){$("loseVeil").classList.add("show");},520);
}
function fmt(s){s=Math.floor(s);return Math.floor(s/60)+":"+String(s%60).padStart(2,"0");}
function toast(t,bad){var e=$("toast");e.textContent=t;e.className="toast show"+(bad?" bad":"");
  clearTimeout(e._t);e._t=setTimeout(function(){e.className="toast";},1500);}
function syncHud(){
  $("cLevel").textContent=(G.level+1)+"/"+LV.length;
  $("cSteps").textContent=G.steps;
  var h=$("cHp");h.innerHTML="";
  for(var i=0;i<3;i++){var d=document.createElement("div");d.className="hp"+(i<G.hearts?"":" off");h.appendChild(d);}
  $("cHpWrap").classList.toggle("warn",G.hearts<=1);
}

/* ---------- voice ---------- */
var V={ws:null,ready:false,noModel:false,stream:null,ctx:null,proc:null,src:null,last:"",lock:0};
function vConnect(){
  return new Promise(function(res){
    if(V.ws&&V.ready){res(true);return;}
    try{
      var ws=new WebSocket("ws://127.0.0.1:8786/");V.ws=ws;ws.binaryType="arraybuffer";var done=false;
      function fin(v){if(done)return;done=true;res(v);}
      ws.onmessage=function(ev){var d;try{d=JSON.parse(ev.data);}catch(e){return;}
        if(d.status==="no_model"){V.noModel=true;V.ready=false;fin(false);return;}
        if(d.status==="ready"){V.ready=true;G.srv=true;fin(true);syncHear();return;}
        if(d.partial&&d.partial.partial){setHeard(d.partial.partial,false);return;}
        if(d.final&&d.final.text){setHeard(d.final.text,true);}};
      ws.onerror=function(){V.ready=false;fin(false);};
      ws.onclose=function(){V.ready=false;G.srv=false;syncHear();};
      setTimeout(function(){fin(V.ready);},4500);
    }catch(e){res(false);}
  });
}
function setHeard(txt,final){
  var t=String(txt||"").replace(/\[unk\]/gi," ").replace(/\s+/g," ").trim();if(!t)return;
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
  if(pushed){var sum=[];for(var q2=0;q2<r.cmds.length;q2++){var o2=r.cmds[q2];
    sum.push((o2.n>1?o2.n+"\u00d7 ":"")+(o2.wall?"\u0434\u043e \u043a\u043e\u043d\u0446\u0430 ":"")+CMDNAME[o2.c]);}
    $("hCmd").textContent=L.cmd+sum.join(", ");}
  if(r.praise){if(!S.play("praise",1))S.play("safe",.9);heartsBurst();}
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
    var lastO=res.cmds[res.cmds.length-1];
    if(wall){res.cmds.push({c:c,n:1,wall:true});wall=false;}
    else if(lastO&&lastO.c===c&&!lastO.wall){lastO.n=cl(lastO.n+cnt,1,10);}
    else res.cmds.push({c:c,n:cnt,wall:false});
  }
  if(wall){if(res.cmds.length)res.cmds[res.cmds.length-1].wall=true;
    else res.cmds.push({c:"fwd",n:1,wall:true});}
  return res;
}
function lev1(a,b){
  if(a===b)return true;var m=a.length,n=b.length;if(Math.abs(m-n)>1)return false;
  var i=0,j=0,e=0;
  while(i<m&&j<n){
    if(a[i]===b[j]){i++;j++;continue;}
    if(++e>1)return false;
    if(m>n)i++;else if(n>m)j++;else{i++;j++;}
  }
  return true;
}
function micStart(){
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){toast(L.micNo,true);return Promise.resolve(false);}
  return vConnect().then(function(ok){
    if(!ok){toast(V.noModel?L.noModel:L.noSrv,true);syncHear();return false;}
    return navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}})
    .then(function(st){
      V.stream=st;var AC=window.AudioContext||window.webkitAudioContext;V.ctx=new AC();
      V.src=V.ctx.createMediaStreamSource(st);
      var mute=V.ctx.createGain();mute.gain.value=0;mute.connect(V.ctx.destination);
      V.proc=V.ctx.createScriptProcessor(4096,1,1);
      var carry=[],ratio=V.ctx.sampleRate/16000;
      V.proc.onaudioprocess=function(ev){
        if(!V.ws||V.ws.readyState!==1)return;
        var ch=ev.inputBuffer.getChannelData(0),i;
        for(i=0;i<ch.length;i++)carry.push(ch[i]);
        var need=Math.floor(carry.length/ratio);if(need<1)return;
        var pcm=new Int16Array(need);
        for(i=0;i<need;i++){var p=i*ratio,i0=Math.floor(p),i1=Math.min(i0+1,carry.length-1),f=p-i0;
          var v=carry[i0]*(1-f)+carry[i1]*f;v=cl(v,-1,1);pcm[i]=v<0?v*0x8000:v*0x7FFF;}
        carry=carry.slice(Math.floor(need*ratio));
        try{V.ws.send(pcm.buffer);}catch(e){}
      };
      V.src.connect(V.proc);V.proc.connect(mute);
      G.mic=true;$("micBtn").className="tb on";syncHear();toast(L.micOn,false);
      return true;
    }).catch(function(){toast(L.micNo,true);return false;});
  });
}
function micStop(){
  try{if(V.proc){V.proc.onaudioprocess=null;V.proc.disconnect();}}catch(e){}
  try{if(V.src)V.src.disconnect();}catch(e){}
  try{if(V.ctx)V.ctx.close();}catch(e){}
  if(V.stream)V.stream.getTracks().forEach(function(t){t.stop();});
  V.proc=V.src=V.ctx=V.stream=null;G.mic=false;$("micBtn").className="tb off";syncHear();
}
function syncHear(){
  $("hDot").className="dot"+(G.mic?" live":"");
  $("hState").textContent=G.mic?L.listen:(G.srv?L.micOff:L.noSrv);
  $("hear").classList.toggle("live",G.mic);
}

/* ---------- drawing ---------- */
function drawBg(t){
  var g=ctx.createLinearGradient(0,0,W*.35,H);
  g.addColorStop(0,"#06171a");g.addColorStop(.5,"#0b262a");g.addColorStop(1,"#123a34");
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  ctx.save();ctx.globalCompositeOperation="lighter";
  var cs=[["rgba(75,242,161,","0.10"],["rgba(70,216,255,","0.08"],["rgba(255,79,163,","0.07"]];
  for(var k=0;k<3;k++){
    var base=H*(.12+k*.1),amp=18+k*10;
    var lg=ctx.createLinearGradient(0,base-60,0,base+80);
    lg.addColorStop(0,cs[k][0]+"0)");lg.addColorStop(.45,cs[k][0]+cs[k][1]+")");lg.addColorStop(1,cs[k][0]+"0)");
    ctx.fillStyle=lg;ctx.beginPath();ctx.moveTo(-20,base+80);
    for(var x=-20;x<=W+20;x+=24)ctx.lineTo(x,base+Math.sin(x*.006+t*.00035+k*1.7)*amp);
    ctx.lineTo(W+20,base+80);ctx.closePath();ctx.fill();
  }
  ctx.restore();
}
function roundRect(x,y,w,h,r){
  ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);
  ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);
  ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();
}
function drawMaze(t){
  var cs=G.cs;
  ctx.save();
  ctx.fillStyle="rgba(3,12,13,.5)";
  roundRect(G.ox-6,G.oy-6,G.cols*cs+12,G.rows*cs+12,14);ctx.fill();
  for(var y=0;y<G.rows;y++)for(var x=0;x<G.cols;x++){
    var px=G.ox+x*cs,py=G.oy+y*cs,terr=inTerr(x,y);
    var den=G.terr[key(x,y)];
    var g=ctx.createLinearGradient(px,py,px+cs,py+cs);
    if(terr&&den){
      if(performance.now()>den.coolUntil){g.addColorStop(0,"#93505c");g.addColorStop(1,"#6f3848");}
      else{g.addColorStop(0,"#c9c2a6");g.addColorStop(1,"#aea78d");}
    }
    else{g.addColorStop(0,"#f4dcae");g.addColorStop(1,"#e6c996");}
    ctx.fillStyle=g;ctx.fillRect(px,py,cs+.5,cs+.5);
    ctx.fillStyle="rgba(160,120,70,.13)";
    var sd=(x*73856093^y*19349663)>>>0;
    for(var s=0;s<3;s++){
      var a=((sd>>(s*5))&31)/31,b=((sd>>(s*3+7))&31)/31;
      ctx.beginPath();ctx.arc(px+a*cs,py+b*cs,cs*.035,0,TAU);ctx.fill();
    }
  }
  for(var i=0;i<G.deco.length;i++){
    var d=G.deco[i],cx=cellX(d.x)+d.dx*cs,cy=cellY(d.y)+d.dy*cs,r=cs*.1*d.s;
    if(d.t===0){
      ctx.fillStyle=["#ff4fa3","#ffd94a","#46d8ff"][Math.floor(d.h*3)];
      for(var p=0;p<5;p++){var a=p/5*TAU+d.h*3;
        ctx.beginPath();ctx.arc(cx+Math.cos(a)*r*.7,cy+Math.sin(a)*r*.7,r*.55,0,TAU);ctx.fill();}
      ctx.fillStyle="#fff6e6";ctx.beginPath();ctx.arc(cx,cy,r*.4,0,TAU);ctx.fill();
    }else if(d.t===1){
      ctx.fillStyle="#b9a37c";ctx.beginPath();ctx.ellipse(cx,cy,r*1.1,r*.8,d.h*3,0,TAU);ctx.fill();
      ctx.fillStyle="rgba(255,255,255,.3)";ctx.beginPath();ctx.ellipse(cx-r*.3,cy-r*.25,r*.4,r*.25,0,0,TAU);ctx.fill();
    }else if(d.t===2){
      ctx.fillStyle="#fff6e6";ctx.fillRect(cx-r*.25,cy,r*.5,r*.9);
      ctx.fillStyle="#ff5252";ctx.beginPath();ctx.ellipse(cx,cy,r*.95,r*.7,0,Math.PI,TAU);ctx.fill();
      ctx.fillStyle="#fff6e6";ctx.beginPath();ctx.arc(cx-r*.3,cy-r*.25,r*.16,0,TAU);ctx.fill();
    }else{
      ctx.strokeStyle="#57bd77";ctx.lineWidth=Math.max(1,r*.3);ctx.lineCap="round";
      for(var q=-1;q<2;q++){ctx.beginPath();ctx.moveTo(cx+q*r*.5,cy+r);
        ctx.quadraticCurveTo(cx+q*r*.8,cy,cx+q*r*1.1,cy-r*.9);ctx.stroke();}
    }
  }
  for(var y2=0;y2<G.rows;y2++)for(var x2=0;x2<G.cols;x2++){
    var den2=G.terr[key(x2,y2)];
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
  var w=cs*.17;
  ctx.lineCap="round";
  function seg(x1,y1,x2,y2){
    ctx.strokeStyle="#1d5236";ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
    ctx.strokeStyle="#2f7d4f";ctx.lineWidth=w*.72;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
    ctx.strokeStyle="rgba(87,189,119,.85)";ctx.lineWidth=w*.3;
    ctx.beginPath();ctx.moveTo(x1,y1-w*.16);ctx.lineTo(x2,y2-w*.16);ctx.stroke();
  }
  for(var y3=0;y3<G.rows;y3++)for(var x3=0;x3<G.cols;x3++){
    var px=G.ox+x3*cs,py=G.oy+y3*cs,c=G.cells[idx(x3,y3)];
    if(c.w[0])seg(px,py,px+cs,py);
    if(c.w[3])seg(px,py,px,py+cs);
    if(y3===G.rows-1&&c.w[2])seg(px,py+cs,px+cs,py+cs);
    if(x3===G.cols-1&&c.w[1])seg(px+cs,py,px+cs,py+cs);
  }
  ctx.restore();
}
function drawGates(t){
  var cs=G.cs,ex=cellX(G.exit.x),ey=G.oy,ix=cellX(G.entry.x),iy=G.oy+G.rows*cs;
  var pulse=.5+.5*Math.sin(t*.003);
  var g=ctx.createRadialGradient(ex,ey,2,ex,ey,cs*1.5);
  g.addColorStop(0,"rgba(255,217,74,"+(.34+pulse*.2)+")");g.addColorStop(1,"rgba(255,176,32,0)");
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(ex,ey,cs*1.5,0,TAU);ctx.fill();
  ctx.save();ctx.globalCompositeOperation="lighter";
  for(var i=0;i<7;i++){
    var a=-Math.PI/2+(i-3)*.19+Math.sin(t*.001+i)*.05;
    ctx.strokeStyle="rgba(255,217,74,"+(.1+pulse*.12)+")";ctx.lineWidth=cs*.09;
    ctx.beginPath();ctx.moveTo(ex,ey);ctx.lineTo(ex+Math.cos(a)*cs*1.5,ey+Math.sin(a)*cs*1.5);ctx.stroke();
  }
  ctx.restore();
  ctx.fillStyle="#ffd94a";roundRect(ex-cs*.42,ey-cs*.16,cs*.84,cs*.2,cs*.08);ctx.fill();
  ctx.fillStyle="#ffb020";roundRect(ex-cs*.3,ey-cs*.3,cs*.6,cs*.16,cs*.06);ctx.fill();
  ctx.fillStyle="#ffe9a8";ctx.font="900 "+Math.max(9,cs*.26)+"px Nunito,sans-serif";ctx.textAlign="center";
  ctx.fillText(L.exitL,ex,ey-cs*.42);
  var g2=ctx.createRadialGradient(ix,iy,2,ix,iy,cs*1.1);
  g2.addColorStop(0,"rgba(75,242,161,.26)");g2.addColorStop(1,"rgba(75,242,161,0)");
  ctx.fillStyle=g2;ctx.beginPath();ctx.arc(ix,iy,cs*1.1,0,TAU);ctx.fill();
  ctx.fillStyle="#4bf2a1";roundRect(ix-cs*.4,iy-cs*.04,cs*.8,cs*.16,cs*.07);ctx.fill();
  ctx.fillStyle="#9dc4b6";ctx.font="900 "+Math.max(9,cs*.24)+"px Nunito,sans-serif";
  ctx.fillText(L.enterL,ix,iy+cs*.42);
}
function drawWolf(w,hunt,sleep,t,cs){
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
function drawGirl(t){
  var g=G.girl,cs=G.cs,s=cs/44;
  var moving=!!g.mv,run=g.runT>0;
  var stride=moving?Math.sin(t*(run?.03:.019))*(run?7:5):0;
  var bob=moving?Math.abs(Math.sin(t*(run?.03:.019)))*(run?3.4:2):Math.sin(t*.003)*1.1;
  var trem=g.scared?Math.sin(t*.05)*1.6:0;
  var x=g.px+trem,y=g.py;
  ctx.save();
  ctx.fillStyle="rgba(3,12,13,.42)";ctx.beginPath();ctx.ellipse(x,y+cs*.3,cs*.24,cs*.08,0,0,TAU);ctx.fill();
  ctx.translate(x,y-bob);ctx.scale(s,s);
  if(run)ctx.rotate((g.dir===3?.1:g.dir===1?-.1:0));
  ctx.strokeStyle="#f6c9a4";ctx.lineWidth=5;ctx.lineCap="round";
  ctx.beginPath();ctx.moveTo(-5,10);ctx.lineTo(-6+stride,20);ctx.stroke();
  ctx.beginPath();ctx.moveTo(5,10);ctx.lineTo(6-stride,20);ctx.stroke();
  ctx.fillStyle="#ff4fa3";
  ctx.beginPath();ctx.moveTo(-11,12);ctx.quadraticCurveTo(-7,-4,-6,-8);
  ctx.lineTo(6,-8);ctx.quadraticCurveTo(7,-4,11,12);ctx.quadraticCurveTo(0,16,-11,12);ctx.closePath();ctx.fill();
  ctx.fillStyle="#ffd94a";ctx.beginPath();ctx.ellipse(0,12,11,2.6,0,0,TAU);ctx.fill();
  ctx.strokeStyle="#f6c9a4";ctx.lineWidth=4;
  var arm=moving?Math.sin(t*(run?.03:.019))*6:0;
  ctx.beginPath();ctx.moveTo(-8,-4);ctx.lineTo(-13-arm,4);ctx.stroke();
  ctx.beginPath();ctx.moveTo(8,-4);ctx.lineTo(13+arm,4);ctx.stroke();
  ctx.fillStyle="#f6c9a4";ctx.beginPath();ctx.arc(0,-16,10,0,TAU);ctx.fill();
  ctx.fillStyle="#6b3f2a";
  ctx.beginPath();ctx.arc(0,-18,10,Math.PI,TAU);ctx.fill();
  ctx.beginPath();ctx.ellipse(-10,-14,3.4,6,.2,0,TAU);ctx.fill();
  ctx.beginPath();ctx.ellipse(10,-14,3.4,6,-.2,0,TAU);ctx.fill();
  ctx.fillStyle="#ff4fa3";
  ctx.beginPath();ctx.arc(-12,-19,2.6,0,TAU);ctx.fill();
  ctx.beginPath();ctx.arc(12,-19,2.6,0,TAU);ctx.fill();
  if(g.dir!==0){
    var ox=g.dir===1?2:g.dir===3?-2:0,oy=g.dir===2?1.4:0;
    if(g.scared){
      ctx.fillStyle="#fff6e6";
      ctx.beginPath();ctx.ellipse(-3.6+ox,-15+oy,2.7,3.2,0,0,TAU);ctx.fill();
      ctx.beginPath();ctx.ellipse(3.6+ox,-15+oy,2.7,3.2,0,0,TAU);ctx.fill();
      ctx.fillStyle="#22303a";
      ctx.beginPath();ctx.arc(-3.6+ox,-15+oy,1.3,0,TAU);ctx.fill();
      ctx.beginPath();ctx.arc(3.6+ox,-15+oy,1.3,0,TAU);ctx.fill();
      ctx.fillStyle="#c81f4a";ctx.beginPath();ctx.ellipse(ox,-10+oy,2.2,2.8,0,0,TAU);ctx.fill();
      ctx.fillStyle="#46d8ff";ctx.beginPath();ctx.ellipse(-9,-20,1.8,2.6,.2,0,TAU);ctx.fill();
    }else{
      ctx.fillStyle="#22303a";
      ctx.beginPath();ctx.arc(-3.4+ox,-15.5+oy,1.5,0,TAU);ctx.fill();
      ctx.beginPath();ctx.arc(3.4+ox,-15.5+oy,1.5,0,TAU);ctx.fill();
      ctx.fillStyle="rgba(255,255,255,.9)";
      ctx.beginPath();ctx.arc(-2.9+ox,-16.1+oy,.5,0,TAU);ctx.fill();
      ctx.beginPath();ctx.arc(3.9+ox,-16.1+oy,.5,0,TAU);ctx.fill();
      ctx.fillStyle="#ff9ec4";
      ctx.beginPath();ctx.ellipse(-6.4,-12,2,1.3,0,0,TAU);ctx.fill();
      ctx.beginPath();ctx.ellipse(6.4,-12,2,1.3,0,0,TAU);ctx.fill();
      ctx.strokeStyle="#c86a52";ctx.lineWidth=1.3;
      ctx.beginPath();ctx.arc(ox,-11.6+oy,2.6,.15*Math.PI,.85*Math.PI);ctx.stroke();
    }
  }else{
    ctx.fillStyle="#6b3f2a";ctx.beginPath();ctx.arc(0,-16,9.4,0,TAU);ctx.fill();
    ctx.fillStyle="#ff4fa3";ctx.beginPath();ctx.arc(0,-22,2.4,0,TAU);ctx.fill();
  }
  ctx.restore();
}
function drawParts(){
  for(var i=0;i<G.parts.length;i++){
    var p=G.parts[i],a=cl(p.life/p.max,0,1);
    if(p.t==="dust"){ctx.fillStyle="rgba(220,191,140,"+(a*.6)+")";
      ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,TAU);ctx.fill();}
    else if(p.t==="leaf"){ctx.fillStyle="rgba(87,189,119,"+a+")";
      ctx.beginPath();ctx.ellipse(p.x,p.y,p.r*1.4,p.r*.7,p.life*7,0,TAU);ctx.fill();}
    else if(p.t==="spark"){ctx.fillStyle=p.c||"#ff5252";ctx.globalAlpha=a;
      ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,TAU);ctx.fill();ctx.globalAlpha=1;}
    else if(p.t==="heart"){ctx.save();ctx.translate(p.x,p.y);ctx.scale(p.r/9,p.r/9);
      ctx.globalAlpha=a;ctx.fillStyle="#ff4fa3";ctx.beginPath();
      ctx.moveTo(0,5);ctx.bezierCurveTo(-9,-3,-6,-11,0,-5);ctx.bezierCurveTo(6,-11,9,-3,0,5);
      ctx.fill();ctx.restore();ctx.globalAlpha=1;}
    else if(p.t==="conf"){ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot);
      ctx.globalAlpha=a;ctx.fillStyle=p.c;ctx.fillRect(-p.r,-p.r*.5,p.r*2,p.r);ctx.restore();ctx.globalAlpha=1;}
  }
}
function drawPollen(t){
  ctx.save();ctx.globalCompositeOperation="lighter";
  for(var i=0;i<G.pollen.length;i++){var p=G.pollen[i];
    ctx.fillStyle="rgba(255,233,168,"+(p.a*.5)+")";
    ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,TAU);ctx.fill();}
  ctx.restore();
  var v=ctx.createRadialGradient(W/2,H/2,Math.min(W,H)*.34,W/2,H/2,Math.max(W,H)*.76);
  v.addColorStop(0,"rgba(0,0,0,0)");v.addColorStop(1,"rgba(2,10,10,.55)");
  ctx.fillStyle=v;ctx.fillRect(0,0,W,H);
}
function render(t){
  ctx.setTransform(DPR,0,0,DPR,0,0);
  if(G.shake>.2)ctx.translate((Math.random()-.5)*G.shake,(Math.random()-.5)*G.shake);
  drawBg(t);
  if(G.cells.length){drawMaze(t);drawGates(t);}
  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    var armed=performance.now()>d.coolUntil;
    var hunting=armed&&G.den===d&&(G.mode==="scare"||G.mode==="run");
    for(var j=0;j<d.wolves.length;j++)drawWolf(d.wolves[j],hunting,!armed,t,G.cs);}
  if(G.cells.length)drawGirl(t);
  drawParts();drawPollen(t);
  ctx.setTransform(DPR,0,0,DPR,0,0);
}

/* ---------- loop (crash-proof) ---------- */
var last=performance.now(),started=false;
function update(dt,t){
  if(G.phase==="play"||G.phase==="win"){
    if(G.phase==="play")G.elapsed=(performance.now()-G.t0)/1000;
    $("cTime").textContent=fmt(G.elapsed);
  }
  G.shake=Math.max(0,G.shake-dt*30);
  var g=G.girl;
  if(g.mv){
    g.mv.t+=dt;
    if(g.mv.t>1.2)g.mv.t=g.mv.dur;
    var k=cl(g.mv.t/g.mv.dur,0,1),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
    g.px=lp(g.mv.fx,g.mv.tx,e);g.py=lp(g.mv.fy,g.mv.ty,e);
    if(k>=1)arrive();
  }
  if(G.mode==="run"&&!G.girl.mv&&!G.path.length)finishEscape();
  if(G.mode==="scare"){
    G.scareT-=dt;
    var f=cl(G.scareT/G.scareMax,0,1);
    $("ringArc").setAttribute("stroke-dashoffset",String(113*(1-f)));
    $("ringNum").textContent=Math.max(0,Math.ceil(G.scareT));
    if(G.scareT<=0)scareTimeout();
    if(Math.random()<dt*3)S.play("growl",.35);
  }
  for(var i=0;i<G.dens.length;i++){
    var d=G.dens[i],hunting=(performance.now()>d.coolUntil)&&G.den===d&&(G.mode==="scare"||G.mode==="run");
    for(var j=0;j<d.wolves.length;j++){
      var w=d.wolves[j],tx,ty;
      if(hunting){
        tx=g.px+(j?18:-18);ty=g.py+10;
        var mnx=1e9,mny=1e9,mxx=-1e9,mxy=-1e9;
        for(var q=0;q<d.terr.length;q++){
          var pp=d.terr[q].split(","),cx=cellX(+pp[0]),cy=cellY(+pp[1]);
          mnx=Math.min(mnx,cx-G.cs*.5);mxx=Math.max(mxx,cx+G.cs*.5);
          mny=Math.min(mny,cy-G.cs*.5);mxy=Math.max(mxy,cy+G.cs*.5);}
        tx=cl(tx,mnx,mxx);ty=cl(ty,mny,mxy);
      }else{tx=w.hx;ty=w.hy;}
      var sp=hunting?(G.mode==="run"?9:4):3.2;
      w.px=lp(w.px,tx,cl(dt*sp,0,1));w.py=lp(w.py,ty,cl(dt*sp,0,1));
    }
  }
  if(!G.girl.mv&&G.phase==="play"&&G.mode==="play"){
    if(G.walkDir!=null){if(!step(G.walkDir,{silent:true}))G.walkDir=null;}
    else pumpQueue();
  }
  for(var i2=G.parts.length-1;i2>=0;i2--){
    var p=G.parts[i2];p.life-=dt;
    p.x+=p.vx*dt;p.y+=p.vy*dt;
    if(p.t==="conf"){p.vy+=380*dt;p.rot+=p.vr*dt;}
    else if(p.t==="heart")p.vy+=40*dt;
    else p.vy+=180*dt;
    if(p.life<=0)G.parts.splice(i2,1);
  }
  for(var i3=0;i3<G.pollen.length;i3++){
    var po=G.pollen[i3];
    po.y-=po.v*dt;po.x+=Math.sin(t*.0006+po.sw)*10*dt;
    if(po.y<-6){po.y=H+6;po.x=Math.random()*W;}
  }
  if(G.phase==="win"){G.winT+=dt;
    if(Math.random()<dt*8)G.parts.push({t:"conf",x:Math.random()*W,y:-10,vx:rr(-30,30),vy:rr(40,120),
      life:rr(1.4,2.4),max:2.4,r:rr(2.5,6),c:["#ffd94a","#ff4fa3","#4bf2a1","#46d8ff"][ri(0,3)],rot:rng()*TAU,vr:rr(-6,6)});}
}
var frameErr=0;
function frame(now){
  var dt=Math.min(.05,(now-last)/1000);last=now;
  try{update(dt,now);}catch(e){if(frameErr<3){frameErr++;console.error("[update]",e);}}
  try{render(now);}catch(e){if(frameErr<3){frameErr++;console.error("[render]",e);}}
  requestAnimationFrame(frame);
}

/* ---------- flow ---------- */
function newGame(level){
  G.level=level||0;G.total=level?G.total:0;G.brave=level?G.brave:0;
  rng=mulberry((Date.now()^(G.level*7919))&0xffffffff);
  G.phase="play";
  $("winVeil").classList.remove("show");$("endVeil").classList.remove("show");
  $("loseVeil").classList.remove("show");$("startVeil").classList.remove("show");
  $("banner").classList.remove("show");$("runBtn").classList.remove("hot");
  genMaze();seedPollen();
  toast(L.fresh,false);
  S.play("portal",.5);
}
function begin(mic){
  S.load();S.startAmb();S.play("click",.6);
  newGame(0);
  if(!started){started=true;requestAnimationFrame(frame);}
  setTimeout(function(){S.play("help",.9);toast(L.start,false);},420);
  if(mic)micStart();else syncHear();
}
$("goMic").onclick=function(){begin(true);};
$("goNo").onclick=function(){begin(false);};
$("nextBtn").onclick=function(){
  S.play("click",.6);
  if(G.level>=LV.length-1){$("winVeil").classList.remove("show");finale();}
  else newGame(G.level+1);
};
$("winNew").onclick=function(){S.play("click",.6);newGame(G.level);};
$("againBtn").onclick=function(){S.play("click",.6);G.total=0;G.brave=0;newGame(0);};
$("retryBtn").onclick=function(){S.play("click",.6);newGame(G.level);};
$("newBtn").onclick=function(){S.play("click",.6);if(G.phase==="start")begin(false);else newGame(G.level);};
$("sndBtn").onclick=function(){S.on=!S.on;S.applyVol();
  this.innerHTML=S.on?"&#128266;":"&#128263;";this.className="tb "+(S.on?"on":"off");
  if(S.on)S.play("click",.6);};
$("micBtn").onclick=function(){if(G.mic)micStop();else micStart();};
Array.prototype.forEach.call($("pad").querySelectorAll(".cb"),function(b){
  b.addEventListener("click",function(){S.play("click",.4);exec(b.dataset.c,"btn");});
});
$("runBtn").addEventListener("click",function(){S.play("click",.5);exec("run","btn");});
Array.prototype.forEach.call($("diffs").querySelectorAll("button"),function(b){
  b.onclick=function(){
    Array.prototype.forEach.call($("diffs").querySelectorAll("button"),function(x){x.classList.remove("on");});
    b.classList.add("on");G.diff=b.dataset.d;};
});
document.addEventListener("keydown",function(e){
  var t=document.activeElement?document.activeElement.tagName:"";
  if(t==="INPUT"||t==="TEXTAREA")return;
  var k=e.code;
  if(k==="ArrowLeft"||k==="KeyA"){e.preventDefault();exec("left","key");}
  else if(k==="ArrowRight"||k==="KeyD"){e.preventDefault();exec("right","key");}
  else if(k==="ArrowUp"||k==="KeyW"){e.preventDefault();exec("up","key");}
  else if(k==="ArrowDown"||k==="KeyS"){e.preventDefault();exec("down","key");}
  else if(k==="Space"){e.preventDefault();exec(G.mode==="scare"?"run":"fwd","key");}
  else if(k==="Backspace"){e.preventDefault();exec("back","key");}
  else if(k==="Enter"||k==="KeyR"){e.preventDefault();exec("run","key");}
});
(function locale(){
  document.title=L.brand;
  Array.prototype.forEach.call(document.querySelectorAll("[data-t]"),function(e){
    var k=e.getAttribute("data-t");if(L[k]!=null)e.textContent=L[k];});
  $("goMic").textContent=L.goMic;$("goNo").textContent=L.goNo;
  $("nextBtn").textContent=L.next;$("winNew").textContent=L.winNew;
  $("againBtn").textContent=L.again;$("retryBtn").textContent=L.retry;
  $("hState").textContent=L.micOff;
})();
resize();syncHud();syncHear();
if(window.ResizeObserver){var pend=false;
  new ResizeObserver(function(){if(pend)return;pend=true;
    requestAnimationFrame(function(){pend=false;resize();});}).observe($("stageWrap"));}
window.addEventListener("resize",resize);
window.addEventListener("orientationchange",function(){setTimeout(resize,220);});
cvs.addEventListener("contextmenu",function(e){e.preventDefault();});
requestAnimationFrame(frame);started=true;
</script>
</body>
</html>'''

# ????? game_source.py (ASCII-???????, ???? HTML ??? r-string, ??????? ????????? ???????????)
WRAPPER = '''import os, io, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
HTML = r"""''' + HTML.replace('"""', '\\"\\"\\"') + '''"""
T = [os.path.join(BASE,"index.html"), os.path.join(BASE,"web","index.html"),
     os.path.join(BASE,"dist","MazeGirl","web","index.html")]
for t in T:
    d = os.path.dirname(t)
    if not os.path.isdir(d): os.makedirs(d)
    io.open(t,"w",encoding="utf-8",newline="\\n").write(HTML)
    print("[OK] %s (%d bytes)" % (t, os.path.getsize(t)))
sa = os.path.join(BASE,"assets")
for t in T[1:]:
    da = os.path.join(os.path.dirname(t),"assets")
    if os.path.isdir(sa):
        if not os.path.isdir(da): os.makedirs(da)
        n=0
        for fn in os.listdir(sa):
            if fn.lower().endswith((".mp3",".wav",".ogg",".m4a")):
                shutil.copyfile(os.path.join(sa,fn), os.path.join(da,fn)); n+=1
        print("[OK] assets -> %s (%d)" % (da,n))
print("[OK] non-ascii in source: %d" % len([c for c in HTML if ord(c)>127]))
'''

# ???????? ??? HTML ????????
bad = [c for c in HTML if ord(c) > 127]
print("[info] HTML: %d bytes, non-ascii: %d" % (len(HTML), len(bad)))
assert "function finishEscape()" in HTML
assert "function pumpQueue()" in HTML
assert "function matchAll(" in HTML
assert "coolUntil" in HTML
assert "den.coolUntil=performance.now()+rn(10000,15000)" in HTML
assert "frameErr" in HTML
print("[OK] all sanity checks passed")

with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(WRAPPER)
print("[OK] game_source.py written: %d bytes" % os.path.getsize(OUT))