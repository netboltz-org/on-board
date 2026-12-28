#!/usr/bin/env python3
"""Task 003 local embed experiment server (Python standard library only).

Origin isolation layout (fixed ports):
  - http://127.0.0.1:8765 : host page (/ and /index.html), /host.js, and /api/load + /api/save
  - http://127.0.0.1:8766 : static vendor/drawio/ files only (no API routes)

The browser never supplies a file path: both API endpoints operate solely on
experiments/embed/tmp/sample.drawio. samples/sample.drawio is read-only and is
copied to tmp/sample.drawio only if tmp/sample.drawio does not exist at startup.
"""

from __future__ import annotations

import hmac
import json
import os
import secrets
import sys
import tempfile
import threading
import urllib.parse
import xml.etree.ElementTree as ET
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_SOURCE = BASE_DIR / "samples" / "sample.drawio"
TMP_DIR = BASE_DIR / "tmp"
WORK_SAMPLE = TMP_DIR / "sample.drawio"
VENDOR_DIR = BASE_DIR / "vendor" / "drawio"
HOST_PAGE = BASE_DIR / "index.html"
HOST_JS = BASE_DIR / "host.js"

BIND_IP = "127.0.0.1"
HOST_PORT = 8765
VENDOR_PORT = 8766
HOST_ORIGIN = f"http://{BIND_IP}:{HOST_PORT}"
VENDOR_ORIGIN = f"http://{BIND_IP}:{VENDOR_PORT}"
EXPECTED_HOST_HEADER = f"{BIND_IP}:{HOST_PORT}"
EXPECTED_VENDOR_HOST_HEADER = f"{BIND_IP}:{VENDOR_PORT}"

TOKEN_HEADER = "X-Task0-Token"
MAX_BODY_BYTES = 10 * 1024 * 1024
FORBIDDEN_SEGMENT_NAMES = {"WEB-INF", "META-INF"}
VENDOR_PREFIX = "/vendor/drawio"

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".map": "application/json; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
    ".drawio": "application/xml; charset=utf-8",
    ".mxgraph": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".gif": "image/gif",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".ttf": "font/ttf",
    ".otf": "font/otf",
    ".eot": "application/vnd.ms-fontobject",
    ".wasm": "application/wasm",
}


class HttpError(Exception):
    def __init__(self, status: int, message: str, allow: str | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.allow = allow


def raw_path_part(target: str) -> str:
    """Extract the raw path without interpreting '//...' as a URL authority."""
    return target.split("?", 1)[0].split("#", 1)[0]


def decode_and_check_segments(raw_path: str) -> str:
    """Percent-decode once, then validate every segment (order prevents %2f bypass)."""
    try:
        path = urllib.parse.unquote(raw_path, errors="strict")
    except (UnicodeDecodeError, ValueError) as exc:
        raise HttpError(403, "invalid percent-encoding in path") from exc

    if "\x00" in path or "\\" in path:
        raise HttpError(403, "backslash or NUL in path is refused")

    for segment in path.split("/"):
        if segment == "":
            continue
        if segment in (".", ".."):
            raise HttpError(403, "dot path segments are refused")
        if segment.upper() in FORBIDDEN_SEGMENT_NAMES:
            raise HttpError(403, "WEB-INF and META-INF are refused")
        if segment.startswith("."):
            raise HttpError(403, "hidden dot-paths are refused")

    return path


def resolve_inside_root(root_dir: Path, relative_path: str) -> Path:
    root_resolved = root_dir.resolve()
    candidate = (root_resolved / relative_path).resolve()
    if candidate == root_resolved:
        raise HttpError(403, "directory access is refused")
    if not candidate.is_relative_to(root_resolved):
        raise HttpError(403, "resolved path escapes allowed root")
    if not candidate.exists():
        raise HttpError(404, "file not found")
    if candidate.is_dir():
        raise HttpError(403, "directory listing is refused")
    if not candidate.is_file():
        raise HttpError(403, "not a regular file")
    return candidate


def ensure_work_sample() -> bool:
    """Copy samples/sample.drawio to tmp/sample.drawio only if missing. Returns True if copied."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    data = SAMPLE_SOURCE.read_bytes()
    try:
        with open(WORK_SAMPLE, "xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        return True
    except FileExistsError:
        return False


def write_work_sample_atomic(xml_bytes: bytes) -> None:
    """Write to a fresh temp file in tmp/, fsync, then os.replace onto tmp/sample.drawio."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(TMP_DIR), prefix=".save-", suffix=".tmp")
    keep_tmp = False
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(xml_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, WORK_SAMPLE)
        keep_tmp = True  # signals temp name has been consumed by rename
    finally:
        if not keep_tmp:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass


def validate_save_payload(payload: object) -> bytes:
    if not isinstance(payload, dict) or set(payload.keys()) != {"xml"}:
        raise HttpError(400, 'body must be a JSON object with only the key "xml"')
    xml_text = payload["xml"]
    if not isinstance(xml_text, str) or not xml_text.strip():
        raise HttpError(400, "xml must be a non-empty string")
    if len(xml_text.encode("utf-8")) > MAX_BODY_BYTES:
        raise HttpError(413, "xml exceeds size limit")

    upper_xml = xml_text.upper()
    if "<!DOCTYPE" in upper_xml or "<!ENTITY" in upper_xml:
        raise HttpError(400, "DOCTYPE and ENTITY declarations are refused")

    xml_bytes = xml_text.encode("utf-8")
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise HttpError(400, f"malformed XML: {exc}") from exc

    if root.tag != "mxfile":
        raise HttpError(400, f"expected <mxfile> root, got <{root.tag}>")
    diagrams = root.findall("diagram")
    if not diagrams:
        raise HttpError(400, "<mxfile> must contain at least one <diagram>")
    ids = [diagram.get("id") for diagram in diagrams]
    if any(not diagram_id for diagram_id in ids) or len(set(ids)) != len(ids):
        raise HttpError(400, "every <diagram> must have a unique non-empty id")

    return xml_bytes


class ExperimentHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], handler_class: type, token: str) -> None:
        self.token = token
        super().__init__(address, handler_class)

    def handle_error(self, request, client_address) -> None:
        exc = sys.exc_info()[1]
        if isinstance(exc, (BrokenPipeError, ConnectionResetError, TimeoutError)):
            return
        sys.stderr.write(
            f"[server] error handling connection from {client_address[0]}:{client_address[1]}: "
            f"{type(exc).__name__}: {exc}\n"
        )


class BaseExperimentHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "OnboardTask003"
    sys_version = ""

    def log_message(self, format: str, *args: object) -> None:
        # Never forward raw BaseHTTPRequestHandler error logs: they can embed self.requestline
        # including the ?token=... query. Only our explicit log_request emits access lines.
        sys.stderr.write(
            f"{self.log_date_time_string()} [server] protocol-level message suppressed to protect token query\n"
        )

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        safe_path = raw_path_part(self.path) if isinstance(self.path, str) else "?"
        sys.stderr.write(
            f'{self.log_date_time_string()} "{self.command} {safe_path} {self.request_version}" {code} {size}\n'
        )

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        # Route stdlib parser errors through our safe, non-reflective JSON response.
        try:
            phrase = HTTPStatus(code).phrase
        except ValueError:
            phrase = "Error"
        self.close_connection = True
        self.send_json_bytes(code, {"error": phrase})

    def send_payload(
        self,
        status: int,
        body: bytes,
        content_type: str,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        if status >= 400:
            self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        if self.close_connection:
            self.send_header("Connection", "close")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        if body and getattr(self, "command", None) != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def send_json_bytes(self, status: int, obj: object, allow: str | None = None) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        extra = {"Allow": allow} if allow else None
        self.send_payload(status, body, "application/json; charset=utf-8", extra)

    def dispatch_safely(self, fn) -> None:
        try:
            fn()
        except HttpError as exc:
            self.send_json_bytes(exc.status, {"error": exc.message}, exc.allow)
        except Exception as exc:  # unexpected errors never leak internals or token
            sys.stderr.write(
                f"{self.log_date_time_string()} [server] internal error: {type(exc).__name__}: {exc}\n"
            )
            self.send_json_bytes(500, {"error": "internal server error"})

    def require_host_header(self, expected_host: str) -> None:
        hosts = self.headers.get_all("Host", [])
        if hosts != [expected_host]:
            raise HttpError(403, "Host header refused")

    def require_api_auth(self) -> None:
        origins = self.headers.get_all("Origin", [])
        if origins != [HOST_ORIGIN]:
            # Explicitly refuses the vendor origin (http://127.0.0.1:8766) and every other origin.
            raise HttpError(403, "Origin header refused")

        tokens = self.headers.get_all(TOKEN_HEADER, [])
        expected_token = getattr(self.server, "token", "")
        if len(tokens) != 1 or not hmac.compare_digest(
            tokens[0].encode("utf-8"), expected_token.encode("utf-8")
        ):
            raise HttpError(403, "token refused")

    def read_json_body(self) -> object:
        content_type = self.headers.get("Content-Type", "")
        if content_type.split(";", 1)[0].strip().lower() != "application/json":
            raise HttpError(415, "Content-Type must be application/json")
        if self.headers.get("Transfer-Encoding") is not None:
            raise HttpError(400, "Transfer-Encoding is refused")
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise HttpError(411, "Content-Length is required")
        try:
            length = int(raw_length)
        except ValueError as exc:
            raise HttpError(400, "invalid Content-Length") from exc
        if length < 0 or length > MAX_BODY_BYTES:
            raise HttpError(413, "request body exceeds size limit")

        body = self.rfile.read(length) if length > 0 else b""
        if len(body) != length:
            raise HttpError(400, "incomplete request body")

        try:
            return json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HttpError(400, "body is not valid UTF-8 JSON") from exc

    def serve_file_bytes(self, path: Path) -> None:
        content_type = MIME_TYPES.get(path.suffix.lower(), "application/octet-stream")
        self.send_payload(200, path.read_bytes(), content_type)


class HostPageHandler(BaseExperimentHandler):
    def do_GET(self) -> None:
        self.dispatch_safely(self.handle_get)

    def do_HEAD(self) -> None:
        self.dispatch_safely(self.handle_get)

    def do_POST(self) -> None:
        self.dispatch_safely(self.handle_post)

    def do_OPTIONS(self) -> None:
        self.dispatch_safely(lambda: self.handle_non_post_method("OPTIONS"))

    def do_PUT(self) -> None:
        self.dispatch_safely(lambda: self.handle_non_post_method("PUT"))

    def do_DELETE(self) -> None:
        self.dispatch_safely(lambda: self.handle_non_post_method("DELETE"))

    def do_PATCH(self) -> None:
        self.dispatch_safely(lambda: self.handle_non_post_method("PATCH"))

    def handle_get(self) -> None:
        self.require_host_header(EXPECTED_HOST_HEADER)
        path = decode_and_check_segments(raw_path_part(self.path))

        if path in ("/api/load", "/api/save"):
            raise HttpError(405, "API endpoints require POST", allow="POST")
        if path in ("/", "/index.html"):
            self.serve_file_bytes(HOST_PAGE)
            return
        if path == "/host.js":
            self.serve_file_bytes(HOST_JS)
            return
        if path == "/favicon.ico":
            self.send_payload(204, b"", "image/x-icon")
            return
        # Nothing from vendor/, samples/, tmp/, or source files is served from port 8765.
        raise HttpError(404, "not found on host origin")

    def handle_post(self) -> None:
        self.require_host_header(EXPECTED_HOST_HEADER)
        path = decode_and_check_segments(raw_path_part(self.path))

        if path not in ("/api/load", "/api/save"):
            raise HttpError(404, "not found on host origin")

        self.require_api_auth()
        payload = self.read_json_body()

        if path == "/api/load":
            if not isinstance(payload, dict) or len(payload) != 0:
                raise HttpError(400, "load body must be an empty JSON object {}; file paths are refused")
            if not WORK_SAMPLE.is_file():
                raise HttpError(500, "working sample missing; restart server.py to recopy it")
            xml_text = WORK_SAMPLE.read_text(encoding="utf-8")
            self.send_json_bytes(200, {"xml": xml_text})
            return

        xml_bytes = validate_save_payload(payload)
        write_work_sample_atomic(xml_bytes)
        # Only reached after write, flush, fsync and os.replace all succeeded.
        self.send_json_bytes(200, {"ok": True, "bytes": len(xml_bytes)})

    def handle_non_post_method(self, method: str) -> None:
        self.require_host_header(EXPECTED_HOST_HEADER)
        path = decode_and_check_segments(raw_path_part(self.path))
        if path in ("/api/load", "/api/save"):
            raise HttpError(405, f"{method} not allowed on API; use POST", allow="POST")
        raise HttpError(405, f"{method} not allowed", allow="GET, HEAD")


class VendorStaticHandler(BaseExperimentHandler):
    def do_GET(self) -> None:
        self.dispatch_safely(self.handle_get)

    def do_HEAD(self) -> None:
        self.dispatch_safely(self.handle_get)

    def do_POST(self) -> None:
        self.dispatch_safely(lambda: self.handle_other("POST"))

    def do_OPTIONS(self) -> None:
        self.dispatch_safely(lambda: self.handle_other("OPTIONS"))

    def do_PUT(self) -> None:
        self.dispatch_safely(lambda: self.handle_other("PUT"))

    def do_DELETE(self) -> None:
        self.dispatch_safely(lambda: self.handle_other("DELETE"))

    def do_PATCH(self) -> None:
        self.dispatch_safely(lambda: self.handle_other("PATCH"))

    def check_vendor_path(self) -> str:
        self.require_host_header(EXPECTED_VENDOR_HOST_HEADER)
        raw_path = raw_path_part(self.path)
        path = decode_and_check_segments(raw_path)
        stripped = path.lstrip("/")
        if stripped == "api" or stripped.startswith("api/"):
            raise HttpError(403, "no API routes on vendor origin")
        return path

    def handle_get(self) -> None:
        path = self.check_vendor_path()

        # Only /vendor/drawio/<file> paths exist on port 8766; "/" and any other
        # prefix (including "/js/...") are refused outright.
        if not path.startswith(VENDOR_PREFIX + "/"):
            raise HttpError(404, "only /vendor/drawio/<file> paths are served on vendor origin")

        relative = path[len(VENDOR_PREFIX) + 1 :]
        file_path = resolve_inside_root(VENDOR_DIR, relative)
        self.serve_file_bytes(file_path)

    def handle_other(self, method: str) -> None:
        self.check_vendor_path()
        raise HttpError(405, f"{method} not allowed on static vendor origin", allow="GET, HEAD")


def main() -> int:
    if not (VENDOR_DIR / "index.html").is_file():
        sys.stderr.write(
            "error: experiments/embed/vendor/drawio/index.html is missing. "
            "Run experiments/embed/fetch.sh first.\n"
        )
        return 1
    if not SAMPLE_SOURCE.is_file():
        sys.stderr.write(f"error: missing {SAMPLE_SOURCE}\n")
        return 1

    copied = ensure_work_sample()

    token = secrets.token_urlsafe(32)
    try:
        vendor_server = ExperimentHTTPServer(
            (BIND_IP, VENDOR_PORT), VendorStaticHandler, token
        )
    except OSError as exc:
        sys.stderr.write(f"error: cannot bind {VENDOR_HOST_HEADER}: {exc}\n")
        return 1

    try:
        host_server = ExperimentHTTPServer((BIND_IP, HOST_PORT), HostPageHandler, token)
    except OSError as exc:
        vendor_server.server_close()
        sys.stderr.write(f"error: cannot bind {EXPECTED_HOST_HEADER}: {exc}\n")
        return 1

    vendor_thread = threading.Thread(
        target=vendor_server.serve_forever,
        kwargs={"poll_interval": 0.2},
        name="vendor-8766",
        daemon=True,
    )
    vendor_thread.start()

    print(f"Copied sample to tmp/: {'yes' if copied else 'no (existing tmp/sample.drawio kept)'}", flush=True)
    print(f"Host origin:   {HOST_ORIGIN} (page + /api)", flush=True)
    print(f"Vendor origin: {VENDOR_ORIGIN} (static vendor/drawio only, no API)", flush=True)
    print(f"Open this URL in your browser:\n{HOST_ORIGIN}/?token={token}\n", flush=True)
    sys.stdout.flush()

    try:
        host_server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nStopping servers...", flush=True)
    finally:
        host_server.server_close()
        vendor_server.shutdown()
        vendor_server.server_close()
        vendor_thread.join(timeout=3)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
