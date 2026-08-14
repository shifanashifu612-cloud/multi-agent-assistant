# app.py
"""Minimal HTTP server for the Basic Calculator App.

This script launches a simple static file server using Python's built‑in
`http.server` module. It serves the files in the directory where the script
resides (i.e., the project root) on ``localhost``. The server is intended for
quick local testing and development – it is not suitable for production use.

Features
--------
- Serves all files (HTML, CSS, JS, etc.) from the script's directory.
- Allows the listening port to be configured via a command‑line argument or
  the ``PORT`` environment variable.
- Provides a clean shutdown on ``Ctrl+C``.
- Logs each request with the client address and request path.

Usage
-----
```bash
# Default port (8000)
python app.py

# Custom port via argument
python app.py --port 8080

# Custom port via environment variable
PORT=5000 python app.py
```
"""

from __future__ import annotations

import argparse
import os
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from socketserver import ThreadingMixIn
from typing import Any

# ---------------------------------------------------------------------------
# Helper classes
# ---------------------------------------------------------------------------

class LoggingHTTPRequestHandler(SimpleHTTPRequestHandler):
    """Subclass of ``SimpleHTTPRequestHandler`` that adds request logging.

    The default handler prints a log line for each request, but the format is
    not ideal for debugging. This subclass overrides ``log_message`` to emit a
    concise, timestamped log entry to ``stderr``.
    """

    def log_message(self, format: str, *args: Any) -> None:  # pragma: no cover - trivial
        sys.stderr.write(f"[{self.log_date_time_string()}] {self.client_address[0]} "
                         f"{format % args}\n")

# ---------------------------------------------------------------------------
# Server entry point
# ---------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command‑line arguments.

    Parameters
    ----------
    argv:
        Optional list of arguments. If ``None`` (the default), ``sys.argv``
        is used.

    Returns
    -------
    argparse.Namespace
        Parsed arguments with a ``port`` attribute.
    """
    parser = argparse.ArgumentParser(
        description="Serve the Basic Calculator static files locally.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-p",
        "--port",
        type=int,
        default=int(os.getenv("PORT", "8000")),
        help="Port number to listen on.",
    )
    return parser.parse_args(argv)


def run_server(port: int) -> None:
    """Start the HTTP server on the given port.

    The server runs in the foreground and can be stopped with ``Ctrl+C``.
    """
    # Ensure we serve from the directory containing this script.
    script_dir = os.path.abspath(os.path.dirname(__file__))
    os.chdir(script_dir)

    handler_class = LoggingHTTPRequestHandler
    server_address = ("", port)

    # ``ThreadingHTTPServer`` provides a simple multithreaded server.
    httpd = ThreadingHTTPServer(server_address, handler_class)
    sa = httpd.socket.getsockname()
    print(f"Serving HTTP on {sa[0] or 'localhost'} port {sa[1]} (http://localhost:{sa[1]}/) ...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nKeyboard interrupt received, shutting down server.")
    finally:
        httpd.server_close()
        print("Server stopped.")


def main() -> None:
    args = parse_args()
    if not (0 < args.port < 65536):
        sys.exit(f"Error: Invalid port number {args.port}. Must be between 1 and 65535.")
    run_server(args.port)


if __name__ == "__main__":
    main()
}