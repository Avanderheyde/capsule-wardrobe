#!/usr/bin/env python3
"""Serve a wardrobe folder on localhost and save the person's answers into wardrobe.json.

Usage: python3 serve.py <wardrobe folder> [--port 8765]

Standard library only. Listens on 127.0.0.1, so nothing is reachable from other machines.
The page may only write the keys in EDITABLE; everything else in wardrobe.json is the agent's.
"""
import argparse, json, os, sys, tempfile, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial

EDITABLE = {"style.description", "style.references", "style.votes", "style.vote_notes", "measurements"}
LOCK = threading.Lock()
APP_PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "app", "index.html")


def write_json(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            super().log_message(fmt, *args)

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        route = self.path.split("?")[0]
        if route == "/api/ping":
            return self.reply(200, {"ok": True})
        if route in ("/", "/index.html") and not os.path.isfile(os.path.join(self.directory, "index.html")):
            # No copy in the wardrobe folder: serve the skill's current page, so updates apply automatically.
            body = open(APP_PAGE, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/save":
            return self.reply(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 2_000_000:
                return self.reply(413, {"error": "too large"})
            msg = json.loads(self.rfile.read(n))
            path, value = msg["path"], msg["value"]
        except Exception:
            return self.reply(400, {"error": "bad request"})
        if path not in EDITABLE:
            return self.reply(403, {"error": f"{path} is not editable from the page"})
        target = os.path.join(self.directory, "wardrobe.json")
        with LOCK:
            with open(target, encoding="utf-8") as f:
                data = json.load(f)
            keys = path.split(".")
            node = data
            for k in keys[:-1]:
                node = node.setdefault(k, {})
            node[keys[-1]] = value
            write_json(target, data)
        return self.reply(200, {"ok": True})


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    folder = os.path.abspath(os.path.expanduser(a.folder))
    if not os.path.isfile(os.path.join(folder, "wardrobe.json")):
        sys.exit(f"No wardrobe.json in {folder}")
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), partial(Handler, directory=folder))
    print(f"Wardrobe page: http://127.0.0.1:{a.port}/  (Ctrl+C to stop)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
