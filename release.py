import os, io, sys, shutil, zipfile
BASE=os.path.dirname(os.path.abspath(__file__))
ver=sys.argv[1] if len(sys.argv)>1 else "1.0"
io.open(os.path.join(BASE,"VERSION"),"w",encoding="utf-8").write(ver+"\n")
APP=os.path.join(BASE,"dist","MazeGirl"); EXE=os.path.join(APP,"MazeGirl.exe")
GAME=os.path.join(APP,"web","index.html")
if not os.path.isfile(EXE): print("[FATAL] run build_exe.py first"); sys.exit(2)
g=io.open(GAME,encoding="utf-8",errors="replace").read()
if not ("genMaze" in g and "drawGirl" in g and len(g)>40000): print("[FATAL] bad game in app"); sys.exit(3)
mdl=None
for root,_,files in os.walk(os.path.join(APP,"models")):
    if "final.mdl" in files: mdl=root; break
if not mdl: print("[FATAL] model missing"); sys.exit(4)
REL=os.path.join(BASE,"release")
if not os.path.isdir(REL): os.makedirs(REL)
name="MazeGirl-%s-portable"%ver; zp=os.path.join(REL,name+".zip")
if os.path.isfile(zp): os.remove(zp)
shutil.make_archive(os.path.join(REL,name),"zip",os.path.dirname(APP),"MazeGirl")
shutil.copyfile(zp,os.path.join(BASE,"MazeGirl-portable.zip"))
ok=True
with zipfile.ZipFile(zp) as z:
    n=z.namelist()
    for need in ("MazeGirl/MazeGirl.exe","MazeGirl/web/index.html"):
        good=need in n; ok=ok and good; print(("[OK] " if good else "[!!] ")+need)
    m=any("final.mdl" in x for x in n); ok=ok and m
    print(("[OK] " if m else "[!!] ")+"model")
    print("[OK] sounds: %d"%len([x for x in n if x.startswith("MazeGirl/web/assets/")]))
    print("[OK] files: %d"%len(n))
if not ok: sys.exit(5)
print("[OK] %s  %.1f MB"%(zp,os.path.getsize(zp)/1048576.0))