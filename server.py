#!/usr/bin/env python3
"""
server.py — Tiny HTTP management API simulating a Cisco FMC-style endpoint.
It demonstrates the class: if a management input is parsed/used unsafely,
it could result in command execution. In this lab, an HTTP POST to /api/config
with JSON containing {"run":"CMD:<shell>"} will execute that command (lab-only).

THIS FILE PURPOSEFULLY RUNS COMMANDS FROM INPUT FOR LOCAL EDUCATIONAL LABS ONLY.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import subprocess
import threading

HOST = '0.0.0.0'
PORT = 8444


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body.encode('utf-8'))

    def do_GET(self):
        if self.path == '/':
            self._send(200, '{"ok":"FMC-sim ready"}')
        else:
            self._send(404, '{"error":"not found"}')

    def do_POST(self):
        if self.path != '/api/config':
            self._send(404, '{"error":"not found"}')
            return
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode('utf-8', errors='ignore')
        try:
            j = json.loads(body)
        except Exception as e:
            self._send(400, '{"error":"bad json"}')
            return

        # LAB: intentionally unsafe behavior: if j["run"] starts with CMD:, execute it
        run = j.get('run', '')
        if isinstance(run, str) and run.upper().startswith('CMD:'):
            cmd = run[4:].strip()
            try:
                proc = subprocess.Popen(
                    cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                out, _ = proc.communicate(timeout=5)
                out_text = out.decode(
                    'utf-8', errors='ignore') if out else "(no output)\n"
                self._send(200, json.dumps(
                    {"status": "ok", "output": out_text}))
            except Exception as e:
                self._send(500, json.dumps(
                    {"error": "exec failed", "detail": str(e)}))
            return
        self._send(200, '{"status":"config applied"}')


def run_server():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"FMC-sim listening on {PORT}", flush=True)
    server.serve_forever()


if __name__ == '__main__':
    run_server()
