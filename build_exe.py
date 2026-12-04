import os, sys, subprocess, shutil, glob
BASE=os.path.dirname(os.path.abspath(__file__))
def run(a): print("[..] "+" ".join(a)); return subprocess.call(a)
try: import PyInstaller
except Exception:
    if run([sys.executable,"-m","pip","install","--disable-pip-version-check","pyinstaller"])!=0: sys.exit(2)
for s in ("game_source.py","prepare_web.py","make_icon.py"):
    if run([sys.executable,os.path.join(BASE,s)])!=0: sys.exit(3)
dist=os.path.join(BASE,"dist"); work=os.path.join(BASE,"build"); spec=os.path.join(BASE,"MazeGirl.spec")
for p in (dist,work):
    if os.path.isdir(p): shutil.rmtree(p,ignore_errors=True)
if os.path.isfile(spec): os.remove(spec)
cmd=[sys.executable,"-m","PyInstaller","--noconfirm","--clean","--onedir","--noconsole",
"--name","MazeGirl","--icon",os.path.join(BASE,"icon.ico"),"--collect-all","vosk",
"--collect-submodules","websockets","--hidden-import","_cffi_backend",
"--distpath",dist,"--workpath",work,"--specpath",BASE,os.path.join(BASE,"launcher.py")]
if run(cmd)!=0: sys.exit(5)
app=os.path.join(dist,"MazeGirl")
if not os.path.isdir(app):
    h=glob.glob(os.path.join(dist,"*","MazeGirl.exe"))
    if not h: sys.exit(6)
    app=os.path.dirname(h[0])
def cp(src,dst):
    if not os.path.isdir(src): return 0
    n=0
    for root,_,files in os.walk(src):
        rel=os.path.relpath(root,src); out=os.path.join(dst,rel) if rel!="." else dst
        if not os.path.isdir(out): os.makedirs(out)
        for f in files: shutil.copyfile(os.path.join(root,f),os.path.join(out,f)); n+=1
    return n
nw=cp(os.path.join(BASE,"web"),os.path.join(app,"web"))
nm=cp(os.path.join(BASE,"models"),os.path.join(app,"models"))
for e in ("icon.ico","LICENSE"):
    p=os.path.join(BASE,e)
    if os.path.isfile(p): shutil.copyfile(p,os.path.join(app,e))
io_=open(os.path.join(app,"README.txt"),"w",encoding="utf-8")
io_.write("MazeGirl - portable\r\n\r\n1) Unzip the whole folder.\r\n2) Run MazeGirl.exe\r\n"
 "3) The game opens in your browser; keep the launcher window open.\r\n\r\n"
 "Voice: vlevo / vpravo / vverh / vniz / nazad / dalshe / begi\r\n"
 "Keys: arrows, Space = forward (or RUN), Backspace = back, Enter = RUN\r\n\r\n"
 "No Python, no internet, no admin rights needed.\r\n")
io_.close()
tot=0
for root,_,files in os.walk(app):
    for f in files: tot+=os.path.getsize(os.path.join(root,f))
print("[OK] app: %s  (%.1f MB, web %d, model %d)"%(app,tot/1048576.0,nw,nm))