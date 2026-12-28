# Pinned Draw.io release for Task 0

This directory belongs to Task 0 (draw.io embed experiment) and was prepared by Task 002. It is throwaway experiment scaffolding, not production code.

## Pin

* Version: `v32.8.3`.
* Release publication date: `2026-12-08`, as stated in `docs/tasks/002-pin-drawio.md` (not independently verified against the GitHub release page).
* Download URL: `https://github.com/jgraph/drawio/releases/download/v32.8.3/draw.war`.
* Expected SHA-256: `2aaaa5f736f2db4ab25c24ded49869d00a631856bc7f54bb23a22478fbf65470`, taken from `docs/tasks/002-pin-drawio.md`.
* Pin source: `docs/tasks/002-pin-drawio.md` (issue #2).

The downloaded `draw.war` matched the expected SHA-256 in every run. The checksum and publication date were not independently cross-checked against a second source published by the Draw.io project, so pin authenticity beyond matching the task brief's digest is **unverified**.

## Usage and prerequisites

Run the script from any working directory:

```sh
experiments/embed/fetch.sh
```

The script requires Bash, `curl`, `sha256sum`, `unzip`, `mktemp`, `mv`, `mkdir`, and `rm`, and it requires network access because every run downloads the archive fresh. It never installs tools. The versions observed during verification on Linux (x86_64) were Bash 5.3.15(1), curl 8.23.0, GNU `sha256sum` (coreutils 9.12), UnZip 6.00, Git 2.53.0, and Python 3.14.10 (Python was used only for test setup and read-only ZIP inspection, not by `fetch.sh`).

The script resolves `tmp/` and `vendor/` relative to its own location:

1. It downloads `draw.war` to `tmp/draw.war.part` using `curl --fail --location`.
2. It verifies the SHA-256 of `tmp/draw.war.part` before extracting anything or creating/modifying `vendor/`. On mismatch it exits with status 1, prints the expected and actual digests, leaves `tmp/draw.war.part` in ignored `tmp/` for inspection, and leaves `vendor/` untouched. On download failure it also exits with status 1 before extracting.
3. On checksum match it renames the file to `tmp/draw.war` and extracts it with `unzip` into a fresh staging directory under `tmp/`.
4. Only after extraction succeeds does it create `vendor/` if needed, remove any previous `vendor/drawio/`, and move the staging directory to `vendor/drawio/`.

Per maintainer instruction there is no backup or restore step around replacing `vendor/drawio/`: if removal or the final move fails partway (for example because of filesystem permissions or a full disk), the previous `vendor/drawio/` is not restored. Concurrent runs are not supported because they share `tmp/draw.war.part`.

`experiments/embed/vendor/` and `experiments/embed/tmp/` are listed in the repository root `.gitignore`. In verification, `draw.war` occupied 53M and the extracted `vendor/drawio/` tree occupied 147M as reported by `du -sh`.

## Licence and notice files actually found

**There is no top-level `LICENSE` or `NOTICE` file at the root of `draw.war`, and no licence file covering the Draw.io application as a whole was found in the archive.** The licence governing the main Draw.io editor application code is therefore **not established by this archive's licence files and is marked unverified here**; no licence text has been supplied from memory. Official Draw.io distribution terms and source-repository licence/notice files must be reviewed before committing or shipping Draw.io assets.

### Licence files extracted to `vendor/drawio/`

A case-insensitive search of extracted paths for `*license*`, `*licence*`, `*notice*`, `*copying*`, and `*copyright*`, cross-checked against the 3,520 entry names in `draw.war`, found exactly five licence files (all named `LICENSE`, in subdirectories):

| Relative path | SHA-256 | What the file contains (observed) |
|---|---|---|
| `img/LICENSE` | `55f8931a59e1f6e3ffff6c950c44339981c4806925ac0d97517a71164b0ca2ea` | A two-line custom restriction on icon sets and stencil libraries, not a standard permissive-licence grant. It says the icon sets and stencil libraries and their derivatives (including traced reproductions and AI-generated images made using them as reference or training input) may not be used in, distributed for use with, or incorporated into Atlassian products or Atlassian marketplace/plugin ecosystem products without explicit written permission, and that this restriction does not apply to end-user diagram output such as exported images or documents. |
| `shapes/LICENSE` | `55f8931a59e1f6e3ffff6c950c44339981c4806925ac0d97517a71164b0ca2ea` | Byte-identical to `img/LICENSE` (same two lines and SHA-256). |
| `stencils/LICENSE` | `f4098ff053b5954abbf69b15811ef06cd277847ca49934beda355c3d841ebdac` | The same two-sentence restriction as `img/LICENSE`, separated by a blank line (three lines total, so the file hash differs). |
| `templates/LICENSE` | `ee8790799bd0e807be1058ab1db714b61d5908ded4f8ed3c239f9827c52c1076` | The full text of the Creative Commons Attribution 4.0 International Public License (CC BY 4.0), 95 lines. The file does not itself name a copyright holder or licensor, and the `templates/` directory contains only `index.xml`, subdirectories, and `LICENSE` with no separate `NOTICE` or attribution file found. |
| `js/libavoid-js/LICENSE` | `6da7ddf40cfea6f568961825b14478e879875f6ad033fad57889ae5bd52103f4` | The full text of the GNU Lesser General Public License Version 2.1, February 1999 (505 lines). `js/libavoid-js/README.md` states that libavoid from Adaptagrams is LGPL-2.1 and that this `LICENSE` is shipped for attribution. A search for `Copyright`, `copyright`, `license`, or `License` in `js/libavoid-js/*.js` found no matches. |

Two additional paths matched the filename search for "license" but are icon images, not licence files; their contents begin with `<svg`:

* `img/lib/azure2/identity/AAD_Licenses.svg`
* `img/lib/mscae/GetMoreLicense.svg`

### Licence and notice entries inside bundled JARs (inspected read-only, not extracted to disk)

`WEB-INF/lib/` contains 11 JAR files. Their ZIP entries were inspected read-only with Python's `zipfile` module (entries whose filename, excluding `.class` files, contained `license`, `licence`, `notice`, `copying`, `copyright`, `third-party`, or `thirdparty`, case-insensitively). Eight JARs contained matching entries; only entry names were listed and their contents were not reviewed line by line:

* `commons-codec-1.15.jar`: `META-INF/LICENSE.txt`, `META-INF/NOTICE.txt`
* `commons-lang3-3.20.0.jar`: `META-INF/LICENSE.txt`, `META-INF/NOTICE.txt`
* `commons-logging-1.2.jar`: `META-INF/LICENSE.txt`, `META-INF/NOTICE.txt`
* `commons-text-1.10.0.jar`: `META-INF/LICENSE.txt`, `META-INF/NOTICE.txt`
* `ehcache-3.8.1.jar`: `LICENSE`, `NOTICE`
* `httpclient-4.5.13.jar`: `META-INF/LICENSE`, `META-INF/NOTICE`
* `httpcore-4.4.13.jar`: `META-INF/LICENSE`, `META-INF/NOTICE`
* `servlet-api.jar`: `META-INF/LICENSE`, `META-INF/NOTICE`

Three JARs had **no matching licence or notice entry** in this scan: `cache-api-1.1.1.jar`, `gson-2.8.9.jar`, and `slf4j-api-1.7.25.jar`. No licence is assumed for them from memory; their licensing is **unverified** here (Maven POM metadata or other files inside the JARs were not inspected).

## Unverified items and open terms questions

* **Main application licence and notices:** The overall licence of Draw.io's own editor code, its required copyright/notice files, and source-offer obligations (if any) are **unverified** from `draw.war` because the WAR contains no top-level or application-wide licence file. Distribution terms for the WAR and for serving it locally as a webapp are **unverified**.
* **Icon and stencil restrictions:** How the custom Atlassian-ecosystem restriction in `img/LICENSE`, `shapes/LICENSE`, and `stencils/LICENSE` applies to bundling or redistributing Draw.io icons and stencils with `onboard` is **unreviewed** and needs maintainer decision (and legal advice if required). Whether icons outside `img/`, `shapes/`, and `stencils/` are covered is also **unverified**.
* **Template attribution:** Which template files are covered by `templates/LICENSE` (CC BY 4.0), who the licensor is, and what creator/copyright attribution must accompany redistribution under Section 3(a) are **unverified**.
* **libavoid LGPL obligations:** Beyond finding the LGPL-2.1 text and the accompanying `README.md` statement, compliance details (copyright notices, corresponding source or relink materials for the prebuilt `libavoid.min.js` bundle) are **unverified**.
* **Other bundled JavaScript and assets:** Many bundled third-party components have no licence or notice file in the archive. For example, `workbox-05b6c01b.js` contains `workbox:core:7.2.0` strings and has no licence comment on its first line (line 1 is minified AMD code), and no Workbox licence file was found. Similarly, `js/elk/` contains only `drawio-elk.min.js` and `js/mermaid/` contains only `drawio-mermaid.min.js` with no `LICENSE` file in either directory. `math4/`, `mxgraph/`, fonts, icon libraries, and other `js/` bundles were not individually audited for inline licence headers or source-map licence fields. Complete third-party asset licensing is therefore **unverified**.
* **JAR completeness:** The licences of `cache-api-1.1.1.jar`, `gson-2.8.9.jar`, and `slf4j-api-1.7.25.jar` and the exact texts/attributions inside all eight matched JAR `LICENSE`/`NOTICE` entries remain **unverified** in this task.
* **Trademarks:** No trademark policy or brand notice file was found in the WAR, and draw.io / diagrams.net trademark conditions are **unverified**.
* **Local serving exposure risk (for a later task):** `WEB-INF/` contains files named `*_client_secret` (such as `github_client_secret` and `google_client_secret`) alongside `web.xml` and `classes/`. Their contents were **not read** in this task because agent rules forbid accessing credentials. Any later local HTTP server for this experiment must not serve `WEB-INF/` or `META-INF/` to the browser; doing so safely is unverified and out of scope for Task 002. The root also contains `service-worker.js`, `workbox-05b6c01b.js`, and `service-worker.js.map`, whose caching and offline effects are untested here.

## Verification performed for Task 002 (final script)

These checks were run against the final `experiments/embed/fetch.sh`:

* Ran `experiments/embed/fetch.sh` twice in a row from a clean `vendor/drawio/`. Both runs exited with status 0. The first staging directory was `experiments/embed/tmp/extract.Gj3Rdo` and the second was `experiments/embed/tmp/extract.qK8DmU`, both moved to `vendor/drawio/`; no `extract.*` staging directories remained in `tmp/`, and `vendor/drawio/index.html` existed.
* Independently ran `sha256sum experiments/embed/tmp/draw.war`, which printed `2aaaa5f736f2db4ab25c24ded49869d00a631856bc7f54bb23a22478fbf65470`.
* Tested a wrong checksum using copies of the final `fetch.sh` in isolated sandboxes under `tmp/` with the expected SHA-256's last digit changed from `0` to `1` and the URL pointed at `file://` of the verified local `tmp/draw.war` (so no extra network downloads occurred):
  * Fresh sandbox: exited with status 1 and the expected mismatch message, and `vendor/` was never created (`test ! -e .../vendor` exited 0). Only `fetch.sh`, `tmp/`, and the unextracted `tmp/draw.war.part` remained in the sandbox.
  * Pre-existing sandbox with `vendor/drawio/SENTINEL.txt`: exited with status 1 and the expected mismatch message. The sentinel's SHA-256 was `6df4294ce312b8730c2f7b0fdcccb783414e6d64897aa0704e72f1e4d63fa008` both before and after the run, and no `extract.*` directory was created. Both test sandboxes were then removed.
* Ran `git check-ignore -v` and `git status --short --untracked-files=all` after writing the deliverables: `vendor/` and `tmp/` were ignored by `.gitignore` lines 1 and 2 and none of their files appeared in `git status`.

**Not tested (out of scope for Task 002):** the local HTTP server, any HTML page, iframe embed mode, Draw.io message exchange, saving or reloading diagrams, two-page diagrams, unsaved switching, network-disconnected browser operation, external request logging from a browser, commits, and pushes. Per `docs/decisions/001-task0.md`, browser and offline tests are performed by the maintainer.

## Upstream licence note

The draw.war archive has no application licence file. The upstream wiki, checked on 2026-12-28, states that the source code is under Apache 2.0 and that icon sets, stencil libraries and templates have extra terms: https://github.com/jgraph/drawio/wiki/FAQ. The licence at the v32.8.3 tag and the trademark rules must be reviewed before redistribution.

## Task 003: load and save in embed mode

This section describes the Task 003 experiment (`docs/tasks/003-embed-load-save.md`), which loads and saves one fixed sample diagram through Draw.io embed mode using the JSON protocol on pinned Draw.io `v32.8.3`. It is experiment scaffolding only, not production code. Lines 1–98 above (the Task 002 pin, licence findings, and upstream licence note) are unchanged.

The browser tests for Task 003 are **not yet run by the agent** and have **not been observed in a browser** at the time this section was written. Per `docs/decisions/001-task0.md`, browser and offline tests are performed by the maintainer with loopback and the network enabled. Section "Messages observed in browser (Task 003)" below is deliberately marked pending until the maintainer pastes a real browser log.

### Why two origins are needed and how origin isolation works

Task 003 runs two HTTP listeners on two fixed loopback ports inside one `server.py` process:

* `http://127.0.0.1:8765` is the **host origin**. It serves only the host page (`/` and `/index.html`), `/host.js`, and the two API endpoints (`POST /api/load` and `POST /api/save`). It never serves `vendor/`, `samples/`, `tmp/`, `server.py`, `WEB-INF/`, or `META-INF/` paths (those return 404, except `WEB-INF`/`META-INF` segments which are refused with 403).
* `http://127.0.0.1:8766` is the **vendor origin**. It serves static files under `vendor/drawio/` only (`GET` and `HEAD` on `/vendor/drawio/<file>`). It has no API routes, does not serve `/` or directory listings, refuses non-`/vendor/drawio/` paths with 404, and refuses non-`GET`/`HEAD` methods with 405.

Both origins are needed, and origin isolation between them is the security boundary:

1. The task brief requires `server.py` to serve the page and `vendor/drawio/`, and the maintainer's approved amendment for Task 003 requires the Draw.io iframe to run on a separate origin from the page that holds the API token and serves `/api`. Putting the page and API on `127.0.0.1:8765` and the Draw.io iframe on `127.0.0.1:8766` satisfies both: the browser loads the page from 8765 and the iframe from 8766, and the two are cross-origin to each other because their ports differ (same `127.0.0.1` host, different origin per the HTML origin model).
2. The random per-run token is held only by the top-level host page on 8765. It travels in the top-level page URL query (`?token=...`, so F5 reload keeps it) and in the `X-Task0-Token` header on same-origin `POST` requests to `/api/load` and `/api/save`. It is **never** placed in the iframe URL, in `postMessage` payloads, or in any Draw.io asset request.
3. A script running inside the cross-origin Draw.io iframe on 8766 cannot read the host page's JavaScript variables or URL query (same-origin policy blocks DOM access across origins). If code on origin `http://127.0.0.1:8766` nevertheless tried to call `/api/load` or `/api/save`:
   * Its requests carry `Origin: http://127.0.0.1:8766`, which the API **explicitly refuses with HTTP 403** even if a valid token were presented.
   * Non-simple cross-origin requests trigger a CORS preflight (`OPTIONS`), which is refused with HTTP 405 and **no `Access-Control-Allow-*` headers** on any response.
   * It does not receive the `X-Task0-Token` header because `postMessage` never carries the token and Draw.io never sees it.
4. Isolation also depends on `postMessage` checks on both sides because Draw.io's embed code posts to `"*"`:
   * Draw.io's side: `isEmbedMessageOrigin` in `app.min.js` accepts messages from **any** origin when `window.location.hostname` is not in `sameOriginEmbedHosts` (on `127.0.0.1` any `127.0.0.1` port passes Draw.io's own origin check). Draw.io only checks `event.source == (this.embedMessageSource || window.opener || window.parent)`. Therefore Draw.io itself would accept commands from another local port if a window reference reached it, and Draw.io posts its own events with `targetOrigin` `"*"`.
   * Host page side (`host.js`): every incoming `message` event is accepted only if `event.origin === "http://127.0.0.1:8766"` **and** `event.source === iframe.contentWindow`. Everything else is logged as `[rejected]` with its origin and source-mismatch reason and is never acted on. Outbound messages use `iframe.contentWindow.postMessage(jsonString, "http://127.0.0.1:8766")` with that exact target origin, never `"*"`. Only JSON-encoded string payloads are sent to Draw.io, because Draw.io's handler expects `event.data` to be a JSON string (`JSON.parse`).
5. Browser `Host` and `Origin` checks plus CORS refusal also protect against DNS-rebinding pages. A page loaded from `http://attacker.example` resolving to `127.0.0.1` sends `Host: attacker.example` (refused 403 because `Host` must equal `127.0.0.1:8765` on the host listener and `127.0.0.1:8766` on the vendor listener) and `Origin: http://attacker.example` (refused 403 by `/api`).
6. Because Draw.io runs cross-origin inside the iframe, DevTools **Network must show requests to both `127.0.0.1:8765` and `127.0.0.1:8766`**. That is expected and required by design; both are loopback addresses on this machine. Any request to a domain or IP other than `127.0.0.1` is not caused by page navigation or the API bridge and must be reported from DevTools.

### Files and what is ever written

* `experiments/embed/server.py`: Python standard library only (`http.server.ThreadingHTTPServer`, `json`, `hmac`, `secrets`, `os`, `tempfile`, `xml.etree.ElementTree`, `urllib.parse`, `pathlib`, `threading`, `http.HTTPStatus`). No third-party packages and no installs.
* `experiments/embed/index.html`: minimal host markup (status line, endpoint summary, three buttons, iframe, `<pre>` log). It includes a `Content-Security-Policy` meta tag (`default-src 'none'; script-src 'self'; connect-src 'self'; frame-src http://127.0.0.1:8766; img-src 'self' data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'`) so the host page can only run `/host.js`, fetch its own origin, and frame `http://127.0.0.1:8766`. It also sets `<meta name="referrer" content="no-referrer">`, and `server.py` sends `Referrer-Policy: no-referrer` on responses so the `?token=` query in the page URL is never sent as a `Referer` header to port 8766.
* `experiments/embed/host.js`: bridge and message logger (no framework, no external scripts, no `innerHTML` — log and status text are written with `textContent` only).
* `experiments/embed/samples/sample.drawio`: pristine sample (SHA-256 `fb9ef5929b4d69ed0dcd73af7babace3e32314b319a8331fbf0df1a4aaf0753f`, `1100` bytes). It contains `<mxfile>` with one `<diagram id="page-1" name="Page-1">` holding two labelled boxes (`Edit me` and `Target`) and one connector edge. This file is **never written** by `server.py`.
* `experiments/embed/tmp/sample.drawio`: the only file ever written by the load/save workflow. It is gitignored by root `.gitignore` line 2 (`experiments/embed/tmp/`).
  * On startup, `server.py` creates `tmp/sample.drawio` **only if it does not already exist**, using exclusive creation (`open(path, "xb")`) from `samples/sample.drawio` plus `flush()` and `os.fsync()`. Existing `tmp/sample.drawio` is left untouched on every subsequent start (so server restarts never wipe edits).
  * On save, `server.py` writes to a fresh temporary file created with `tempfile.mkstemp(dir="tmp", prefix=".save-", suffix=".tmp")`, writes and `flush()`es and `os.fsync()`s it, closes it, and then calls `os.replace()` onto `tmp/sample.drawio`. If any step before `os.replace` fails, only that specific temporary file is unlinked; the previous `tmp/sample.drawio` is left intact. `200 {"ok": true, "bytes": N}` is returned only after `os.replace()` has succeeded.
* `tmp/draw.war` and `vendor/drawio/` come from Task 002 (`fetch.sh`) and are never modified by `server.py`. `tmp/draw.war` is not touched at all.
* Server access logs written to stderr strip the query string (`raw_path_part` splits on `?` and `#`), and `log_message` (used by stdlib parse errors) never prints the raw request line, so tokens in `?token=...` are not written to stderr.

To reset the working sample back to pristine contents while the server is **stopped**, run from the repository root:

```sh
cp experiments/embed/samples/sample.drawio experiments/embed/tmp/sample.drawio
```

(With the server running, a direct file copy is not atomic and could race with an in-flight `os.replace`; stop the server first.)

### How to run

Prerequisites on this machine (already present from Task 002):

* Python 3 (`python3`, standard library only; version observed `3.14.10`).
* Extracted vendor tree at `experiments/embed/vendor/drawio/` (created by `experiments/embed/fetch.sh` in Task 002). If missing, `server.py` exits with status 1 and asks you to run `fetch.sh` first; it never downloads or installs anything itself.

Run from the repository root (or from any working directory, since all paths are resolved relative to `server.py`'s own directory):

```sh
python3 experiments/embed/server.py
```

* Both ports `8765` and `8766` are fixed. If either is already bound (for example by another `server.py` instance), `server.py` prints an error to stderr and exits with status 1 without starting a half-open pair. `ThreadingHTTPServer` uses `allow_reuse_address = True` (`SO_REUSEADDR`), so restarting immediately after Ctrl+C works even while `TIME-WAIT` sockets from earlier connections still exist.
* At startup the server prints lines like these to stdout (token shown as `<random>` here; the real token differs every run):

```text
Copied sample to tmp/: yes
Host origin:   http://127.0.0.1:8765 (page + /api)
Vendor origin: http://127.0.0.1:8766 (static vendor/drawio only, no API)
Open this URL in your browser:
http://127.0.0.1:8765/?token=<random>
```

* Open the exact printed URL (`http://127.0.0.1:8765/?token=...`) in your browser. Opening `http://127.0.0.1:8765/` without `?token=` shows an explicit error and does not start the iframe. Opening via `http://localhost:8765/...` is refused because `Host` must be `127.0.0.1:8765`.
* Press **F5** (or Ctrl+R) on that page to reload: the URL keeps `?token=...`, so the same server run still accepts the token. The message log is kept in `sessionStorage` across reloads of the same tab, so pre-reload saves and post-reload loads appear together.
* Restarting `server.py` (Ctrl+C, then run again) generates a **new** random token (43 URL-safe characters from `secrets.token_urlsafe(32)`). You must open the newly printed URL after a restart; the old token returns HTTP 403 and a page still open from before the restart will fail load/save with 403 until reloaded from the new URL.
* Stop with Ctrl+C (`SIGINT`) in the terminal running `server.py` (`KeyboardInterrupt` closes both listeners cleanly). If `tmp/sample.drawio` is missing on startup it is recopied from `samples/sample.drawio`.

### Running the non-browser HTTP tests

`experiments/embed/test_server.py` is the standard-library-only HTTP and file-safety test harness for `server.py`. **Stop any running `server.py` first** (it uses the same fixed ports `8765` and `8766`).

Run from the repository root:

```sh
python3 experiments/embed/test_server.py
```

* All paths are resolved relative to `test_server.py`'s own location, so running it from another working directory (for example `cd experiments/embed && python3 test_server.py`) also works.
* All test output and temporary files stay in gitignored `experiments/embed/tmp/`:
  * Full `PASS`/`FAIL` lines and the summary are written to `experiments/embed/tmp/test_server.log` (also printed to stdout). stderr is normally empty.
  * The server writes and renames its `.save-*.tmp` files inside `tmp/`; test cleanup uses `.restore-*.tmp` inside `tmp/` and removes it after restoring.
* `tmp/sample.drawio` prior bytes (if the file exists) are read into memory and the file is unlinked before starting so the first-run copy is exercised, then **restored atomically to its exact prior bytes (or removed again if it was absent before) in `finally`**, so any existing local edits in `tmp/sample.drawio` are not lost by running the tests. `samples/sample.drawio` is never written and its SHA-256 is checked before and after.
* The script starts `server.py` child processes itself (with `-B` and `PYTHONDONTWRITEBYTECODE=1` so no `__pycache__` is created) and always stops them in `finally` (`terminate()`, then `wait()`, with `kill()` fallback). It never prints response bodies from `WEB-INF/` or `META-INF/` requests and runs no external commands besides the Python interpreter.
* Exit codes: `0` = all checks passed; `1` = a check failed or an unexpected exception occurred; `2` = ports `8765`/`8766` already had a live listener when checked (nothing was touched, `tmp/test_server.log` is not rewritten).

### Endpoints, headers, and refusals

Common response headers on both ports: `Content-Type`, `Content-Length`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`, and no `Access-Control-Allow-Origin` or other `Access-Control-Allow-*` header on any response (including errors and `OPTIONS`).

| Listener | Route | Allowed method | Checks required for success | Success response | Refusals observed by agent over HTTP |
|---|---|---|---|---|---|
| 8765 | `/` or `/index.html` | `GET`, `HEAD` | `Host: 127.0.0.1:8765` (exact, single header); path free of `.`/`..`/hidden segments and `WEB-INF`/`META-INF` | `200` `index.html` | Wrong/missing/duplicate `Host` → 403; `POST`/`PUT`/`DELETE`/`OPTIONS` → 405 |
| 8765 | `/host.js` | `GET`, `HEAD` | Same as above | `200` `host.js` | Same as above |
| 8765 | `/favicon.ico` | `GET`, `HEAD` | Same as above | `204` empty | Wrong `Host` → 403 |
| 8765 | `/api/load` | `POST` | Exact `Host: 127.0.0.1:8765`; exact single `Origin: http://127.0.0.1:8765`; single `X-Task0-Token` matching per-run token via `hmac.compare_digest`; `Content-Type: application/json`; body JSON `{}` with no keys; `Content-Length` ≤ 10 MiB (`10 * 1024 * 1024` bytes) | `200 {"xml": "<contents of tmp/sample.drawio>"}` | Bad/missing token or `Host` or `Origin` → 403 (including `Origin: http://127.0.0.1:8766`, `Origin: null`, trailing-slash origins, query-string token only); wrong `Content-Type` → 415; non-empty or malformed JSON body (including any `path` key) → 400; non-POST methods including `OPTIONS` → 405; oversized body → 413 |
| 8765 | `/api/save` | `POST` | Same auth/Host/Origin/token/`Content-Type`/size checks; JSON object with **only** the key `"xml"`, whose value is a non-empty UTF-8 string; XML well-formed with `<mxfile>` root, at least one `<diagram>` child, unique non-empty `id` on every `<diagram>`, and no `<!DOCTYPE` or `<!ENTITY` (case-insensitive) | `200 {"ok": true, "bytes": N}` only after atomic write succeeds | Auth/Origin/Host refusals → 403; XML or JSON or extra-key (`path`) violations → 400 (file unchanged); oversize → 413; write failure → 500 (`{"error": "..."}`, not `ok:true`); non-POST/`OPTIONS` → 405 |
| 8765 | everything else | — | — | — | `WEB-INF`/`META-INF` segment (any case, percent-decoded before splitting), `.`/`..`, backslash, or NUL in path → 403; all other unlisted paths (`/vendor/...`, `/samples/...`, `/tmp/...`, `/server.py`, unknown paths) → 404 |
| 8766 | `/vendor/drawio/<file>` (existing regular file inside resolved `vendor/drawio/`) | `GET`, `HEAD` | `Host: 127.0.0.1:8766` (exact, single header); decoded path segments contain no `.`, `..`, hidden dot-segments, backslash, NUL, or case-insensitive `WEB-INF`/`META-INF`; `Path.resolve()` stays inside resolved `vendor/drawio/`; not a directory | `200` file bytes with explicit MIME type (`text/javascript` for `.js`, `text/css`, `application/xml` for `.xml`, `application/json`, `image/svg+xml`, `image/png`, fonts, etc.) | Any refusal → non-200 |
| 8766 | `/`, `/index.html`, `/js/...`, `/vendor/drawio`, any path outside `/vendor/drawio/` | `GET`, `HEAD` | — | — | 404 |
| 8766 | `/vendor/drawio/` and subdirectories | `GET`, `HEAD` | — | — | 403 (directory access refused; no listing ever produced) |
| 8766 | `/api/load`, `/api/save` (any method, any token, any Origin) | — | — | — | 403 (`/api/...` explicitly refused on vendor origin before method handling) or 405 |
| 8766 | `OPTIONS`, `POST`, `PUT`, `DELETE`, `PATCH` on static paths | — | — | — | 405 (`Allow: GET, HEAD`), never any `Access-Control-Allow-*` header |
| 8766 | `WEB-INF/`, `META-INF/` (any case, percent-encoded, via `..`), traversal, `%2f` after decode, backslash, NUL, invalid UTF-8 percent-encoding (`%FF`) | — | — | — | 403 or 404 (never file contents); these refusals were verified against `WEB-INF/web.xml` and `META-INF/MANIFEST.MF` which exist on disk |

`pathlib.Path.resolve()` containment is also checked on the resolved filesystem path, so symlinks cannot escape `vendor/drawio/` even if one were placed there. `server.py` reads no `WEB-INF/` file at runtime and serves none; it never reads `WEB-INF/*_client_secret` during serving.

### Iframe URL and URL parameters (verified in pinned v32.8.3 files)

`host.js` builds the iframe URL from `new URLSearchParams({...})`, producing:

```text
http://127.0.0.1:8766/vendor/drawio/index.html?embed=1&proto=json&keepmodified=1&noExitBtn=1&pwa=0&plugins=0&ui=kennedy
```

All citations below are byte offsets in the uncompressed UTF-8 string read from `experiments/embed/vendor/drawio/js/app.min.js` (`12,291,592` bytes) and neighbouring files in the pinned tree. These are static source checks, not browser observations.

* Script loading on port 8766 (`index.html`, `js/bootstrap.js`): `index.html` uses relative `styles/grapheditor.css`, `js/bootstrap.js`, and `js/main.js`, so all resolve to `http://127.0.0.1:8766/vendor/drawio/...`. In `bootstrap.js`, `mxSameOriginEmbedHosts` lists `app.diagrams.net`, `stage.diagrams.net`, `viewer.diagrams.net`, `preprod.diagrams.net`, `test.draw.io`, `ac.draw.io`, `aj.draw.io`, `www.draw.io` — `127.0.0.1` is **not** listed, so the redirect to `https://embed.diagrams.net` does not fire. `supportedDomain` is false on `127.0.0.1`, so `bootstrap.js` loads `js/PreConfig.js` → `js/app.min.js` → `js/PostConfig.js` (all relative, all on 8766). CSP meta injection in `bootstrap.js` is gated on `mxIsElectron` (false here; `Init.js` sets `window.mxIsElectron = false` when `urlParams.embed == "1"`).
* `DRAWIO_BASE_URL` and `EditorUi.drawHost`: on `127.0.0.1`, `Init.js` (offset ~133375 in `app.min.js`, inlined by build) leaves `window.DRAWIO_BASE_URL` defaulting to `https://app.diagrams.net` (`/.*\.draw\.io$/` and `.*\.diagrams\.net$` do not match `127.0.0.1`), and `EditorUi.drawHost` is set from it (~9935281). It is only consulted by host-dependent features such as remote host links; `DRAWIO_SERVER_URL` is derived from `window.location.origin` + path directory (`http://127.0.0.1:8766/vendor/drawio/`). `DRAWIO_LOG_URL` defaults to `""` on `127.0.0.1` (~141480). Whether the running browser attempts any external URL (fonts, telemetry, image proxy, etc.) is a **browser observation pending maintainer verification**, not established by static reading alone.

| Parameter | Why it is set (or omitted) | Static source evidence in `app.min.js` |
|---|---|---|
| `embed=1` | Enables embed mode (`initializeEmbedMode`), `EmbedFile` as current file, embed message handler, embed button container, and the embed `save` override. | `App.main` / `App.prototype` calls `initializeEmbedMode()` (`app.min.js` @10382814, wrapper guarded by `this.initEmbedDone` @11039125 so plugin/timer callbacks cannot re-initialise); `"1"==urlParams.embed` branches throughout. |
| `proto=json` | Selects JSON-string messages (`JSON.stringify` on send, `JSON.parse` on receive) instead of legacy string commands. | `initializeEmbedMode` posts `'{"event":"init"}'` when `"json"==urlParams.proto` (@10421035); inbound handler parses string data and `save` serialises `createLoadMessage("save")` (@11237271). |
| `keepmodified=1` | Prevents Draw.io from clearing `editor.modified` and calling `clearStatus()` immediately after posting `save`. Host clears `modified` only after server write succeeds. | Embed `save` override (@11237271): `"0"!=urlParams.modified&&"1"!=urlParams.keepmodified&&(c.editor.modified=!1,c.clearStatus())`. |
| `noExitBtn=1` | Hides the embed Exit button (Save button stays visible because `noSaveBtn` is omitted). `exit` messages are also logged and ignored by `host.js`. | `addEmbedButtons` (@10422850): `"1"!=urlParams.noExitBtn` gates Exit button; `"1"==urlParams.noSaveBtn` gates Save button. |
| `pwa=0` | Disables Draw.io's service worker registration so old cached copies cannot affect reload or future tests. | `Editor.enableServiceWorker="0"!=urlParams.pwa&&...` (@9685790). On `127.0.0.1` the remaining terms are also false, so service worker stays off. |
| `plugins=0` | Disables loading plugins stored in `localStorage` (or `p=` query) and skips the `embedModePluginsCount` plugin path, avoiding plugin network loads and extra `initializeEmbedMode` triggers. | `App.main` plugin block (`if("0"!=urlParams.plugins&&"1"!=urlParams.offline)` @11031963); `App.embedModePluginsCount` defaults to `0` (@11038516). |
| `ui=kennedy` | Pins the classic `kennedy` theme so the embed Save button and status bar render deterministically, independent of `localStorage` `.drawio-config` or fusion-default onboarding. | `isFusionThemeDefaultStart` requires `null==urlParams.ui` (@12267156); `window.uiTheme` reads `urlParams.ui` (@140355); `App.main` keeps `"kennedy"` when set (@11025038); status bar shown in `kennedy` via `statusContainer` logic (@10305350). |
| `pages` omitted | Ensures `save` returns a full `<mxfile>` document (`getFileData(true)`), not a bare `<mxGraphModel>`. In JS `"0" != undefined` is `true`. | Save override (@11237271): `C="0"!=urlParams.pages||null!=c.pages&&1<c.pages.length?c.getFileData(!0):mxUtils.getXml(c.editor.getGraphXml())`. Do **not** pass `pages=0`, which would return bare `<mxGraphModel>` on a single-page file (rejected by `/api/save`). |
| `saveAndExit` and `publishClose` omitted | Ensures saving never sets `exit:true` on the `save` message and never exits the iframe. | Save override (@11237271): `H.exit=!0` is set only when `v===true` AND (`urlParams.saveAndExit=="1"` OR `urlParams.publishClose=="1"`). Both `saveAndExit` action (`Ctrl+S`/`Cmd+S`, which calls `save.funct(!0)`) and the Save button (`save.funct(!1)`) therefore send a plain `save` event without `exit` here. |
| `configure` omitted | Avoids host-supplied configure XML round-trip during startup. | `Init.js` `configure` handling and `App.main` `"1"==urlParams.configure` post-to-parent branch (@11033031 area). |

Google APIs / external script loading in `App.main` were checked statically: `https://apis.google.com/js/api.js` is gated on `"1"!=urlParams.embed` (or explicit `"1"==urlParams.gapi` in embed mode) (@11016336, @11032861), so it is not loaded in this configuration. `App.SIMPLE_PEER_URL` is a relative local path (`js/simplepeer/simplepeer9.10.0.min.js`, @11014597) and is skipped when `"1"==urlParams.embed&&"1"!=urlParams.embedRT` (@11031650).

### Messages exchanged and how save acknowledgement works

Draw.io's embed bridge in `v32.8.3` uses **JSON strings** in `postMessage` (both directions), not JS objects. The host page's `host.js` always stringifies outbound objects and always sends to exact target origin `"http://127.0.0.1:8766"`. Draw.io posts its outbound events to `(window.opener || window.parent).postMessage(jsonString, "*")`.

`createLoadMessage(name)` (@10385719) builds the base object for Draw.io events:
`{event, pageVisible, translate, bounds, currentPage, scale, page, modelBounds, containerSize}`.

| Direction | Message (JSON after parsing; on the wire it is a JSON string) | Source in pinned code / sender | Meaning and handling by `host.js` |
|---|---|---|---|
| Draw.io → host (`in`) | `{"event":"init"}` | Posted by `initializeEmbedMode` once embed is ready (@10421035) | First `init` triggers `POST /api/load` (`{}` with `X-Task0-Token` header) and then outbound `{"action":"load","xml":...}`. Duplicate `init` messages are still logged verbatim but logged locally as ignored so they cannot wipe unsaved edits by reloading. |
| Host → Draw.io (`out`) | `{"action":"load","xml":"<mxfile ...>...</mxfile>"}` | Sent by `host.js` after `/api/load` returns HTTP 200 with string `xml` | `installMessageHandler` (@10394673) `load` branch parses/loads `xml` into an `EmbedFile`, sets `editor.modified = false`, enables graph, adds embed buttons, and posts `event:"load"` back to parent. |
| Draw.io → host (`in`) | `{"event":"load","xml":"<mxfile ...>...</mxfile>","currentPage":0,"scale":1,...}` | `createLoadMessage("load")` with `Bb.xml` posted to parent (@10419566) | Logged verbatim; host status line updated to report `event=load` received. |
| Draw.io → host (`in`) | `{"event":"save","xml":"<mxfile ...>...</mxfile>","currentPage":0,"scale":1,...}` (no `exit` field in our URL config) | Embed `save` override on `c.actions.get("save").funct` (@11237271), invoked by Save button (`save.funct(!1)`), `Ctrl+S`/`Cmd+S` (`saveAndExit` shortcut → `save.funct(!0)` without `saveAndExit=1`), or host `invokeAction` | Host requires `typeof msg.xml === "string"`, then runs `POST /api/save` with `{"xml": msg.xml}` and `X-Task0-Token`. Draw.io itself does **not** write a file: `v=c.getCurrentFile(); null==v||v.constructor==EmbedFile||...||c.saveFile()` skips `saveFile()` for `EmbedFile`. |
| Host → Draw.io (`out`) on save start | `{"action":"status","message":"Saving..."}` | Sent by `host.js` before `fetch('/api/save', ...)` | `status` handler (@10400012) calls `editor.setStatus(htmlEntities(message))` inside `updateStatus`. `modified` omitted → `editor.modified` unchanged (stays `true` under `keepmodified=1`). |
| Host → Draw.io (`out`) **only after HTTP 200 and `ok:true` from `/api/save`** | `{"action":"status","message":"Saved","modified":false}` | Sent by `host.js` after `/api/save` succeeds (server already did temp write + `fsync` + `os.replace`) | **This is Draw.io's save acknowledgement mechanism in `proto=json`.** `proto=json` has no dedicated `saved` event and no built-in persistence ack from Draw.io to host. Handler (@10400012): `null!=X.message&&this.editor.setStatus(mxUtils.htmlEntities(X.message))` and `null!=X.modified&&(this.editor.modified=X.modified)` (in JS `null != false` is `true`, so `editor.modified` becomes `false`). Status bar shows `Saved` and the document is marked unmodified. |
| Host → Draw.io (`out`) on save failure | `{"action":"status","message":"Save failed - not saved","modified":true}` | Sent by `host.js` on non-200 response, `ok !== true`, network error, or non-string `xml` | Status bar shows `Save failed - not saved` and `editor.modified` is explicitly set/stayed `true`. No `"Saved"` message is sent on failure. |
| Host → Draw.io (`out`) when clicking host "Request save" button | `{"action":"invokeAction","actionName":"save"}` | Sent by `host.js` button handler | `invokeAction` handler in `installMessageHandler` looks up `this.actions.get(X.actionName)` and calls `Ia.funct()`, reaching the embed `save` override. Optional convenience; Draw.io's own Save button works without it. |
| Draw.io → host (`in`) | `{"event":"exit","modified":...}`, `{"event":"openLink","href":...,"target":...}`, `{"event":"size",...}`, or any other event | Various embed handlers (`exit` action, wrapped `graph.openLink` at @10421150, etc.) | Always logged verbatim in `[in]`. `exit` only updates host status text (never closes or navigates anything). `openLink` is ignored (no `window.open`). Unknown/unexpected message types are logged and ignored. |
| Any window → host | Anything failing `event.origin === "http://127.0.0.1:8766"` or `event.source === iframe.contentWindow` | Any sender (self-`postMessage`, popup, other local port, extension, synthetic `MessageEvent`) | Logged under `[rejected]` with exact reason(s) and never parsed or acted on. Non-string or invalid-JSON payloads from the accepted iframe window are also logged and ignored. |

### Host page log format

Every inbound (`[in]`), outbound (`[out]`), rejected (`[rejected]`), error (`[error]`), and bridge lifecycle (`[local]`) line is written into `<pre id="log">` via `textContent` with a sequence number and ISO timestamp. Raw message payloads are logged verbatim on their line, so grepping the `<pre>` text for an edited label string finds it inside the `save`/`load` XML lines. The log is persisted in `sessionStorage` under key `onboard.task003.messageLog.v1` (capped at 2000 lines / ~2,000,000 characters, dropping oldest lines, with quota-error fallback), which lets a single pasted log show pre-reload save and post-reload reload together. **Copy log** copies the full `<pre>` text (`navigator.clipboard.writeText` on the `127.0.0.1` secure context, with a `textarea`/`execCommand('copy')` fallback). **Clear log** empties the `<pre>` and removes the `sessionStorage` key. Tokens are never written to the log or to `console` (note: `host.js` intentionally keeps the log in the page DOM/`sessionStorage` rather than duplicating multi-megabyte XML strings to DevTools `console`).

### Verification performed by agent (non-browser only)

Environment: Linux x86_64, Python `3.14.10` (`python3 -B`), Node.js `v24.21.0` (syntax check only). No packages were installed, no network downloads were made, and no browser was launched by the agent.

1. JavaScript syntax check:
   * Command: `node --check experiments/embed/host.js`
   * Result: exit status 0 (`node --version` printed `v24.21.0`).
2. Non-browser HTTP and file-safety test harness (`experiments/embed/test_server.py`, moved into the repository from the agent's initial scratch script):
   * Command (from repository root): `python3 experiments/embed/test_server.py`
   * Result: exit status 0, stderr empty, **`SUMMARY: 283/283 checks passed, 0 failed.`** Full output written to `experiments/embed/tmp/test_server.log` (also printed to stdout). Also observed passing with exit status 0 and `SUMMARY: 283/283 checks passed, 0 failed.` when run from inside `experiments/embed` (`python3 -B test_server.py`), confirming path resolution does not depend on the caller's working directory. Separately verified the busy-port guard: with a `server.py` instance already listening on 8765/8766, running `python3 experiments/embed/test_server.py` exited with status `2`, printed `Port(s) [8765, 8766] already have a live listener...` to stderr, and left `tmp/sample.drawio` byte-identical.
   * Earlier run of the pre-move scratch version also passed 270/270 checks; `test_server.py` adds explicit checks for Draw.io-shaped `<mxfile>` round-trip, pre-existing non-sample `tmp/sample.drawio` preservation at startup, non-pristine prior `tmp/sample.drawio` restoration in `finally`, `.restore-*` temp cleanup, and `/test_server.py` static non-exposure (283 checks total).
   * Every response also checked for absence of `Access-Control-*` headers where stated. Specific checks that passed (observed HTTP statuses):
     * First startup created `tmp/sample.drawio` byte-identical to `samples/sample.drawio` (it was absent before first start).
     * `POST /api/load` with correct token, `Origin: http://127.0.0.1:8765`, `Host: 127.0.0.1:8765` returned 200 and exact sample XML. `POST /api/save` with `value="agent-http-edit-1"` then `value="agent-http-edit-2"` returned 200 `{"ok":true}` and updated `tmp/sample.drawio` on disk. `samples/sample.drawio` SHA-256 stayed identical throughout.
     * Server stopped and restarted: new token differed from old token; `tmp/sample.drawio` was **not** recopied (`edit-2` marker persisted on disk); `/api/load` with the new token returned the edited XML; old token on both `/api/load` and `/api/save` returned 403.
     * Wrong token, missing token, non-ASCII wrong token (403, not 500), duplicate token headers, token in `?token=` query only, and missing `X-Task0-Token` on both endpoints: all 403.
     * `Origin` refusals with valid token on both endpoints: `http://127.0.0.1:8766` (vendor origin), `null`, `http://127.0.0.1:8765/`, `http://localhost:8765`, `http://127.0.0.1:8766.evil.example`, `https://evil.example`, empty `Origin`, missing `Origin`, and duplicate `Origin` headers: all 403. Also verified `Origin: http://127.0.0.1:8766` over a raw socket request (403).
     * `Host` refusals: `evil.example`, `localhost:8765`, `127.0.0.1:8766`, `127.0.0.1:8765.evil.example`, `127.0.0.1` (no port), missing `Host`, and duplicate `Host` headers on `/`, `/host.js`, and `/api/*` on 8765, and wrong/missing `Host` on 8766: all 403.
     * `GET`/`PUT`/`DELETE`/`OPTIONS` on `/api/load` and `/api/save` (including CORS preflight headers from 8765, 8766, `null`, and `https://evil.example`): all 405 with no `Access-Control-Allow-*` headers. `POST` and `OPTIONS` on vendor static paths on 8766: 405.
     * Browser-never-sends-path and payload refusals: `path` in `/api/load` (`samples/sample.drawio`, `../samples/sample.drawio`), extra `"path"` key in `/api/save`, non-object bodies, invalid JSON, `Content-Type: text/plain` or form-urlencoded (415), non-string/empty `xml`, malformed XML `<broken`, `<html>` root, bare `<mxGraphModel>` root, duplicate `diagram` `id`s, `<mxfile>` with zero diagrams, and `<!DOCTYPE ... SYSTEM "file:///etc/passwd">` XXE payload: all 400 (except `Content-Type` → 415 and oversize → 413), and `tmp/sample.drawio` hash never changed on rejected saves. `Content-Length` of 11 MiB returned 413. After tests, `tmp/` contained only `draw.war`, `sample.drawio`, and `test_server.log` (no leftover `.save-*.tmp` or `.restore-*.tmp` files), and `tmp/sample.drawio` was restored byte-for-byte to its pre-run contents (pristine sample bytes in the agent's run, verified via Python).
     * Vendor files on 8765: `/vendor/drawio/index.html`, `/vendor/drawio/js/bootstrap.js`, `/samples/sample.drawio`, `/tmp/sample.drawio`, `/server.py` all returned 404.
     * Vendor origin 8766 positive checks: `GET /vendor/drawio/index.html` (200 exact bytes, `text/html`), `GET /vendor/drawio/js/bootstrap.js` (200 JS MIME), `GET /vendor/drawio/js/PreConfig.js` (200), `GET /vendor/drawio/styles/grapheditor.css` (200 CSS MIME), `GET /vendor/drawio/resources/dia.txt` (200), `HEAD /vendor/drawio/js/app.min.js` (200, `Content-Length: 12291592`, empty body, `Referrer-Policy: no-referrer`).
     * Vendor origin 8766 refusals: `/` (404), `/index.html` (404), `/js/bootstrap.js` (404), `/vendor/drawio` (404), directory URLs `/vendor/drawio/`, `/vendor/drawio/js/`, `/vendor/drawio/resources/` (403 with no listing), `POST /api/load` and `POST /api/save` on 8766 with valid token and either origin (403).
     * `WEB-INF` and `META-INF` refusals (`WEB-INF/web.xml` and `META-INF/MANIFEST.MF` verified to exist on disk first; response bodies for `WEB-INF`/`META-INF` paths never printed): `/vendor/drawio/WEB-INF/`, `/vendor/drawio/WEB-INF/web.xml`, `/vendor/drawio/META-INF/MANIFEST.MF`, lowercase/mixed-case `web-inf`/`Web-Inf`/`meta-inf`, percent-encoded `%57EB-INF`, fully percent-encoded `WEB-INF` and `META-INF`, `/vendor/drawio/js/../WEB-INF/web.xml`, `/vendor/drawio/js/%2e%2e/WEB-INF/web.xml`, `/WEB-INF/web.xml`, `/META-INF/MANIFEST.MF`, query-suffixed `WEB-INF/web.xml?token=...`, raw absolute-form URI `http://evil.example/vendor/drawio/WEB-INF/web.xml`, and the same on 8765: all 403.
     * Traversal/encoding battery on 8766: `/vendor/drawio/../index.html`, `../../index.html`, `%2e%2e` segments, `%2e%2e%2fWEB-INF%2fweb.xml`, double-encoded `%252e%252e`, backslash `..%5cWEB-INF%5cweb.xml`, `..%2f..%2fserver.py`, `..%2f..%2f..%2f..%2fetc/passwd`, `.` segments, hidden `.hidden` segment, `%00` NUL in path or suffix, invalid UTF-8 `%FF`: all refused (403 or 404, never file contents).
     * Token hygiene: token appeared exactly once on stdout (the printed `http://127.0.0.1:8765/?token=...` line) and zero times in stderr even when requests included `?token=...`.
     * `git check-ignore -v` confirmed `experiments/embed/tmp/sample.drawio`, `experiments/embed/tmp/test_server.log`, and `experiments/embed/vendor/drawio/index.html` match root `.gitignore` (`experiments/embed/tmp/` and `experiments/embed/vendor/`); `git status --short --untracked-files=all` listed only `M experiments/embed/README.md` and untracked `host.js`, `index.html`, `samples/sample.drawio`, `server.py`, and `test_server.py` under `experiments/embed/`, with no `tmp/` or `vendor/` files listed and nothing staged or committed.
3. Signal shutdown check:
   * Command: Python snippet starting `python3 -B server.py` in `experiments/embed`, reading stdout until the `?token=` URL line, sending `SIGINT`, calling `p.wait(timeout=8)`.
   * Result: `SIGINT exit code: 0`, `stderr empty after clean run: True`. Immediately afterwards `ss -tanp` showed no `LISTEN` sockets on 8765 or 8766 (only `TIME-WAIT` entries from the test run), and binding both ports with `SO_REUSEADDR` succeeded immediately (a raw `bind()` without `SO_REUSEADDR` fails while `TIME-WAIT` entries exist, which is standard TCP behaviour and is why `server.py`'s `allow_reuse_address = True` matters for immediate restarts).

### What was NOT tested by the agent

* Launching any browser, loading `index.html` or Draw.io in a real browser, executing Draw.io JavaScript, or receiving a real `postMessage` from Draw.io.
* Whether Draw.io finishes loading across two origins in an actual browser without runtime errors, CORS/CSP issues, missing asset paths, or frame-ancestor problems (static source review says it should; browser result is pending).
* Whether `event=init` arrives exactly once in practice, whether `event=load` arrives after `action=load`, and whether `status` `message:"Saved"` + `modified:false` visibly updates Draw.io's status bar and internal `editor.modified` flag in the browser.
* Whether `event=save` XML saved by Draw.io round-trips cleanly through `/api/save` and reloads with edits intact in the browser canvas (server round-trip of XML was tested via HTTP, not Draw.io's serializer/deserializer in a browser).
* Browser reload with unsaved changes (including whether Draw.io's `window.onbeforeunload` prompt fires) and browser behaviour after server restart (page holding old token until reloaded from the new URL).
* Any external/non-loopback HTTP requests made by Draw.io at runtime in a real browser (fonts, telemetry, icon search, error logging, etc.). Loopback stays enabled and network is not disconnected in Task 003.
* Two-page diagrams, switching between two files/boards with unsaved changes, offline/network-disconnected operation, Rust code, styling, GitHub integration, and commits (all out of scope for Task 003).

### Browser test steps for the maintainer (Task 003)

All steps keep loopback and network enabled. Do these with DevTools open on the **host page** (`F12` → **Console**, and **Network** with **Preserve log** ticked).

1. **Start fresh server:**
   * If you want to start from the pristine sample, while no server is running run:
     `cp experiments/embed/samples/sample.drawio experiments/embed/tmp/sample.drawio`
     (Optional; skip if you want to keep an existing `tmp/sample.drawio` to check it is not overwritten on startup.)
   * Run `python3 experiments/embed/server.py` from the repository root. Copy the full URL it prints on the line after `Open this URL in your browser:` (`http://127.0.0.1:8765/?token=...`).
2. **Load and check origins:**
   * Paste the printed URL into your browser tab with DevTools already open.
   * Expected page status sequence: `Starting Draw.io iframe…` → `Loading sample from server…` → `Sent action=load to Draw.io…` → `Draw.io reported event=load (diagram loaded in iframe)…`.
   * Expected on canvas: two boxes (`Edit me` and `Target`) joined by an arrow, plus Draw.io's embed Save button.
   * In **Network**, confirm document/script requests go to `http://127.0.0.1:8765` (page, `host.js`, `/api/load`) and `http://127.0.0.1:8766` (`/vendor/drawio/index.html?...`, `/vendor/drawio/js/...`, `/vendor/drawio/styles/...`, `/vendor/drawio/mxgraph/...`, `/vendor/drawio/resources/...`). Filter Network by `domain:127.0.0.1` off or check domains column and **note any request whose domain/host is not `127.0.0.1`** (record URL, status, and whether it failed). Also check `?token=` never appears in iframe or asset URLs (only on the top document request).
   * In the page's **Message log**, confirm you see `[in]` `{"event":"init"}` from `origin=http://127.0.0.1:8766 sourceOk=true`, `[out]` `action=load`, and `[in]` `event=load` (with `xml` starting `<mxfile`).
3. **Edit, save, and verify ack order and reload survival:**
   * In the Draw.io iframe, double-click the `Edit me` label and change it to a distinctive string, e.g. `browser-edit-task003-a`. Click outside the box to commit the label edit (important: Draw.io commits label text on leaving edit mode; embed `save` also calls `stopEditing()`, but committing first avoids ambiguity).
   * Click Draw.io's **Save** button (or press Ctrl+S / Cmd+S with focus inside the iframe). Alternatively click the host page's **Request save** button.
   * In the log, verify the order:
     1. `[in]` `... "event":"save"` containing your new label and `<mxfile`.
     2. `[out]` `{"action":"status","message":"Saving..."}`.
     3. `[local]` `/api/save succeeded (ok:true); sending Draw.io status ack Saved + modified:false`.
     4. `[out]` `{"action":"status","message":"Saved","modified":false}`.
   * In **Network**, confirm `POST /api/load` and `POST /api/save` went to `http://127.0.0.1:8765`, returned 200, carried `X-Task0-Token` in Request Headers, and carried `Origin: http://127.0.0.1:8765`. Confirm the `status` `Saved` message with `modified:false` appears in the log **after** `/api/save` returned 200.
   * Press **F5** on the host page (keep `?token=` in the URL). The canvas should come back showing `browser-edit-task003-a`. Click **Copy log** (or select the `<pre>` text) into a scratch buffer: it should contain both the pre-reload `event=save`/`Saved` ack and, below the new `=== host page loaded ... ===` line, the post-reload `init`/`action=load`/`event=load`.
4. **Server restart survival:**
   * With the edited label saved, press **Ctrl+C** in the `server.py` terminal. Confirm it exits cleanly.
   * Run `python3 experiments/embed/server.py` again. Confirm it prints `Copied sample to tmp/: no (existing tmp/sample.drawio kept)` and prints a URL with a **different** `token=`.
   * Open the new URL in the browser. Confirm the canvas still shows `browser-edit-task003-a`.
   * In the host page's DevTools Console on origin `http://127.0.0.1:8765`, run:
     ```js
     fetch('/api/load', {
       method: 'POST',
       headers: {'Content-Type': 'application/json', 'X-Task0-Token': 'wrong-token'},
       body: '{}'
     }).then(r => console.log('wrong token status:', r.status))
     ```
     Expected console output: `wrong token status: 403` (and no `Access-Control-Allow-Origin` on that response in Network).
   * Optionally reload the **old** tab URL (the pre-restart `?token=...` URL): load should fail with a status-line error mentioning `HTTP 403` and a `[error]` log line (wrong old token after restart).
5. **Origin and CORS refusals (`Origin: http://127.0.0.1:8766` explicit check):**
   * Browsers do not allow `fetch()` to spoof the forbidden `Origin` header, so test `Origin: http://127.0.0.1:8766` with `curl` from a terminal (`curl` is already installed per Task 002; replace `<TOKEN>` with the current token value from the page URL):
     ```sh
     curl -i -X POST http://127.0.0.1:8765/api/load \
       -H 'Content-Type: application/json' \
       -H 'Origin: http://127.0.0.1:8766' \
       -H 'X-Task0-Token: <TOKEN>' \
       --data '{}'
     ```
     Expected: `HTTP/1.1 403 Forbidden`, body `{"error": "Origin header refused"}`, and **no** `Access-Control-Allow-Origin` header.
     Repeat with `-H 'Origin: http://127.0.0.1:8765'` (expected `HTTP/1.1 200 OK`) and with `-H 'Host: evil.example'` added to the valid-Origin call (expected `HTTP/1.1 403 Forbidden`).
   * In the `http://127.0.0.1:8765` page's DevTools Console, try calling the vendor port's API:
     ```js
     fetch('http://127.0.0.1:8766/api/load', {
       method: 'POST',
       headers: {'Content-Type': 'application/json'},
       body: '{}'
     }).then(r => console.log('unexpected status', r.status)).catch(e => console.log('blocked/failed as expected:', String(e)))
     ```
     Expected: promise rejects (browser CORS/network error such as `TypeError: Failed to fetch`); in Network the request to `127.0.0.1:8766/api/load` is 403 (or preflight 405) with no `Access-Control-Allow-Origin` and never returns XML.
6. **`WEB-INF/`, `META-INF/`, and traversal refusals in browser and via fetch:**
   * Open a new browser tab directly to `http://127.0.0.1:8766/vendor/drawio/WEB-INF/web.xml`. Expected: browser shows `{"error": "WEB-INF and META-INF are refused"}` (HTTP 403 — confirm 403 in DevTools Network if opened directly). Also check `http://127.0.0.1:8766/vendor/drawio/META-INF/MANIFEST.MF` → 403, and `http://127.0.0.1:8766/vendor/drawio/%57EB-INF/web.xml` → 403.
   * Open `http://127.0.0.1:8766/` → expected 404 `{"error": "only /vendor/drawio/<file> paths are served on vendor origin"}`. Open `http://127.0.0.1:8765/vendor/drawio/index.html` → expected 404.
   * From the `http://127.0.0.1:8765` page's DevTools Console run:
     ```js
     fetch('http://127.0.0.1:8766/vendor/drawio/WEB-INF/web.xml')
       .then(r => r.text().then(t => console.log('status', r.status, 'text', t)))
       .catch(e => console.log('blocked/failed:', String(e)))
     ```
     Expected: `fetch` rejects with a CORS/network error (403 without `Access-Control-Allow-Origin`), and no `WEB-INF` content is readable from script. (Do not paste any secret file contents anywhere; `web.xml` is only a config file, and `*_client_secret` files must never be requested or read.)
7. **`postMessage` spoofing negative tests from host console (on `http://127.0.0.1:8765`):**
   * Self-`postMessage` (wrong origin and wrong source):
     ```js
     window.postMessage(JSON.stringify({
       event: 'save',
       xml: '<mxfile><diagram id="spoof1" name="spoof"></diagram></mxfile>'
     }), location.origin);
     ```
     Expected in page log: a `[rejected]` line with `origin http://127.0.0.1:8765 != http://127.0.0.1:8766; source is not iframe.contentWindow`. No `/api/save` request in Network; `tmp/sample.drawio` unchanged.
   * Synthetic wrong-origin event claiming to be a save (wrong origin):
     ```js
     window.dispatchEvent(new MessageEvent('message', {
       data: JSON.stringify({
         event: 'save',
         xml: '<mxfile><diagram id="spoof2" name="spoof"></diagram></mxfile>'
       }),
       origin: 'http://evil.example',
       source: null
     }));
     ```
     Expected in page log: `[rejected]` line with `origin http://evil.example != http://127.0.0.1:8766`. No `/api/save` request in Network.
8. **Optional failure-path check (proves Draw.io is told "Saved" only after write succeeds):**
   * With an edit made in Draw.io and Draw.io still showing modified state, temporarily trigger a failing save from the host page by sending an invalid override? `host.js` always sends Draw.io's valid XML, so to test failure safely you can use DevTools **Network → right-click `/api/save` → Block request URL** (or block request domain temporarily) and press Draw.io **Save**.
   * Expected while `/api/save` is blocked: log shows `[out]` `Save failed - not saved` with `modified:true`, **no** `[out]` `... "message":"Saved" ...` line for that attempt, host status says `Save FAILED`, and Draw.io status text says `Save failed - not saved`. Unblock the URL in DevTools and press **Save** again → next save succeeds with `Saved` + `modified:false`. (Confirm exact DevTools block menu label for your browser; Firefox and Chrome both offer per-URL request blocking.)
9. **Send results back for README completion:**
   * Click **Copy log** on the host page and paste the full copied log (or save it to a file and give the path) in your reply.
   * Also report: browser name and version; any Console errors/warnings (especially CSP, CORS, or `postMessage` origin warnings); any Network requests to non-`127.0.0.1` hosts (exact URLs, or note none observed); and which of steps 2–8 passed or failed.
   * After receiving that real log, update only the subsection "Messages observed in browser (Task 003)" below from the pasted evidence (and correct any expectation mismatches above if observed behaviour differs) and stop for review.

### Messages observed in browser (Task 003)

**Browser test reported passed by the maintainer.** No browser has been run by the agent. This subsection records the maintainer's summary report of the browser run, not a verbatim `Copy log` paste: exact raw JSON payloads, per-line `origin`/`sourceOk` fields, and exact `<pre>` timestamps were not pasted and are **not recorded** here. Sequence and message names below are quoted from the maintainer's report.

Observed sequence reported by the maintainer:

1. **Initial load:** `init -> load request -> load event`.
2. **Save after edit:** `save -> status "Saving..." -> /api/save ok -> status "Saved" with modified:false` (maintainer noted `about 90 ms after save`; this timing is the maintainer's approximate figure and was not independently timed by the agent). The `status` `"Saved"` with `modified:false` ack was reported after `/api/save` succeeded, matching the required post-write acknowledgement order.
3. **Fresh page load after saving:** Saved labels were present after a fresh page load.

| Item | Observed result from maintainer run |
|---|---|
| Initial load messages | Observed (maintainer report): `init -> load request -> load event`. Verbatim JSON lines and `origin` fields were not pasted (not recorded here). |
| Save messages and save acknowledgement | Observed (maintainer report): `save -> status "Saving..." -> /api/save ok -> status "Saved" with modified:false` (about 90 ms after save, per maintainer's approximate report). |
| Labels after fresh page load | Observed (maintainer report): saved labels were present after a fresh page load. |
| Overall browser test result | **Passed** (reported by maintainer). |
| Browser name and version | **Not checked** (not recorded by maintainer). |
| Console errors / warnings (JavaScript exceptions, CSP, CORS, `postMessage` warnings) | **Not checked** (not recorded by maintainer). Absence of console errors is neither confirmed nor ruled out. |
| External / non-loopback network requests in DevTools Network | **Not checked** (not recorded by maintainer). Neither presence nor absence of requests to hosts other than `127.0.0.1` is confirmed by this report. |
| Exact raw JSON payloads, message origin/source values, full pre/post-reload log lines | Not recorded (verbatim `Copy log` output was not pasted). |
| Browser observations for server restart with new token URL, `postMessage` spoofing rejection, `WEB-INF`/`META-INF` browser-tab refusal, `curl` `Origin: http://127.0.0.1:8766` refusal, and blocked-`/api/save` failure path | Not reported in the maintainer's summary. (Server-side refusals, token rotation, and restart persistence of `tmp/sample.drawio` were separately observed by the agent's non-browser HTTP harness, `test_server.py`.) |

### Limitations and remaining risks (Task 003)

* **Last-write-wins, no conflict detection:** `/api/save` blindly replaces `tmp/sample.drawio` with whatever valid `<mxfile>` XML arrives with the current token. There is no mtime/hash precondition, version counter, or conflict copy. Two tabs open at once, an external edit to `tmp/sample.drawio`, or an older tab still holding the current token will overwrite each other's edits silently. Conflict recovery is a stated project rule for production later, not implemented in this diagnostic.
* **Fixed file, fixed page count untested:** The browser never supplies a path and the server touches only `tmp/sample.drawio`. Multi-page diagrams and switching between two files with unsaved changes are out of scope and untested (even though omitting `pages` makes Draw.io return a full `<mxfile>` on save).
* **Unsaved changes on reload are not auto-saved:** `host.js` does not save automatically on page unload. If the user reloads or closes the page with unsaved edits, protection depends on Draw.io's own `window.onbeforeunload` prompt (`EditorUi.prototype.onBeforeUnload` returns a message when `editor.modified` is truthy and `!editor.isChromelessView()`), which is untested in a browser here. Saving with `keepmodified=1` means `editor.modified` stays `true` after a save until the host's `status` ack clears it — that ordering is source-verified only until the browser run confirms it.
* **Log persistence scope:** `sessionStorage` survives F5 in the same tab only. Closing the tab/window, opening a new tab, or using private-browsing cleanup loses the log. The log cap (2000 lines / ~2 MB) drops oldest lines, so a very long session could drop the earliest `init` message.
* **No Java servlet functionality:** `server.py` is static file serving plus two JSON endpoints, not a servlet container. Servlet-backed endpoints under Draw.io (`/export`, `/import`, etc.) do not exist and return 404 on 8766 (and outside `/vendor/drawio/` even under `WEB-INF` they are 403). `PreConfig.js` sets `EXPORT_URL = null`, so PDF export falls back to the print dialog per `PreConfig.js`'s own comment; other export paths (canvas/image export, embedded SVG export via `sendEmbeddedSvgExport`) and features like templates, stencils with remote URLs, or plugins are untested.
* **Token in page URL:** The per-run token appears in the top-level URL query, so it sits in browser history for `127.0.0.1:8765` until cleared or the server is restarted. It is not sent in `Referer` (both `<meta name="referrer" content="no-referrer">` and `Referrer-Policy: no-referrer` are set) and is never sent to 8766 in the iframe URL. It protects against web pages/other origins and tokenless local processes, not against someone with full read access to your browser profile or machine.
* **Loopback exposure of static vendor tree:** Port 8766 serves static files inside `vendor/drawio/` to any local client connecting to `127.0.0.1:8766` with `Host: 127.0.0.1:8766`, except `WEB-INF/`, `META-INF/`, hidden dot-segments, and directories, which are always refused. Only run it on a trusted machine; it is an experiment server, not hardened production hosting.
* **Third-party licensing unchanged:** Serving `vendor/drawio/` locally from gitignored Task 002 extraction does not commit Draw.io assets. Upstream licence, icon/stencil restrictions, template attribution, and trademark questions remain exactly as recorded in the Task 002 sections and `## Upstream licence note` above; nothing in Task 003 resolves or changes them.
* **Out of scope, untested:** two-page diagrams, board switching with unsaved changes, offline/network-disconnected operation, Rust domain logic, styling, GitHub integration, and commits.
