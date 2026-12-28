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
