# onboard agent instructions

## Authority and scope

Read `docs/design.md` and the current task brief before changing files. The design is a proposal with explicit open questions. Do not treat a proposed behaviour as tested. The maintainer approves changes to core choices. If a requirement is ambiguous or conflicts with observed behaviour, stop and explain the evidence and options.

## Working method

1. Inspect the repository and identify the current task and relevant files.
2. Propose a short plan, acceptance criteria and intended changes. Wait for maintainer approval before editing.
3. Implement only the approved task. Keep changes small and avoid unrelated refactors.
4. Run relevant tests. Report exact commands, results, failures and what was not tested.
5. Summarise changed files and remaining risks. Stop for review. Do not start the next task automatically.

## Architecture

* One workspace repository contains multiple projects, nested folders and boards. One workspace publishes one site.
* A board is a `.drawio` file and a matching `.board.toml` file. Stable IDs survive moves. The catalog walks the filesystem. No central registry.
* Rust owns domain rules, persistence, Git orchestration and publishing. The CLI and browser use the same library. Keep business rules out of `main.rs` and the web UI.
* TypeScript and Vite build the editor shell and read-only viewer. No plain HTML or CSS application implementation. Minimal host markup and necessary styling are allowed. No framework without approval.
* Draw.io is the editor. Git owns history. GitHub Pages hosts the generated site. Start with a browser interface and synchronous Rust. Defer desktop packaging and live collaboration.
* Give a reason before adding any dependency. Do not silently change the architecture.

## Data and operations

* Never overwrite unsaved or externally changed work. Preserve recoverable copies when conflicts occur.
* Do not silently resolve diagram conflicts or stage unrelated changes. Test Git behaviour with temporary repositories and two clones.
* Boards start unpublished. Public repository history is still public. Review changed public boards before push.
* Use argument lists for external commands. Never construct shell commands by concatenating user input.
* Work only inside this repository. Ask before installing anything or running `git push`, `gh`, `sudo`, `rm`, or other destructive or remote-changing commands. Do not access credentials or modify unrelated files.
* These rules are instructions, not enforcement. The maintainer must configure OpenCode permissions separately for the installed version.

## Evidence

Never claim a test passed unless it ran. Distinguish observed behaviour from assumptions. State the version of external tools and software used. Document failures and untested cases. Use complete sentences in documentation. Do not invent metrics, results or capabilities.

## Current task: Task 0 only

Prove Draw.io embed mode in `experiments/embed/`. Use a pinned release and a small disposable local server and page. The experiment is not production code. Do not implement the Rust application, Git integration, GitHub integration or styling.

Demonstrate loading a sample diagram, receiving XML on save, writing it to disk and reloading it. Test a two-page diagram and switching between two files with unsaved changes. Repeat with the network disconnected. Record the release, source, checksum, messages exchanged, attempted external requests, actual results and limitations. Review distribution terms before committing third-party assets. Ask before downloading or installing anything.

If offline operation fails, report the exact failure and stop. If it succeeds, report the evidence and wait for approval. Do not proceed to Task 1 without explicit approval.
