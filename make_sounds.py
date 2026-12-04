import os, math, wave, struct, random, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
if not os.path.isdir(A): os.makedirs(A)
SR = 44100
rnd = random.Random(20260412)

def wr(name, s):
    p = os.path.join(A, name)
    data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767)) for v in s)
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data); w.close()
    return len(s) / float(SR)

def lp(src, k):
    out = []; y = 0.0
    for v in src:
        y += k * (v - y); out.append(y)
    return out

def noise(n): return [rnd.uniform(-1, 1) for _ in range(n)]

def bell(f, d, amp, dec, bright=0.3):
    n = int(SR * d); o = []
    for i in range(n):
        t = i / float(SR)
        e = min(1.0, t / 0.006) * math.exp(-dec * t)
        o.append(amp * e * (math.sin(2*math.pi*f*t) + bright*math.sin(4*math.pi*f*t) + bright*0.4*math.sin(6*math.pi*f*t)))
    return o

def mix(*parts):
    n = max(len(p) for p in parts); o = [0.0]*n
    for p in parts:
        for i, v in enumerate(p): o[i] += v
    return o

def cat(*parts):
    o = []
    for p in parts: o += p
    return o

if not os.path.exists(os.path.join(A, "step.wav")):
    n = int(SR*0.07); s = lp(noise(n), 0.25)
    wr("step.wav", [v*0.5*math.exp(-46*i/float(SR)) for i, v in enumerate(s)])
if not os.path.exists(os.path.join(A, "bump.wav")):
    n = int(SR*0.18); s = lp(noise(n), 0.08)
    o = []
    for i in range(n):
        t = i/float(SR); e = math.exp(-20*t)
        o.append(e*(0.5*s[i] + 0.35*math.sin(2*math.pi*88*t)))
    wr("bump.wav", o)
if not os.path.exists(os.path.join(A, "click.wav")):
    wr("click.wav", bell(1500, 0.05, 0.22, 60, 0.2))
if not os.path.exists(os.path.join(A, "growl.wav")):
    n = int(SR*1.05); nz = lp(noise(n), 0.05); o = []
    for i in range(n):
        t = i/float(SR)
        e = min(1.0, t/0.06) * math.exp(-1.5*t)
        am = 0.55 + 0.45*math.sin(2*math.pi*23*t)
        f = 74 - 16*t
        o.append(0.42*e*am*(nz[i]*1.5 + 0.7*math.sin(2*math.pi*f*t) + 0.3*math.sin(4*math.pi*f*t)))
    wr("growl.wav", o)
if not os.path.exists(os.path.join(A, "bark.wav")):
    n = int(SR*0.24); nz = lp(noise(n), 0.4); o = []
    for i in range(n):
        t = i/float(SR); e = min(1.0, t/0.004)*math.exp(-17*t)
        o.append(0.4*e*(nz[i] + 0.5*math.sin(2*math.pi*(260-160*t)*t)))
    wr("bark.wav", o)
if not os.path.exists(os.path.join(A, "scare.wav")):
    n = int(SR*0.5); o = []
    for i in range(n):
        t = i/float(SR); e = min(1.0, t/0.01)*math.exp(-4.5*t)
        f = 940 - 520*t + 26*math.sin(2*math.pi*13*t)
        o.append(0.26*e*(math.sin(2*math.pi*f*t) + 0.25*math.sin(4*math.pi*f*t)))
    wr("scare.wav", o)
if not os.path.exists(os.path.join(A, "run.wav")):
    n = int(SR*0.6); nz = noise(n); o = []; y = 0.0
    for i in range(n):
        t = i/float(SR); k = 0.06 + 0.5*(t/0.6)
        y += k*(nz[i]-y)
        e = math.sin(math.pi*min(1.0, t/0.6))**1.3
        o.append(0.3*e*(nz[i]-y))
    wr("run.wav", o)
if not os.path.exists(os.path.join(A, "safe.wav")):
    wr("safe.wav", cat(bell(659,0.12,0.24,4), bell(880,0.12,0.24,4), bell(1174,0.26,0.26,3)))
if not os.path.exists(os.path.join(A, "portal.wav")):
    wr("portal.wav", mix(bell(1244,0.6,0.2,3.2,0.5), bell(1867,0.6,0.12,3.6,0.4), bell(2489,0.5,0.07,4.2,0.3)))
if not os.path.exists(os.path.join(A, "win.wav")):
    s = cat(bell(523,0.12,0.25,2.4), bell(659,0.12,0.25,2.4), bell(784,0.12,0.25,2.4), bell(1046,0.2,0.26,2.2))
    n = int(SR*0.95); ch = []
    for i in range(n):
        t = i/float(SR); e = min(1.0, t/0.012)*math.exp(-2.0*t)
        vib = 1.0 + 0.0035*math.sin(2*math.pi*5.5*t); v = 0.0
        for fq, am in ((1046,0.2),(1318,0.16),(1568,0.14),(2093,0.07),(261,0.13)):
            v += am*math.sin(2*math.pi*fq*vib*t) + am*0.22*math.sin(4*math.pi*fq*vib*t)
        ch.append(e*v)
    wr("win.wav", s + ch)
if not os.path.exists(os.path.join(A, "lose.wav")):
    s = cat(bell(440,0.18,0.22,3), bell(349,0.18,0.22,3), bell(262,0.5,0.24,2.2))
    wr("lose.wav", s)
if not os.path.exists(os.path.join(A, "ambience.wav")):
    n = int(SR*8.0); nz = noise(n); wind = lp(nz, 0.012); o = []
    for i in range(n):
        t = i/float(SR)
        am = 0.55 + 0.45*math.sin(2*math.pi*0.09*t) + 0.2*math.sin(2*math.pi*0.23*t)
        fade = min(1.0, t/0.8) * min(1.0, (8.0-t)/0.8)
        o.append(0.16*am*fade*wind[i]*3.0)
    wr("ambience.wav", o)

OLD = os.path.join(os.path.dirname(BASE), "DragonRrr", "assets")
for src, dst in (("help_girl.mp3","girl_help.mp3"), ("girl.mp3","girl_alt.mp3"), ("success.mp3","praise.mp3")):
    sp = os.path.join(OLD, src); dp = os.path.join(A, dst)
    if os.path.isfile(sp) and not os.path.isfile(dp):
        shutil.copyfile(sp, dp); print("[OK] reused " + src + " -> " + dst)
print("[OK] sound kit ready in assets/")