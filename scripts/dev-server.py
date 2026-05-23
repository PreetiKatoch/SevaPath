#!/usr/bin/env python3
"""
Development HTTP server with no-cache headers.
Prevents browser caching of JS/CSS/HTML files during development.

Usage:
    python scripts/dev-server.py <directory> <port>
    
Examples:
    python scripts/dev-server.py admin-portal-html 3001
    python scripts/dev-server.py ngo-portal 8082
"""
import sys
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from functools import partial


class NoCacheHandler(SimpleHTTPRequestHandler):
    """HTTP handler that adds no-cache headers to all responses."""

    def end_headers(self):
        # Disable caching for all files in development
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        # Skip noisy .well-known requests from Chrome DevTools
        if ".well-known" in str(args[0]):
            return
        super().log_message(format, *args)


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/dev-server.py <directory> <port>")
        print("Example: python scripts/dev-server.py admin-portal-html 3001")
        sys.exit(1)

    directory = sys.argv[1]
    port = int(sys.argv[2])

    if not os.path.isdir(directory):
        print(f"Error: Directory '{directory}' not found")
        sys.exit(1)

    handler = partial(NoCacheHandler, directory=directory)
    server = HTTPServer(("", port), handler)

    print(f"Development server (no-cache) running at http://localhost:{port}")
    print(f"Serving files from: {os.path.abspath(directory)}")
    print("Press Ctrl+C to stop")
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.shutdown()


if __name__ == "__main__":
    main()
