# Task 002: pin and verify Draw.io (issue #2)

## Pin
* Release: v32.8.3, published 2026-12-08
* URL: https://github.com/jgraph/drawio/releases/download/v32.8.3/draw.war
* SHA-256: 2aaaa5f736f2db4ab25c24ded49869d00a631856bc7f54bb23a22478fbf65470

## Deliverables
1. .gitignore entries for experiments/embed/vendor/ and experiments/embed/tmp/.
2. experiments/embed/fetch.sh: download to tmp/, verify the SHA-256, stop on mismatch, extract to vendor/drawio/. It must be safe to run twice.
3. experiments/embed/README.md: version, URL, checksum, and the licence and notice files actually found. Mark anything unverified.

## Done when
* The script succeeds twice in a row.
* A wrong checksum makes it fail and extract nothing.
* git status shows no downloaded files.

## Out of scope
The server, the page, embed mode and commits. The maintainer commits.
