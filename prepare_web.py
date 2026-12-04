import os, io, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
WEB  = os.path.join(BASE, "web")
src  = os.path.join(BASE, "index.html")
if not os.path.isfile(src):
    print("[FATAL] index.html not found"); raise SystemExit(2)
t = io.open(src, encoding="utf-8", errors="replace").read()
if not ("makeCore" in t or "drawGirl" in t) or len(t) < 30000:
    print("[FATAL] index.html looks broken (%d bytes)" % len(t)); raise SystemExit(2)
SHIM = '''<script>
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
</script>'''
t = t.replace('"ws://localhost:8766/"','(function(){var H=location.hostname||"127.0.0.1";return "ws://"+H+":8786/";})()', 1)
if "</head>" in t:
    t = t.replace("</head>", SHIM + "\n</head>", 1)
if not os.path.isdir(WEB): os.makedirs(WEB)
io.open(os.path.join(WEB, "index.html"), "w", encoding="utf-8", newline="\n").write(t)
sa, da = os.path.join(BASE, "assets"), os.path.join(WEB, "assets")
if os.path.isdir(sa):
    if not os.path.isdir(da): os.makedirs(da)
    n = 0
    for fn in os.listdir(sa):
        if fn.lower().endswith((".mp3",".wav",".ogg")):
            shutil.copyfile(os.path.join(sa, fn), os.path.join(da, fn)); n += 1
    print("[OK] assets copied: %d" % n)
print("[OK] web/index.html ready (%d bytes)" % os.path.getsize(os.path.join(WEB,"index.html")))