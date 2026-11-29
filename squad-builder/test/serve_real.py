"""Serve the Squad Builder page and the real library (read only) for checking the page in a browser (Nov 29).

    python squad-builder/test/serve_real.py [--lib "D:\\Kitbash Library"] [--port 8777]
    then open http://localhost:8777/Squad%20Builder.html?lib=/reallib/

/            the squad-builder folder (the built page)
/reallib/... the library, GET only (the page reads _builder/index.json, catalog.json, previews, _hidden.txt,
             _retype.txt). Nothing is written: in this mode the page keeps hides and retags for the visit only."""
import argparse, os, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import unquote, urlsplit

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
A = argparse.ArgumentParser(); A.add_argument("--lib", default="D:/Kitbash Library"); A.add_argument("--port", type=int, default=8777)
args = A.parse_args()
LIB = os.path.abspath(args.lib)


class H(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = unquote(urlsplit(path).path)
        if p.startswith("/reallib/"):
            full = os.path.abspath(os.path.join(LIB, p[len("/reallib/"):]))
            return full if full.startswith(LIB) else os.path.join(LIB, "__nope__")
        full = os.path.abspath(os.path.join(HERE, p.lstrip("/")))
        return full if full.startswith(HERE) else os.path.join(HERE, "__nope__")

    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()

    def log_message(self, *a): pass


print("serving %s and %s on http://localhost:%d/Squad%%20Builder.html?lib=/reallib/" % (HERE, LIB, args.port), flush=True)
ThreadingHTTPServer(("127.0.0.1", args.port), H).serve_forever()
