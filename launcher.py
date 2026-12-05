import os, sys, json, socket, threading, time, webbrowser
BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
if not os.path.isdir(WEB): WEB = BASE
MODELS = os.path.join(BASE, "models")
HTTP_PORT = 8785
WS_PORT = 8786
GRAMMAR = [
 "\u0432\u043b\u0435\u0432\u043e","\u043d\u0430\u043b\u0435\u0432\u043e","\u0432\u043f\u0440\u0430\u0432\u043e","\u043d\u0430\u043f\u0440\u0430\u0432\u043e",
 "\u0432\u0432\u0435\u0440\u0445","\u0432\u043d\u0438\u0437","\u043d\u0430\u0437\u0430\u0434","\u0432\u0435\u0440\u043d\u0438\u0441\u044c","\u043e\u0431\u0440\u0430\u0442\u043d\u043e",
 "\u0434\u0430\u043b\u044c\u0448\u0435","\u0438\u0434\u0438","\u0432\u043f\u0435\u0440\u0435\u0434","\u043f\u0440\u043e\u0434\u043e\u043b\u0436\u0430\u0439",
 "\u043e\u0434\u0438\u043d","\u0434\u0432\u0430","\u0442\u0440\u0438","\u0447\u0435\u0442\u044b\u0440\u0435","\u043f\u044f\u0442\u044c",
 "\u0448\u0435\u0441\u0442\u044c","\u0441\u0435\u043c\u044c","\u0432\u043e\u0441\u0435\u043c\u044c","\u0434\u0435\u0432\u044f\u0442\u044c","\u0434\u0435\u0441\u044f\u0442\u044c",
 "\u0440\u0430\u0437","\u0440\u0430\u0437\u0430","\u0434\u043e","\u043a\u043e\u043d\u0446\u0430",
 "\u043c\u043e\u043b\u043e\u0434\u0435\u0446","\u0443\u043c\u043d\u0438\u0446\u0430","[unk]"
]
def log(*a): print("[launcher]", *a); sys.stdout.flush()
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
def start_http():
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw): super().__init__(*a, directory=WEB, **kw)
        def log_message(self, *a): pass
        def end_headers(self):
            self.send_header("Cache-Control","no-store")
            self.send_header("Access-Control-Allow-Origin","*")
            super().end_headers()
    srv = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log("HTTP  http://127.0.0.1:%d/" % HTTP_PORT)
def load_model():
    try:
        import vosk
    except ImportError:
        log("[!!] vosk not installed"); return None, None
    path = find_model()
    if not path:
        log("[!!] model not found"); return vosk, None
    vosk.SetLogLevel(-1)
    log("loading model", os.path.basename(path))
    m = vosk.Model(path)
    log("model ready")
    return vosk, m
def mkrec(vosk, model, mode):
    if mode == "free":
        r = vosk.KaldiRecognizer(model, 16000)
    else:
        try:
            r = vosk.KaldiRecognizer(model, 16000, json.dumps(GRAMMAR, ensure_ascii=False))
        except Exception:
            r = vosk.KaldiRecognizer(model, 16000)
    r.SetWords(True)
    return r
def start_ws(vosk, model):
    import asyncio, websockets
    loop = asyncio.new_event_loop()
    async def handler(ws, path=None):
        if model is None:
            await ws.send(json.dumps({"status":"no_model"}))
            try:
                async for _ in ws: pass
            except Exception: pass
            return
        mode = "nav"
        rec = mkrec(vosk, model, mode)
        try:
            await ws.send(json.dumps({"status":"ready","sample_rate":16000}))
            async for msg in ws:
                if isinstance(msg, str):
                    try: cmd = json.loads(msg)
                    except Exception: continue
                    act = cmd.get("action")
                    if act == "mode":
                        mode = "free" if cmd.get("mode") == "free" else "nav"
                        rec = mkrec(vosk, model, mode)
                        await ws.send(json.dumps({"status":"mode","mode":mode}))
                    elif act == "reset":
                        rec = mkrec(vosk, model, mode)
                        await ws.send(json.dumps({"status":"reset"}))
                    elif act == "final":
                        await ws.send(json.dumps({"final": json.loads(rec.FinalResult())}))
                        rec = mkrec(vosk, model, mode)
                else:
                    if rec.AcceptWaveform(msg):
                        res = json.loads(rec.Result())
                        if res.get("text","").strip():
                            log("[WS]", res["text"])
                            await ws.send(json.dumps({"final": res}))
                    else:
                        par = json.loads(rec.PartialResult()).get("partial","")
                        if par.strip():
                            await ws.send(json.dumps({"partial":{"partial":par}}))
        except Exception as e:
            log("[WS]", repr(e))
    async def main():
        async with websockets.serve(handler, "127.0.0.1", WS_PORT, max_size=20*1024*1024):
            log("WS    ws://127.0.0.1:%d/" % WS_PORT)
            await asyncio.Future()
    def run():
        asyncio.set_event_loop(loop)
        try: loop.run_until_complete(main())
        except Exception as e: log("[WS fatal]", repr(e))
    threading.Thread(target=run, daemon=True).start()
def main():
    log("base=", BASE); log("web=", WEB)
    start_http()
    vosk, model = load_model()
    start_ws(vosk, model)
    url = "http://127.0.0.1:%d/" % HTTP_PORT
    try:
        with open(os.path.join(WEB, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"httpPort":HTTP_PORT,"wsPort":WS_PORT,
                       "engine":"ready" if model else "no_model"}, f)
    except Exception as e: log("[!] config", repr(e))
    log("ready:", url)
    time.sleep(0.6)
    try: webbrowser.open(url)
    except Exception: pass
    try:
        while True: time.sleep(3600)
    except KeyboardInterrupt:
        log("bye")
if __name__ == "__main__":
    try: main()
    except Exception as e:
        log("FATAL", repr(e))
        import traceback; traceback.print_exc()
        input("Press Enter to exit...")