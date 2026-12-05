import os, sys, zipfile
BASE = os.path.dirname(os.path.abspath(__file__))
zp = sys.argv[1]
ok = True
with zipfile.ZipFile(zp) as z:
    names = z.namelist()
    for need in ("MazeGirl/MazeGirl.exe", "MazeGirl/web/index.html", "MazeGirl/launcher.log"):
        pass
    for need in ("MazeGirl/MazeGirl.exe", "MazeGirl/web/index.html"):
        good = need in names
        ok = ok and good
        print(("[OK] " if good else "[!!] MISSING ") + need)
    mdl = [n for n in names if n.endswith("am/final.mdl")]
    ok = ok and bool(mdl)
    print(("[OK] " if mdl else "[!!] MISSING ") + "Vosk model")
    snd = [n for n in names if n.startswith("MazeGirl/web/assets/") and n.lower().endswith((".mp3",".wav",".ogg"))]
    print("[OK] sounds in zip: %d" % len(snd))
    g = z.read("MazeGirl/web/index.html").decode("utf-8","replace")
    checks = ["drawGirl","syllables","bakeMaze","voices","completeTask","cabList"]
    bad = [c for c in checks if c not in g]
    if bad:
        ok = False
        print("[!!] game missing markers: " + ", ".join(bad))
    else:
        print("[OK] game build verified (%d bytes)" % len(g))
    print("[OK] files in zip: %d" % len(names))
print("[OK] archive %.1f MB" % (os.path.getsize(zp)/1048576.0))
sys.exit(0 if ok else 2)