"""Serve the local archive with seekable films and PDFs: python3 tools/serve_preview.py."""
import argparse
import mimetypes
import re
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PRIVATE_ROUTES = (
    "tools/private-preview/pure-and-fragrant-2023.pdf",
    "tools/private-preview/film/Watch-Beopjeong-Chair.html",
    "tools/private-preview/film/Beopjeong-Chair-Reviewed.mp4",
)
PUBLIC_ROUTE = re.compile(
    r"[\w.-]+\.(?:html|js|css|svg)|(?:images|texts)/(?:[\w.-]+/)*[\w.-]+\."
    r"(?:jpe?g|webp|png|svg|pdf|gif)|media/bulil-am-story/(?:hwadu|roof)\.(?:mp4|en\.vtt)"
    r"|media/animations/(?:songgwang-sa|bulil-am)\.mp4"
    r"|media/funeral/(?:gilsangsa-departure|songgwangsa-cremation)\.(?:mp4|en\.vtt)"
    r"|tools/site-audit-\d{4}-\d{2}-\d{2}\.html"
    r"|data/beopjeong-english-references\.(?:ris|bib|json)",
    re.I,
)


def public_file(route):
    if PUBLIC_ROUTE.fullmatch(route) and not any(p.startswith(".") for p in route.split("/")):
        path = ROOT / route
        if path.is_file() and path == path.resolve():
            return path
    return None


def byte_range(request, size):
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", request)
    if not match or not any(match.groups()) or not size:
        raise ValueError
    start, end = match.groups()
    if not start:
        start = max(0, size - int(end))
        end = size - 1
    else:
        start = int(start)
        end = min(int(end), size - 1) if end else size - 1
    if start > end:
        raise ValueError
    return start, end


class Preview(BaseHTTPRequestHandler):
    def serve(self, include_body):
        if self.headers.get("Host", "").split(":")[0].lower() not in ("localhost", "127.0.0.1"):
            self.send_error(403)
            return
        route = unquote(urlsplit(self.path).path).lstrip("/") or "index.html"
        path = self.server.private_files.get(route) or public_file(route)
        if not path:
            self.send_error(404)
            return
        try:
            stream = path.open("rb")
        except OSError:
            self.send_error(404)
            return
        with stream:
            size = stream.seek(0, 2)
            requested = self.headers.get("Range")
            partial = requested and not self.headers.get("If-Range")
            try:
                start, end = byte_range(requested, size) if partial else (0, size - 1)
            except ValueError:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(206 if partial else 200)
            self.send_header("Content-Type", mimetypes.guess_type(route)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Accept-Ranges", "bytes")
            if partial:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            if include_body:
                stream.seek(start)
                try:
                    if end == size - 1:
                        shutil.copyfileobj(stream, self.wfile, length=256 * 1024)
                    else:
                        while stream.tell() <= end:
                            chunk = stream.read(min(256 * 1024, end - stream.tell() + 1))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # Browsers cancel in-flight reads when the viewer seeks.

    def do_GET(self):
        self.serve(True)

    def do_HEAD(self):
        self.serve(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8784)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Preview) as server:
        server.private_files = {name: (ROOT / name).resolve() for name in PRIVATE_ROUTES
                                if (ROOT / name).is_file()}
        server.serve_forever()
