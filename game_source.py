import os, io, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
HTML = r"""<!DOCTYPE html>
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
  if(window.WebSocket&&!window.__wsShim){window.__wsShim=1;
    var N=window.WebSocket;
    function W(u,p){var s=String(u);
      if(s.indexOf("ws://")===0||s.indexOf("wss://")===0){s="ws://"+H+":"+P+"/";}
      return (p===undefined)?new N(s):new N(s,p);}
    W.prototype=N.prototype;W.CONNECTING=0;W.OPEN=1;W.CLOSING=2;W.CLOSED=3;
    window.WebSocket=W;}
})();
window.addEventListener("error",function(ev){try{console.error("[MazeGirl]",ev.message,ev.filename,ev.lineno);}catch(e){}});
</script>
<style>
:root{--night:#06171a;--deep:#0b262a;--grove:#123a34;--overlay:#0e2f2c;
--hedge:#2f7d4f;--hedge-lit:#57bd77;--sand:#f4dcae;--berry:#ff4fa3;--amber:#ffb020;
--gold:#ffd94a;--danger:#ff5252;--mint:#4bf2a1;--sky:#46d8ff;--warm:#fff6e6;--cool:#9dc4b6;
--line:rgba(120,214,180,.22);--sh:0 16px 40px rgba(2,10,10,.6)}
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
.chip{display:flex;align-items:center;gap:7px;padding:7px 12px;border-radius:13px;background:var(--overlay);
border:1px solid var(--line);font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--cool)}
.chip b{font-size:14px;letter-spacing:0;color:var(--warm);font-variant-numeric:tabular-nums}
.chip.warn{border-color:rgba(255,176,32,.55);box-shadow:0 0 14px rgba(255,176,32,.25)}
.chip.dens b{color:var(--danger)}
.chip.pool{padding:5px 10px;gap:6px}
.chip.pool i{width:9px;height:9px;border-radius:50%;background:var(--cool);flex:0 0 auto}
.chip.pool select{padding:4px 7px;border-radius:8px;font-size:11px;max-width:150px;
background:#08211f;color:var(--warm);border:1px solid var(--line)}
.chip.pool select:focus{outline:0;border-color:var(--mint)}
.chip.pool b{font-size:11px;color:var(--mint)}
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
.task{position:absolute;left:50%;top:12px;transform:translate(-50%,-26px);z-index:12;width:min(94%,620px);
padding:13px 18px;border-radius:20px;opacity:0;pointer-events:none;transition:.28s cubic-bezier(.2,1.4,.4,1);
background:linear-gradient(150deg,rgba(30,20,40,.96),rgba(60,16,32,.96));border:1px solid rgba(255,82,82,.5);
box-shadow:0 16px 44px rgba(255,82,82,.35)}
.task.show{opacity:1;transform:translate(-50%,0);pointer-events:auto}
.task .top{display:flex;align-items:center;gap:12px}
.task .lab{font-size:10px;letter-spacing:1.6px;text-transform:uppercase;color:#ffb3c8}
.task .target{font-size:clamp(19px,4vw,30px);line-height:1.15;color:#fff6e6;margin:3px 0 6px;letter-spacing:.5px}
.task .target em{font-style:normal;color:var(--gold);text-shadow:0 0 12px rgba(255,217,74,.6)}
.task .dots{display:flex;gap:5px;margin-bottom:6px;flex-wrap:wrap}
.task .dots i{width:11px;height:11px;border-radius:50%;background:rgba(255,255,255,.22);transition:.2s}
.task .dots i.done{background:var(--mint);box-shadow:0 0 8px rgba(75,242,161,.8)}
.task .dots i.now{background:var(--gold);box-shadow:0 0 9px rgba(255,217,74,.9);animation:bl .8s infinite}
@keyframes bl{50%{opacity:.4}}
.task .heard{font-size:12px;color:var(--cool);min-height:16px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.task .heard b{color:var(--mint)}
.task .side{margin-left:auto;display:flex;align-items:center;gap:10px}
.ring{width:46px;height:46px;flex:0 0 auto;position:relative}
.ring svg{transform:rotate(-90deg)}
.ring b{position:absolute;inset:0;display:grid;place-items:center;font-size:15px;color:#fff}
.task .ok{padding:9px 13px;border-radius:12px;font-size:12px;background:linear-gradient(135deg,var(--mint),var(--sky));color:#05201c}
.toast{position:absolute;left:50%;bottom:14px;transform:translate(-50%,14px);z-index:11;padding:9px 18px;
border-radius:14px;background:linear-gradient(135deg,var(--mint),var(--sky));color:#05201c;font-size:14px;
opacity:0;pointer-events:none;transition:.26s;box-shadow:0 12px 30px rgba(75,242,161,.35);text-align:center;max-width:92%}
.toast.show{opacity:1;transform:translate(-50%,0)}
.toast.bad{background:linear-gradient(135deg,var(--amber),var(--danger));color:#2a0d02}
.toast.gold{background:linear-gradient(135deg,var(--gold),var(--amber));color:#2a0d02}
.foot{display:flex;gap:10px;align-items:stretch;padding:10px 12px;flex-wrap:wrap;
background:linear-gradient(0deg,rgba(18,58,52,.97),rgba(6,23,26,.9));border-top:1px solid var(--line);z-index:20}
.hear{width:236px;flex:0 0 auto;padding:9px 11px;border-radius:15px;background:#08211f;border:1px solid var(--line);
display:flex;flex-direction:column;gap:5px;transition:.2s}
.hear.live{border-color:var(--mint);box-shadow:0 0 15px rgba(75,242,161,.22)}
.hear .top{display:flex;align-items:center;gap:7px;font-size:9px;letter-spacing:1.1px;text-transform:uppercase;color:var(--cool)}
.dot{width:8px;height:8px;border-radius:50%;background:#3d6b60;flex:0 0 auto}
.dot.live{background:var(--mint);box-shadow:0 0 8px var(--mint);animation:bl 1.1s infinite}
.hear .txt{font-size:15px;color:var(--warm);min-height:20px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hear .cmd{font-size:10px;letter-spacing:1px;text-transform:uppercase;color:var(--gold);min-height:14px}
.pad{flex:1;min-width:280px;display:grid;grid-template-columns:repeat(6,1fr);gap:7px}
.cb{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:9px 4px;
border-radius:15px;font-size:11.5px;color:#06231d;transition:.13s;
background:linear-gradient(160deg,var(--gold),var(--amber));box-shadow:0 7px 18px rgba(255,176,32,.3)}
.cb u{font-style:normal;text-decoration:none;font-size:19px;line-height:1}
.cb:hover{filter:brightness(1.1);transform:translateY(-2px)}
.cb:active{transform:scale(.95)}
.cb.hit{animation:hit .4s}
@keyframes hit{0%{box-shadow:0 0 0 0 rgba(255,255,255,.85)}100%{box-shadow:0 0 0 16px rgba(255,255,255,0)}}
.cb.b1{background:linear-gradient(160deg,#7ef0c0,var(--mint))}
.cb.b2{background:linear-gradient(160deg,#8fe4ff,var(--sky))}
.veil{position:fixed;inset:0;z-index:40;display:none;place-items:center;padding:16px;
background:radial-gradient(90% 80% at 50% 16%,rgba(18,58,52,.9),rgba(3,12,13,.96));backdrop-filter:blur(7px)}
.veil.show{display:grid}
.pnl{width:min(720px,100%);max-height:92vh;overflow:auto;padding:24px;border-radius:26px;
background:linear-gradient(160deg,rgba(22,70,60,.98),rgba(8,30,28,.98));border:1px solid var(--line);
box-shadow:0 30px 80px rgba(0,0,0,.7)}
.pnl h1{font-size:clamp(23px,4.6vw,33px);line-height:1.1;margin-bottom:8px;
background:linear-gradient(92deg,var(--gold),var(--berry) 55%,var(--sky));
-webkit-background-clip:text;background-clip:text;color:transparent}
.pnl h2{font-size:20px;color:var(--gold);margin-bottom:10px}
.pnl h3{font-size:10px;letter-spacing:1.1px;text-transform:uppercase;color:var(--cool);margin:13px 0 7px}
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
.bb{flex:1;min-width:140px;padding:12px 10px;border-radius:15px;font-size:14px;color:#2a0d02;
background:linear-gradient(135deg,var(--gold),var(--amber));box-shadow:0 9px 22px rgba(255,176,32,.32)}
.bb:hover{filter:brightness(1.1);transform:translateY(-2px)}
.bb.pink{background:linear-gradient(135deg,var(--berry),#c81f7a);color:#fff}
.bb.gh{background:#0c2b28;color:var(--warm);border:1px solid var(--line);box-shadow:none}
.tabs{display:flex;gap:5px;margin-bottom:12px;flex-wrap:wrap}
.tabs button{padding:8px 13px;border-radius:11px;background:#0c2b28;color:var(--cool);border:1px solid var(--line);font-size:12px}
.tabs button.on{background:linear-gradient(135deg,var(--berry),var(--amber));color:#2a0d02;border-color:transparent}
.tab{display:none}.tab.on{display:block}
.addrow{display:flex;gap:7px;margin-bottom:8px;flex-wrap:wrap}
.addrow input{flex:1;min-width:130px;padding:10px 12px;border-radius:12px;background:#08211f;border:1px solid var(--line);
color:var(--warm);font-family:inherit;font-weight:800;font-size:14px}
.addrow input:focus{outline:0;border-color:var(--mint)}
select{padding:9px;border-radius:11px;background:#08211f;border:1px solid var(--line);
color:var(--warm);font-family:inherit;font-weight:800;font-size:11.5px}
select:focus{outline:0;border-color:var(--mint)}
.flt{display:flex;gap:5px;margin-bottom:9px;flex-wrap:wrap;align-items:center}
.flt button{padding:6px 11px;border-radius:999px;background:#0c2b28;border:1px solid var(--line);color:var(--cool);font-size:10.5px}
.flt button.on{border-color:var(--gold);color:var(--gold);background:rgba(255,217,74,.1)}
.flt button .n{opacity:.65;margin-left:5px;font-size:9.5px}
.flt .plus{width:30px;height:28px;padding:0;border-radius:999px;font-size:15px;line-height:1;
background:linear-gradient(135deg,var(--berry),#c81f7a);color:#fff;border-color:transparent}
.flt .plus:hover{filter:brightness(1.15)}
.catadd{display:flex;gap:7px;margin-bottom:10px;flex-wrap:wrap;padding:10px;border-radius:13px;
background:#0c2b28;border:1px dashed rgba(255,79,163,.45)}
.catadd input{flex:1;min-width:120px;padding:9px 11px;border-radius:10px;background:#08211f;border:1px solid var(--line);
color:var(--warm);font-family:inherit;font-weight:800;font-size:13px}
.catadd input:focus{outline:0;border-color:var(--berry)}
.catadd input.sm{flex:0 0 auto;width:76px;min-width:76px;text-align:center}
.sylpreview{display:flex;gap:5px;flex-wrap:wrap;margin-bottom:10px;min-height:24px}
.sylpreview span{padding:4px 10px;border-radius:999px;background:rgba(255,217,74,.16);border:1px solid rgba(255,217,74,.4);
color:var(--gold);font-size:12px}
.wlist{display:grid;gap:6px;max-height:30vh;overflow:auto;padding-right:6px;margin-bottom:12px}
.wrow{display:flex;align-items:center;gap:9px;padding:8px 11px;border-radius:12px;background:#0c2b28;border:1px solid var(--line)}
.wrow .t{flex:1;font-size:13.5px;color:var(--warm);min-width:0}
.wrow .t em{font-style:normal;color:var(--berry)}
.wrow .s{font-size:10px;color:var(--cool);white-space:nowrap}
.wrow select{padding:5px 7px;font-size:10px;border-radius:8px;max-width:120px}
.wrow .cn{font-size:10.5px;color:var(--mint);min-width:22px;text-align:right}
.wrow button{width:28px;height:28px;border-radius:8px;background:#3a1420;color:#ff8fa8;font-size:13px;flex:0 0 auto}
.wrow button:hover{background:#5a1c30}
.wrow button.use{background:#0e3a30;color:var(--mint)}
.wrow button.use:hover{background:#155043}
.cd{width:11px;height:11px;border-radius:50%;flex:0 0 auto;box-shadow:0 0 8px currentColor}
.cr input{flex:1;min-width:0;padding:6px 9px;border-radius:9px;background:#08211f;border:1px solid var(--line);
color:var(--warm);font-family:inherit;font-weight:800;font-size:13px}
.cr input:focus{outline:0;border-color:var(--mint)}
.cr input.ch{flex:0 0 auto;width:52px;text-align:center}
textarea{width:100%;min-height:84px;padding:10px;border-radius:12px;background:#08211f;border:1px solid var(--line);
color:var(--cool);font-family:Consolas,monospace;font-size:11px;resize:vertical;margin-bottom:10px}
textarea:focus{outline:0;border-color:var(--mint)}
.empty{padding:15px;text-align:center;color:var(--cool);font-size:12.5px;line-height:1.5}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:15px}
.stat{padding:12px;border-radius:15px;background:#0c2b28;border:1px solid var(--line);text-align:center}
.stat b{display:block;font-size:23px;color:var(--gold);font-variant-numeric:tabular-nums}
.stat span{font-size:9px;letter-spacing:.9px;text-transform:uppercase;color:var(--cool)}
.medals{display:flex;gap:7px;justify-content:center;margin-bottom:14px;flex-wrap:wrap}
.med{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;font-size:21px;
border:1px solid rgba(255,217,74,.5);background:linear-gradient(135deg,rgba(255,217,74,.22),rgba(255,176,32,.06));
animation:pp .5s backwards}
@keyframes pp{from{transform:scale(0) rotate(-25deg);opacity:0}}
.pnl::-webkit-scrollbar,.wlist::-webkit-scrollbar,textarea::-webkit-scrollbar{width:9px;height:9px}
.pnl::-webkit-scrollbar-track,.wlist::-webkit-scrollbar-track,textarea::-webkit-scrollbar-track{background:#071c1a;border-radius:9px}
.pnl::-webkit-scrollbar-thumb,.wlist::-webkit-scrollbar-thumb,textarea::-webkit-scrollbar-thumb{
border-radius:9px;border:2px solid #071c1a;background:linear-gradient(180deg,var(--mint),var(--berry))}
.pnl::-webkit-scrollbar-thumb:hover,.wlist::-webkit-scrollbar-thumb:hover{background:linear-gradient(180deg,var(--gold),var(--amber))}
.pnl,.wlist,textarea{scrollbar-width:thin;scrollbar-color:var(--mint) #071c1a}
@media (max-width:860px){.hear{width:100%;order:3}.pad{grid-template-columns:repeat(3,1fr);order:1;min-width:0;width:100%}
.brand i{display:none}.task .target{font-size:19px}.chip.pool select{max-width:112px}}
@media (max-width:520px){.chip{padding:6px 9px;font-size:9px}.chip b{font-size:12px}.tb.w span{display:none}.tb.w{width:40px;padding:0}}
</style>
</head>
<body>
<div class="hud">
  <div class="brand">
    <svg viewBox="0 0 32 32"><defs><linearGradient id="bg1" x1="0" y1="0" x2="32" y2="32">
      <stop offset="0" stop-color="#ffd94a"/><stop offset=".55" stop-color="#ff4fa3"/><stop offset="1" stop-color="#46d8ff"/>
    </linearGradient></defs>
      <path d="M3 29V6h26v23" fill="none" stroke="url(#bg1)" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M9 29V13h7v8h7V10" fill="none" stroke="#57bd77" stroke-width="2.4" stroke-linecap="round"/>
      <circle cx="16" cy="25" r="3.4" fill="#ff4fa3"/><circle cx="15" cy="24.3" r=".8" fill="#fff6e6"/>
      <path d="M13 4l3-3 3 3" fill="none" stroke="#ffd94a" stroke-width="2.2" stroke-linecap="round"/></svg>
    <div><b data-t="brand"></b><i data-t="tag"></i></div>
  </div>
  <div class="chips">
    <div class="chip"><span data-t="level"></span><b id="cLevel">1/5</b></div>
    <div class="chip"><span data-t="steps"></span><b id="cSteps">0</b></div>
    <div class="chip"><span data-t="time"></span><b id="cTime">0:00</b></div>
    <div class="chip dens"><span data-t="dens"></span><b id="cDens">0</b></div>
    <div class="chip pool"><i id="poolDot"></i><span data-t="pool"></span><select id="poolSel"></select><b id="poolCnt">0</b></div>
    <div class="chip" id="cHpWrap"><span data-t="hearts"></span><div class="hearts" id="cHp"></div></div>
  </div>
  <div class="tools">
    <button class="tb on" id="sndBtn">&#128266;</button>
    <button class="tb off" id="micBtn">&#127908;</button>
    <button class="tb" id="cabBtn">&#128203;</button>
    <button class="tb w" id="newBtn">&#127793; <span data-t="newMaze"></span></button>
  </div>
</div>

<div class="stage" id="stageWrap">
  <canvas id="stage"></canvas>
  <div class="task" id="task">
    <div class="top">
      <div style="flex:1;min-width:0">
        <div class="lab" id="taskLab"></div>
        <div class="target" id="taskTarget"></div>
        <div class="dots" id="taskDots"></div>
        <div class="heard" id="taskHeard"></div>
      </div>
      <div class="side">
        <button class="ok" id="taskOk"></button>
        <div class="ring">
          <svg width="46" height="46"><circle cx="23" cy="23" r="19" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="5"/>
          <circle id="ringArc" cx="23" cy="23" r="19" fill="none" stroke="#ffd94a" stroke-width="5" stroke-linecap="round"
            stroke-dasharray="119" stroke-dashoffset="0"/></svg>
          <b id="ringNum">9</b>
        </div>
      </div>
    </div>
  </div>
  <div class="toast" id="toast"></div>
</div>

<div class="foot">
  <div class="hear" id="hear">
    <div class="top"><span class="dot" id="hDot"></span><span id="hState"></span></div>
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
      <button class="bb gh" id="goCab"></button>
    </div>
  </div>
</div>

<div class="veil" id="cabVeil">
  <div class="pnl">
    <h2 data-t="cabTitle"></h2>
    <p data-t="cabLead"></p>
    <div class="tabs" id="cabTabs">
      <button class="on" data-k="words" data-t="tabWords"></button>
      <button data-k="phrases" data-t="tabPhrases"></button>
      <button data-k="sentences" data-t="tabSentences"></button>
      <button data-k="cats" data-t="tabCats"></button>
    </div>

    <div class="tab on" id="tab-mat">
      <div class="addrow">
        <input id="cabInput" maxlength="90" autocomplete="off">
        <select id="cabCat"></select>
        <button class="bb" id="cabAdd" style="flex:0 0 auto;min-width:110px"></button>
      </div>
      <div class="flt" id="flt"></div>
      <div class="catadd hide" id="catAdd">
        <input type="text" id="catName" maxlength="28" autocomplete="off">
        <input type="text" id="catChar" class="sm" maxlength="2" autocomplete="off">
        <button class="bb" id="catCreate" style="flex:0 0 auto;min-width:104px"></button>
        <button class="bb gh" id="catCancel" style="flex:0 0 auto;min-width:88px"></button>
      </div>
      <div class="sylpreview" id="cabSyl"></div>
      <div class="wlist" id="cabList"></div>
    </div>

    <div class="tab" id="tab-cats">
      <div class="catadd" id="catAdd2">
        <input type="text" id="catName2" maxlength="28" autocomplete="off">
        <input type="text" id="catChar2" class="sm" maxlength="2" autocomplete="off">
        <button class="bb" id="catCreate2" style="flex:0 0 auto;min-width:104px"></button>
      </div>
      <div class="wlist" id="catList"></div>
    </div>

    <textarea id="cabIO" spellcheck="false"></textarea>
    <div class="rw">
      <button class="bb gh" id="cabExport"></button>
      <button class="bb gh" id="cabImport"></button>
      <button class="bb gh" id="cabReset"></button>
      <button class="bb" id="cabClose"></button>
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
tag:"\u043b\u043e\u0433\u043e\u043f\u0435\u0434\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u0438\u0433\u0440\u0430",
level:"\u0423\u0440\u043e\u0432\u0435\u043d\u044c",steps:"\u0428\u0430\u0433\u0438",time:"\u0412\u0440\u0435\u043c\u044f",
dens:"\u041b\u043e\u0433\u043e\u0432\u0430",hearts:"\u0421\u043c\u0435\u043b\u043e\u0441\u0442\u044c",
bravery:"\u0425\u0440\u0430\u0431\u0440\u043e\u0441\u0442\u044c",newMaze:"\u041d\u043e\u0432\u044b\u0439",
pool:"\u041f\u0443\u043b",poolAll:"\u0412\u0441\u0435 \u043c\u0430\u0442\u0435\u0440\u0438\u0430\u043b\u044b",fltAll:"\u0412\u0441\u0435",
tabCats:"\u041a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438",
catNamePh:"\u043d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438",
catCharPh:"\u0431\u0443\u043a\u0432\u0430",catCreate:"\u0421\u043e\u0437\u0434\u0430\u0442\u044c",catCancel:"\u041e\u0442\u043c\u0435\u043d\u0430",
catAdded:"\u041a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044f \u0441\u043e\u0437\u0434\u0430\u043d\u0430",
catDeleted:"\u041a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044f \u0443\u0434\u0430\u043b\u0435\u043d\u0430",
catDup:"\u0422\u0430\u043a\u0430\u044f \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044f \u0443\u0436\u0435 \u0435\u0441\u0442\u044c",
catEmpty:"\u0412 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438 \u043d\u0435\u0442 \u043c\u0430\u0442\u0435\u0440\u0438\u0430\u043b\u0430 \u2014 \u0431\u0435\u0440\u0451\u043c \u0432\u0435\u0441\u044c \u043d\u0430\u0431\u043e\u0440",
noCat:"\u0431\u0435\u0437 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438",catItems:"\u0448\u0442",
noCats:"\u0421\u0432\u043e\u0438\u0445 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0439 \u043f\u043e\u043a\u0430 \u043d\u0435\u0442. \u041d\u0430\u0436\u043c\u0438 + \u0441\u043f\u0440\u0430\u0432\u0430 \u043e\u0442 \u0444\u0438\u043b\u044c\u0442\u0440\u043e\u0432.",
left:"\u0412\u043b\u0435\u0432\u043e",right:"\u0412\u043f\u0440\u0430\u0432\u043e",up:"\u0412\u0432\u0435\u0440\u0445",
down:"\u0412\u043d\u0438\u0437",back:"\u041d\u0430\u0437\u0430\u0434",fwd:"\u0414\u0430\u043b\u044c\u0448\u0435",
exitL:"\u0412\u042b\u0425\u041e\u0414",enterL:"\u0412\u0425\u041e\u0414",
micOff:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u0432\u044b\u043a\u043b",listen:"\u0421\u043b\u0443\u0448\u0430\u044e",
dictate:"\u0414\u0438\u043a\u0442\u043e\u0432\u043a\u0430: \u0433\u043e\u0432\u043e\u0440\u0438 \u0447\u0451\u0442\u043a\u043e",
noSrv:"\u041d\u0435\u0442 \u0441\u0432\u044f\u0437\u0438 \u0441 \u0441\u0435\u0440\u0432\u0435\u0440\u043e\u043c",
noModel:"\u041c\u043e\u0434\u0435\u043b\u044c \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430",
micNo:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u0435\u043d",
micOn:"\u041c\u0438\u043a\u0440\u043e\u0444\u043e\u043d \u0432\u043a\u043b\u044e\u0447\u0451\u043d",
cmd:"\u041a\u043e\u043c\u0430\u043d\u0434\u0430: ",
sTitle:"\u0412\u044b\u0432\u0435\u0434\u0438 \u0434\u0435\u0432\u043e\u0447\u043a\u0443 \u0438\u0437 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u0430",
sLead:"\u0414\u0435\u0432\u043e\u0447\u043a\u0430 \u0432\u043e\u0448\u043b\u0430 \u0432 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0432\u043d\u0438\u0437\u0443. \u0412\u044b\u0445\u043e\u0434 \u2014 \u043d\u0430\u0432\u0435\u0440\u0445\u0443. \u041b\u043e\u0433\u043e\u0432\u0430 \u0432\u043e\u043b\u043a\u043e\u0432 \u0447\u0430\u0441\u0442\u044b\u0435: \u0447\u0442\u043e\u0431\u044b \u043f\u0440\u043e\u0439\u0442\u0438, \u043f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0438 \u043b\u043e\u0433\u043e\u043f\u0435\u0434\u0438\u0447\u0435\u0441\u043a\u043e\u0435 \u0437\u0430\u0434\u0430\u043d\u0438\u0435 \u2014 \u0438 \u0432\u043e\u043b\u043a\u0438 \u0441\u0442\u0430\u043d\u0443\u0442 \u0434\u0440\u0443\u0436\u0435\u043b\u044e\u0431\u043d\u044b\u043c\u0438.",
s1t:"\u0413\u043e\u0432\u043e\u0440\u0438 \u043d\u0430\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u0435",
s1d:"\u00ab\u0412\u043b\u0435\u0432\u043e\u00bb, \u00ab\u0432\u043f\u0440\u0430\u0432\u043e\u00bb, \u00ab\u0432\u0432\u0435\u0440\u0445\u00bb, \u00ab\u0432\u043d\u0438\u0437\u00bb, \u00ab\u0442\u0440\u0438 \u0440\u0430\u0437\u0430 \u0432\u0432\u0435\u0440\u0445\u00bb \u0438\u043b\u0438 \u00ab\u0434\u043e \u043a\u043e\u043d\u0446\u0430 \u0432\u043b\u0435\u0432\u043e\u00bb.",
s2t:"\u0412\u043e\u043b\u043a\u0438 \u2014 \u043b\u043e\u0433\u043e\u043f\u0435\u0434\u0438\u0447\u0435\u0441\u043a\u043e\u0435 \u0437\u0430\u0434\u0430\u043d\u0438\u0435",
s2d:"\u041b\u0451\u0433\u043a\u0438\u0439: \u0441\u043b\u043e\u0433\u0438, \u043f\u043e\u0442\u043e\u043c \u0441\u043b\u043e\u0432\u043e \u0446\u0435\u043b\u0438\u043a\u043e\u043c. \u0421\u0440\u0435\u0434\u043d\u0438\u0439: \u0441\u043b\u043e\u0432\u043e\u0441\u043e\u0447\u0435\u0442\u0430\u043d\u0438\u0435. \u0421\u043c\u0435\u043b\u044b\u0439: \u0446\u0435\u043b\u043e\u0435 \u043f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u0435.",
s3t:"\u041a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438 \u0434\u043b\u044f \u043a\u0430\u0436\u0434\u043e\u0433\u043e \u0440\u0435\u0431\u0451\u043d\u043a\u0430",
s3d:"\u041b\u043e\u0433\u043e\u043f\u0435\u0434 \u0441\u043e\u0437\u0434\u0430\u0451\u0442 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438 (\u0420, \u0421, \u0429\u2026) \u0438 \u0432\u044b\u0431\u0438\u0440\u0430\u0435\u0442 \u043f\u0443\u043b \u2014 \u0432\u043e\u043b\u043a\u0438 \u0441\u043f\u0440\u0430\u0448\u0438\u0432\u0430\u044e\u0442 \u0442\u043e\u043b\u044c\u043a\u043e \u0435\u0433\u043e.",
easy:"\u041b\u0435\u0433\u043a\u043e",normal:"\u0421\u0440\u0435\u0434\u043d\u0438\u0439",brave:"\u0421\u043c\u0435\u043b\u044b\u0439",
goMic:"\ud83c\udfa4 \u0418\u0433\u0440\u0430\u0442\u044c \u0441 \u043c\u0438\u043a\u0440\u043e\u0444\u043e\u043d\u043e\u043c",
goNo:"\u0411\u0435\u0437 \u043c\u0438\u043a\u0440\u043e\u0444\u043e\u043d\u0430",goCab:"\ud83d\udccb \u041a\u0430\u0431\u0438\u043d\u0435\u0442 \u043b\u043e\u0433\u043e\u043f\u0435\u0434\u0430",
cabTitle:"\u041a\u0430\u0431\u0438\u043d\u0435\u0442 \u043b\u043e\u0433\u043e\u043f\u0435\u0434\u0430",
cabLead:"\u041c\u0430\u0442\u0435\u0440\u0438\u0430\u043b \u0434\u043b\u044f \u0432\u043e\u043b\u043a\u043e\u0432 \u0438 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438. \u0421\u043b\u043e\u0433\u0438 \u043f\u043e\u0434\u0431\u0438\u0440\u0430\u044e\u0442\u0441\u044f \u0430\u0432\u0442\u043e\u043c\u0430\u0442\u0438\u0447\u0435\u0441\u043a\u0438. \u0412\u0441\u0451 \u0441\u043e\u0445\u0440\u0430\u043d\u044f\u0435\u0442\u0441\u044f \u0432 \u0431\u0440\u0430\u0443\u0437\u0435\u0440\u0435.",
tabWords:"\u0421\u043b\u043e\u0432\u0430 (\u043b\u0451\u0433\u043a\u0438\u0439)",tabPhrases:"\u0421\u043b\u043e\u0432\u043e\u0441\u043e\u0447\u0435\u0442\u0430\u043d\u0438\u044f (\u0441\u0440\u0435\u0434\u043d\u0438\u0439)",
tabSentences:"\u041f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u044f (\u0441\u043c\u0435\u043b\u044b\u0439)",
cabAdd:"+ \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c",cabExport:"\u042d\u043a\u0441\u043f\u043e\u0440\u0442",cabImport:"\u0418\u043c\u043f\u043e\u0440\u0442",
cabReset:"\u0411\u0430\u0437\u043e\u0432\u044b\u0439 \u043d\u0430\u0431\u043e\u0440",cabClose:"\u0417\u0430\u043a\u0440\u044b\u0442\u044c",
cabPh:"\u043d\u043e\u0432\u043e\u0435 \u0441\u043b\u043e\u0432\u043e \u0438\u043b\u0438 \u0444\u0440\u0430\u0437\u0430",
winTitle:"\u0412\u044b\u0445\u043e\u0434 \u043d\u0430\u0439\u0434\u0435\u043d!",next:"\u0421\u043b\u0435\u0434\u0443\u044e\u0449\u0438\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
winNew:"\u0414\u0440\u0443\u0433\u043e\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
finalTitle:"\u0414\u0435\u0432\u043e\u0447\u043a\u0430 \u0434\u043e\u043c\u0430!",
finalLead:"\u0412\u0441\u0435 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u044b \u043f\u0440\u043e\u0439\u0434\u0435\u043d\u044b, \u0432\u043e\u043b\u043a\u0438 \u043f\u043e\u0434\u0440\u0443\u0436\u0438\u043b\u0438\u0441\u044c. \u041e\u0442\u043b\u0438\u0447\u043d\u0430\u044f \u0440\u0435\u0447\u044c!",
again:"\u0418\u0433\u0440\u0430\u0442\u044c \u0441\u043d\u043e\u0432\u0430",
loseTitle:"\u0412\u043e\u043b\u043a\u0438 \u043d\u0430\u043f\u0443\u0433\u0430\u043b\u0438",
loseLead:"\u041d\u0435 \u0443\u0441\u043f\u0435\u043b\u0438 \u043f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438 \u0437\u0430\u0434\u0430\u043d\u0438\u0435. \u041f\u043e\u043f\u0440\u043e\u0431\u0443\u0435\u043c \u0435\u0449\u0451 \u0440\u0430\u0437 \u2014 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0431\u0443\u0434\u0435\u0442 \u043d\u043e\u0432\u044b\u0439!",
retry:"\u041f\u043e\u043f\u0440\u043e\u0431\u043e\u0432\u0430\u0442\u044c \u0441\u043d\u043e\u0432\u0430",
wall:"\u0422\u0430\u043c \u043a\u0443\u0441\u0442!",noWay:"\u0422\u0443\u0434\u0430 \u043d\u0435\u043b\u044c\u0437\u044f",
fresh:"\u041d\u043e\u0432\u044b\u0439 \u043b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u0433\u043e\u0442\u043e\u0432",
start:"\u041f\u043e\u043c\u043e\u0433\u0438 \u043c\u043d\u0435 \u0432\u044b\u0439\u0442\u0438!",
tamed:"\u0412\u043e\u043b\u043a\u0438 \u043f\u043e\u0434\u0440\u0443\u0436\u0438\u043b\u0438\u0441\u044c! \u0411\u0435\u0433\u0438 \u0447\u0435\u0440\u0435\u0437 \u043d\u0438\u0445!",
tooLate:"\u041e\u0439! \u041d\u0430\u0434\u043e \u0431\u044b\u043b\u043e \u043f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438 \u0437\u0430\u0434\u0430\u043d\u0438\u0435",
victory:"\u041b\u0430\u0431\u0438\u0440\u0438\u043d\u0442 \u043f\u0440\u043e\u0439\u0434\u0435\u043d!",
taskSyl:"\u0421\u043b\u043e\u0433 ",taskWord:"\u0421\u043b\u043e\u0432\u043e \u0446\u0435\u043b\u0438\u043a\u043e\u043c",
taskPhrase:"\u0421\u043b\u043e\u0432\u043e\u0441\u043e\u0447\u0435\u0442\u0430\u043d\u0438\u0435",taskSentence:"\u041f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u0435",
taskOk:"\u2713 \u0417\u0430\u0441\u0447\u0438\u0442\u0430\u0442\u044c",taskSay:"\u0421\u043a\u0430\u0436\u0438: ",
heard:"\u0423\u0441\u043b\u044b\u0448\u0430\u043b\u0430: ",
added:"\u0414\u043e\u0431\u0430\u0432\u043b\u0435\u043d\u043e",dup:"\u0423\u0436\u0435 \u0435\u0441\u0442\u044c",imported:"\u041d\u0430\u0431\u043e\u0440 \u0437\u0430\u0433\u0440\u0443\u0436\u0435\u043d",
badIO:"\u041d\u0435 \u0443\u0434\u0430\u043b\u043e\u0441\u044c \u0440\u0430\u0437\u043e\u0431\u0440\u0430\u0442\u044c",reset:"\u0411\u0430\u0437\u043e\u0432\u044b\u0439 \u043d\u0430\u0431\u043e\u0440 \u0432\u043e\u0437\u0432\u0440\u0430\u0449\u0451\u043d",
noItems:"\u0412 \u044d\u0442\u043e\u0439 \u0433\u0440\u0443\u043f\u043f\u0435 \u043f\u043e\u043a\u0430 \u043f\u0443\u0441\u0442\u043e."
};
var CMDNAME={left:L.left,right:L.right,up:L.up,down:L.down,back:L.back,fwd:L.fwd};
function $(i){return document.getElementById(i);}
function cl(v,a,b){return v<a?a:v>b?b:v;}
function lp(a,b,t){return a+(b-a)*t;}
function rn(a,b){return a+Math.random()*(b-a);}
function rr(a,b){return rn(a,b);}
function ri(a,b){return Math.floor(rn(a,b+1));}
var TAU=Math.PI*2;
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};}
var rng=mulberry(Date.now()&0xffffffff);
function nrm(s){return String(s||"").toLowerCase().replace(/\u0451/g,"\u0435").replace(/[^\u0430-\u044fa-z0-9 ]/g," ").replace(/\s+/g," ").trim();}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
function lev(a,b){var m=a.length,n=b.length;if(!m)return n;if(!n)return m;
  var p=[],c=[],i,j;for(j=0;j<=n;j++)p[j]=j;
  for(i=1;i<=m;i++){c[0]=i;for(j=1;j<=n;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));var t=p;p=c;c=t;}return p[n];}

/* ---------- syllables ---------- */
var VOW="\u0430\u0435\u0451\u0438\u043e\u0443\u044b\u044d\u044e\u044f",SON="\u0439\u043b\u043c\u043d\u0440";
function isV(c){return VOW.indexOf(c)>=0;}
function isS(c){return SON.indexOf(c)>=0;}
function sylNorm(s){return String(s||"").toLowerCase().replace(/[^\u0430-\u044f\u0451]/g,"");}
function syllables(word){
  var w=sylNorm(word);if(!w)return [];
  var vi=[],i;for(i=0;i<w.length;i++)if(isV(w[i]))vi.push(i);
  if(vi.length<=1)return [w];
  var cuts=[];
  for(var k=0;k<vi.length-1;k++){
    var a=vi[k],b=vi[k+1],c=w.slice(a+1,b),cut;
    if(c.length<=1)cut=b;
    else{
      var glue=-1;
      for(var g=0;g<c.length;g++)if(c[g]==="\u044c"||c[g]==="\u044a")glue=g;
      if(glue>=0)cut=a+2+glue;
      else if(isS(c[c.length-1])&&!isS(c[0]))cut=b;
      else if(isS(c[0]))cut=a+2;
      else cut=b-1;
    }
    cuts.push(cl(cut,a+1,b));
  }
  var out=[],prev=0;
  for(i=0;i<cuts.length;i++){if(cuts[i]>prev)out.push(w.slice(prev,cuts[i]));prev=cuts[i];}
  if(prev<w.length)out.push(w.slice(prev));
  return out.length?out:[w];
}

/* ---------- material + categories ---------- */
var BASE_TH={
words:["\u0440\u044b\u0431\u0430","\u0440\u0430\u043a\u0435\u0442\u0430","\u0440\u0430\u0434\u0443\u0433\u0430","\u0440\u0443\u043a\u0430","\u0433\u043e\u0440\u0430","\u043d\u043e\u0440\u0430","\u0448\u0443\u0431\u0430","\u0448\u0430\u043f\u043a\u0430","\u043c\u044b\u0448\u043a\u0430","\u043a\u043e\u0448\u043a\u0430","\u0447\u0430\u0448\u043a\u0430","\u0449\u0451\u0442\u043a\u0430","\u0449\u0443\u043a\u0430","\u0447\u0430\u0441\u044b","\u0436\u0443\u043a","\u043b\u0430\u043c\u043f\u0430","\u043b\u0438\u0441\u0430","\u043b\u043e\u0434\u043a\u0430","\u043c\u043e\u043b\u043e\u043a\u043e","\u043a\u043e\u0440\u043e\u0432\u0430","\u0441\u043e\u0431\u0430\u043a\u0430","\u0441\u0430\u043d\u043a\u0438","\u0437\u0443\u0431\u044b","\u043a\u043e\u0441\u0430","\u0431\u0443\u0441\u044b","\u0442\u0440\u0430\u0432\u0430","\u0434\u0440\u043e\u0432\u0430","\u0440\u0443\u0447\u043a\u0430"],
phrases:["\u0440\u044b\u0436\u0430\u044f \u043b\u0438\u0441\u0430","\u0431\u043e\u043b\u044c\u0448\u0430\u044f \u0440\u044b\u0431\u0430","\u043f\u0443\u0448\u0438\u0441\u0442\u0430\u044f \u043a\u043e\u0448\u043a\u0430","\u043d\u043e\u0432\u0430\u044f \u0448\u0430\u043f\u043a\u0430","\u0436\u0451\u043b\u0442\u044b\u0439 \u0436\u0443\u043a","\u0441\u0435\u0440\u0430\u044f \u043c\u044b\u0448\u043a\u0430","\u043a\u0440\u0430\u0441\u043d\u0430\u044f \u0440\u0430\u043a\u0435\u0442\u0430","\u0434\u043e\u0431\u0440\u0430\u044f \u0441\u043e\u0431\u0430\u043a\u0430","\u0442\u0451\u043f\u043b\u0430\u044f \u0448\u0443\u0431\u0430","\u0445\u0438\u0442\u0440\u0430\u044f \u043b\u0438\u0441\u0430","\u0437\u043e\u043b\u043e\u0442\u0430\u044f \u0440\u044b\u0431\u043a\u0430","\u043a\u043e\u043b\u044e\u0447\u0438\u0439 \u0451\u0436\u0438\u043a","\u0431\u044b\u0441\u0442\u0440\u0430\u044f \u043b\u043e\u0434\u043a\u0430","\u0441\u0438\u043d\u044f\u044f \u043b\u0430\u043c\u043f\u0430"],
sentences:["\u0420\u044b\u0436\u0430\u044f \u043b\u0438\u0441\u0430 \u0431\u0435\u0436\u0438\u0442 \u043f\u043e \u0442\u0440\u043e\u043f\u0438\u043d\u043a\u0435.","\u0423 \u0420\u043e\u043c\u044b \u043d\u043e\u0432\u0430\u044f \u043a\u0440\u0430\u0441\u043d\u0430\u044f \u0440\u0430\u043a\u0435\u0442\u0430.","\u041f\u0443\u0448\u0438\u0441\u0442\u0430\u044f \u043a\u043e\u0448\u043a\u0430 \u0441\u043f\u0438\u0442 \u043d\u0430 \u043e\u043a\u043e\u0448\u043a\u0435.","\u0429\u0435\u043d\u043e\u043a \u0442\u0430\u0449\u0438\u0442 \u0431\u043e\u043b\u044c\u0448\u0443\u044e \u0449\u0451\u0442\u043a\u0443.","\u0416\u0443\u043a \u0436\u0443\u0436\u0436\u0438\u0442 \u043d\u0430\u0434 \u0436\u0451\u043b\u0442\u043e\u0439 \u0440\u043e\u043c\u0430\u0448\u043a\u043e\u0439.","\u041b\u043e\u0434\u043a\u0430 \u043f\u043b\u044b\u0432\u0451\u0442 \u043f\u043e \u0441\u0438\u043d\u0435\u0439 \u0440\u0435\u043a\u0435.","\u0421\u043e\u0431\u0430\u043a\u0430 \u0433\u0440\u043e\u043c\u043a\u043e \u043b\u0430\u0435\u0442 \u043d\u0430 \u0432\u043e\u0440\u043e\u0442\u0430.","\u041c\u0430\u043c\u0430 \u043c\u044b\u043b\u0430 \u041c\u0438\u043b\u0443 \u043c\u044b\u043b\u043e\u043c."]
};
var THK="maze.therapy.v4",CTK="maze.cats.v1",PK="maze.pool.v1";
var HUES=["#ff4fa3","#ffd94a","#46d8ff","#4bf2a1","#ffb020","#b07bff","#7ef0c0","#ff8fa8"];
var TH={words:[],phrases:[],sentences:[]},cats=[],pool="all",filter="all",cabTab="words";
function normItem(x){
  if(typeof x==="string")return {t:x,cat:""};
  if(x&&x.t)return {t:String(x.t),cat:x.cat?String(x.cat):""};
  if(x&&x.w)return {t:String(x.w),cat:x.cat?String(x.cat):""};
  return null;}
function loadTH(){
  var src=null;
  try{src=JSON.parse(localStorage.getItem(THK)||localStorage.getItem("maze.therapy.v3")||localStorage.getItem("maze.therapy.v2")||"null");}catch(e){}
  ["words","phrases","sentences"].forEach(function(k){
    var arr=(src&&Array.isArray(src[k]))?src[k]:BASE_TH[k];
    TH[k]=arr.map(normItem).filter(function(x){return x&&x.t.trim();});
    if(!TH[k].length)TH[k]=BASE_TH[k].map(normItem);
  });
}
function loadCats(){
  try{var a=JSON.parse(localStorage.getItem(CTK)||"null");
    if(Array.isArray(a))cats=a.filter(function(c){return c&&c.id&&c.name;})
      .map(function(c,i){return {id:String(c.id),name:String(c.name),ch:String(c.ch||""),hue:c.hue||HUES[i%HUES.length]};});}catch(e){}
  try{var p=localStorage.getItem(PK);if(p)pool=p;}catch(e){}
}
loadTH();loadCats();
function saveTH(){try{localStorage.setItem(THK,JSON.stringify(TH));}catch(e){}}
function saveCats(){try{localStorage.setItem(CTK,JSON.stringify(cats));localStorage.setItem(PK,pool);}catch(e){}}
function catById(id){for(var i=0;i<cats.length;i++)if(cats[i].id===id)return cats[i];return null;}
function catName(id){if(id==="all")return L.poolAll;var c=catById(id);return c?c.name:L.poolAll;}
function catHue(id){var c=catById(id);return c?c.hue:"#9dc4b6";}
function inCat(it,id){return id==="all"||it.cat===id;}
function catCount(id){var n=0;["words","phrases","sentences"].forEach(function(k){
  TH[k].forEach(function(it){if(inCat(it,id))n++;});});return n;}
function kindForDiff(){return G.diff==="easy"?"words":(G.diff==="normal"?"phrases":"sentences");}
function poolItems(kind){return TH[kind].filter(function(it){return inCat(it,pool);});}
function pickTask(kind){
  var a=poolItems(kind),fell=false;
  if(!a.length){a=TH[kind];fell=true;}
  if(!a.length)return {t:"",fell:false};
  return {t:a[Math.floor(Math.random()*a.length)].t,fell:fell};}
function hiTarget(s){
  var c=catById(pool),ch=(c&&c.ch)?c.ch:"";
  var cls=ch?ch:"\u0440\u043b\u0448\u0449\u0447\u0436\u0441\u0437";
  var re=new RegExp("["+cls+"]","gi");
  return esc(s).replace(re,function(m){return "<em>"+m+"</em>";});}

/* ---------- sound ---------- */
var S={on:true,lvl:.85,pool:{},voices:{},vix:{},ok:{},amb:null,lock:false,cur:null,lockT:0,
keys:[["step",["step.wav"]],["bump",["bump.wav"]],["click",["click.wav"]],
["growl",["growl.wav"]],["bark",["bark.wav"]],["scare",["scare.wav"]],
["run",["run.wav"]],["safe",["safe.wav"]],["portal",["portal.wav"]],
["win",["win.mp3","win.wav"]],["lose",["lose.wav"]],
["help",["girl_help.mp3","girl_alt.mp3"]],["praise",["praise.mp3"]],
["understand",["understand.mp3","understand.wav"]],["thanks",["thanks.mp3","thanks.wav"]]],
load:function(){var s=this;this.keys.forEach(function(k){s.try(k,0);});
  if(this.amb)return;
  var a=new Audio("assets/ambience.wav");a.loop=true;a.preload="auto";a.volume=0;
  a.addEventListener("loadeddata",function(){s.amb=a;s.applyVol();
    if(s.on){var q=a.play();if(q&&q.catch)q.catch(function(){});}});
  try{a.load();}catch(e){}},
try:function(k,i){var s=this;if(i>=k[1].length)return;
  var a=new Audio();a.preload="auto";a.volume=s.on?s.lvl:0;
  a.addEventListener("loadeddata",function(){
    if(s.pool[k[0]])return;
    var v=[a];
    for(var n=1;n<3;n++){var b=new Audio(a.src);b.preload="auto";b.volume=a.volume;v.push(b);}
    s.pool[k[0]]=a;s.voices[k[0]]=v;s.vix[k[0]]=0;s.ok[k[0]]=1;});
  a.addEventListener("error",function(){s.try(k,i+1);});
  a.src="assets/"+k[1][i];try{a.load();}catch(e){}},
release:function(){if(this.lockT){clearTimeout(this.lockT);this.lockT=0;}
  if(this.cur){try{this.cur.pause();}catch(e){}this.cur=null;}this.lock=false;},
play:function(k,v,mode){
  if(!this.on)return false;
  var vs=this.voices[k];if(!vs||!vs.length)return false;
  if(mode!=="ui"&&mode!=="force"&&this.lock)return false;
  if(mode==="force")this.release();
  var n=this.vix[k]||0;this.vix[k]=(n+1)%vs.length;
  var c=vs[n];
  try{c.currentTime=0;}catch(e){}
  c.volume=cl(this.lvl*(v==null?1:v),0,1);
  if(mode!=="ui"){
    this.lock=true;this.cur=c;var self=this;
    var rel=function(){if(self.cur===c)self.release();};
    c.onended=rel;c.onerror=rel;
    var d=(c.duration&&isFinite(c.duration))?c.duration*1000+220:1500;
    this.lockT=setTimeout(rel,cl(d,350,7000));
  }else{c.onended=null;c.onerror=null;}
  try{var p=c.play();if(p&&p.catch)p.catch(function(){if(mode!=="ui"&&S.cur===c)S.release();});}
  catch(e){if(mode!=="ui"&&this.cur===c)this.release();return false;}
  return true;},
startAmb:function(){if(!this.amb)return;try{this.amb.currentTime=0;var p=this.amb.play();
  if(p&&p.catch)p.catch(function(){});}catch(e){}this.applyVol();},
applyVol:function(){var v=this.on?this.lvl:0;
  if(!this.on)this.release();
  if(this.amb)this.amb.volume=cl(v*.22,0,1);
  var s=this;Object.keys(this.voices).forEach(function(k){
    s.voices[k].forEach(function(a){a.volume=cl(v,0,1);});});}};

/* ---------- state ---------- */
var DX=[0,1,0,-1],DY=[-1,0,1,0];
var LV=[{c:9,r:11,w:5},{c:11,r:13,w:6},{c:13,r:15,w:8},{c:15,r:17,w:10},{c:17,r:19,w:12}];
var DIFF={easy:{w:-2,t:1.5,sc:.92,task:9},normal:{w:0,t:1,sc:1,task:11},brave:{w:3,t:.8,sc:1.1,task:13}};
var G={phase:"start",diff:"normal",level:0,steps:0,total:0,hearts:3,brave:0,
t0:0,elapsed:0,cols:0,rows:0,cells:[],cs:40,ox:0,oy:0,
entry:{x:0,y:0},exit:{x:0,y:0},dens:[],terr:{},deco:[],solPath:null,solKey:"",
bfsPrev:null,bfsQ:null,
girl:{x:0,y:0,px:0,py:0,dir:0,mv:null,scared:0,runT:0,sad:0},
hist:[],lastDir:0,cmdQueue:[],walkDir:null,mode:"play",den:null,path:[],pathPenalty:false,
task:null,parts:[],pollen:[],shake:0,winT:0,heard:"",heardCmd:"",heartAcc:0,
mic:false,srv:false,pause:false};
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
  var want=Math.max(2,cfg.w+df.w),cand=[];
  for(var y=0;y<G.rows;y++)for(var x=0;x<G.cols;x++){
    var de=Math.abs(x-G.entry.x)+Math.abs(y-G.entry.y);
    var dx2=Math.abs(x-G.exit.x)+Math.abs(y-G.exit.y);
    if(de>=3&&dx2>=2)cand.push({x:x,y:y,used:false});
  }
  for(var s2=cand.length-1;s2>0;s2--){
    var j2=Math.floor(rng()*(s2+1)),tmp=cand[s2];cand[s2]=cand[j2];cand[j2]=tmp;
  }
  G.dens=[];G.terr={};
  function placePass(minD){
    for(var i=0;i<cand.length&&G.dens.length<want;i++){
      var p=cand[i];if(p.used)continue;
      var ok=true;
      for(var k=0;k<G.dens.length;k++){
        var o=G.dens[k];
        if(Math.abs(o.x-p.x)+Math.abs(o.y-p.y)<minD){ok=false;break;}
      }
      if(!ok)continue;
      p.used=true;
      var terr=[key(p.x,p.y)];
      for(var d2=0;d2<4;d2++){
        var tx=p.x+DX[d2],ty=p.y+DY[d2];
        if(inb(tx,ty)&&!wall(p.x,p.y,d2)&&!(tx===G.exit.x&&ty===G.exit.y)&&!(tx===G.entry.x&&ty===G.entry.y))
          terr.push(key(tx,ty));
      }
      var den={x:p.x,y:p.y,terr:terr,coolUntil:0,tamed:false,
        wolves:[{ox:-.22,oy:.1,px:0,py:0,hx:0,hy:0,ph:rng()*TAU},
                {ox:.24,oy:-.08,px:0,py:0,hx:0,hy:0,ph:rng()*TAU}]};
      G.dens.push(den);
      for(var t2=0;t2<terr.length;t2++)if(!G.terr[terr[t2]])G.terr[terr[t2]]=den;
    }
  }
  placePass(3);
  if(G.dens.length<want)placePass(2);
  G.deco=[];
  for(var y2=0;y2<G.rows;y2++)for(var x2=0;x2<G.cols;x2++){
    if((x2===G.entry.x&&y2===G.entry.y)||(x2===G.exit.x&&y2===G.exit.y))continue;
    if(inTerr(x2,y2))continue;
    if(rng()<.34)G.deco.push({x:x2,y:y2,t:ri(0,3),dx:rr(-.26,.26),dy:rr(-.26,.26),s:rr(.7,1.2),h:rng()});
  }
  G.bfsPrev=new Int32Array(G.cols*G.rows);
  G.bfsQ=new Int32Array(G.cols*G.rows);
  G.girl.x=G.entry.x;G.girl.y=G.entry.y;G.girl.dir=0;G.girl.mv=null;
  G.girl.scared=0;G.girl.runT=0;G.girl.sad=0;
  G.hist=[];G.lastDir=0;G.mode="play";G.den=null;G.path=[];G.task=null;
  G.steps=0;G.hearts=3;G.parts.length=0;G.winT=0;G.shake=0;G.heartAcc=0;
  G.cmdQueue.length=0;G.walkDir=null;G.solPath=null;G.solKey="";
  layout();placeWolves(true);
  G.girl.px=cellX(G.girl.x);G.girl.py=cellY(G.girl.y);
  G.t0=performance.now();G.elapsed=0;
  mazeSig="";bakeMaze();syncHud(true);
}
function placeWolves(snap){
  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    for(var j=0;j<d.wolves.length;j++){var w=d.wolves[j];
      w.hx=cellX(d.x)+w.ox*G.cs;w.hy=cellY(d.y)+w.oy*G.cs;
      if(snap){w.px=w.hx;w.py=w.hy;}}}}
var cvs=$("stage"),ctx=cvs.getContext("2d",{alpha:false}),W=0,H=0,DPR=1;
var bgCan=null,mazeCan=null,mazeSig="",GR={};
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
function makeLayer(){
  var c=document.createElement("canvas");
  c.width=Math.max(1,Math.floor(W*DPR));c.height=Math.max(1,Math.floor(H*DPR));
  var x=c.getContext("2d");x.setTransform(DPR,0,0,DPR,0,0);
  return {c:c,x:x};
}
function bakeStatic(){
  var L0=makeLayer();bgCan=L0.c;var b=L0.x;
  var sky=b.createLinearGradient(0,0,W*.35,H);
  sky.addColorStop(0,"#06171a");sky.addColorStop(.5,"#0b262a");sky.addColorStop(1,"#123a34");
  b.fillStyle=sky;b.fillRect(0,0,W,H);
  var sr=mulberry(1337);
  for(var i=0;i<90;i++){
    b.fillStyle="rgba(255,233,168,"+(0.05+sr()*0.12)+")";
    b.beginPath();b.arc(sr()*W,sr()*H,sr()*1.6+.4,0,TAU);b.fill();
  }
  GR.aur=[];
  var cols=[["rgba(75,242,161,","0.10"],["rgba(70,216,255,","0.08"],["rgba(255,79,163,","0.07"]];
  for(var k=0;k<3;k++){
    var base=H*(.12+k*.1);
    var lg=b.createLinearGradient(0,base-60,0,base+80);
    lg.addColorStop(0,cols[k][0]+"0)");lg.addColorStop(.45,cols[k][0]+cols[k][1]+")");lg.addColorStop(1,cols[k][0]+"0)");
    GR.aur.push({g:lg,base:base,amp:18+k*10,k:k});
  }
  GR.vig=ctx.createRadialGradient(W/2,H/2,Math.min(W,H)*.34,W/2,H/2,Math.max(W,H)*.76);
  GR.vig.addColorStop(0,"rgba(0,0,0,0)");GR.vig.addColorStop(1,"rgba(2,10,10,.55)");
}
function rr2(c,x,y,w,h,r){
  c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);
  c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);
  c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();
}
function bakeMaze(){
  if(!G.cells.length)return;
  var sig=G.cols+"x"+G.rows+"|"+G.cs.toFixed(2)+"|"+G.ox.toFixed(1)+"|"+G.oy.toFixed(1)+"|"+W+"x"+H;
  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    sig+=d.tamed?"t":(performance.now()>d.coolUntil?"a":"s");}
  if(sig===mazeSig&&mazeCan)return;
  mazeSig=sig;
  var L0=makeLayer();mazeCan=L0.c;var c=L0.x;
  var cs=G.cs,now=performance.now();
  c.fillStyle="rgba(3,12,13,.5)";
  rr2(c,G.ox-6,G.oy-6,G.cols*cs+12,G.rows*cs+12,14);c.fill();
  for(var y=0;y<G.rows;y++)for(var x=0;x<G.cols;x++){
    var px=G.ox+x*cs,py=G.oy+y*cs,den=G.terr[key(x,y)];
    var g=c.createLinearGradient(px,py,px+cs,py+cs);
    if(den){
      if(den.tamed){g.addColorStop(0,"#cfe8c9");g.addColorStop(1,"#b7d8b0");}
      else if(now>den.coolUntil){g.addColorStop(0,"#93505c");g.addColorStop(1,"#6f3848");}
      else{g.addColorStop(0,"#c9c2a6");g.addColorStop(1,"#aea78d");}
    }else{g.addColorStop(0,"#f4dcae");g.addColorStop(1,"#e6c996");}
    c.fillStyle=g;c.fillRect(px,py,cs+.5,cs+.5);
    c.fillStyle="rgba(160,120,70,.13)";
    var sd=(x*73856093^y*19349663)>>>0;
    for(var s=0;s<3;s++){
      var a=((sd>>(s*5))&31)/31,b2=((sd>>(s*3+7))&31)/31;
      c.beginPath();c.arc(px+a*cs,py+b2*cs,cs*.035,0,TAU);c.fill();}
  }
  for(var i2=0;i2<G.deco.length;i2++){
    var d2=G.deco[i2],cx=cellX(d2.x)+d2.dx*cs,cy=cellY(d2.y)+d2.dy*cs,r=cs*.1*d2.s;
    if(d2.t===0){
      c.fillStyle=["#ff4fa3","#ffd94a","#46d8ff"][Math.floor(d2.h*3)];
      for(var p=0;p<5;p++){var an=p/5*TAU+d2.h*3;
        c.beginPath();c.arc(cx+Math.cos(an)*r*.7,cy+Math.sin(an)*r*.7,r*.55,0,TAU);c.fill();}
      c.fillStyle="#fff6e6";c.beginPath();c.arc(cx,cy,r*.4,0,TAU);c.fill();
    }else if(d2.t===1){
      c.fillStyle="#b9a37c";c.beginPath();c.ellipse(cx,cy,r*1.1,r*.8,d2.h*3,0,TAU);c.fill();
    }else if(d2.t===2){
      c.fillStyle="#fff6e6";c.fillRect(cx-r*.25,cy,r*.5,r*.9);
      c.fillStyle="#ff5252";c.beginPath();c.ellipse(cx,cy,r*.95,r*.7,0,Math.PI,TAU);c.fill();
    }else{
      c.strokeStyle="#57bd77";c.lineWidth=Math.max(1,r*.3);c.lineCap="round";
      for(var q=-1;q<2;q++){c.beginPath();c.moveTo(cx+q*r*.5,cy+r);
        c.quadraticCurveTo(cx+q*r*.8,cy,cx+q*r*1.1,cy-r*.9);c.stroke();}
    }
  }
  for(var y2=0;y2<G.rows;y2++)for(var x2=0;x2<G.cols;x2++){
    var dn=G.terr[key(x2,y2)];if(!dn)continue;
    var cx2=cellX(x2),cy2=cellY(y2);
    if(dn.tamed){
      c.fillStyle="rgba(255,79,163,.25)";
      for(var f2=0;f2<2;f2++){
        var fx=cx2+(f2?.2:-.18)*cs,fy=cy2+(f2?.18:-.14)*cs;
        c.beginPath();c.arc(fx,fy,cs*.05,0,TAU);c.fill();}
      continue;
    }
    var armed=now>dn.coolUntil;
    c.fillStyle=armed?"rgba(38,14,20,.55)":"rgba(70,70,58,.35)";
    for(var b3=0;b3<2;b3++){
      var ox2=(b3?.18:-.16)*cs,oy2=(b3?.1:.26)*cs;
      c.beginPath();c.ellipse(cx2+ox2,cy2+oy2,cs*.055,cs*.042,0,0,TAU);c.fill();
      for(var t3=0;t3<3;t3++){c.beginPath();
        c.arc(cx2+ox2+(t3-1)*cs*.035,cy2+oy2-cs*.05,cs*.02,0,TAU);c.fill();}
    }
    if(armed){
      c.strokeStyle="rgba(122,40,54,.85)";c.lineWidth=Math.max(1,cs*.05);c.lineCap="round";
      for(var th=0;th<3;th++){
        var ax=cx2+(th-1)*cs*.26,ay=cy2-cs*.3;
        c.beginPath();c.moveTo(ax,ay+cs*.16);c.lineTo(ax-cs*.06,ay);
        c.moveTo(ax,ay+cs*.16);c.lineTo(ax+cs*.07,ay-cs*.02);c.stroke();}
    }
    if(x2===dn.x&&y2===dn.y){
      c.fillStyle="#5b4636";c.beginPath();c.ellipse(cx2,cy2+cs*.1,cs*.34,cs*.22,0,Math.PI,TAU);c.fill();
      c.fillStyle="#241610";c.beginPath();c.ellipse(cx2,cy2+cs*.12,cs*.2,cs*.13,0,Math.PI,TAU);c.fill();
    }
  }
  var w=cs*.17;c.lineCap="round";
  function seg(x1,y1,x2,y2){
    c.strokeStyle="#1d5236";c.lineWidth=w;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();
    c.strokeStyle="#2f7d4f";c.lineWidth=w*.72;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();
    c.strokeStyle="rgba(87,189,119,.85)";c.lineWidth=w*.3;
    c.beginPath();c.moveTo(x1,y1-w*.16);c.lineTo(x2,y2-w*.16);c.stroke();
  }
  for(var y3=0;y3<G.rows;y3++)for(var x3=0;x3<G.cols;x3++){
    var px3=G.ox+x3*cs,py3=G.oy+y3*cs,cl3=G.cells[idx(x3,y3)];
    if(cl3.w[0])seg(px3,py3,px3+cs,py3);
    if(cl3.w[3])seg(px3,py3,px3,py3+cs);
    if(y3===G.rows-1&&cl3.w[2])seg(px3,py3+cs,px3+cs,py3+cs);
    if(x3===G.cols-1&&cl3.w[1])seg(px3+cs,py3,px3+cs,py3+cs);
  }
  var ex=cellX(G.exit.x),ey=G.oy,ix=cellX(G.entry.x),iy=G.oy+G.rows*cs;
  GR.exit=ctx.createRadialGradient(ex,ey,2,ex,ey,cs*1.5);
  GR.exit.addColorStop(0,"rgba(255,217,74,.46)");GR.exit.addColorStop(1,"rgba(255,176,32,0)");
  GR.entry=ctx.createRadialGradient(ix,iy,2,ix,iy,cs*1.1);
  GR.entry.addColorStop(0,"rgba(75,242,161,.26)");GR.entry.addColorStop(1,"rgba(75,242,161,0)");
}
function resize(){
  var r=$("stageWrap").getBoundingClientRect();
  DPR=Math.min(2,window.devicePixelRatio||1);
  W=Math.max(200,Math.floor(r.width));H=Math.max(200,Math.floor(r.height));
  cvs.width=Math.floor(W*DPR);cvs.height=Math.floor(H*DPR);
  cvs.style.width=W+"px";cvs.style.height=H+"px";
  ctx.setTransform(DPR,0,0,DPR,0,0);
  layout();bakeStatic();mazeSig="";bakeMaze();seedPollen();
}
function seedPollen(){G.pollen.length=0;
  for(var i=0;i<40;i++)G.pollen.push({x:rng()*W,y:rng()*H,r:rr(.7,2.2),v:rr(6,18),sw:rr(0,TAU),a:rr(.18,.55)});}

/* ---------- movement ---------- */
var DIRI={up:0,right:1,down:2,left:3};
function exec(cmd){
  if(G.phase!=="play"||G.task||G.pause)return;
  flash(cmd);G.walkDir=null;
  if(G.cmdQueue.length<8)G.cmdQueue.push({c:cmd,wall:false});
}
function execWall(cmd){
  if(G.phase!=="play"||G.task||G.pause)return;
  flash(cmd);G.walkDir=null;
  if(G.cmdQueue.length<8)G.cmdQueue.push({c:cmd,wall:true});
}
function pumpQueue(){
  if(G.phase!=="play"||G.mode!=="play"||G.girl.mv||G.task)return;
  var q=G.cmdQueue.shift();if(!q)return;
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
  G.heardCmd=CMDNAME[cmd]||"";setTxt("hCmd",G.heardCmd?L.cmd+G.heardCmd:"");
}
function step(d,o){
  o=o||{};
  if(d==null||d===undefined)return false;
  var x=G.girl.x,y=G.girl.y;
  if(!inb(x+DX[d],y+DY[d])||wall(x,y,d)){
    G.girl.dir=d;G.shake=Math.max(G.shake,3);S.play("bump",.6,"ui");
    if(!o.silent)toast(L.wall,true);
    for(var i=0;i<5;i++)G.parts.push({t:"leaf",x:cellX(x)+DX[d]*G.cs*.42,y:cellY(y)+DY[d]*G.cs*.42,
      vx:rr(-40,40)-DX[d]*50,vy:rr(-60,10)-DY[d]*50,life:.5,max:.5,r:rr(2,4)});
    return false;
  }
  var nx=x+DX[d],ny=y+DY[d];
  G.girl.dir=d;G.lastDir=d;
  G.girl.mv={fx:cellX(x),fy:cellY(y),tx:cellX(nx),ty:cellY(ny),t:0,dur:.19,nx:nx,ny:ny,back:!!o.back};
  S.play("step",.5,"ui");
  for(var j=0;j<3;j++)G.parts.push({t:"dust",x:cellX(x),y:cellY(y)+G.cs*.2,vx:rr(-24,24),vy:rr(-16,4),life:.32,max:.32,r:rr(1.5,3.2)});
  return true;
}
function goBack(){
  if(!G.hist.length){toast(L.noWay,true);S.play("bump",.5,"ui");return;}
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
  if(den&&!den.tamed&&performance.now()>den.coolUntil)startTask(den);
}

/* ---------- therapy task ---------- */
function startTask(den){
  G.mode="scare";G.den=den;G.girl.scared=1;
  G.walkDir=null;G.cmdQueue.length=0;
  G.shake=11;
  S.play("growl",1,"force");
  setTimeout(function(){S.play("bark",.8,"ui");},240);
  setTimeout(function(){S.play("scare",.85,"ui");},90);
  var df=DIFF[G.diff],stages,kind,fell=false;
  if(G.diff==="easy"){
    var r0=pickTask("words");fell=r0.fell;
    var w=r0.t||"\u0440\u044b\u0431\u0430",sy=syllables(w);
    stages=sy.length>1?sy.concat([w]):[w];kind="syl";
  }else if(G.diff==="normal"){
    var r1=pickTask("phrases");fell=r1.fell;
    stages=[r1.t||"\u0440\u044b\u0436\u0430\u044f \u043b\u0438\u0441\u0430"];kind="phrase";
  }else{
    var r2=pickTask("sentences");fell=r2.fell;
    stages=[r2.t||"\u041c\u0430\u043c\u0430 \u043c\u044b\u043b\u0430 \u041c\u0438\u043b\u0443 \u043c\u044b\u043b\u043e\u043c."];kind="sentence";
  }
  G.task={kind:kind,stages:stages,idx:0,t:df.task*df.t,max:df.task*df.t,heard:""};
  sendMode("free");renderTask();
  $("task").classList.add("show");
  if(fell)toast(L.catEmpty,"bad");
  for(var i=0;i<14;i++)G.parts.push({t:"spark",x:G.girl.px,y:G.girl.py-G.cs*.2,
    vx:rr(-90,90),vy:rr(-130,-30),life:.6,max:.6,r:rr(2,4),c:"#ff5252"});
}
function renderTask(){
  var t=G.task;if(!t)return;
  var target=t.stages[t.idx],lab;
  if(t.kind==="syl")lab=(t.idx<t.stages.length-1)?(L.taskSyl+(t.idx+1)+"/"+(t.stages.length-1)):L.taskWord;
  else if(t.kind==="phrase")lab=L.taskPhrase;else lab=L.taskSentence;
  setTxt("taskLab",lab);
  $("taskTarget").innerHTML=hiTarget(target);
  var dots=$("taskDots");dots.innerHTML="";
  for(var i=0;i<t.stages.length;i++){
    var d=document.createElement("i");
    if(i<t.idx)d.className="done";else if(i===t.idx)d.className="now";
    dots.appendChild(d);
  }
  renderHeard(true);setTxt("taskOk",L.taskOk);
}
function renderHeard(force){
  var t=G.task;if(!t)return;
  var html=t.heard?(L.heard+"<b>"+esc(t.heard)+"</b>"):(L.taskSay+esc(t.stages[t.idx]));
  if(force||G._heardHtml!==html){G._heardHtml=html;$("taskHeard").innerHTML=html;}
}
function stageMatch(text,target,isSyl){
  var nt=nrm(text),tt=nrm(target);
  if(!nt||!tt)return false;
  var toks=nt.split(" ");
  if(isSyl){
    for(var i=0;i<toks.length;i++){
      var w=toks[i];
      if(w===tt)return true;
      if(lev(w,tt)<=1)return true;
      if(w.indexOf(tt)===0&&w.length<=tt.length+2)return true;
      if(tt.indexOf(w)===0&&w.length>=tt.length-1&&w.length>=2)return true;
    }
    return false;
  }
  var tw=tt.split(" ");
  if(tw.length===1){
    for(var j=0;j<toks.length;j++){
      if(toks[j]===tt)return true;
      if(lev(toks[j],tt)<=1)return true;
      if(tt.length>=6&&lev(toks[j],tt)<=2)return true;
    }
    return false;
  }
  var pos=0;
  for(var k=0;k<tw.length;k++){
    var found=false;
    while(pos<toks.length){
      var cand=toks[pos];pos++;
      if(cand===tw[k]||lev(cand,tw[k])<=1||(tw[k].length>=6&&lev(cand,tw[k])<=2)){found=true;break;}
    }
    if(!found)return false;
  }
  return true;
}
function stageDone(){
  var t=G.task;if(!t)return;
  t.idx++;t.heard="";t.t=t.max;
  S.play("click",.9,"ui");
  for(var i=0;i<10;i++)G.parts.push({t:"spark",x:G.girl.px,y:G.girl.py-G.cs*.3,
    vx:rr(-80,80),vy:rr(-140,-40),life:.6,max:.6,r:rr(2,4),c:"#4bf2a1"});
  if(t.idx>=t.stages.length){completeTask();return;}
  renderTask();
}
function taskHeard(text,final){
  var t=G.task;if(!t)return;
  t.heard=text;
  var isSyl=(t.kind==="syl"&&t.idx<t.stages.length-1);
  if(!final&&!isSyl){renderHeard();return;}
  if(stageMatch(text,t.stages[t.idx],isSyl))stageDone();else renderHeard();
}
function manualAccept(){if(G.task)stageDone();}
function completeTask(){
  var den=G.den;if(den)den.tamed=true;
  G.task=null;G.mode="run";G.girl.scared=0;G.girl.runT=1;G.girl.sad=0;
  G.path=forwardPath();G.pathPenalty=false;
  $("task").classList.remove("show");
  sendMode("nav");
  S.play("safe",1,"force");
  setTimeout(function(){S.play("run",.7,"ui");},120);
  toast(L.tamed,false);heartsBurst();mazeSig="";syncHud(true);
  if(!G.path.length){finishEscape();return;}
  nextPathCell();
}
function forwardPath(){
  var path=[],cur={x:G.girl.x,y:G.girl.y},d=G.lastDir;
  for(var i=0;i<14;i++){
    var nx=cur.x+DX[d],ny=cur.y+DY[d];
    if(!inb(nx,ny)||wall(cur.x,cur.y,d))break;
    path.push({x:nx,y:ny});cur={x:nx,y:ny};
    if(!inTerr(cur.x,cur.y))break;
  }
  if(!path.length||inTerr(cur.x,cur.y)){
    var prev=G.bfsPrev,q=G.bfsQ;
    for(var z=0;z<prev.length;z++)prev[z]=-1;
    var start=G.girl.y*G.cols+G.girl.x,head=0,tail=0,target=-1;
    q[tail++]=start;prev[start]=start;
    while(head<tail){
      var c=q[head++],cx=c%G.cols,cy=(c/G.cols)|0;
      if(!inTerr(cx,cy)&&c!==start){target=c;break;}
      for(var d2=0;d2<4;d2++){
        if(wall(cx,cy,d2))continue;
        var ni=(cy+DY[d2])*G.cols+(cx+DX[d2]);
        if(prev[ni]!==-1)continue;
        prev[ni]=c;q[tail++]=ni;
      }
    }
    if(target>=0){
      path=[];var c2=target;
      while(c2!==start){path.push({x:c2%G.cols,y:(c2/G.cols)|0});c2=prev[c2];}
      path.reverse();
    }
  }
  return path;
}
function retreatPath(){
  var cur={x:G.girl.x,y:G.girl.y},h=G.hist.slice(),path=[];
  while(inTerr(cur.x,cur.y)&&h.length){var p=h.pop();path.push(p);cur=p;}
  if(inTerr(cur.x,cur.y)){
    for(var d=0;d<4;d++){var nx=cur.x+DX[d],ny=cur.y+DY[d];
      if(inb(nx,ny)&&!wall(cur.x,cur.y,d)&&!inTerr(nx,ny)){path.push({x:nx,y:ny});break;}}
  }
  return path;
}
function taskTimeout(){
  var den=G.den;
  G.hearts--;syncHud(true);
  G.task=null;$("task").classList.remove("show");
  sendMode("nav");
  if(G.hearts<=0){lose();return;}
  if(den)den.coolUntil=performance.now()+6000;
  G.mode="run";G.girl.scared=0;G.girl.runT=1;G.girl.sad=1;
  G.path=retreatPath();G.pathPenalty=true;
  S.play("run",.9,"force");toast(L.tooLate,true);mazeSig="";
  if(!G.path.length){finishEscape();return;}
  nextPathCell();
}
function nextPathCell(){
  var t=G.path.shift();
  var d=0;for(var i=0;i<4;i++)if(G.girl.x+DX[i]===t.x&&G.girl.y+DY[i]===t.y)d=i;
  G.girl.dir=d;
  G.girl.mv={fx:G.girl.px,fy:G.girl.py,tx:cellX(t.x),ty:cellY(t.y),t:0,
    dur:G.pathPenalty?.18:.12,nx:t.x,ny:t.y,back:true,run:true};
  for(var j=0;j<4;j++)G.parts.push({t:"dust",x:G.girl.px,y:G.girl.py+G.cs*.2,
    vx:rr(-50,50),vy:rr(-30,6),life:.36,max:.36,r:rr(2,4)});
}
function finishEscape(){
  if(G.mode!=="run")return;
  G.den=null;G.mode="play";G.girl.runT=0;G.girl.sad=0;
  var pen=G.pathPenalty;G.pathPenalty=false;G.path.length=0;
  if(!pen){G.brave++;
    for(var i=0;i<12;i++)G.parts.push({t:"heart",x:G.girl.px,y:G.girl.py,
      vx:rr(-60,60),vy:rr(-120,-40),life:1.1,max:1.1,r:rr(4,8)});}
  syncHud();
}
function levelWin(){
  G.phase="win";G.winT=0;G.shake=8;G.task=null;
  $("task").classList.remove("show");sendMode("nav");
  if(!S.play("win",1,"force"))S.play("portal",1,"force");
  toast(L.victory,"gold");
  for(var i=0;i<120;i++)G.parts.push({t:"conf",x:cellX(G.exit.x),y:cellY(G.exit.y),
    vx:rr(-260,260),vy:rr(-340,-60),life:rr(1.1,2.2),max:2.2,r:rr(2.5,6),
    c:["#ffd94a","#ff4fa3","#4bf2a1","#46d8ff","#ffb020"][ri(0,4)],rot:rng()*TAU,vr:rr(-8,8)});
  setTxt("wSteps",String(G.steps));setTxt("wTime",fmt(G.elapsed));setTxt("wBrave",String(G.brave));
  var m=$("winMed");m.innerHTML="";
  var n=Math.min(5,1+G.brave+(G.hearts>=3?1:0));
  for(var j=0;j<n;j++){var d=document.createElement("div");d.className="med";
    d.style.animationDelay=(j*.08)+"s";d.textContent="\u2b50";m.appendChild(d);}
  setTxt("nextBtn",G.level>=LV.length-1?L.again:L.next);
  setTimeout(function(){$("winVeil").classList.add("show");},900);
}
function finale(){
  G.phase="end";S.play("win",1,"force");
  setTxt("eSteps",String(G.total));setTxt("eTime",fmt(G.elapsed));setTxt("eBrave",String(G.brave));
  var m=$("endMed");m.innerHTML="";
  for(var j=0;j<5;j++){var d=document.createElement("div");d.className="med";
    d.style.animationDelay=(j*.09)+"s";d.textContent=["\ud83c\udf3f","\ud83d\udc3a","\u2b50","\ud83c\udfc6","\ud83d\udc96"][j];m.appendChild(d);}
  $("endVeil").classList.add("show");
}
function lose(){
  G.phase="lose";G.task=null;$("task").classList.remove("show");sendMode("nav");
  S.play("lose",1,"force");
  setTimeout(function(){$("loseVeil").classList.add("show");},520);
}
function fmt(s){s=Math.floor(s);return Math.floor(s/60)+":"+String(s%60).padStart(2,"0");}
function toast(t,kind){var e=$("toast");e.textContent=t;
  e.className="toast show"+(kind===true||kind==="bad"?" bad":(kind==="gold"?" gold":""));
  clearTimeout(e._t);e._t=setTimeout(function(){e.className="toast";},1800);}
var HC={};
function setTxt(id,v){if(HC[id]!==v){HC[id]=v;var e=$(id);if(e)e.textContent=v;}}
function syncHud(force){
  setTxt("cLevel",(G.level+1)+"/"+LV.length);
  setTxt("cSteps",String(G.steps));
  var left=0;for(var i=0;i<G.dens.length;i++)if(!G.dens[i].tamed)left++;
  setTxt("cDens",left+"/"+G.dens.length);
  if(force||HC._hp!==G.hearts){
    HC._hp=G.hearts;
    var h=$("cHp");h.innerHTML="";
    for(var j=0;j<3;j++){var d=document.createElement("div");d.className="hp"+(j<G.hearts?"":" off");h.appendChild(d);}
    $("cHpWrap").classList.toggle("warn",G.hearts<=1);
  }
}
function updatePool(){
  var sel=$("poolSel");
  sel.innerHTML="";
  var o0=document.createElement("option");o0.value="all";o0.textContent=L.poolAll;sel.appendChild(o0);
  cats.forEach(function(c){var o=document.createElement("option");o.value=c.id;o.textContent=c.name;sel.appendChild(o);});
  if(pool!=="all"&&!catById(pool))pool="all";
  sel.value=pool;
  var n=poolItems(kindForDiff()).length;
  setTxt("poolCnt",String(n));
  var d=$("poolDot");if(d)d.style.background=pool==="all"?"#9dc4b6":catHue(pool);
}

/* ---------- voice ---------- */
var V={ws:null,ready:false,noModel:false,stream:null,ctx:null,proc:null,src:null,lock:0,mode:"nav"};
function sendMode(m){
  V.mode=m;
  if(V.ws&&V.ws.readyState===1){try{V.ws.send(JSON.stringify({action:"mode",mode:m}));}catch(e){}}
  syncHear();
}
function vConnect(){
  return new Promise(function(res){
    if(V.ws&&V.ready){res(true);return;}
    try{
      var ws=new WebSocket("ws://127.0.0.1:8786/");V.ws=ws;ws.binaryType="arraybuffer";var done=false;
      function fin(v){if(done)return;done=true;res(v);}
      ws.onopen=function(){try{ws.send(JSON.stringify({action:"mode",mode:V.mode}));}catch(e){}};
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
  if(G.pause)return;
  var t=String(txt||"").replace(/\[unk\]/gi," ").replace(/\s+/g," ").trim();if(!t)return;
  G.heard=t;setTxt("hTxt",t);
  if(G.task){taskHeard(t,final);return;}
  if(!final)return;
  var now=performance.now();
  if(now-V.lock<240)return;
  V.lock=now;
  var r=matchAll(t),pushed=0;
  for(var i=0;i<r.cmds.length;i++){
    var o=r.cmds[i];
    if(o.wall){
      if(/\u0434\u043e|\u043a\u043e\u043d\u0446\u0430/.test(nrm(t))){execWall(o.c);pushed++;continue;}
      for(var w=0;w<o.n;w++){exec(o.c);pushed++;}
      continue;
    }
    for(var k=0;k<o.n;k++){exec(o.c);pushed++;}
  }
  if(pushed){
    var sum=[];for(var q2=0;q2<r.cmds.length;q2++){var o2=r.cmds[q2];
      sum.push((o2.n>1?o2.n+"\u00d7 ":"")+(o2.wall?"\u0434\u043e \u043a\u043e\u043d\u0446\u0430 ":"")+CMDNAME[o2.c]);}
    setTxt("hCmd",L.cmd+sum.join(", "));
    if(Math.random()<.3)setTimeout(function(){S.play(Math.random()<.25?"thanks":"understand",1);},150);
  }
  if(r.praise){S.play("praise",1);heartsBurst();}
}
var NUMW={};
NUMW["\u043e\u0434\u0438\u043d"]=1;NUMW["\u043e\u0434\u043d\u0430"]=1;NUMW["\u043e\u0434\u043d\u043e"]=1;
NUMW["\u0434\u0432\u0430"]=2;NUMW["\u0434\u0432\u0435"]=2;NUMW["\u043f\u0430\u0440\u0430"]=2;
NUMW["\u0442\u0440\u0438"]=3;NUMW["\u0447\u0435\u0442\u044b\u0440\u0435"]=4;NUMW["\u043f\u044f\u0442\u044c"]=5;
NUMW["\u0448\u0435\u0441\u0442\u044c"]=6;NUMW["\u0441\u0435\u043c\u044c"]=7;NUMW["\u0432\u043e\u0441\u0435\u043c\u044c"]=8;
NUMW["\u0434\u0435\u0432\u044f\u0442\u044c"]=9;NUMW["\u0434\u0435\u0441\u044f\u0442\u044c"]=10;
var PRAISEW={};
PRAISEW["\u043c\u043e\u043b\u043e\u0434\u0435\u0446"]=1;PRAISEW["\u0443\u043c\u043d\u0438\u0446\u0430"]=1;PRAISEW["\u0445\u043e\u0440\u043e\u0448\u0430\u044f"]=1;
var SKIPW={};
SKIPW["\u0440\u0430\u0437"]=1;SKIPW["\u0440\u0430\u0437\u0430"]=1;SKIPW["\u0440\u0430\u0437\u044b"]=1;
SKIPW["\u0448\u0430\u0433\u0430"]=1;SKIPW["\u0448\u0430\u0433\u043e\u0432"]=1;SKIPW["\u043a\u043b\u0435\u0442\u043a\u0438"]=1;
function numOf(w){if(/^\d+$/.test(w))return cl(parseInt(w,10),1,10);return NUMW[w]||0;}
function cmdOf(w){
  var map=[["back",["\u043d\u0430\u0437\u0430\u0434","\u0432\u0435\u0440\u043d\u0438\u0441\u044c","\u043e\u0431\u0440\u0430\u0442\u043d\u043e"]],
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
      if(w2.length>=4&&Math.abs(w.length-w2.length)<=1&&lev(w,w2)<=1)return map[j][0];
    }
  }
  return null;
}
function matchAll(t){
  var s=nrm(t),res={cmds:[],praise:false};
  if(!s)return res;
  var ws=s.split(" "),pend=0,wallF=false;
  for(var i=0;i<ws.length;i++){
    var w=ws[i];
    if(PRAISEW[w]){res.praise=true;continue;}
    if(w==="\u0434\u043e"||w==="\u043a\u043e\u043d\u0446\u0430"){wallF=true;continue;}
    if(SKIPW[w])continue;
    var n=numOf(w);
    if(n){pend=n;continue;}
    var c=cmdOf(w);if(!c)continue;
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
    if(wallF){res.cmds.push({c:c,n:1,wall:true});wallF=false;}
    else if(lastO&&lastO.c===c&&!lastO.wall){lastO.n=cl(lastO.n+cnt,1,10);}
    else res.cmds.push({c:c,n:cnt,wall:false});
  }
  if(wallF){if(res.cmds.length)res.cmds[res.cmds.length-1].wall=true;
    else res.cmds.push({c:"fwd",n:1,wall:true});}
  return res;
}
function micStart(){
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){toast(L.micNo,true);return Promise.resolve(false);}
  return vConnect().then(function(ok){
    if(!ok){toast(V.noModel?L.noModel:L.noSrv,true);syncHear();return false;}
    if(V.stream){G.mic=true;$("micBtn").className="tb on";syncHear();return true;}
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
  setTxt("hState",G.mic?(G.task?L.dictate:L.listen):(G.srv?L.micOff:L.noSrv));
  $("hear").classList.toggle("live",G.mic);
}

/* ---------- breadcrumb ---------- */
function bfsPath(){
  if(G.diff!=="easy"||!G.cells.length){G.solPath=null;return;}
  var k=G.girl.x+","+G.girl.y;
  if(k===G.solKey)return;
  G.solKey=k;
  var sx=G.girl.x,sy=G.girl.y,ex=G.exit.x,ey=G.exit.y;
  if(sx===ex&&sy===ey){G.solPath=[];return;}
  var prev=G.bfsPrev,q=G.bfsQ;
  for(var z=0;z<prev.length;z++)prev[z]=-1;
  var start=sy*G.cols+sx,head=0,tail=0,found=false;
  q[tail++]=start;prev[start]=start;
  while(head<tail){
    var cur=q[head++],cx=cur%G.cols,cy=(cur/G.cols)|0;
    if(cx===ex&&cy===ey){found=true;break;}
    for(var d=0;d<4;d++){
      if(wall(cx,cy,d))continue;
      var ni=(cy+DY[d])*G.cols+(cx+DX[d]);
      if(prev[ni]!==-1)continue;
      prev[ni]=cur;q[tail++]=ni;
    }
  }
  if(!found){G.solPath=null;return;}
  var path=[],c2=ey*G.cols+ex;
  while(c2!==start){path.push(c2);c2=prev[c2];}
  path.reverse();G.solPath=path;
}
function drawHintPath(t){
  if(!G.solPath||!G.solPath.length)return;
  var pulse=.30+.22*Math.sin(t*.004),n=G.solPath.length;
  for(var i=0;i<n;i++){
    var c=G.solPath[i],cx=c%G.cols,cy=(c/G.cols)|0;
    ctx.fillStyle="rgba(255,217,74,"+(pulse*(1-i/n*.55))+")";
    ctx.beginPath();ctx.arc(cellX(cx),cellY(cy),G.cs*.085,0,TAU);ctx.fill();
  }
}

/* ---------- drawing ---------- */
function drawAurora(t){
  ctx.save();ctx.globalCompositeOperation="lighter";
  for(var k=0;k<GR.aur.length;k++){
    var a=GR.aur[k];
    ctx.fillStyle=a.g;ctx.beginPath();ctx.moveTo(-20,a.base+80);
    for(var x=-20;x<=W+20;x+=28)
      ctx.lineTo(x,a.base+Math.sin(x*.006+t*.00035+a.k*1.7)*a.amp);
    ctx.lineTo(W+20,a.base+80);ctx.closePath();ctx.fill();
  }
  ctx.restore();
}
function drawGates(t){
  var cs=G.cs,ex=cellX(G.exit.x),ey=G.oy,ix=cellX(G.entry.x),iy=G.oy+G.rows*cs;
  var pulse=.5+.5*Math.sin(t*.003);
  ctx.save();ctx.globalAlpha=.6+pulse*.4;
  ctx.fillStyle=GR.exit;ctx.beginPath();ctx.arc(ex,ey,cs*1.5,0,TAU);ctx.fill();
  ctx.restore();
  ctx.fillStyle="#ffd94a";rr2(ctx,ex-cs*.42,ey-cs*.16,cs*.84,cs*.2,cs*.08);ctx.fill();
  ctx.fillStyle="#ffe9a8";ctx.font="900 "+Math.max(9,cs*.26)+"px Nunito,sans-serif";ctx.textAlign="center";
  ctx.fillText(L.exitL,ex,ey-cs*.42);
  ctx.fillStyle=GR.entry;ctx.beginPath();ctx.arc(ix,iy,cs*1.1,0,TAU);ctx.fill();
  ctx.fillStyle="#4bf2a1";rr2(ctx,ix-cs*.4,iy-cs*.04,cs*.8,cs*.16,cs*.07);ctx.fill();
  ctx.fillStyle="#9dc4b6";ctx.font="900 "+Math.max(9,cs*.24)+"px Nunito,sans-serif";
  ctx.fillText(L.enterL,ix,iy+cs*.42);
  for(var i=0;i<G.dens.length;i++){
    var d=G.dens[i];
    if(d.tamed||performance.now()<=d.coolUntil)continue;
    var cx=cellX(d.x),cy=cellY(d.y),gl=.5+.5*Math.sin(t*.006+d.x);
    ctx.fillStyle="rgba(255,82,82,"+(.45+gl*.45)+")";
    ctx.beginPath();ctx.arc(cx-cs*.06,cy+cs*.07,cs*.035,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(cx+cs*.06,cy+cs*.07,cs*.035,0,TAU);ctx.fill();
  }
}
function drawWolf(w,hunt,sleep,tame,t,cs){
  var x=w.px,y=w.py,s=cs/44;
  var bob=tame?Math.abs(Math.sin(t*.008+w.ph))*2.2:(sleep?0:Math.sin(t*.006+w.ph)*(hunt?2.2:1.3));
  ctx.save();ctx.translate(x,y-bob+(sleep?3:0));ctx.scale(s,s*(sleep?.9:1));
  ctx.fillStyle="rgba(3,12,13,.4)";ctx.beginPath();ctx.ellipse(0,15,17,5,0,0,TAU);ctx.fill();
  ctx.scale((G.girl.px>x)?1:-1,1);
  var body=tame?"#8fa8b8":(sleep?"#4e5f69":"#5b6d78");
  var head=tame?"#9db4c4":(sleep?"#5b6d78":"#6b7f8a");
  if(cs<24){
    ctx.fillStyle=body;ctx.beginPath();ctx.ellipse(0,3,16,11,0,0,TAU);ctx.fill();
    ctx.fillStyle=head;ctx.beginPath();ctx.ellipse(11,-6,10,9,0,0,TAU);ctx.fill();
    ctx.fillStyle=tame?"#fff6e6":(hunt?"#ff5252":"#ffb020");
    ctx.beginPath();ctx.arc(11,-7,3,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(18,-7,3,0,TAU);ctx.fill();
    ctx.restore();return;
  }
  ctx.strokeStyle=tame?"#7d94a3":"#4a5a63";ctx.lineWidth=6;ctx.lineCap="round";
  var wag=tame?Math.sin(t*.02+w.ph)*6:Math.sin(t*.01+w.ph)*(sleep?1:3);
  ctx.beginPath();ctx.moveTo(-13,2);ctx.quadraticCurveTo(-24,-2,-22,-11+wag);ctx.stroke();
  ctx.fillStyle=body;ctx.beginPath();ctx.ellipse(0,3,16,11,0,0,TAU);ctx.fill();
  ctx.fillStyle=tame?"#6d8494":"#43535c";
  ctx.beginPath();ctx.ellipse(-6,12,4,4,0,0,TAU);ctx.fill();
  ctx.beginPath();ctx.ellipse(7,12,4,4,0,0,TAU);ctx.fill();
  ctx.fillStyle=head;ctx.beginPath();ctx.ellipse(11,-6,10,9,0,0,TAU);ctx.fill();
  if(tame){
    ctx.fillStyle="#7d94a3";
    ctx.beginPath();ctx.moveTo(4,-12);ctx.quadraticCurveTo(0,-4,6,-2);ctx.quadraticCurveTo(9,-6,8,-12);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(16,-12);ctx.quadraticCurveTo(21,-4,15,-2);ctx.quadraticCurveTo(12,-6,13,-12);ctx.closePath();ctx.fill();
    ctx.fillStyle="#ffb3c8";
    ctx.beginPath();ctx.moveTo(5,-10);ctx.quadraticCurveTo(3,-5,6,-4);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(15,-10);ctx.quadraticCurveTo(18,-5,15,-4);ctx.closePath();ctx.fill();
  }else{
    ctx.fillStyle="#4a5a63";
    ctx.beginPath();ctx.moveTo(5,-13);ctx.lineTo(7,-23);ctx.lineTo(13,-14);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(15,-14);ctx.lineTo(19,-23);ctx.lineTo(21,-12);ctx.closePath();ctx.fill();
  }
  ctx.fillStyle=tame?"#c4d6e2":"#8b9ea8";ctx.beginPath();ctx.ellipse(19,-2,7,5,0,0,TAU);ctx.fill();
  ctx.fillStyle="#22303a";ctx.beginPath();ctx.arc(24,-3,2.1,0,TAU);ctx.fill();
  if(tame){
    ctx.fillStyle="#fff6e6";
    ctx.beginPath();ctx.arc(10,-7,4.6,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(18,-7,4.6,0,TAU);ctx.fill();
    var look=Math.sin(t*.003+w.ph)*1.2;
    ctx.fillStyle="#22303a";
    ctx.beginPath();ctx.arc(10+look,-6.4,2.3,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(18+look,-6.4,2.3,0,TAU);ctx.fill();
    ctx.fillStyle="#fff";
    ctx.beginPath();ctx.arc(11+look,-7.4,.9,0,TAU);ctx.fill();
    ctx.beginPath();ctx.arc(19+look,-7.4,.9,0,TAU);ctx.fill();
    ctx.fillStyle="rgba(255,120,160,.5)";
    ctx.beginPath();ctx.ellipse(6,-1,2.4,1.4,0,0,TAU);ctx.fill();
    ctx.beginPath();ctx.ellipse(22,-1,2.4,1.4,0,0,TAU);ctx.fill();
    ctx.fillStyle="#ff8fa8";
    ctx.beginPath();ctx.ellipse(19,3,2.2,3+Math.sin(t*.01+w.ph)*.8,0,0,TAU);ctx.fill();
  }else if(hunt){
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
  if(sleep&&!tame){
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
function drawPollen(){
  ctx.save();ctx.globalCompositeOperation="lighter";
  for(var i=0;i<G.pollen.length;i++){var p=G.pollen[i];
    ctx.fillStyle="rgba(255,233,168,"+(p.a*.5)+")";
    ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,TAU);ctx.fill();}
  ctx.restore();
  ctx.fillStyle=GR.vig;ctx.fillRect(0,0,W,H);
}
function render(t){
  ctx.setTransform(DPR,0,0,DPR,0,0);
  if(G.shake>.2)ctx.translate((Math.random()-.5)*G.shake,(Math.random()-.5)*G.shake);
  if(bgCan)ctx.drawImage(bgCan,0,0,W,H);else{ctx.fillStyle="#06171a";ctx.fillRect(0,0,W,H);}
  drawAurora(t);
  if(mazeCan)ctx.drawImage(mazeCan,0,0,W,H);
  if(G.cells.length){drawHintPath(t);drawGates(t);}
  var now=performance.now();
  for(var i=0;i<G.dens.length;i++){var d=G.dens[i];
    var armed=now>d.coolUntil;
    var hunting=!d.tamed&&armed&&G.den===d&&(G.mode==="scare"||G.mode==="run");
    for(var j=0;j<d.wolves.length;j++)
      drawWolf(d.wolves[j],hunting,!d.tamed&&!armed,d.tamed,t,G.cs);}
  if(G.cells.length)drawGirl(t);
  drawParts();drawPollen();
  ctx.setTransform(DPR,0,0,DPR,0,0);
}

/* ---------- loop ---------- */
var last=performance.now(),started=false,frameErr=0;
function update(dt,t){
  if(G.pause)return;
  if(G.phase==="play"){G.elapsed=(t-G.t0)/1000;setTxt("cTime",fmt(G.elapsed));}
  G.shake=Math.max(0,G.shake-dt*30);
  var g=G.girl;
  if(g.mv){
    g.mv.t+=dt;
    if(g.mv.t>1.2)g.mv.t=g.mv.dur;
    var k=cl(g.mv.t/g.mv.dur,0,1),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
    g.px=lp(g.mv.fx,g.mv.tx,e);g.py=lp(g.mv.fy,g.mv.ty,e);
    if(k>=1)arrive();
  }
  if(G.mode==="run"&&!g.mv&&!G.path.length)finishEscape();
  if(G.task){
    G.task.t-=dt;
    var f=cl(G.task.t/G.task.max,0,1),off=Math.round(119*(1-f));
    if(HC._ring!==off){HC._ring=off;$("ringArc").setAttribute("stroke-dashoffset",String(off));}
    setTxt("ringNum",String(Math.max(0,Math.ceil(G.task.t))));
    if(G.task.t<=0)taskTimeout();
    else if(Math.random()<dt*1.6)S.play("growl",.28);
  }
  var now=performance.now(),sigDirty=false;
  for(var i=0;i<G.dens.length;i++){
    var d=G.dens[i];
    var armed=now>d.coolUntil;
    if(d._armed!==armed){d._armed=armed;sigDirty=true;}
    var hunting=!d.tamed&&armed&&G.den===d&&(G.mode==="scare"||G.mode==="run");
    for(var j=0;j<d.wolves.length;j++){
      var w=d.wolves[j],tx,ty;
      if(d.tamed||hunting){
        tx=g.px+(j?(d.tamed?26:18):(d.tamed?-26:-18));ty=g.py+(d.tamed?14:10);
        var mnx=1e9,mny=1e9,mxx=-1e9,mxy=-1e9;
        for(var q0=0;q0<d.terr.length;q0++){
          var pp0=d.terr[q0].split(","),cx0=cellX(+pp0[0]),cy0=cellY(+pp0[1]);
          if(cx0-G.cs*.5<mnx)mnx=cx0-G.cs*.5;
          if(cx0+G.cs*.5>mxx)mxx=cx0+G.cs*.5;
          if(cy0-G.cs*.5<mny)mny=cy0-G.cs*.5;
          if(cy0+G.cs*.5>mxy)mxy=cy0+G.cs*.5;}
        tx=cl(tx,mnx,mxx);ty=cl(ty,mny,mxy);
      }else{tx=w.hx;ty=w.hy;}
      var sp=d.tamed?2.4:(hunting?(G.mode==="run"?9:4):3.2);
      w.px=lp(w.px,tx,cl(dt*sp,0,1));w.py=lp(w.py,ty,cl(dt*sp,0,1));
    }
    if(d.tamed){
      G.heartAcc+=dt;
      if(G.heartAcc>1.4){G.heartAcc=0;
        G.parts.push({t:"heart",x:d.wolves[0].px,y:d.wolves[0].py-G.cs*.3,
          vx:rr(-18,18),vy:rr(-55,-30),life:1,max:1,r:rr(3,5)});}
    }
  }
  if(sigDirty)bakeMaze();
  if(!g.mv&&G.phase==="play"&&G.mode==="play"&&!G.task){
    if(G.walkDir!=null){if(!step(G.walkDir,{silent:true}))G.walkDir=null;}
    else pumpQueue();
    if(G.diff==="easy")bfsPath();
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
function frame(now){
  var dt=Math.min(.05,(now-last)/1000);last=now;
  try{update(dt,now);}catch(e){if(frameErr<3){frameErr++;console.error("[update]",e);}}
  try{render(now);}catch(e){if(frameErr<3){frameErr++;console.error("[render]",e);}}
  requestAnimationFrame(frame);
}

/* ---------- cabinet ---------- */
function openCab(){G.pause=true;$("cabVeil").classList.add("show");renderCab();}
function closeCab(){G.pause=false;$("cabVeil").classList.remove("show");last=performance.now();dropFocus();}
function catOptions(sel,val){
  sel.innerHTML="";
  var o0=document.createElement("option");o0.value="";o0.textContent=L.noCat;sel.appendChild(o0);
  cats.forEach(function(c){var o=document.createElement("option");o.value=c.id;o.textContent=c.name;sel.appendChild(o);});
  sel.value=val||"";
}
function renderFilters(){
  var flt=$("flt");flt.innerHTML="";
  function chip(id,label){
    var b=document.createElement("button");
    b.className=(filter===id?"on":"");
    b.innerHTML=esc(label)+'<span class="n">'+catCount(id)+"</span>";
    if(id!=="all"){b.style.borderColor=catHue(id);if(filter!==id)b.style.color=catHue(id);}
    b.onclick=function(){filter=id;renderCab();};
    flt.appendChild(b);
  }
  chip("all",L.fltAll);
  cats.forEach(function(c){chip(c.id,c.name+(c.ch?" ["+c.ch+"]":""));});
  var plus=document.createElement("button");
  plus.className="plus";plus.textContent="+";plus.title=L.catCreate;
  plus.onclick=function(){$("catAdd").classList.remove("hide");$("catName").focus();};
  flt.appendChild(plus);
}
function renderCab(){
  renderFilters();
  catOptions($("cabCat"),$("cabCat").value);
  $("cabInput").placeholder=L.cabPh;
  $("catName").placeholder=L.catNamePh;$("catChar").placeholder=L.catCharPh;
  $("catName2").placeholder=L.catNamePh;$("catChar2").placeholder=L.catCharPh;
  var isCats=cabTab==="cats";
  $("tab-mat").classList.toggle("on",!isCats);
  $("tab-cats").classList.toggle("on",isCats);
  if(isCats){renderCatList();return;}
  var list=$("cabList");list.innerHTML="";
  var arr=TH[cabTab].filter(function(it){return inCat(it,filter);});
  if(!arr.length)list.innerHTML='<div class="empty">'+esc(L.noItems)+"</div>";
  arr.forEach(function(it){
    var idx=TH[cabTab].indexOf(it);
    var row=document.createElement("div");row.className="wrow";
    var t=document.createElement("div");t.className="t";t.innerHTML=hiTarget(it.t);
    row.appendChild(t);
    if(cabTab==="words"){
      var s=document.createElement("div");s.className="s";
      s.textContent=syllables(it.t).join(" \u00b7 ");
      row.appendChild(s);
    }
    var sel=document.createElement("select");
    catOptions(sel,it.cat);
    sel.onchange=function(){it.cat=sel.value;saveTH();renderCab();updatePool();this.blur();};
    row.appendChild(sel);
    var del=document.createElement("button");del.textContent="\u2715";
    del.onclick=function(){TH[cabTab].splice(idx,1);
      if(!TH[cabTab].length)TH[cabTab]=BASE_TH[cabTab].map(normItem);
      saveTH();renderCab();updatePool();};
    row.appendChild(del);
    list.appendChild(row);
  });
  updateSylPreview();
}
function renderCatList(){
  var box=$("catList");box.innerHTML="";
  if(!cats.length){box.innerHTML='<div class="empty">'+esc(L.noCats)+"</div>";return;}
  cats.forEach(function(c,i){
    var row=document.createElement("div");row.className="wrow cr";
    var dot=document.createElement("i");dot.className="cd";dot.style.background=c.hue;dot.style.color=c.hue;
    var nm=document.createElement("input");nm.value=c.name;nm.maxLength=28;
    nm.onchange=function(){var v=nm.value.trim();if(!v){nm.value=c.name;return;}
      c.name=v;saveCats();renderCab();updatePool();};
    var ch=document.createElement("input");ch.className="ch";ch.value=c.ch;ch.maxLength=2;
    ch.onchange=function(){c.ch=ch.value.replace(/[^\u0430-\u044f\u0451]/gi,"").slice(0,2).toLowerCase();
      ch.value=c.ch;saveCats();renderCab();};
    var cnt=document.createElement("span");cnt.className="cn";cnt.textContent=catCount(c.id);
    var use=document.createElement("button");use.className="use";use.textContent="\u25b6";use.title=L.pool;
    use.onclick=function(){pool=c.id;saveCats();updatePool();toast(L.pool+": "+c.name,false);};
    var del=document.createElement("button");del.textContent="\u2715";
    del.onclick=function(){
      ["words","phrases","sentences"].forEach(function(k){
        TH[k].forEach(function(it){if(it.cat===c.id)it.cat="";});});
      cats.splice(i,1);
      if(pool===c.id)pool="all";
      if(filter===c.id)filter="all";
      saveCats();saveTH();renderCab();updatePool();toast(L.catDeleted,false);};
    row.appendChild(dot);row.appendChild(nm);row.appendChild(ch);row.appendChild(cnt);
    row.appendChild(use);row.appendChild(del);
    box.appendChild(row);
  });
}
function updateSylPreview(){
  var box=$("cabSyl");box.innerHTML="";
  if(cabTab!=="words")return;
  var v=$("cabInput").value.trim();
  if(!v)return;
  var sy=syllables(v);
  for(var i=0;i<sy.length;i++){var s=document.createElement("span");s.textContent=sy[i];box.appendChild(s);}
  var w=document.createElement("span");w.textContent="\u2192 "+v;box.appendChild(w);
}
function cabAdd(){
  var v=$("cabInput").value.trim().replace(/\s+/g," ");
  if(!v||cabTab==="cats")return;
  var arr=TH[cabTab];
  for(var i=0;i<arr.length;i++)if(nrm(arr[i].t)===nrm(v)){toast(L.dup,true);return;}
  arr.push({t:v,cat:$("cabCat").value||""});
  saveTH();$("cabInput").value="";renderCab();updatePool();toast(L.added,false);
}
function createCat(nameEl,charEl){
  var v=nameEl.value.trim();
  if(!v)return;
  for(var i=0;i<cats.length;i++)if(cats[i].name.toLowerCase()===v.toLowerCase()){toast(L.catDup,true);return;}
  var ch=charEl.value.replace(/[^\u0430-\u044f\u0451]/gi,"").slice(0,2).toLowerCase();
  var id="c"+Date.now().toString(36)+Math.floor(Math.random()*900+100);
  cats.push({id:id,name:v,ch:ch,hue:HUES[cats.length%HUES.length]});
  saveCats();nameEl.value="";charEl.value="";
  $("catAdd").classList.add("hide");
  filter=id;renderCab();updatePool();toast(L.catAdded,false);
}
function cabExport(){
  $("cabIO").value=JSON.stringify({cats:cats,words:TH.words,phrases:TH.phrases,sentences:TH.sentences});
}
function cabImport(){
  try{
    var o=JSON.parse($("cabIO").value);
    if(!o)throw 0;
    var nc=[];
    if(Array.isArray(o.cats))o.cats.forEach(function(c,i){
      if(c&&c.name)nc.push({id:String(c.id||("c"+i)),name:String(c.name),
        ch:String(c.ch||""),hue:c.hue||HUES[i%HUES.length]});});
    var map={};nc.forEach(function(c,i){if(o.cats[i]&&o.cats[i].id)map[String(o.cats[i].id)]=c.id;});
    var next={};
    ["words","phrases","sentences"].forEach(function(k){
      var src=Array.isArray(o[k])?o[k]:BASE_TH[k];
      next[k]=src.map(normItem).filter(function(x){return x&&x.t.trim();});
      next[k].forEach(function(it){it.cat=it.cat?(map[it.cat]||it.cat):"";});
      if(!next[k].length)next[k]=BASE_TH[k].map(normItem);
    });
    cats=nc;TH=next;
    var ids={};cats.forEach(function(c){ids[c.id]=1;});
    ["words","phrases","sentences"].forEach(function(k){
      TH[k].forEach(function(it){if(it.cat&&!ids[it.cat])it.cat="";});});
    if(pool!=="all"&&!ids[pool])pool="all";
    filter="all";
    saveCats();saveTH();renderCab();updatePool();toast(L.imported,false);
  }catch(e){toast(L.badIO,true);}
}
function cabReset(){
  TH={words:BASE_TH.words.map(normItem),phrases:BASE_TH.phrases.map(normItem),sentences:BASE_TH.sentences.map(normItem)};
  saveTH();renderCab();updatePool();toast(L.reset,false);
}

/* ---------- flow ---------- */
function newGame(level){
  G.level=level||0;G.total=level?G.total:0;G.brave=level?G.brave:0;
  rng=mulberry((Date.now()^(G.level*7919))&0xffffffff);
  G.phase="play";G.pause=false;
  $("winVeil").classList.remove("show");$("endVeil").classList.remove("show");
  $("loseVeil").classList.remove("show");$("startVeil").classList.remove("show");
  $("task").classList.remove("show");
  S.release();
  genMaze();seedPollen();sendMode("nav");updatePool();
  last=performance.now();
  toast(L.fresh,false);S.play("portal",.5,"ui");
}
function begin(mic){
  S.load();S.startAmb();S.play("click",.6,"ui");
  newGame(0);
  if(!started){started=true;requestAnimationFrame(frame);}
  setTimeout(function(){S.play("help",.9);toast(L.start,false);},450);
  if(mic)micStart();else syncHear();
}
$("goMic").onclick=function(){begin(true);};
$("goNo").onclick=function(){begin(false);};
$("goCab").onclick=function(){openCab();};
$("cabBtn").onclick=function(){openCab();};
$("cabClose").onclick=function(){closeCab();};
$("cabAdd").onclick=function(){cabAdd();};
$("cabInput").addEventListener("input",updateSylPreview);
$("cabInput").addEventListener("keydown",function(e){if(e.key==="Enter")cabAdd();});
$("cabCat").addEventListener("change",function(){this.blur();});
$("catCreate").onclick=function(){createCat($("catName"),$("catChar"));};
$("catCancel").onclick=function(){$("catAdd").classList.add("hide");$("catName").value="";$("catChar").value="";};
$("catName").addEventListener("keydown",function(e){if(e.key==="Enter")createCat($("catName"),$("catChar"));});
$("catChar").addEventListener("keydown",function(e){if(e.key==="Enter")createCat($("catName"),$("catChar"));});
$("catCreate2").onclick=function(){createCat($("catName2"),$("catChar2"));};
$("catName2").addEventListener("keydown",function(e){if(e.key==="Enter")createCat($("catName2"),$("catChar2"));});
$("catChar2").addEventListener("keydown",function(e){if(e.key==="Enter")createCat($("catName2"),$("catChar2"));});
$("cabExport").onclick=function(){cabExport();};
$("cabImport").onclick=function(){cabImport();};
$("cabReset").onclick=function(){cabReset();};
$("poolSel").onchange=function(){pool=this.value;saveCats();updatePool();this.blur();};
$("poolSel").addEventListener("keydown",function(e){
  if(e.code==="Space"){e.preventDefault();e.stopPropagation();this.blur();spaceAction();}});
Array.prototype.forEach.call($("cabTabs").querySelectorAll("button"),function(b){
  b.onclick=function(){
    Array.prototype.forEach.call($("cabTabs").querySelectorAll("button"),function(x){x.classList.remove("on");});
    b.classList.add("on");cabTab=b.dataset.k;renderCab();this.blur();};
});
$("taskOk").onclick=function(){manualAccept();};
$("nextBtn").onclick=function(){
  S.play("click",.6,"ui");
  if(G.level>=LV.length-1){$("winVeil").classList.remove("show");finale();}
  else newGame(G.level+1);
};
$("winNew").onclick=function(){S.play("click",.6,"ui");newGame(G.level);};
$("againBtn").onclick=function(){S.play("click",.6,"ui");G.total=0;G.brave=0;newGame(0);};
$("retryBtn").onclick=function(){S.play("click",.6,"ui");newGame(G.level);};
$("newBtn").onclick=function(){S.play("click",.6,"ui");if(G.phase==="start")begin(false);else newGame(G.level);};
$("sndBtn").onclick=function(){S.on=!S.on;S.applyVol();
  this.innerHTML=S.on?"&#128266;":"&#128263;";this.className="tb "+(S.on?"on":"off");
  if(S.on)S.play("click",.6,"ui");};
$("micBtn").onclick=function(){if(G.mic)micStop();else micStart();};
Array.prototype.forEach.call($("pad").querySelectorAll(".cb"),function(b){
  b.addEventListener("click",function(){S.play("click",.4,"ui");exec(b.dataset.c);this.blur();});
});
Array.prototype.forEach.call($("diffs").querySelectorAll("button"),function(b){
  b.onclick=function(){
    Array.prototype.forEach.call($("diffs").querySelectorAll("button"),function(x){x.classList.remove("on");});
    b.classList.add("on");G.diff=b.dataset.d;updatePool();this.blur();};
});
function isTextField(el){
  if(!el)return false;
  var t=el.tagName;
  if(t==="TEXTAREA")return true;
  if(el.isContentEditable)return true;
  if(t==="INPUT"){var ty=(el.type||"text").toLowerCase();
    return ["text","search","number","email","url","password","tel"].indexOf(ty)>=0;}
  return false;}
function dropFocus(){
  var el=document.activeElement;
  if(el&&el!==document.body&&(el.tagName==="SELECT"||el.tagName==="BUTTON")){try{el.blur();}catch(e){}}}
function spaceAction(){
  if(G.pause||G.phase!=="play")return;
  if(G.task){manualAccept();return;}
  exec("fwd");}
document.addEventListener("keydown",function(e){
  var el=document.activeElement,cab=$("cabVeil").classList.contains("show");
  if(e.code==="Escape"){closeCab();return;}
  if(isTextField(el))return;
  if(el&&el.tagName==="SELECT"&&cab)return;
  if(e.code==="Space"){
    e.preventDefault();
    if(e.repeat)return;
    dropFocus();spaceAction();return;}
  if(G.pause)return;
  if(G.task){if(e.code==="Enter"){e.preventDefault();manualAccept();}return;}
  var k=e.code;
  if(k==="ArrowLeft"||k==="KeyA"){e.preventDefault();exec("left");}
  else if(k==="ArrowRight"||k==="KeyD"){e.preventDefault();exec("right");}
  else if(k==="ArrowUp"||k==="KeyW"){e.preventDefault();exec("up");}
  else if(k==="ArrowDown"||k==="KeyS"){e.preventDefault();exec("down");}
  else if(k==="Backspace"){e.preventDefault();exec("back");}
  else if(k==="Enter"){e.preventDefault();exec("fwd");}
});
(function locale(){
  document.title=L.brand;
  Array.prototype.forEach.call(document.querySelectorAll("[data-t]"),function(e){
    var k=e.getAttribute("data-t");if(L[k]!=null)e.textContent=L[k];});
  $("goMic").textContent=L.goMic;$("goNo").textContent=L.goNo;$("goCab").textContent=L.goCab;
  $("nextBtn").textContent=L.next;$("winNew").textContent=L.winNew;
  $("againBtn").textContent=L.again;$("retryBtn").textContent=L.retry;
  $("cabAdd").textContent=L.cabAdd;$("cabExport").textContent=L.cabExport;
  $("cabImport").textContent=L.cabImport;$("cabReset").textContent=L.cabReset;
  $("cabClose").textContent=L.cabClose;
  $("catCreate").textContent=L.catCreate;$("catCancel").textContent=L.catCancel;
  $("catCreate2").textContent=L.catCreate;
  $("hState").textContent=L.micOff;
})();
resize();syncHud(true);syncHear();updatePool();
if(window.ResizeObserver){var pend=false;
  new ResizeObserver(function(){if(pend)return;pend=true;
    requestAnimationFrame(function(){pend=false;resize();});}).observe($("stageWrap"));}
window.addEventListener("resize",resize);
window.addEventListener("orientationchange",function(){setTimeout(resize,220);});
cvs.addEventListener("contextmenu",function(e){e.preventDefault();});
requestAnimationFrame(frame);started=true;
</script>
</body>
</html>"""
T = [os.path.join(BASE,"index.html"), os.path.join(BASE,"web","index.html"),
     os.path.join(BASE,"dist","MazeGirl","web","index.html")]
for t in T:
    d = os.path.dirname(t)
    if not os.path.isdir(d): os.makedirs(d)
    io.open(t,"w",encoding="utf-8",newline="\n").write(HTML)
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