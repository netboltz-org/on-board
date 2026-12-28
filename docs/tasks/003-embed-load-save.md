# Task 003: load and save in embed mode (issue #3)

## Deliverables in experiments/embed/
1. server.py, Python standard library only, bound to 127.0.0.1. It serves the page and vendor/drawio/, and never WEB-INF/ or META-INF/.
2. index.html and host.js, which run Draw.io in an iframe using embed mode with the JSON protocol. Verify URL parameters and messages against the pinned files.
3. samples/sample.drawio, copied to tmp/ on first run. Only the tmp/ copy is ever written.
4. A README section on how to run it, and the messages observed.

## Safety
* The load and save endpoints require a random per-run token and check Host and Origin.
* The browser never sends a file path.
* The page checks the origin and source of every message.
* Saves use a temporary file and rename. Draw.io is told "saved" only after the write succeeds.

## Done when
* An edit survives a page reload and a server restart.
* A wrong token and a request for WEB-INF/ are both refused.
* The page logs every message exchanged.

## Out of scope
Two pages, board switching, offline testing, Rust, styling and commits.
