from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import csv
import io
import json

from books import CHART, display, post, statements


def calculate(payload):
    rows = payload.get("rows")
    if rows is None:
        rows = list(csv.reader((ROOT / "journal.csv").read_text().splitlines()))[1:]
    if not isinstance(rows, list) or not all(isinstance(row, list) for row in rows):
        raise ValueError("Invalid journal")
    ledger = post(rows)
    balances, totals = statements(ledger)
    trial = [[name, display(max(value, 0)), display(max(-value, 0))]
             for name, value in balances.items()]
    total = display(sum(max(value, 0) for value in balances.values()))
    trial.append(["Total", total, total])
    return dict(rows=rows, chart=CHART, trial=trial,
                ledger={k: [[day, memo, display(n)] for day, memo, n in lines]
                        for k, lines in ledger.items()},
                totals={k: display(v) for k, v in totals.items()})

ROOT = Path(__file__).parent
ASSETS = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/app.js": ("app.js", "text/javascript")}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ASSETS:
            return self.send_error(404)
        name, mime = ASSETS[self.path]
        self.reply((ROOT / name).read_bytes(), mime)

    def do_POST(self):
        if self.path != "/report" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(400)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 1000000:
                raise ValueError("Request exceeds 1 MB")
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("Expected a JSON object")
            self.reply(json.dumps(calculate(payload)).encode())
        except (ValueError, csv.Error, TypeError, AttributeError, KeyError, RecursionError):
            self.reply(b'{"error":"Check the file format and values. Limit requests to 1 MB."}', status=400)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
