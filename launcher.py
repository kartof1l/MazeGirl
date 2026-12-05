# MazeGirl launcher: local HTTP + Vosk (nav grammar / free dictation) + control panel.
# Safe for PyInstaller --noconsole: stdout/stderr may be None.
import os, sys, json, socket, threading, time, webbrowser, traceback

def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE   = app_dir()
WEB    = os.path.join(BASE, "web")
if not os.path.isdir(WEB): WEB = BASE
MODELS = os.path.join(BASE, "models")
LOGP   = os.path.join(BASE, "launcher.log")

T = {
 "title":  "\u041b\u0430\u0431\u0438\u0440\u0438\u043d\u0442",
 "run":    "\u0421\u0435\u0440\u0432\u0435\u0440 \u0440\u0430\u0431\u043e\u0442\u0430\u0435\u0442",
 "open":   "\u041e\u0442\u043a\u0440\u044b\u0442\u044c \u0438\u0433\u0440\u0443",
 "exit":   "\u0412\u044b\u0445\u043e\u0434",
 "model":  "\u041c\u043e\u0434\u0435\u043b\u044c",
 "ok":     "\u0437\u0430\u0433\u0440\u0443\u0436\u0435\u043d\u0430",
 "no":     "\u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430",
 "load":   "\u0437\u0430\u0433\u0440\u0443\u0436\u0430\u0435\u0442\u0441\u044f\u2026",
 "hint":   "\u041d\u0435 \u0437\u0430\u043a\u0440\u044b\u0432\u0430\u0439\u0442\u0435 \u044d\u0442\u043e \u043e\u043a\u043d\u043e \u0432\u043e \u0432\u0440\u0435\u043c\u044f \u0438\u0433\u0440\u044b",
 "opened": "\u0418\u0433\u0440\u0430 \u043e\u0442\u043a\u0440\u044b\u0442\u0430 \u0432 \u0431\u0440\u0430\u0443\u0437\u0435\u0440\u0435",
 "offline":"\u0438\u0433\u0440\u0430 \u0440\u0430\u0431\u043e\u0442\u0430\u0435\u0442 \u043a\u043d\u043e\u043f\u043a\u0430\u043c\u0438",
}

GRAMMAR = [
 "\u0432\u043b\u0435\u0432\u043e","\u043d\u0430\u043b\u0435\u0432\u043e","\u0432\u043f\u0440\u0430\u0432\u043e","\u043d\u0430\u043f\u0440\u0430\u0432\u043e",
 "\u0432\u0432\u0435\u0440\u0445","\u0432\u043d\u0438\u0437","\u043d\u0430\u0437\u0430\u0434","\u0432\u0435\u0440\u043d\u0438\u0441\u044c","\u043e\u0431\u0440\u0430\u0442\u043d\u043e",
 "\u0434\u0430\u043b\u044c\u0448\u0435","\u0438\u0434\u0438","\u0432\u043f\u0435\u0440\u0435\u0434","\u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0430\u0439",
 "\u043e\u0434\u0438\u043d","\u0434\u0432\u0430","\u0442\u0440\u0438","\u0447\u0435\u0442\u044b\u0440\u0435","\u043f\u044f\u0442\u044c",
 "\u0448\u0435\u0441\u0442\u044c","\u0441\u0435\u043c\u044c","\u0432\u043e\u0441\u0435\u043c\u044c","\u0434\u0435\u0432\u044f\u0442\u044c","\u0434\u0435\u0441\u044f\u0442\u044c",
 "\u0440\u0430\u0437","\u0440\u0430\u0437\u0430","\u0434\u043e","\u043a\u043e\u043d\u0446\u0430",
 "\u043c\u043e\u043b\u043e\u0434\u0435\u0446","\u0443\u043c\u043d\u0438\u0446\u0430","[unk]"
]

_lf = None
def log(*a):
    global _lf
    msg = " ".join(str(x) for x in a)
    try:
        if sys.stdout is not None:
            sys.stdout.write("[launcher] " + msg + "\n")
            try: sys.stdout.flush()
            except Exception: pass
    except Exception:
        pass
    try:
        if _lf is None: _lf = open(LOGP, "a", encoding="utf-8")
        _lf.write(msg + "\n"); _lf.flush()
    except Exception:
        pass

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

ST = {"http":0, "ws":0, "vosk":None, "model":None, "engine":"loading",
      "url":"", "httpd":None, "loop":None}

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=WEB, **kw)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

def write_config():
    try:
        with open(os.path.join(WEB, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"httpPort":ST["http"], "wsPort":ST["ws"], "engine":ST["engine"]}, f)
    except Exception as e:
        log("[!] config", repr(e))

def start_http():
    for p in [8785] + [free_port() for _ in range(12)]:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            ST["http"] = p; ST["httpd"] = srv
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            log("HTTP http://127.0.0.1:%d/" % p)
            return p
        except OSError:
            continue
    raise RuntimeError("no free HTTP port")

def mkrec(v, model, mode):
    if mode == "free":
        r = v.KaldiRecognizer(model, 16000)
    else:
        try:
            r = v.KaldiRecognizer(model, 16000, json.dumps(GRAMMAR, ensure_ascii=False))
        except Exception:
            r = v.KaldiRecognizer(model, 16000)
    r.SetWords(True)
    return r

def load_model_async(cb):
    def work():
        try:
            import vosk
            ST["vosk"] = vosk
            path = find_model()
            if not path:
                ST["engine"] = "no_model"; log("[!!] model not found in", MODELS); cb(); return
            vosk.SetLogLevel(-1)
            log("loading model", os.path.basename(path))
            ST["model"] = vosk.Model(path)
            ST["engine"] = "ready"
            log("model ready")
        except Exception as e:
            ST["engine"] = "no_model"; log("[!!] vosk", repr(e))
        cb()
    threading.Thread(target=work, daemon=True).start()

def start_ws():
    import asyncio, websockets
    loop = asyncio.new_event_loop(); ST["loop"] = loop
    async def handler(ws, path=None):
        v = ST["vosk"]; model = ST["model"]
        if model is None:
            await ws.send(json.dumps({"status":"no_model"}))
            try:
                async for _ in ws: pass
            except Exception: pass
            return
        mode = "nav"
        rec = mkrec(v, model, mode)
        try:
            await ws.send(json.dumps({"status":"ready","sample_rate":16000}))
            async for msg in ws:
                if isinstance(msg, str):
                    try: cmd = json.loads(msg)
                    except Exception: continue
                    act = cmd.get("action")
                    if act == "mode":
                        mode = "free" if cmd.get("mode") == "free" else "nav"
                        rec = mkrec(v, model, mode)
                        await ws.send(json.dumps({"status":"mode","mode":mode}))
                    elif act == "reset":
                        rec = mkrec(v, model, mode)
                        await ws.send(json.dumps({"status":"reset"}))
                    elif act == "final":
                        await ws.send(json.dumps({"final": json.loads(rec.FinalResult())}))
                        rec = mkrec(v, model, mode)
                else:
                    if rec.AcceptWaveform(msg):
                        res = json.loads(rec.Result())
                        if res.get("text","").strip():
                            log("[say]", res["text"])
                            await ws.send(json.dumps({"final": res}))
                    else:
                        par = json.loads(rec.PartialResult()).get("partial","")
                        if par.strip():
                            await ws.send(json.dumps({"partial":{"partial":par}}))
        except Exception as e:
            log("[ws]", repr(e))
    async def main():
        for p in [8786] + [free_port() for _ in range(12)]:
            try:
                async with websockets.serve(handler, "127.0.0.1", p, max_size=20*1024*1024):
                    ST["ws"] = p; write_config(); log("WS ws://127.0.0.1:%d/" % p)
                    await asyncio.Future()
                return
            except OSError:
                continue
    def run():
        asyncio.set_event_loop(loop)
        try: loop.run_until_complete(main())
        except Exception as e: log("[ws fatal]", repr(e))
    threading.Thread(target=run, daemon=True).start()

def panel():
    import tkinter as tk
    BG="#0b262a"; FG="#fff6e6"; COOL="#9dc4b6"; GOLD="#ffd94a"; PINK="#ff4fa3"; OK="#4bf2a1"; WARN="#ffb020"
    r = tk.Tk(); r.title(T["title"]); r.configure(bg=BG); r.resizable(False, False)
    W, H = 440, 268
    sw, sh = r.winfo_screenwidth(), r.winfo_screenheight()
    r.geometry("%dx%d+%d+%d" % (W, H, (sw-W)//2, (sh-H)//3))
    try:
        ic = os.path.join(BASE, "icon.ico")
        if os.path.isfile(ic): r.iconbitmap(ic)
    except Exception: pass
    c = tk.Canvas(r, width=W, height=78, bg=BG, highlightthickness=0); c.pack(fill="x")
    for i in range(44):
        t = i/43.0
        c.create_rectangle(i*10, 0, i*10+10, 78,
            fill="#%02x%02x%02x" % (int(11+22*t), int(38+34*t), int(42+18*t)), width=0)
    c.create_rectangle(22, 20, 60, 60, outline=GOLD, width=3)
    c.create_line(31, 60, 31, 36, 47, 36, 47, 50, 54, 50, fill="#57bd77", width=3)
    c.create_oval(36, 50, 46, 60, fill=PINK, outline="")
    c.create_text(76, 30, anchor="w", text=T["title"], fill=GOLD, font=("Segoe UI", 14, "bold"))
    c.create_text(76, 54, anchor="w", text=T["run"], fill=COOL, font=("Segoe UI", 9))
    b = tk.Frame(r, bg=BG); b.pack(fill="both", expand=True, padx=18, pady=(10, 10))
    uv = tk.StringVar(value="..."); mv = tk.StringVar(value=T["model"]+": "+T["load"]); sv = tk.StringVar(value="")
    tk.Label(b, textvariable=uv, bg=BG, fg="#46d8ff", font=("Consolas", 10), anchor="w").pack(fill="x")
    ml = tk.Label(b, textvariable=mv, bg=BG, fg=COOL, font=("Segoe UI", 9), anchor="w"); ml.pack(fill="x", pady=(6, 0))
    tk.Label(b, textvariable=sv, bg=BG, fg=OK, font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(2, 6))
    def mk(txt, cmd, prim=False):
        x = tk.Button(b, text=txt, command=cmd, bd=0, relief="flat",
            bg=(PINK if prim else "#123a34"), fg=("#fff" if prim else FG),
            activebackground=(GOLD if prim else "#1a5245"),
            activeforeground=("#2a0d02" if prim else FG),
            font=("Segoe UI", 10, "bold"), cursor="hand2", pady=7)
        x.pack(fill="x", pady=3); return x
    def op():
        try: webbrowser.open(ST["url"]); sv.set(T["opened"])
        except Exception as e: log("[open]", repr(e))
    def quit_():
        try:
            if ST["httpd"]: ST["httpd"].shutdown()
            if ST["loop"]: ST["loop"].call_soon_threadsafe(ST["loop"].stop)
        except Exception: pass
        r.destroy()
    mk(T["open"], op, True)
    mk(T["exit"], quit_)
    tk.Label(r, text=T["hint"], bg=BG, fg=COOL, font=("Segoe UI", 8)).pack(pady=(0, 8))
    def refresh():
        uv.set(ST["url"])
        if ST["engine"] == "ready":
            mv.set(T["model"]+": "+T["ok"]); ml.configure(fg=OK)
        elif ST["engine"] == "no_model":
            mv.set(T["model"]+": "+T["no"]+"  \u00b7  "+T["offline"]); ml.configure(fg=WARN)
        else:
            mv.set(T["model"]+": "+T["load"]); ml.configure(fg=COOL)
        write_config(); r.after(800, refresh)
    r.protocol("WM_DELETE_WINDOW", quit_)
    refresh(); r.after(900, op); r.mainloop()

def fatal(msg):
    log("FATAL", msg)
    try:
        import tkinter as tk, tkinter.messagebox as mb
        r = tk.Tk(); r.withdraw()
        mb.showerror("MazeGirl", msg[-1500:]); r.destroy()
    except Exception:
        pass

def main():
    log("=" * 50)
    log("base =", BASE)
    log("web  =", WEB)
    log("models =", MODELS)
    start_http()
    start_ws()
    for _ in range(80):
        if ST["ws"]: break
        time.sleep(0.05)
    ST["url"] = "http://127.0.0.1:%d/" % ST["http"]
    write_config()
    load_model_async(write_config)
    log("ready", ST["url"])
    try:
        panel()
    except Exception as e:
        log("[panel]", repr(e))
        try: webbrowser.open(ST["url"])
        except Exception: pass
        try:
            while True: time.sleep(3600)
        except KeyboardInterrupt:
            log("bye")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        fatal(traceback.format_exc())