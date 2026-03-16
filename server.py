#!/usr/bin/env python3
import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

WAITLIST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'waitlist.json')
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public')

if not os.path.exists(WAITLIST_FILE):
    with open(WAITLIST_FILE, 'w') as f:
        json.dump([], f)


def read_waitlist():
    with open(WAITLIST_FILE, 'r') as f:
        return json.load(f)


def write_waitlist(data):
    with open(WAITLIST_FILE, 'w') as f:
        json.dump(data, f, indent=2)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_POST(self):
        if self.path == '/api/waitlist':
            content_length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(content_length))
            email = body.get('email', '').strip().lower()

            if not email or '@' not in email:
                self._json_response(400, {'error': 'Please enter a valid email address.'})
                return

            waitlist = read_waitlist()
            if any(e['email'] == email for e in waitlist):
                self._json_response(409, {'error': "You're already on the waitlist!"})
                return

            from datetime import datetime, timezone
            waitlist.append({'email': email, 'joinedAt': datetime.now(timezone.utc).isoformat()})
            write_waitlist(waitlist)
            print(f"New signup: {email} (total: {len(waitlist)})")
            self._json_response(200, {'message': 'Success', 'position': len(waitlist)})
        else:
            self._json_response(404, {'error': 'Not found'})

    def do_GET(self):
        if self.path == '/api/waitlist/count':
            waitlist = read_waitlist()
            self._json_response(200, {'count': len(waitlist)})
        else:
            super().do_GET()

    def _json_response(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        print(f"[server] {args[0]}")


if __name__ == '__main__':
    port = 3000
    server = HTTPServer(('0.0.0.0', port), Handler)
    print(f"DevFlow AI running at http://localhost:{port}")
    server.serve_forever()
