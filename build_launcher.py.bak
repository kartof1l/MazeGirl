import os, io
BASE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(BASE, "launcher.py")

GRAMMAR_PY = (
    'GRAMMAR = [\n'
    '    "\\u0432\\u043b\\u0435\\u0432\\u043e", "\\u0432\\u043f\\u0440\\u0430\\u0432\\u043e", '
    '"\\u0432\\u0432\\u0435\\u0440\\u0445", "\\u0432\\u043d\\u0438\\u0437",\n'
    '    "\\u043d\\u0430\\u0437\\u0430\\u0434", "\\u0432\\u0435\\u0440\\u043d\\u0438\\u0441\\u044c", '
    '"\\u043e\\u0431\\u0440\\u0430\\u0442\\u043d\\u043e",\n'
    '    "\\u0434\\u0430\\u043b\\u044c\\u0448\\u0435", "\\u0434\\u0430\\u043b\\u044c\\u0448\\u0435\\u0435", '
    '"\\u0438\\u0434\\u0438", "\\u0432\\u043f\\u0435\\u0440\\u0451\\u0434", "\\u0432\\u043f\\u0435\\u0440\\u0435\\u0434",\n'
    '    "\\u0431\\u0435\\u0433\\u0438", "\\u0431\\u0435\\u0436\\u0430\\u0442\\u044c", '
    '"\\u0443\\u0431\\u0435\\u0433\\u0430\\u0439", "\\u0431\\u044b\\u0441\\u0442\\u0440\\u0435\\u0435",\n'
    '    "\\u043e\\u0434\\u0438\\u043d", "\\u0434\\u0432\\u0430", "\\u0442\\u0440\\u0438", '
    '"\\u0447\\u0435\\u0442\\u044b\\u0440\\u0435", "\\u043f\\u044f\\u0442\\u044c",\n'
    '    "\\u0448\\u0435\\u0441\\u0442\\u044c", "\\u0441\\u0435\\u043c\\u044c", '
    '"\\u0432\\u043e\\u0441\\u0435\\u043c\\u044c", "\\u0434\\u0435\\u0432\\u044f\\u0442\\u044c", '
    '"\\u0434\\u0435\\u0441\\u044f\\u0442\\u044c",\n'
    '    "\\u0440\\u0430\\u0437", "\\u0440\\u0430\\u0437\\u0430",\n'
    '    "\\u0434\\u043e", "\\u043a\\u043e\\u043d\\u0446\\u0430",\n'
    '    "\\u043c\\u043e\\u043b\\u043e\\u0434\\u0435\\u0446", '
    '"\\u0441\\u043f\\u0430\\u0441\\u0438\\u0431\\u043e", "\\u0443\\u043c\\u043d\\u0438\\u0446\\u0430",\n'
    '    "[unk]",\n'
    ']\n'
)

# launcher body (ASCII, all user-facing strings are unicode escapes)
BODY = r'''# MazeGirl launcher: local server + Vosk + control panel. No admin, no Python needed.
import os, sys, json, socket, threading, webbrowser, traceback, time, urllib.request, zipfile

def app_dir():
    if getattr(sys, "frozen", False): return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE   = app_dir()
WEB    = os.path.join(BASE, "web")
if not os.path.isdir(WEB): WEB = BASE
MODELS = os.path.join(BASE, "models")
LOCK   = os.path.join(BASE, "dragonrrr.lock")
LOGP   = os.path.join(BASE, "launcher.log")

T = {
 "title":  "\u041b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
 "run":    "\u0421\u0435\u0440\u0432\u0435\u0440 \u0440\u0430\u0431\u043e\u0442\u0430\u0435\u0442",
 "open":   "\u041e\u0442\u043a\u0440\u044b\u0442\u044c \u0438\u0433\u0440\u0443",
 "copy":   "\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0441\u044b\u043b\u043a\u0443",
 "exit":   "\u0412\u044b\u0445\u043e\u0434",
 "model":  "\u041c\u043e\u0434\u0435\u043b\u044c",
 "loaded": "\u0437\u0430\u0433\u0440\u0443\u0436\u0435\u043d\u0430",
 "missing":"\u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430",
 "load":   "\u0437\u0430\u0433\u0440\u0443\u0436\u0430\u0435\u0442\u0441\u044f\u2026",
 "get":    "\u0421\u043a\u0430\u0447\u0430\u0442\u044c \u043c\u043e\u0434\u0435\u043b\u044c (~40 \u041c\u0411)",
 "hint":   "\u041d\u0435 \u0437\u0430\u043a\u0440\u044b\u0432\u0430\u0439\u0442\u0435 \u044d\u0442\u043e \u043e\u043a\u043d\u043e \u0432\u043e \u0432\u0440\u0435\u043c\u044f \u0438\u0433\u0440\u044b",
 "copied": "\u0421\u0441\u044b\u043b\u043a\u0430 \u0441\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0430",
 "opened": "\u0418\u0433\u0440\u0430 \u043e\u0442\u043a\u0440\u044b\u0442\u0430 \u0432 \u0431\u0440\u0430\u0443\u0437\u0435\u0440\u0435",
 "dl":     "\u0417\u0430\u0433\u0440\u0443\u0437\u043a\u0430 \u043c\u043e\u0434\u0435\u043b\u0438\u2026",
 "done":   "\u0413\u043e\u0442\u043e\u0432\u043e",
 "err":    "\u041e\u0448\u0438\u0431\u043a\u0430",
 "offline":"\u0420\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u0432\u0430\u043d\u0438\u0435 \u0432\u044b\u043a\u043b\u044e\u0447\u0435\u043d\u043e",
}
MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip"

''' + GRAMMAR_PY + r'''

_lf = None
def log(m):
    global _lf
    try:
        if _lf is None: _lf = open(LOGP, "w", encoding="utf-8")
        _lf.write(str(m) + "\n"); _lf.flush()
    except Exception: pass

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

def find_model():
    roots = []
    if os.path.isdir(MODELS):
        for sub in sorted(os.listdir(MODELS)):
            p = os.path.join(MODELS, sub)
            if os.path.isdir(p): roots.append(p)
        roots.append(MODELS)
    for r in roots:
        if os.path.isfile(os.path.join(r, "am", "final.mdl")): return r
    return None

def already_running():
    try:
        with open(LOCK, "r", encoding="utf-8") as f: info = json.load(f)
        urllib.request.urlopen("http://127.0.0.1:%d/config.json" % int(info["http"]), timeout=1.2).read()
        return info
    except Exception:
        return None

STATE = {"http": 0, "ws": 0, "model": None, "vosk": None, "engine": "loading",
         "url": "", "httpd": None, "loop": None}

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=WEB, **kw)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

def start_http():
    tries = [8785] + [free_port() for _ in range(12)]
    for p in tries:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            STATE["http"] = p; STATE["httpd"] = srv
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            log("[OK] http %d" % p)
            return p
        except OSError: continue
    raise RuntimeError("no free HTTP port")

def load_model_async(cb):
    def work():
        try:
            import vosk
            STATE["vosk"] = vosk
            path = find_model()
            if not path:
                STATE["engine"] = "no_model"; cb(); return
            vosk.SetLogLevel(-1)
            STATE["model"] = vosk.Model(path)
            STATE["engine"] = "ready"
            log("[OK] model " + path)
        except Exception as e:
            STATE["engine"] = "no_model"; log("[!] vosk %r" % (e,))
        cb()
    threading.Thread(target=work, daemon=True).start()

def start_ws():
    import asyncio, websockets
    loop = asyncio.new_event_loop(); STATE["loop"] = loop
    async def handler(ws, path=None):
        vosk = STATE["vosk"]; model = STATE["model"]
        if model is None:
            await ws.send(json.dumps({"status": "no_model"}))
            try:
                async for _ in ws: pass
            except Exception: pass
            return
        try:
            rec = vosk.KaldiRecognizer(model, 16000, json.dumps(GRAMMAR, ensure_ascii=False))
        except Exception as e:
            log("[WS] grammar rejected, falling back: %r" % (e,))
            rec = vosk.KaldiRecognizer(model, 16000)
        rec.SetWords(True)
        try:
            await ws.send(json.dumps({"status": "ready", "sample_rate": 16000}))
            async for msg in ws:
                if isinstance(msg, str):
                    try: cmd = json.loads(msg)
                    except Exception: continue
                    if cmd.get("action") == "reset":
                        try:
                            rec = vosk.KaldiRecognizer(model, 16000, json.dumps(GRAMMAR, ensure_ascii=False))
                        except Exception:
                            rec = vosk.KaldiRecognizer(model, 16000)
                        rec.SetWords(True)
                        await ws.send(json.dumps({"status": "reset"}))
                    elif cmd.get("action") == "final":
                        await ws.send(json.dumps({"final": json.loads(rec.FinalResult())}))
                        try:
                            rec = vosk.KaldiRecognizer(model, 16000, json.dumps(GRAMMAR, ensure_ascii=False))
                        except Exception:
                            rec = vosk.KaldiRecognizer(model, 16000)
                        rec.SetWords(True)
                else:
                    if rec.AcceptWaveform(msg):
                        res = json.loads(rec.Result())
                        if res.get("text", "").strip():
                            log("[WS] " + res["text"])
                            await ws.send(json.dumps({"final": res}))
                    else:
                        par = json.loads(rec.PartialResult()).get("partial", "")
                        if par.strip():
                            await ws.send(json.dumps({"partial": {"partial": par}}))
        except Exception as e:
            log("[WS] %r" % (e,))
    async def main():
        tries = [8786] + [free_port() for _ in range(12)]
        for p in tries:
            try:
                async with websockets.serve(handler, "127.0.0.1", p, max_size=20*1024*1024):
                    STATE["ws"] = p; write_config(); log("[OK] ws %d" % p)
                    await asyncio.Future()
                return
            except OSError: continue
    def run():
        asyncio.set_event_loop(loop)
        try: loop.run_until_complete(main())
        except Exception as e: log("[WS fatal] %r" % (e,))
    threading.Thread(target=run, daemon=True).start()

def write_config():
    try:
        with open(os.path.join(WEB, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"httpPort": STATE["http"], "wsPort": STATE["ws"], "engine": STATE["engine"]}, f)
    except Exception as e: log("[!] config %r" % (e,))

def download_model(progress, done):
    def work():
        try:
            if not os.path.isdir(MODELS): os.makedirs(MODELS)
            zp = os.path.join(MODELS, "model.zip")
            def hook(a, b, c):
                if c > 0: progress(min(100, int(a*b*100/c)))
            urllib.request.urlretrieve(MODEL_URL, zp, hook)
            with zipfile.ZipFile(zp) as z: z.extractall(MODELS)
            os.remove(zp)
            load_model_async(done)
        except Exception as e:
            log("[dl] %r" % (e,)); done(False)
    threading.Thread(target=work, daemon=True).start()

def panel():
    import tkinter as tk
    BG="#0c1830"; FG="#fff4e6"; COOL="#8ea6c8"; GOLD="#ffd23f"; FIRE="#ff8a1f"; OK="#4bf2a1"; WARN="#ffb020"
    root = tk.Tk(); root.title(T["title"]); root.configure(bg=BG); root.resizable(False, False)
    W, H = 460, 330
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry("%dx%d+%d+%d" % (W, H, (sw-W)//2, (sh-H)//3))
    try:
        ico = os.path.join(BASE, "icon.ico")
        if os.path.isfile(ico): root.iconbitmap(ico)
    except Exception: pass
    head = tk.Canvas(root, width=W, height=92, bg=BG, highlightthickness=0); head.pack(fill="x")
    for i in range(46):
        t = i/45.0
        head.create_rectangle(i*10, 0, i*10+10, 92,
            fill="#%02x%02x%02x" % (int(12+40*t), int(24+20*t), int(48+30*t)), width=0)
    head.create_oval(24, 22, 66, 70, fill=FIRE, outline="")
    head.create_oval(34, 36, 58, 66, fill=GOLD, outline="")
    head.create_oval(40, 46, 52, 62, fill="#fff6e2", outline="")
    head.create_text(86, 36, anchor="w", text=T["title"], fill=GOLD, font=("Segoe UI", 15, "bold"))
    head.create_text(86, 60, anchor="w", text=T["run"], fill=COOL, font=("Segoe UI", 9))
    body = tk.Frame(root, bg=BG); body.pack(fill="both", expand=True, padx=18, pady=(10, 14))
    url_v = tk.StringVar(value="..."); mdl_v = tk.StringVar(value=T["model"]+": "+T["load"]); sta_v = tk.StringVar(value="")
    tk.Label(body, textvariable=url_v, bg=BG, fg="#3fe0ff", font=("Consolas", 10), anchor="w").pack(fill="x")
    mrow = tk.Label(body, textvariable=mdl_v, bg=BG, fg=COOL, font=("Segoe UI", 9), anchor="w"); mrow.pack(fill="x", pady=(6, 0))
    tk.Label(body, textvariable=sta_v, bg=BG, fg=OK, font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(2, 8))
    def mkbtn(text, cmd, primary=False):
        b = tk.Button(body, text=text, command=cmd, bd=0, relief="flat",
                      bg=(FIRE if primary else "#12234a"), fg=("#2a0d02" if primary else FG),
                      activebackground=(GOLD if primary else "#1b3160"),
                      activeforeground=("#2a0d02" if primary else FG),
                      font=("Segoe UI", 10, "bold"), cursor="hand2", pady=8)
        b.pack(fill="x", pady=3); return b
    def open_game(): webbrowser.open(STATE["url"]); sta_v.set(T["opened"])
    def copy_url():
        root.clipboard_clear(); root.clipboard_append(STATE["url"]); sta_v.set(T["copied"])
    def quit_app():
        try:
            if STATE["httpd"]: STATE["httpd"].shutdown()
            if STATE["loop"]: STATE["loop"].call_soon_threadsafe(STATE["loop"].stop)
        except Exception: pass
        try:
            if os.path.isfile(LOCK): os.remove(LOCK)
        except Exception: pass
        root.destroy()
    mkbtn(T["open"], open_game, True)
    mkbtn(T["copy"], copy_url)
    getb = mkbtn(T["get"], lambda: do_get())
    mkbtn(T["exit"], quit_app)
    tk.Label(root, text=T["hint"], bg=BG, fg=COOL, font=("Segoe UI", 8)).pack(pady=(0, 8))
    def do_get():
        getb.configure(state="disabled", text=T["dl"]+" 0%")
        def prog(p): root.after(0, lambda: getb.configure(text=T["dl"]+" %d%%" % p))
        def fin(ok=True):
            def ui():
                if STATE["engine"] == "ready": getb.pack_forget(); sta_v.set(T["done"])
                else: getb.configure(state="normal", text=T["get"]); sta_v.set(T["err"])
                refresh()
            root.after(0, ui)
        download_model(prog, fin)
    def refresh():
        url_v.set(STATE["url"])
        if STATE["engine"] == "ready":
            mdl_v.set(T["model"]+": "+T["loaded"]); mrow.configure(fg=OK)
            try: getb.pack_forget()
            except Exception: pass
        elif STATE["engine"] == "no_model":
            mdl_v.set(T["model"]+": "+T["missing"]+"  \u00b7  "+T["offline"]); mrow.configure(fg=WARN)
        else:
            mdl_v.set(T["model"]+": "+T["load"]); mrow.configure(fg=COOL)
        write_config(); root.after(700, refresh)
    root.protocol("WM_DELETE_WINDOW", quit_app)
    refresh(); root.after(900, open_game); root.mainloop()

def main():
    log("base=" + BASE); log("web=" + WEB)
    prev = already_running()
    if prev:
        webbrowser.open("http://127.0.0.1:%d/" % int(prev["http"])); return
    hp = start_http(); start_ws()
    for _ in range(80):
        if STATE["ws"]: break
        time.sleep(0.05)
    STATE["url"] = "http://127.0.0.1:%d/" % hp
    write_config()
    try:
        with open(LOCK, "w", encoding="utf-8") as f:
            json.dump({"http": hp, "ws": STATE["ws"], "pid": os.getpid()}, f)
    except Exception: pass
    load_model_async(write_config)
    log("ready " + STATE["url"] + " ws=" + str(STATE["ws"]))
    log("grammar words: %d (first 6: %s)" % (len(GRAMMAR), GRAMMAR[:6]))
    try: panel()
    except Exception as e:
        log("[panel] %r" % (e,)); webbrowser.open(STATE["url"])
        try:
            while True: time.sleep(3600)
        except KeyboardInterrupt: pass

if __name__ == "__main__":
    try: main()
    except Exception:
        log(traceback.format_exc())
        try:
            import tkinter.messagebox as mb, tkinter as tk
            r = tk.Tk(); r.withdraw(); mb.showerror("MazeGirl", traceback.format_exc()[-1200:]); r.destroy()
        except Exception: pass
'''

# sanity: decode the grammar and show it
g_test = eval(GRAMMAR_PY.split("=", 1)[1].strip())
print("[OK] grammar decoded (%d words):" % len(g_test))
print("     " + " ".join(g_test[:12]) + " ...")

with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(BODY)
print("[OK] launcher.py written (%d bytes)" % os.path.getsize(OUT))

# sanity: re-read and check GRAMMAR survives
with io.open(OUT, "r", encoding="utf-8") as f:
    text = f.read()
ns = {"__file__": OUT}; exec(compile(text, OUT, "exec"), ns)
print("[OK] grammar in file: %d words" % len(ns["GRAMMAR"]))
print("     " + " ".join(ns["GRAMMAR"][:8]))