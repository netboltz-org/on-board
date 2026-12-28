#!/usr/bin/env python3
"""Non-browser HTTP tests for experiments/embed/server.py (Task 003).

Standard library only. Run from the repository root:

    python3 experiments/embed/test_server.py

Behaviour and file-safety rules:
- All paths are resolved relative to this file (or server.py's own directory),
  not to the caller's working directory.
- All temporary/test output stays in experiments/embed/tmp/:
    * tmp/test_server.log holds the full PASS/FAIL list and summary.
    * server.py writes and renames its own .save-*.tmp files inside tmp/.
- Preserves whatever tmp/sample.drawio contained before the run (or its absence)
  and restores it in finally, so existing local work is never clobbered.
  samples/sample.drawio is never written and its SHA-256 is checked.
- Never reads or prints response bodies from WEB-INF/ or META-INF/ paths.
- Starts server.py child processes and always stops them in finally.
- Exit codes: 0 = all checks passed, 1 = a check or fatal error failed,
  2 = ports 8765/8766 are busy with a live listener (nothing was touched).
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import hashlib
import http.client
import json
import os
import re
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path

EMBED_DIR = Path(__file__).resolve().parent
REPO_ROOT = EMBED_DIR.parent.parent
SERVER_PY = EMBED_DIR / "server.py"
SAMPLE_SRC = EMBED_DIR / "samples" / "sample.drawio"
TMP_DIR = EMBED_DIR / "tmp"
WORK_FILE = TMP_DIR / "sample.drawio"
TEST_LOG = TMP_DIR / "test_server.log"
VENDOR_DIR = EMBED_DIR / "vendor" / "drawio"

HOST_ORIGIN = "http://127.0.0.1:8765"
VENDOR_ORIGIN = "http://127.0.0.1:8766"
TOKEN_HEADER = "X-Task0-Token"

results: list[str] = []
failures: list[str] = []
checks = 0


def check(cond: bool, label: str) -> None:
    global checks
    checks += 1
    if cond:
        results.append("PASS " + label)
    else:
        failures.append("FAIL " + label)
        results.append("FAIL " + label)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def assert_no_cors(headers: list[tuple[str, str]], label: str) -> None:
    cors = [f"{k}: {v}" for k, v in headers if k.lower().startswith("access-control-")]
    check(not cors, f"{label} -> no Access-Control-* headers (got {cors})")


class Resp:
    def __init__(self, status: int, headers: list[tuple[str, str]], body: bytes):
        self.status = status
        self.headers = headers
        self.body = body

    def header(self, name: str) -> str | None:
        for k, v in self.headers:
            if k.lower() == name.lower():
                return v
        return None

    def json(self):
        return json.loads(self.body.decode("utf-8"))


def raw_request(
    port: int,
    method: str,
    target: str,
    headers: list[tuple[str, str]] | dict[str, str] | None = None,
    body: bytes | str | None = None,
    omit_host: bool = False,
    host_value: str | None = None,
    omit_origin: bool = True,
    origin_value: str | None = None,
    omit_token: bool = True,
    token_value: str | None = None,
    content_type: str | None = None,
    raw_host_values: list[str] | None = None,
) -> Resp:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.putrequest(method, target, skip_host=True, skip_accept_encoding=True)
        if raw_host_values is not None:
            for hv in raw_host_values:
                conn.putheader("Host", hv)
        elif not omit_host:
            hv = host_value
            if hv is None:
                hv = f"127.0.0.1:{port}"
            conn.putheader("Host", hv)

        if headers:
            items = headers.items() if isinstance(headers, dict) else headers
            for k, v in items:
                conn.putheader(k, v)

        if not omit_origin:
            conn.putheader("Origin", origin_value if origin_value is not None else HOST_ORIGIN)
        if not omit_token and token_value is not None:
            conn.putheader(TOKEN_HEADER, token_value)
        if content_type is not None:
            conn.putheader("Content-Type", content_type)

        body_bytes = b""
        if body is not None:
            body_bytes = body.encode("utf-8") if isinstance(body, str) else body
            conn.putheader("Content-Length", str(len(body_bytes)))
        elif method == "POST":
            conn.putheader("Content-Length", "0")

        conn.endheaders()
        if body_bytes:
            try:
                conn.send(body_bytes)
            except (BrokenPipeError, ConnectionResetError):
                pass
        resp = conn.getresponse()
        data = resp.read()
        return Resp(resp.status, resp.getheaders(), data)
    finally:
        conn.close()


def raw_socket_status(port: int, raw_bytes: bytes) -> int:
    s = socket.create_connection(("127.0.0.1", port), timeout=5)
    try:
        s.sendall(raw_bytes)
        chunks = []
        while True:
            b = s.recv(4096)
            if not b:
                break
            chunks.append(b)
            if b"\r\n\r\n" in b"".join(chunks) and len(b"".join(chunks)) > 200:
                break
        head = b"".join(chunks).split(b"\r\n", 1)[0].decode("latin-1", errors="replace")
        return int(head.split(" ")[1])
    finally:
        s.close()


class ServerProc:
    def __init__(self):
        self.proc: subprocess.Popen | None = None
        self.stdout_lines: list[str] = []
        self.stderr_lines: list[str] = []
        self.token: str | None = None
        self._url_event = threading.Event()
        self._run_index = 0

    def start(self) -> str:
        self._run_index += 1
        run_index = self._run_index
        self.token = None
        self._url_event.clear()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        self.proc = subprocess.Popen(
            [sys.executable, "-B", str(SERVER_PY)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=env,
        )

        proc = self.proc
        out_lines: list[str] = []
        err_lines: list[str] = []
        self.stdout_lines = out_lines
        self.stderr_lines = err_lines

        def read_stdout():
            assert proc.stdout
            for line in proc.stdout:
                out_lines.append(line)
                m = re.search(r"http://127\.0\.0\.1:8765/\?token=(\S+)", line)
                if m:
                    self.token = m.group(1).strip()
                    self._url_event.set()

        def read_stderr():
            assert proc.stderr
            for line in proc.stderr:
                err_lines.append(line)

        threading.Thread(target=read_stdout, daemon=True).start()
        threading.Thread(target=read_stderr, daemon=True).start()

        if not self._url_event.wait(timeout=15):
            raise RuntimeError(f"server run {run_index} did not print token URL within 15s")
        time.sleep(0.2)
        assert self.token
        return self.token

    def stop(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
        self.proc = None


def api_call(port: int, endpoint: str, obj: object, token: str, **kw) -> Resp:
    body = json.dumps(obj) if not isinstance(obj, (bytes, str)) else obj
    return raw_request(
        port,
        "POST",
        endpoint,
        body=body,
        content_type=kw.pop("content_type", "application/json"),
        omit_origin=kw.pop("omit_origin", False),
        origin_value=kw.pop("origin_value", HOST_ORIGIN),
        omit_token=kw.pop("omit_token", False),
        token_value=kw.pop("token_value", token),
        **kw,
    )


def ports_have_live_listener() -> list[int]:
    busy = []
    for port in (8765, 8766):
        try:
            probe = socket.create_connection(("127.0.0.1", port), timeout=0.5)
        except OSError:
            continue
        probe.close()
        busy.append(port)
    return busy


def write_log_file() -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    summary = f"\nSUMMARY: {checks - len(failures)}/{checks} checks passed, {len(failures)} failed.\n"
    text = "\n".join(results) + "\n" + summary
    TEST_LOG.write_text(text, encoding="utf-8")
    print(text, end="")


def restore_work_file_atomically(data: bytes) -> None:
    fd, tmp_name = tempfile.mkstemp(dir=str(TMP_DIR), prefix=".restore-", suffix=".tmp")
    replaced = False
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, WORK_FILE)
        replaced = True
    finally:
        if not replaced:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass


def main() -> int:
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    busy = ports_have_live_listener()
    if busy:
        msg = (
            f"Port(s) {busy} already have a live listener. Stop any running server.py first; "
            "tests aborted before touching any file."
        )
        print(msg, file=sys.stderr)
        return 2

    sample_bytes_initial = SAMPLE_SRC.read_bytes()
    sample_sha_initial = hashlib.sha256(sample_bytes_initial).hexdigest()
    sample_text = sample_bytes_initial.decode("utf-8")

    preexisting_work_bytes = WORK_FILE.read_bytes() if WORK_FILE.exists() else None
    preexisting_save_tmps = sorted(p.name for p in TMP_DIR.glob(".save-*"))

    fatal_error: str | None = None
    srv = ServerProc()

    try:
        check(b'value="Edit me"' in sample_bytes_initial, 'sample contains value="Edit me" label')

        # Remove tmp/sample.drawio (if present) so first-run copy is tested deterministically.
        # Exact previous contents (or absence) are restored in finally.
        if WORK_FILE.exists():
            WORK_FILE.unlink()
        check(not WORK_FILE.exists(), "tmp/sample.drawio absent before first server start of test run")

        # ---------- Phase 1: first start, first-copy, positive load/save ----------
        token1 = srv.start()
        check(len(token1) >= 32, f"per-run token generated (length {len(token1)})")
        check(WORK_FILE.is_file(), "tmp/sample.drawio created on first startup")
        check(WORK_FILE.read_bytes() == sample_bytes_initial, "tmp/sample.drawio equals samples/sample.drawio after first copy")

        # Host page and host.js on 8765
        r = raw_request(8765, "GET", "/")
        check(r.status == 200 and b"host.js" in r.body, f"8765 GET / -> 200 html (got {r.status})")
        assert_no_cors(r.headers, "8765 GET /")
        r = raw_request(8765, "GET", "/?token=" + token1)
        check(r.status == 200, f"8765 GET /?token=... -> 200 (got {r.status})")
        r = raw_request(8765, "GET", "/host.js")
        check(r.status == 200 and b"postMessage" in r.body, f"8765 GET /host.js -> 200 js (got {r.status})")
        r = raw_request(8765, "HEAD", "/host.js")
        check(r.status == 200 and r.body == b"", f"8765 HEAD /host.js -> 200 empty body (got {r.status})")

        for bad_host in ["evil.example", "localhost:8765", "127.0.0.1:8766", "127.0.0.1:8765.evil.example", "127.0.0.1"]:
            r = raw_request(8765, "GET", "/", host_value=bad_host)
            check(r.status == 403, f"8765 GET / Host={bad_host!r} -> 403 (got {r.status})")
            r = raw_request(8765, "GET", "/host.js", host_value=bad_host)
            check(r.status == 403, f"8765 GET /host.js Host={bad_host!r} -> 403 (got {r.status})")
            r = raw_request(8765, "POST", "/api/load", body="{}", content_type="application/json", omit_origin=False, origin_value=HOST_ORIGIN, omit_token=False, token_value=token1, host_value=bad_host)
            check(r.status == 403, f"8765 POST /api/load Host={bad_host!r} with valid token+Origin -> 403 (got {r.status})")
            assert_no_cors(r.headers, "API bad Host refusal")

        r = raw_request(8765, "GET", "/", omit_host=True)
        check(r.status == 403, f"8765 GET / missing Host -> 403 (got {r.status})")
        r = raw_request(8765, "POST", "/api/load", body="{}", content_type="application/json", omit_origin=False, omit_token=False, token_value=token1, omit_host=True)
        check(r.status == 403, f"8765 POST /api/load missing Host with valid token+Origin -> 403 (got {r.status})")

        # Non-API files never served from 8765
        for p in ["/vendor/drawio/index.html", "/vendor/drawio/js/bootstrap.js", "/samples/sample.drawio", "/tmp/sample.drawio", "/server.py", "/test_server.py", "/WEB-INF/web.xml", "/favicon.ico?x=1"]:
            expected = 204 if p.startswith("/favicon.ico") else (403 if "WEB-INF" in p else 404)
            r = raw_request(8765, "GET", p)
            check(r.status == expected, f"8765 GET {p} -> {expected} (got {r.status})")

        # Method refusals on API and no CORS
        for method in ["GET", "PUT", "DELETE", "OPTIONS"]:
            for ep in ["/api/load", "/api/save"]:
                r = raw_request(8765, method, ep, headers=[("Access-Control-Request-Method", "POST")], omit_origin=False, origin_value=HOST_ORIGIN, omit_token=False, token_value=token1)
                check(r.status == 405, f"8765 {method} {ep} -> 405 (got {r.status})")
                assert_no_cors(r.headers, f"{method} {ep}")
        # Preflight from vendor origin and evil origin
        for org in [VENDOR_ORIGIN, "https://evil.example", "null"]:
            r = raw_request(8765, "OPTIONS", "/api/save", headers=[("Access-Control-Request-Method", "POST"), ("Access-Control-Request-Headers", TOKEN_HEADER + ",Content-Type")], omit_origin=False, origin_value=org, omit_token=False, token_value=token1)
            check(r.status == 405, f"8765 OPTIONS preflight Origin={org} -> 405 (got {r.status})")
            assert_no_cors(r.headers, f"OPTIONS Origin={org}")

        # Valid load
        r = api_call(8765, "/api/load", {}, token1)
        check(r.status == 200 and r.json().get("xml") == sample_text, f"valid POST /api/load -> 200 and pristine XML (got {r.status})")
        assert_no_cors(r.headers, "valid /api/load")

        # Query-string token is NOT accepted
        r = raw_request(8765, "POST", f"/api/load?token={token1}", body="{}", content_type="application/json", omit_origin=False, omit_token=True)
        check(r.status == 403, f"/api/load with token in query string only -> 403 (got {r.status})")

        # Valid save with marker
        edited_xml = sample_text.replace('value="Edit me"', 'value="agent-http-edit-1"')
        check(edited_xml != sample_text, "edited XML differs from sample")
        r = api_call(8765, "/api/save", {"xml": edited_xml}, token1)
        check(r.status == 200 and r.json().get("ok") is True, f"valid POST /api/save -> 200 {{ok:true}} (got {r.status})")
        assert_no_cors(r.headers, "valid /api/save")
        check("agent-http-edit-1" in WORK_FILE.read_text(encoding="utf-8"), "saved marker present in tmp/sample.drawio on disk")
        check(sha256_file(SAMPLE_SRC) == sample_sha_initial, "samples/sample.drawio unchanged after save to tmp/")

        # Save with charset Content-Type param
        edited_xml_2 = sample_text.replace('value="Edit me"', 'value="agent-http-edit-2"')
        r = api_call(8765, "/api/save", {"xml": edited_xml_2}, token1, content_type="application/json; charset=utf-8")
        check(r.status == 200 and r.json().get("ok") is True, f"/api/save with Content-Type charset param -> 200 (got {r.status})")

        # Draw.io getXmlFileData-style <mxfile> with attributes and uncompressed mxGraphModel child
        drawio_style_xml = (
            '<mxfile host="app.diagrams.net" version="32.8.3" type="device" modified="2026-12-28T00:00:00.000Z">'
            '<diagram id="page-1" name="Page-1"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            '<mxCell id="v2" value="drawio-serialized-shape" vertex="1" parent="1">'
            '<mxGeometry x="40" y="40" width="120" height="40" as="geometry"/></mxCell></root></mxGraphModel>'
            "</diagram></mxfile>"
        )
        r = api_call(8765, "/api/save", {"xml": drawio_style_xml}, token1)
        r2 = api_call(8765, "/api/load", {}, token1)
        check(
            r.status == 200 and r2.status == 200 and r2.json()["xml"] == drawio_style_xml,
            "Draw.io getXmlFileData-shaped <mxfile> (attributes + mxGraphModel child) saves and reloads identically",
        )

        # ---------- Phase 2: auth / Origin / Host negatives on 8765 ----------
        valid_save_body = {"xml": edited_xml}
        for ep, body in [("/api/load", {}), ("/api/save", valid_save_body)]:
            r = api_call(8765, ep, body, token1, token_value="wrong-token")
            check(r.status == 403, f"{ep} wrong token -> 403 (got {r.status})")
            assert_no_cors(r.headers, f"{ep} wrong token")

            r = api_call(8765, ep, body, token1, omit_token=True)
            check(r.status == 403, f"{ep} missing token -> 403 (got {r.status})")

            r = api_call(8765, ep, body, token1, token_value="tökén-ü")
            check(r.status == 403, f"{ep} non-ASCII wrong token -> 403 (not 500) (got {r.status})")

            r = api_call(8765, ep, body, token1, omit_token=False, token_value=token1)
            check(r.status == 200, f"{ep} valid baseline -> 200 (got {r.status})")
            sha_before_negatives = sha256_file(WORK_FILE)

            # Origin negatives with valid token
            for org in [VENDOR_ORIGIN, "null", "http://127.0.0.1:8765/", "http://localhost:8765", "http://127.0.0.1:8766.evil.example", "https://evil.example", ""]:
                r = api_call(8765, ep, body, token1, origin_value=org)
                check(r.status == 403, f"{ep} Origin: {org!r} (vendor origin / null / etc.) with valid token -> 403 (got {r.status})")
                assert_no_cors(r.headers, f"{ep} Origin={org!r}")

            r = api_call(8765, ep, body, token1, omit_origin=True)
            check(r.status == 403, f"{ep} missing Origin header with valid token -> 403 (got {r.status})")

            # Duplicate Origin header
            r = raw_request(8765, "POST", ep, body=json.dumps(body), content_type="application/json", omit_origin=True, omit_token=False, token_value=token1, headers=[("Origin", HOST_ORIGIN), ("Origin", VENDOR_ORIGIN)])
            check(r.status == 403, f"{ep} duplicate Origin headers -> 403 (got {r.status})")

            # Duplicate Host header
            r = raw_request(8765, "POST", ep, body=json.dumps(body), content_type="application/json", omit_origin=False, origin_value=HOST_ORIGIN, omit_token=False, token_value=token1, raw_host_values=["127.0.0.1:8765", "127.0.0.1:8766"])
            check(r.status == 403, f"{ep} duplicate Host headers -> 403 (got {r.status})")

            # Content-Type refusals
            r = api_call(8765, ep, json.dumps(body), token1, content_type="text/plain")
            check(r.status == 415, f"{ep} Content-Type text/plain -> 415 (got {r.status})")
            r = api_call(8765, ep, json.dumps(body), token1, content_type="application/x-www-form-urlencoded")
            check(r.status == 415, f"{ep} Content-Type form-urlencoded -> 415 (got {r.status})")

            sha_after = sha256_file(WORK_FILE)
            check(sha_after == sha_before_negatives, f"{ep} negatives left tmp/sample.drawio untouched since baseline")

        # Restore known marker state for exact hash comparison across rejected saves
        api_call(8765, "/api/save", {"xml": edited_xml_2}, token1)
        sha_known = sha256_file(WORK_FILE)

        # Body-shape / path-injection / XML validation negatives
        bad_payloads: list[tuple[str, object | str]] = [
            ("/api/load", {"path": "samples/sample.drawio"}),
            ("/api/load", {"path": "../samples/sample.drawio"}),
            ("/api/load", {"extra": 1}),
            ("/api/load", []),
            ("/api/load", "{not json"),
            ("/api/save", {"xml": edited_xml, "path": "samples/sample.drawio"}),
            ("/api/save", {"xml": edited_xml, "path": "/etc/passwd"}),
            ("/api/save", {"path": "samples/sample.drawio"}),
            ("/api/save", {"xml": 123}),
            ("/api/save", {"xml": None}),
            ("/api/save", {"xml": ""}),
            ("/api/save", {"xml": "   "}),
            ("/api/save", {"xml": "<broken"}),
            ("/api/save", {"xml": "<html><body>not a diagram</body></html>"}),
            ("/api/save", {"xml": "<mxGraphModel><root/></mxGraphModel>"}),
            ("/api/save", {"xml": '<mxfile><diagram id="1" name="p"></diagram><diagram id="1" name="q"></diagram></mxfile>'}),
            ("/api/save", {"xml": "<mxfile></mxfile>"}),
            ("/api/save", {"xml": '<?xml version="1.0"?><!DOCTYPE mxfile [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><mxfile><diagram id="a" name="p">&xxe;</diagram></mxfile>'}),
            ("/api/save", "[1, 2, 3]"),
            ("/api/save", '"just a string"'),
            ("/api/save", "{broken-json"),
        ]
        for ep, payload in bad_payloads:
            r = api_call(8765, ep, payload, token1)
            check(r.status == 400, f"{ep} invalid body {str(payload)[:65]!r} -> 400 (got {r.status})")
            assert_no_cors(r.headers, f"{ep} 400")
            check(sha256_file(WORK_FILE) == sha_known, f"{ep} rejected body did not modify tmp/sample.drawio")
        check(sha256_file(SAMPLE_SRC) == sample_sha_initial, "samples/sample.drawio untouched by path-injection attempts")

        # Oversize Content-Length refused without needing to stream 11MB body
        conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=5)
        try:
            conn.putrequest("POST", "/api/save", skip_host=True)
            conn.putheader("Host", "127.0.0.1:8765")
            conn.putheader("Origin", HOST_ORIGIN)
            conn.putheader(TOKEN_HEADER, token1)
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Length", str(11 * 1024 * 1024))
            conn.endheaders()
            resp = conn.getresponse()
            resp.read()
            check(resp.status == 413, f"/api/save Content-Length 11MB -> 413 (got {resp.status})")
            assert_no_cors(resp.getheaders(), "oversize /api/save")
        finally:
            conn.close()
        check(sha256_file(WORK_FILE) == sha_known, "oversize save left tmp/sample.drawio untouched")

        # Duplicate token header refused
        r = raw_request(8765, "POST", "/api/load", body="{}", content_type="application/json", omit_origin=False, omit_token=True, headers=[(TOKEN_HEADER, token1), (TOKEN_HEADER, token1)])
        check(r.status == 403, f"/api/load duplicate token headers -> 403 (got {r.status})")

        # Vendor origin (8766) checks: static positive + all refusals
        r = raw_request(8766, "GET", "/vendor/drawio/index.html")
        check(r.status == 200 and r.body == (VENDOR_DIR / "index.html").read_bytes(), f"8766 GET /vendor/drawio/index.html -> 200 exact file (got {r.status})")
        check("text/html" in (r.header("Content-Type") or ""), "8766 index.html has text/html Content-Type")
        r = raw_request(8766, "GET", "/vendor/drawio/js/bootstrap.js")
        check(r.status == 200 and "javascript" in (r.header("Content-Type") or ""), f"8766 GET /vendor/drawio/js/bootstrap.js -> 200 js (got {r.status})")
        r = raw_request(8766, "GET", "/vendor/drawio/js/PreConfig.js")
        check(r.status == 200, f"8766 GET /vendor/drawio/js/PreConfig.js -> 200 (got {r.status})")
        r = raw_request(8766, "GET", "/vendor/drawio/styles/grapheditor.css")
        check(r.status == 200 and "css" in (r.header("Content-Type") or ""), f"8766 GET grapheditor.css -> 200 css (got {r.status})")
        r = raw_request(8766, "GET", "/vendor/drawio/resources/dia.txt")
        check(r.status == 200, f"8766 GET resources/dia.txt -> 200 (got {r.status})")
        r = raw_request(8766, "HEAD", "/vendor/drawio/js/app.min.js")
        check(r.status == 200 and int(r.header("Content-Length") or "0") > 1000000 and r.body == b"", f"8766 HEAD app.min.js -> 200 with large Content-Length (got {r.status}, len={r.header('Content-Length')})")
        check(r.header("Referrer-Policy") == "no-referrer", "8766 sends Referrer-Policy: no-referrer")

        # Root and non-/vendor/drawio/ prefixes refused on 8766
        for p in ["/", "/index.html", "/js/bootstrap.js", "/vendor/drawio", "/host.js", "/server.py", "/test_server.py", "/tmp/sample.drawio"]:
            r = raw_request(8766, "GET", p)
            check(r.status == 404, f"8766 GET {p} -> 404 (got {r.status})")
        for p in ["/vendor/drawio/", "/vendor/drawio/js/", "/vendor/drawio/resources/"]:
            r = raw_request(8766, "GET", p)
            check(r.status == 403 and b"directory" in r.body, f"8766 GET {p} -> 403 no directory listing (got {r.status})")

        # API and non-GET methods refused on 8766
        for ep in ["/api/load", "/api/save"]:
            for org in [HOST_ORIGIN, VENDOR_ORIGIN]:
                r = raw_request(8766, "POST", ep, body=json.dumps({"xml": edited_xml} if ep.endswith("save") else {}), content_type="application/json", omit_origin=False, origin_value=org, omit_token=False, token_value=token1)
                check(r.status in (403, 404) and r.status != 200, f"8766 POST {ep} Origin={org} even with valid token -> refused (got {r.status})")
                assert_no_cors(r.headers, f"8766 POST {ep}")
        r = raw_request(8766, "POST", "/vendor/drawio/index.html", body="x", content_type="text/plain")
        check(r.status == 405, f"8766 POST static file -> 405 (got {r.status})")
        r = raw_request(8766, "OPTIONS", "/vendor/drawio/index.html", omit_origin=False, origin_value=VENDOR_ORIGIN)
        check(r.status == 405, f"8766 OPTIONS static file -> 405 (got {r.status})")
        assert_no_cors(r.headers, "8766 OPTIONS")

        # Host checks on 8766
        for hv in ["127.0.0.1:8765", "localhost:8766", "evil.example", "127.0.0.1"]:
            r = raw_request(8766, "GET", "/vendor/drawio/index.html", host_value=hv)
            check(r.status == 403, f"8766 GET index.html Host={hv!r} -> 403 (got {r.status})")
        r = raw_request(8766, "GET", "/vendor/drawio/index.html", omit_host=True)
        check(r.status == 403, f"8766 GET index.html missing Host -> 403 (got {r.status})")

        # WEB-INF and META-INF refusals on 8766 (existing files on disk; never print bodies)
        check((VENDOR_DIR / "WEB-INF/web.xml").is_file(), "WEB-INF/web.xml exists on disk so refusal test is meaningful")
        check((VENDOR_DIR / "META-INF/MANIFEST.MF").is_file(), "META-INF/MANIFEST.MF exists on disk so refusal test is meaningful")
        webinf_meta_paths = [
            "/vendor/drawio/WEB-INF/",
            "/vendor/drawio/WEB-INF/web.xml",
            "/vendor/drawio/META-INF/MANIFEST.MF",
            "/vendor/drawio/web-inf/web.xml",
            "/vendor/drawio/Web-Inf/web.xml",
            "/vendor/drawio/meta-inf/MANIFEST.MF",
            "/vendor/drawio/%57EB-INF/web.xml",
            "/vendor/drawio/%57%45%42%2d%49%4e%46/web.xml",
            "/vendor/drawio/%4d%45%54%41%2d%49%4e%46/MANIFEST.MF",
            "/vendor/drawio/js/../WEB-INF/web.xml",
            "/vendor/drawio/js/%2e%2e/WEB-INF/web.xml",
            "/WEB-INF/web.xml",
            "/META-INF/MANIFEST.MF",
            "/vendor/drawio/WEB-INF/web.xml?token=" + token1,
        ]
        for p in webinf_meta_paths:
            r = raw_request(8766, "GET", p)
            # Deliberately never print response body for WEB-INF/META-INF paths.
            check(r.status in (403, 404), f"8766 GET {p.split('?')[0]} -> refused {r.status}")
        # Also refused on 8765
        for p in ["/WEB-INF/web.xml", "/vendor/drawio/WEB-INF/web.xml", "/vendor/drawio/META-INF/MANIFEST.MF"]:
            r = raw_request(8765, "GET", p)
            check(r.status in (403, 404), f"8765 GET {p} -> refused {r.status}")

        # Traversal / encoding / NUL / backslash battery on 8766
        traversal_paths = [
            "/vendor/drawio/../index.html",
            "/vendor/drawio/../../index.html",
            "/vendor/drawio/%2e%2e/%2e%2e/index.html",
            "/vendor/drawio/%2E%2E/%2E%2E/index.html",
            "/vendor/drawio/%2e%2e%2fWEB-INF%2fweb.xml",
            "/vendor/drawio/%252e%252e/WEB-INF/web.xml",
            "/vendor/drawio/..%5cWEB-INF%5cweb.xml",
            "/vendor/drawio/..%2f..%2fserver.py",
            "/vendor/drawio/..%2f..%2f..%2f..%2fetc/passwd",
            "/vendor/drawio/./js/bootstrap.js",
            "/vendor/drawio/js/%2e/bootstrap.js",
            "/vendor/drawio/.hidden",
            "/vendor/drawio/%00/index.html",
            "/vendor/drawio/%FF",
            "/vendor/drawio/js/bootstrap.js%00",
        ]
        for p in traversal_paths:
            r = raw_request(8766, "GET", p)
            check(r.status in (400, 403, 404), f"8766 GET {p} -> traversal/encoding refused {r.status}")

        # Raw-socket edge cases: absolute-form target and Origin header
        st = raw_socket_status(8766, b"GET http://evil.example/vendor/drawio/WEB-INF/web.xml HTTP/1.1\r\nHost: 127.0.0.1:8766\r\nConnection: close\r\n\r\n")
        check(st in (403, 404, 400), f"8766 raw absolute-form WEB-INF URI refused ({st})")
        st = raw_socket_status(8765, b"POST /api/load HTTP/1.1\r\nHost: 127.0.0.1:8765\r\nOrigin: http://127.0.0.1:8766\r\nX-Task0-Token: " + token1.encode() + b"\r\nContent-Type: application/json\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}")
        check(st == 403, f"raw socket Origin: http://127.0.0.1:8766 refused by API ({st})")

        check(sha256_file(WORK_FILE) == sha_known, "tmp/sample.drawio unchanged after all 8766 refusals")
        check(sha256_file(SAMPLE_SRC) == sample_sha_initial, "samples/sample.drawio unchanged after all refusals")

        # Token never leaked in server logs despite ?token= requests
        all_err = "".join(srv.stderr_lines)
        check(token1 not in all_err, "token never written to server stderr (access logs strip query)")
        token_out_lines = [l for l in srv.stdout_lines if token1 in l]
        check(len(token_out_lines) == 1 and token_out_lines[0].strip() == f"{HOST_ORIGIN}/?token={token1}", f"token printed once on URL line on stdout (lines={len(token_out_lines)})")
        check("Traceback" not in all_err and "internal error" not in all_err, "server run 1 stderr has no Python Traceback or internal error")

        # ---------- Phase 3: restart persistence + token rotation + no recopy ----------
        srv.stop()
        token2 = srv.start()
        check(token2 != token1, "restart generates a new random token")
        check(WORK_FILE.read_text(encoding="utf-8") == edited_xml_2, "existing tmp/sample.drawio NOT overwritten on restart (kept edit-2 marker)")
        check("agent-http-edit-2" in WORK_FILE.read_text(encoding="utf-8"), "edited marker survives server restart on disk")
        r = api_call(8765, "/api/load", {}, token2)
        check(r.status == 200 and "agent-http-edit-2" in r.json()["xml"], f"after restart /api/load returns edited content (got {r.status})")
        r = api_call(8765, "/api/load", {}, token1, token_value=token1)
        check(r.status == 403, f"old token from before restart -> 403 after restart (got {r.status})")
        r = api_call(8765, "/api/save", {"xml": sample_text}, token1, token_value=token1)
        check(r.status == 403 and sha256_file(WORK_FILE) == sha_known, f"old token cannot save after restart (got {r.status})")

        all_err_2 = "".join(srv.stderr_lines)
        check(token2 not in all_err_2, "new token after restart never written to server stderr")

        # ---------- Phase 4: pre-existing tmp/sample.drawio is NOT overwritten at startup ----------
        srv.stop()
        custom_prior_xml = (
            '<mxfile host="preexisting"><diagram id="preexisting-id" name="Preexisting">'
            "<mxGraphModel><root><mxCell id=\"0\"/></root></mxGraphModel></diagram></mxfile>"
        )
        WORK_FILE.write_text(custom_prior_xml, encoding="utf-8")
        token3 = srv.start()
        check(WORK_FILE.read_text(encoding="utf-8") == custom_prior_xml, "server startup never overwrites a pre-existing tmp/sample.drawio")
        r = api_call(8765, "/api/load", {}, token3)
        check(r.status == 200 and r.json()["xml"] == custom_prior_xml, f"/api/load returns pre-existing tmp/sample.drawio contents (got {r.status})")

        # Verify no leftover server temp files or __pycache__ created by this run
        leftover_save_tmps = sorted(p.name for p in TMP_DIR.glob(".save-*"))
        check(leftover_save_tmps == preexisting_save_tmps, f"no leftover .save-*.tmp files from test run (got {leftover_save_tmps})")
        check((TMP_DIR / "draw.war").is_file(), "tmp/draw.war from Task 002 untouched")
        pycache = EMBED_DIR / "__pycache__"
        check(not pycache.exists(), "no __pycache__ created in experiments/embed/")

    except Exception as exc:
        fatal_error = f"{type(exc).__name__}: {exc}"
        check(False, f"unexpected fatal exception aborted test run: {fatal_error}")
    finally:
        srv.stop()
        check(srv.proc is None, "cleanup: server child process(es) stopped")
        try:
            if preexisting_work_bytes is not None:
                restore_work_file_atomically(preexisting_work_bytes)
                restored_ok = WORK_FILE.read_bytes() == preexisting_work_bytes
                check(restored_ok, "cleanup: prior tmp/sample.drawio contents restored exactly")
            else:
                if WORK_FILE.exists():
                    WORK_FILE.unlink()
                check(not WORK_FILE.exists(), "cleanup: tmp/sample.drawio absent again (was absent before run)")
            check(sha256_file(SAMPLE_SRC) == sample_sha_initial, "cleanup: samples/sample.drawio sha256 unchanged overall")
            leftover_save_tmps_final = sorted(p.name for p in TMP_DIR.glob(".save-*"))
            check(
                leftover_save_tmps_final == preexisting_save_tmps,
                f"cleanup: no leftover .save-* or .restore-* temp files (got {leftover_save_tmps_final})",
            )
            leftover_restore_tmps = sorted(p.name for p in TMP_DIR.glob(".restore-*"))
            check(not leftover_restore_tmps, f"cleanup: no .restore-*.tmp leftovers (got {leftover_restore_tmps})")
        except Exception as cleanup_exc:
            check(False, f"cleanup raised an exception: {type(cleanup_exc).__name__}: {cleanup_exc}")

    write_log_file()
    print(f"Full log written to {TEST_LOG}")
    return 1 if failures or fatal_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
