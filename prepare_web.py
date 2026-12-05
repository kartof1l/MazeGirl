import os, io, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
src = os.path.join(BASE, "index.html")
t = io.open(src, encoding="utf-8", errors="replace").read()
if "drawGirl" not in t or len(t) < 30000:
    print("[FATAL] index.html broken"); raise SystemExit(2)
if not os.path.isdir(WEB): os.makedirs(WEB)
io.open(os.path.join(WEB, "index.html"), "w", encoding="utf-8", newline="\n").write(t)
sa, da = os.path.join(BASE, "assets"), os.path.join(WEB, "assets")
if os.path.isdir(sa):
    if not os.path.isdir(da): os.makedirs(da)
    n = 0
    for fn in os.listdir(sa):
        if fn.lower().endswith((".mp3",".wav",".ogg",".m4a")):
            shutil.copyfile(os.path.join(sa, fn), os.path.join(da, fn)); n += 1
    print("[OK] assets copied: %d" % n)
print("[OK] web/index.html ready (%d bytes)" % os.path.getsize(os.path.join(WEB,"index.html")))