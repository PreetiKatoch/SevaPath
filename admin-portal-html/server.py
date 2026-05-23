#!/usr/bin/env python3
"""No-cache development server for admin-portal-html. 
Usage: cd admin-portal-html && python server.py
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler

class NoCacheHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        if ".well-known" in str(args[0]):
            return
        super().log_message(format, *args)

if __name__ == "__main__":
    server = HTTPServer(("", 3001), NoCacheHandler)
    print("Admin Portal running at http://localhost:3001 (no-cache)")
    print("Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
