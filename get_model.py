import os, sys, shutil, urllib.request, zipfile
BASE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(BASE, "models")
NAME = "vosk-model-small-ru-0.22"
def has(p): return os.path.isfile(os.path.join(p, "am", "final.mdl"))
target = os.path.join(M, NAME)
if has(target):
    print("[OK] model already present"); sys.exit(0)
if not os.path.isdir(M): os.makedirs(M)
cands = []
parent = os.path.dirname(BASE)
for d in os.listdir(parent) if os.path.isdir(parent) else []:
    p = os.path.join(parent, d, "models")
    if os.path.isdir(p):
        for sub in os.listdir(p):
            q = os.path.join(p, sub)
            if os.path.isdir(q) and has(q): cands.append(q)
if cands:
    print("[..] copying model from " + cands[0])
    shutil.copytree(cands[0], target)
    print("[OK] model copied")
else:
    print("[..] downloading model (~40 MB)")
    zp = os.path.join(M, "m.zip")
    def hook(a,b,c):
        if c>0:
            sys.stdout.write("\r[dl] %d%%" % min(100,int(a*b*100/c))); sys.stdout.flush()
    urllib.request.urlretrieve("https://alphacephei.com/vosk/models/"+NAME+".zip", zp, hook)
    print("")
    with zipfile.ZipFile(zp) as z: z.extractall(M)
    os.remove(zp)
    print("[OK] model downloaded")