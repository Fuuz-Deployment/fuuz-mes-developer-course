"""Mock ERP for Lab 9. Standard library only.

  python server.py [--port 8088]

GET  /workorders?status=RELEASED            -> released orders not yet completed
POST /workorders/<orderNumber>/completion   -> {"goodQuantity": n, "scrapQuantity": n, "completedAt": "..."}
GET  /workorders/<orderNumber>              -> one order, including any posted completion
POST /workorders                            -> add an order (same shape as orders.json entries)

Orders are kept in memory and seeded from orders.json. Create an HTTP connection named MockERP in Fuuz
whose base URL points at this server (training only: no authentication).
"""
import argparse, json, os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS = {o["orderNumber"]: o for o in json.load(open(os.path.join(HERE, "orders.json")))}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/workorders":
            status = parse_qs(u.query).get("status", [None])[0]
            rows = [o for o in ORDERS.values() if status is None or o["status"] == status]
            return self._send(200, rows)
        m = re.fullmatch(r"/workorders/([^/]+)", u.path)
        if m and m.group(1) in ORDERS:
            return self._send(200, ORDERS[m.group(1)])
        self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/workorders":
            o = self._body()
            o.setdefault("status", "RELEASED")
            ORDERS[o["orderNumber"]] = o
            return self._send(201, o)
        m = re.fullmatch(r"/workorders/([^/]+)/completion", u.path)
        if m and m.group(1) in ORDERS:
            o = ORDERS[m.group(1)]
            o["completion"] = self._body()
            o["status"] = "COMPLETE"
            print(f"completion received for {o['orderNumber']}: {o['completion']}")
            return self._send(200, o)
        self._send(404, {"error": "not found"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8088)
    port = ap.parse_args().port
    print(f"Mock ERP on http://localhost:{port}/workorders?status=RELEASED")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
