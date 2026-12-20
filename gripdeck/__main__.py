"""Local server. Run python -m gripdeck --help."""

import argparse
import json
import mimetypes
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from uuid import uuid4

from .run import PILOT, Session, paired, read_trace, replay
from .world import CATALOG, MODES

WEB = Path(__file__).parent / "web"


class Panel(BaseHTTPRequestHandler):
    def send(self, data, code=200, mime="application/json"):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/state":
            return self.send(self.server.session.state())
        if path in ("/", "/ui.js", "/style.css"):
            file = WEB / ("index.html" if path == "/" else path[1:])
            return self.send(file.read_bytes(), mime=mimetypes.guess_type(file.name)[0])
        self.send_error(404)

    def do_POST(self):
        if (
            self.path != "/control"
            or self.headers.get("Origin") != self.server.origin
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 2048:
                raise ValueError("Invalid payload")
            value = self.server.session.act(json.loads(self.rfile.read(n)))
        except (KeyError, ValueError, TypeError) as err:
            return self.send({"error": str(err)}, 400)
        self.send(value)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=18771)
    p.add_argument("--task", choices=CATALOG, default="button-press-topdown-v3")
    p.add_argument("--seed", type=int, default=71)
    p.add_argument("--mode", choices=MODES, default="point")
    p.add_argument("--budget", type=int, default=18)
    p.add_argument("--actor", default="human")
    p.add_argument("--out", type=Path, default=Path("runs"))
    p.add_argument("--open", action="store_true")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--pilot", action="store_true")
    group.add_argument(
        "--extension", action="store_true", help="Run the other eight tasks as pairs"
    )
    group.add_argument("--pair", nargs="+", choices=CATALOG)
    group.add_argument("--verify", nargs="+", type=Path)
    group.add_argument("--fork", type=Path)
    p.add_argument("--at", type=int, default=0)
    args = p.parse_args()
    if args.verify:
        for path in args.verify:
            w, h, n = replay(path)
            print("MATCH", path.name, n, w.steps, w.peak, w.stable)
            w.close()
        return
    if not (0 <= args.seed <= 2**31 - 100 and 1 <= args.budget <= 500):
        p.error("Invalid seed or budget")
    branch = None
    experiment = bool(args.pilot or args.pair or args.extension)
    if args.pilot:
        plan = paired(seed=args.seed)
    elif args.extension:
        plan = paired([k for k in CATALOG if k not in PILOT], args.seed)
    elif args.pair:
        plan = paired(args.pair, args.seed)
    else:
        if args.fork:
            meta = read_trace(args.fork)[0]
            if meta.get("parent"):
                p.error("Select an unbranched parent.")
            args.task, args.seed = meta["task"], meta["seed"]
            branch = (args.fork, args.at)
        plan = [dict(task=args.task, mode=args.mode, seed=args.seed)]
    root = args.out / (datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:6])
    with HTTPServer(("127.0.0.1", args.port), Panel) as http:
        http.origin = "http://127.0.0.1:" + str(http.server_port)
        http.session = Session(root, plan, args.actor, args.budget, experiment, branch)
        try:
            print(http.origin, root, flush=True)
            if args.open:
                webbrowser.open(http.origin)
            http.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            http.session.finish("shutdown")


if __name__ == "__main__":
    main()
