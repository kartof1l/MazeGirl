import os, math, wave, struct
BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
if not os.path.isdir(A): os.makedirs(A)
SR = 44100

def wr(name, samples):
    p = os.path.join(A, name)
    data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v))*32767)) for v in samples)
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data); w.close()
    return len(samples) / float(SR)

def bell(f, d, amp, dec, bright=0.3):
    n = int(SR * d); o = []
    for i in range(n):
        t = i / float(SR)
        e = min(1.0, t/0.006) * math.exp(-dec*t)
        o.append(amp*e*(math.sin(2*math.pi*f*t) + bright*math.sin(4*math.pi*f*t) + bright*0.4*math.sin(6*math.pi*f*t)))
    return o

if not os.path.exists(os.path.join(A, "understand.wav")):
    s = bell(1046, 0.08, 0.22, 6) + bell(1318, 0.10, 0.22, 5)
    wr("understand.wav", s)
    print("[OK] assets/understand.wav (2-note confirm)")
if not os.path.exists(os.path.join(A, "thanks.wav")):
    s = bell(523, 0.12, 0.24, 4) + bell(784, 0.12, 0.24, 4) + bell(1046, 0.22, 0.26, 3)
    wr("thanks.wav", s)
    print("[OK] assets/thanks.wav (3-note thanks)")