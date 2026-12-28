# onboard: system design and implementation guide

Status: proposal. Nothing described here is built yet. Where something has not been tested, this document says so.

Readers: the maintainer, the research partner, OpenCode, and any other assistant asked to review the design.

This version replaces the earlier descriptions. The main change is that one website now holds **many projects**, and each project holds **many boards, organised in folders**. The earlier design had a single flat list of boards, which was wrong for how onboard will really be used.

---

## Part 1. The idea

### 1.1 One sentence

onboard keeps engineering diagrams in an ordinary folder, gives them a real history through Git, and publishes all your projects as one browsable website on GitHub Pages.

### 1.2 The picture to hold in your head

Think of a bookshelf.

The **workspace** is the whole shelf. It is one Git repository, and it becomes one website.

A **project** is one book on the shelf, such as a campus network, a hospital queue system or a compiler assignment.

A **folder** is a chapter inside a book, such as the UML chapter.

A **board** is one drawing in that chapter.

So a finished site might look like this to a visitor:

```text
My Engineering Boards
  Campus Network
    Problem
    Solution
    Design
    UML
      Class diagram: inventory
      Class diagram: authentication
      Sequence diagram: login
  Hospital Queue
    Problem
    Architecture
    UML
      Class diagram: queue
```

Every one of those lines at the deepest level is a separate Draw.io file with its own history.

### 1.3 What we borrow and what we build

Draw.io draws. Git remembers. GitHub stores and hosts. We do not rebuild any of them.

We build the parts between them: how projects and boards are organised, how a diagram is saved without being damaged, how two people avoid destroying each other's work, how the website is produced, and a command line and browser interface that make all this feel like one tool.

---

## Part 2. The most important decision: how many repositories

Everything else follows from this, so it comes first.

### 2.1 The three options

**Option A: one repository holds every project.** The workspace repository has a `projects` folder. One publishing job builds one website containing all of them.

**Option B: one repository per project.** Each project becomes its own site at its own address. A separate index site would have to link them together.

**Option C: a central site that collects from many repositories.** Each project has its own repository, and a central job downloads them all and builds one site.

### 2.2 The decision

**We choose option A.**

It gives exactly what was asked for: one address, many version controlled projects, many boards in each. It needs one login, one publishing job and one clone. A teammate gets everything with one command.

Option B makes the user manage many repositories and leaves them without a single home page. Option C sounds attractive but requires one repository's job to read others, which brings access tokens, partial failures and the question of when the central site should rebuild. That is a lot of machinery for a first version.

### 2.3 What option A costs, stated honestly

You should know these before accepting it.

**Access is all or nothing.** Anyone who can push to the repository can change any project in it. There is no "Ben may only edit the hospital project".

**Visibility is all or nothing.** If the repository is public, every project in it is readable there.

**Size is shared.** GitHub recommends that a Pages source repository stay under 1 GB, the published site may be no larger than 1 GB, a deployment times out after 10 minutes, and there is a soft bandwidth limit of 100 GB per month. Diagrams are small text files, so this is comfortable unless many large images are embedded.

**One broken file can block publishing** for everything, as explained in Part 10.

The escape route is simple. A group of projects that needs different people or different privacy becomes **a second workspace**, with its own repository and address. onboard should allow you to have several workspaces on one machine from the start. It just does not join them into one site.

### 2.4 The web address

GitHub allows one user or organisation site for each account. If the repository is named `yourname.github.io`, the site lives at the root of that address. If it has another name, such as `boards`, the site lives at `yourname.github.io/boards/`.

If your root site is already used for something else, such as a portfolio, use the second form. onboard must work with both, so the viewer uses relative addresses and never assumes it is at the root.

A GitHub organisation has its own site, so a team can have `teamname.github.io` as a shared shelf.

On a free plan, Pages works from public repositories only. Private source repositories need a paid plan, and a private repository still does not by itself mean a private website.

---

## Part 3. Projects, folders and boards on disk

### 3.1 The layout

```text
my-boards/                          the workspace (one Git repository)
  onboard.toml                      workspace settings
  .gitattributes                    diagram merge rule
  .gitignore
  .github/workflows/publish.yml     how the site is built
  .onboard/                         local only, never committed
  projects/
    campus-network/
      project.toml                  title and description
      problem.drawio
      problem.board.toml
      solution.drawio
      solution.board.toml
      design.drawio
      design.board.toml
      uml/
        folder.toml                 optional title and order
        inventory-classes.drawio
        inventory-classes.board.toml
        auth-classes.drawio
        auth-classes.board.toml
        login-sequence.drawio
        login-sequence.board.toml
    hospital-queue/
      project.toml
      ...
```

### 3.2 Rules of the layout

1. A directory directly under `projects/` that contains `project.toml` is a project.
2. A directory inside a project is a folder. It needs no registration.
3. A board is a pair of files with the same base name: `name.drawio` and `name.board.toml`.
4. Folders may be nested. We limit the depth to four levels inside a project, so that addresses and menus stay readable. This limit is easy to raise and hard to lower.
5. Git does not record empty directories. A folder therefore exists for your teammates only once it holds a board or a `folder.toml`. `onboard folder new` writes the `folder.toml` so that the folder survives.

### 3.3 Why there is no central list

It is tempting to keep one file that lists every project and every board. We deliberately do not.

Suppose Ada adds a board to the campus project while Ben adds one to the hospital project. With a central list, both edit the same file and can get a conflict, although their work has nothing in common. With no list, they touch completely different files and Git combines them without trouble.

The directories **are** the list. onboard reads them whenever it needs to. For a few hundred boards this is fast enough, and if it ever is not, we will measure it and add a local cache that can be deleted at any time.

### 3.4 The settings files

The workspace file:

```toml
format_version = 1
id = "w-8d2kq7xa"
name = "my-boards"
site_title = "My Engineering Boards"
```

A project file:

```toml
format_version = 1
id = "p-3mfa91tc"
title = "Campus Network"
summary = "Design of a school network"
order = 10
```

A board file:

```toml
format_version = 1
id = "b-7f3k9q2m"
title = "Problem statement"
kind = "drawio"
published = false
order = 10
```

`format_version` lets a future onboard recognise old files. If onboard meets a version it does not understand, it refuses to write and tells the user to upgrade.

`kind` has one value today. It leaves room for written documents later without guessing what they will look like.

`order` controls the position in menus. We count in tens so that something can be placed between two items without renumbering everything. Items with equal numbers are sorted by name.

### 3.5 Names and identifiers are different things

Every project and board has two ways of being identified.

The **path** is for people: `campus-network/uml/auth-classes`. It is what you type and what you read.

The **ID** is for the machine: `b-7f3k9q2m`. It is random, created once, and never changed. It survives renaming and moving.

Why both? If identity came from the path, moving a board into the UML folder would turn it into a different board, and every link to it would break. If people had to type random IDs, the tool would be unpleasant.

IDs are random rather than counted, because two people working offline would both create "board number 5".

Rules for path names: lower case letters, digits and hyphens. No spaces, no dots at the start, nothing that means "go up a folder". Titles can contain anything. Lower case only matters because some file systems treat `Design` and `design` as the same file while others do not.

`onboard board import "~/Downloads/My Final Design (2).drawio"` therefore suggests the name `my-final-design-2` and keeps the original wording as the title.

### 3.6 Boards and Draw.io pages are not the same

One Draw.io file can already contain several pages, shown as tabs. So there are two ways to group drawings.

Use **pages inside one board** when the drawings always change together and are read together, such as three zoom levels of one network.

Use **separate boards** when the drawings have their own history, can be edited by different people, or may be published separately, such as Problem, Solution and Design.

The second is the default advice, because conflicts happen per file. Two people editing different pages of the same file still collide. The editor and viewer must support pages, but onboard treats one file as one unit.

### 3.7 Project templates

Creating the same structure by hand every time is tedious, so:

```text
onboard project new campus-network --template engineering
```

creates `problem`, `solution`, `design` and a `uml` folder. A `blank` template creates only the project. Templates are a convenience at creation time. Nothing later depends on a project keeping that shape.

For version one the templates are built into the program. User defined templates can come later if someone asks.

---

## Part 4. The commands

Commands address things by path. These are proposals.

```text
onboard init my-boards
onboard status
onboard check

onboard project new campus-network --template engineering
onboard project list
onboard project rename campus-network school-network

onboard folder new school-network/uml/use-cases

onboard board new school-network/uml/use-cases/enrolment
onboard board import ~/old.drawio school-network/design
onboard board list school-network
onboard board move school-network/design school-network/architecture/design
onboard board remove school-network/old-idea

onboard open
onboard open school-network/uml/auth-classes

onboard commit school-network -m "Add authentication classes"
onboard log school-network
onboard log school-network/design
onboard restore school-network/design --revision a81c902
onboard tag school-network v1

onboard remote create
onboard clone owner/my-boards
onboard pull
onboard push
onboard resolve

onboard publish school-network/design
onboard publish school-network
onboard unpublish school-network/problem
```

Behaviour worth spelling out:

**Removing** a board or project asks for confirmation. It refuses if there are uncommitted changes, unless you pass an explicit flag. Once committed, a removed board can be restored from history.

**Importing** copies the file. The original is never moved or changed.

**Moving and renaming** move both files of a board together and keep the ID.

**`check`** looks for a diagram without its description file, a description without its diagram, broken XML, duplicate IDs, illegal names and unsupported format versions. A common real case is someone dragging a `.drawio` file into the folder by hand. `check` reports it and offers to adopt it. Another is copying a board's two files to make a new one, which duplicates the ID. `check` offers to give the copy a new ID.

---

## Part 5. Inside the program

### 5.1 One package, clear modules

```text
src/
  main.rs          reads arguments, prints results, sets exit codes
  lib.rs           the library that does the work
  error.rs         named kinds of failure
  names.rs         path rules and ID creation
  workspace.rs     find, create and read a workspace
  project.rs       projects and folders
  board.rs         import, read, save, move, remove
  catalog.rs       walks the folders and builds the tree
  git.rs           runs Git and interprets the answers
  sync.rs          decides what is safe, handles conflicts
  github.rs        runs gh
  serve.rs         local web server
  publish.rs       builds the public site files
web/
  editor/          sidebar plus Draw.io frame
  viewer/          public read only site
```

`catalog.rs` is the new heart of this version. It walks `projects/` once and returns a tree of projects, folders and boards. The `board list` command, the local sidebar, `check` and the publisher all use it. There is one definition of what exists.

### 5.2 Rules for the code

`main.rs` contains no business rules. The browser and the command line call the same library functions.

External programs receive a list of arguments. We never build a shell command by joining strings.

The library returns typed errors. A message to the user says what failed, whether their work is safe, and what to do next.

We start without asynchronous Rust. Libraries we expect to need are `clap` for arguments, `serde` and `toml` for files, and a small HTTP server library. Each new dependency needs a stated reason.

The web pages are plain TypeScript built with Vite. The sidebar is a tree with expand and collapse, which does not require a framework. If the interface grows past what is comfortable, we revisit React.

---

## Part 6. Editing

### 6.1 Opening

`onboard open` starts a server on your own machine and opens the browser. You see a sidebar with every project, its folders and its boards, and an empty area. Selecting a board loads it into Draw.io. `onboard open school-network/design` goes straight there.

### 6.2 The conversation with Draw.io

Draw.io has an embed mode: it runs inside a frame on our page, and the two exchange messages.

1. Draw.io says it is ready.
2. Our page asks the server for the board by ID.
3. The server replies with the XML and a fingerprint of the file.
4. Our page tells Draw.io to load it.
5. When you save, Draw.io returns the XML.
6. Our page sends it to the server with the old fingerprint.
7. Only after the server confirms the write do we tell Draw.io that the board is saved.

We use a pinned, unmodified Draw.io release, downloaded during setup and verified. We do not fork it. Whether editing works fully with the network off is **not yet verified** and is the first experiment.

### 6.3 Switching boards

This is new with many boards and easy to get wrong. If you click another board while the current one has unsaved changes, the page must ask: save, discard or stay. It must never quietly replace the diagram. The same applies when closing the tab.

### 6.4 Saving safely

The server compares the old fingerprint with the file on disk. If they differ, something else changed it, such as a pull in another terminal, and the save is refused. Your version can be kept as a copy.

If they match, the server checks that the content is a valid diagram, writes a temporary file in the same folder, flushes it, and renames it over the original. A crash should leave the old or the new version, not a mixture.

### 6.5 Protecting the local server

A server on your machine can be targeted by other web pages open in your browser. So:

* It listens only on `127.0.0.1`.
* It requires a random secret for each session.
* It checks the requested host name and the origin of requests.
* The browser names boards by ID only, never by file path.
* Symbolic links that lead outside the workspace are refused.
* It stops when you stop the command.

---

## Part 7. History with many projects

### 7.1 One repository, one timeline

All projects share one Git history. A commit is a snapshot of the whole workspace. That is not a problem, because Git can show history for any folder or file.

`onboard log school-network` shows the commits that touched that project. `onboard log school-network/design` shows the life of one board.

### 7.2 Committing one project at a time

`onboard commit school-network -m "..."` records only that project's changes and starts the message with the project name. If the hospital project has half finished work, it stays uncommitted. `onboard commit --all` exists for the times you mean everything.

### 7.3 Push sends every commit

This point surprises people. You commit by project, but **push sends all commits on the branch**. If you committed hospital work yesterday and campus work today, pushing sends both. Git has no notion of pushing one folder.

So `onboard push` lists what it is about to send, grouped by project, before sending. If something must not be shared yet, do not commit it yet.

### 7.4 Versions of a project

`onboard tag school-network v1` creates a Git tag named `school-network/v1`. It marks the state of the project at a moment, such as "what we submitted". You can restore from a tag later. Browsing old tagged versions on the website is a later feature.

### 7.5 Restoring

Restoring brings an earlier version of a board, or a whole project, into your folder as a new, uncommitted change. History is not rewritten. A deleted board can be brought back the same way, with both of its files and its original ID.

Renamed files are a subtlety. Git does not record renames as such. It recognises them from similar content, so the history view across a move needs testing.

---

## Part 8. Working with other people

### 8.1 The merge rule for diagrams

The workspace contains:

```text
*.drawio -text -merge
```

This tells Git not to combine diagram files line by line. In a small test with Git 2.43, two people changed different lines of the same file. Git reported a conflict, left the local version intact and kept all three versions available, and aborting the merge restored a clean state.

Why so strict? Two edits can look unrelated in XML and still produce nonsense, such as a connector attached to a shape that the other person deleted.

### 8.2 What each situation does

| Ada does | Ben does | Result |
|---|---|---|
| Edits campus design | Edits hospital design | Combined automatically |
| Adds a board | Adds a different board | Combined automatically |
| Edits campus design | Edits campus design | Conflict, a person chooses |
| Creates a board at `uml/users` | Creates a board at `uml/users` | Conflict, offer to keep both under two names |
| Moves a board | Edits the same board | Must be tested, the goal is to carry the edit to the new place |
| Deletes a board | Edits the same board | Conflict, a person chooses |

Each row becomes an automated test. Until the test passes, the row is a goal and not a fact.

### 8.3 Pull

Pull requires a clean workspace. It fetches, compares and then either moves forward, combines changes, or stops with a list of the conflicting boards, named by project and title rather than by raw file path.

### 8.4 Resolve

For each conflicting board you choose:

* **Keep mine.**
* **Keep theirs.**
* **Keep both.** Theirs becomes a new board beside yours, with a new ID, so that you can open both and copy across by hand.

You can also abandon the whole pull and return to where you were.

### 8.5 A quiet publishing risk after merging

Suppose Ben marks a board as public, while Ada, who has not seen that, adds internal server addresses to the same board. Ben changed the description file and Ada changed the diagram. Git combines them cleanly, and Ada's details are now headed for the website.

So after a pull, and again before a push, onboard lists the **public boards whose content has changed**, so that a human looks at them.

---

## Part 9. Deciding what is public

Every board has `published = false` when created. Nothing reaches the site by accident.

`onboard publish school-network/design` marks one board. `onboard publish school-network` marks every board the project contains **at that moment**. A board added later starts private again.

A project appears on the site only if at least one of its boards is public. Its title, summary and the names of the folders leading to public boards become visible.

Marking sends nothing. The site changes after a commit and a push.

Two warnings belong in the README:

1. Unpublished does not mean secret. In a public repository anyone can read every file and its history.
2. Unpublishing removes a board from the next build of the site. It does not remove it from the Git history or from copies people already made.

---

## Part 10. Building and viewing the website

### 10.1 The publishing job

A push to the main branch starts a GitHub Actions job in the workspace repository:

1. Check out the commit.
2. Download a specific release of the onboard viewer and publisher, and verify its checksum.
3. Run the publisher, which uses the same `catalog` code as your machine.
4. Validate every public board.
5. Copy only public boards into the output.
6. Write the manifest.
7. Deploy to Pages.

The whole site is rebuilt each time. That is simple and fast enough at this size.

If any public board is invalid, the job **fails** and the previously published site stays online. Quietly skipping a board would be worse, because a visitor would see a site that looks complete and is not. The cost is that a broken board in one project delays updates for all, so `commit` runs `check` first to catch it on your machine.

A practical consequence: publishing depends on onboard having a released version that the job can download. That release must exist before the publishing milestone can be finished.

### 10.2 The manifest

The manifest is generated, never edited by hand:

```json
{
  "formatVersion": 1,
  "title": "My Engineering Boards",
  "commit": "a81c902",
  "projects": [
    {
      "id": "p-3mfa91tc",
      "slug": "campus-network",
      "title": "Campus Network",
      "children": [
        { "type": "board", "id": "b-7f3k9q2m", "slug": "problem",
          "title": "Problem statement", "file": "data/b-7f3k9q2m.drawio" },
        { "type": "folder", "slug": "uml", "title": "UML", "children": [] }
      ]
    }
  ]
}
```

Published files are named by ID, so that the public site does not depend on your folder names for loading.

### 10.3 Addresses on the site

A static host serves files and cannot invent pages for addresses that do not exist. So the viewer puts the location after a `#`:

```text
.../#/campus-network/uml/auth-classes      readable
.../#/b/b-7f3k9q2m                         permanent
```

The readable link is pleasant to share but breaks if the board moves. The permanent link survives. The viewer offers a "copy permanent link" button.

### 10.4 What the visitor sees

A home page listing projects with their summaries. A project view with a sidebar of folders and boards. A diagram area with zoom, page tabs and a fit to screen button. The commit the site was built from. No editing, no login.

Only the selected diagram is downloaded. It must be usable on a phone.

Search and thumbnail previews are good later features. Version one does not have them.

A diagram from someone else is untrusted input, since it can contain links and formatted text. We keep the viewer's protections on, restrict what the page may load, and update the pinned Draw.io version deliberately.

---

## Part 11. Connecting to GitHub

onboard stores no password or token. You run `gh auth login` once.

`onboard remote create` asks for the repository name and visibility, shows the resulting web address, and then creates the repository, connects it, pushes and enables Pages. It reports each step. Running it again after a failure continues from where it stopped and never creates a second repository.

`onboard status` reports separately: uncommitted changes by project, commits not yet pushed, whether the remote could be checked, and whether the last deployment succeeded. A successful push is not a successful deployment.

---

## Part 12. Following one story from start to finish

1. You run `onboard init my-boards`. A folder and a Git repository appear. No network is needed.
2. You run `onboard project new campus-network --template engineering`. Four starting points appear: problem, solution, design and a UML folder.
3. You run `onboard open`. The sidebar shows the project. You draw the problem on the problem board and save. The file on disk changes. Nothing is committed.
4. You import last week's sketch with `onboard board import`.
5. You run `onboard commit campus-network -m "Describe the problem"`.
6. You start a second project for a hospital queue. Its history does not mix with the first when you view logs.
7. You run `onboard publish campus-network/problem`, commit again, then `onboard remote create`.
8. GitHub builds the site. It shows one project with one board. The hospital project is absent from the site, although it is visible in a public repository.
9. A teammate runs `onboard clone`, edits a UML board, commits and pushes.
10. You run `onboard pull`. If you touched other boards, it combines. If you touched that one, `onboard resolve` walks you through it.

---

## Part 13. When things go wrong

| Situation | What onboard must do |
|---|---|
| No internet while editing | Carry on. Only remote commands fail, with a clear reason |
| Push fails halfway | Keep local commits, report that nothing is confirmed, allow a retry |
| Crash during save | Leave a complete old or new file |
| Board changed on disk while open | Refuse to overwrite, offer a copy |
| Switching boards with unsaved work | Ask first |
| Repository created but Pages setup fails | Report partial success, resume on retry |
| Deployment fails after a push | Say so, the old site is still the live one |
| Hand copied files with duplicate ID | `check` detects and repairs on request |
| Newer format than the program knows | Refuse to write, ask to upgrade |
| Path that tries to leave the workspace | Refuse |

---

## Part 14. Testing

**Unit tests** cover names, IDs, tree building, publish selection and manifest generation.

**Integration tests** use temporary folders and real Git, with two clones of one workspace, and cover every row of the table in Part 8.

**Browser checks** cover load, save, reload, page tabs, switching boards and offline use.

**Publication tests** confirm that private boards are absent from the output, that a broken public board fails the build, and that the site works both at the root and under `/boards/`.

A feature is done when its behaviour has been observed, including at least one failure.

---

## Part 15. Building it

### 15.1 Your machine

Kali with zsh. Git, `gh`, the basic C build tools, Rust through rustup, Node and npm. No desktop framework libraries yet. A Makefile offers `setup`, `build`, `test` and `check`. A clean Ubuntu job on GitHub builds and tests every change.

`onboard` is already taken on crates.io. Keep the project and command name, and use `onboard-cli` as the package name, which was free when checked on 28 December 2026.

### 15.2 Milestones

| Step | Build | Done when |
|---|---|---|
| 0 | Draw.io experiment | Load, save and reload work with the network off |
| 1 | `init`, `check`, names and IDs | Bad names and duplicate IDs are refused |
| 2 | Projects, folders, boards, catalog | The tree in Part 1 can be created and listed |
| 3 | Server, sidebar, editor, safe save | Switching boards never loses work |
| 4 | Commit, log, restore, tag | History works per project and per board |
| 5 | Clone, pull, push, resolve | Every row in Part 8 has a passing test |
| 6 | Remote creation | A retry after failure behaves correctly |
| 7 | Publisher and viewer | Two projects show on one site, private boards do not |
| 8 | A stranger's trial | Someone else completes the journey from the README |

Desktop window, documents and whiteboards, old version browsing, search, thumbnails and live collaboration all come after step 8.

### 15.3 Who does what

The **maintainer** decides, approves risky commands, tests by hand and merges.

The **research partner** answers risky questions with small experiments: offline embedding, viewer behaviour with multiple pages, licence and trademark conditions for what we ship, Git behaviour on moves, and later whether BlockSuite can be used on its own.

**Claude** helps design, writes task briefs and reviews what is pasted into the chat. It does not have access to your terminal from that chat.

**OpenCode** reads the repository, plans, edits and tests in your terminal, one task at a time.

**ChatGPT** or any second reviewer is asked to find where this design loses work or assumes too much. Disagreements are settled by experiments and official documentation.

### 15.4 Starting rules for `AGENTS.md`

```markdown
# Rules for agents working on onboard

- Read docs/design.md and the current task before changing anything.
- Do one task. Propose a plan first.
- Do not add a dependency without giving the reason.
- Ask before git push, gh, sudo, rm, or installing anything.
- Never touch files outside this repository.
- Put rules in the library, not in main.rs or in the web pages.
- Never claim a test passed unless you ran it. Say what you did not check.
- If the design seems wrong, stop and explain. Do not change it silently.
- Write complete sentences in documentation.
```

These are instructions, not enforcement. Set OpenCode's permission settings as well, in the format that matches your installed version.

### 15.5 The first task brief

```markdown
Task 0: prove Draw.io embed mode works for onboard.

Goal: in experiments/embed/, a small local page that loads a pinned
Draw.io release in a frame, loads a sample diagram, receives the XML
on save, writes it to disk, and loads it again.

Also try: a file with two pages, and switching between two files with
unsaved changes.

Out of scope: Rust design, styling, Git, GitHub.

Done when: all of the above works with the network disconnected, or
you can show exactly what does not.

Report: the Draw.io version used, the messages exchanged, any request
that tried to leave the machine, and what was not tested.
```

The experiment may use a tiny throwaway server in any convenient language. It is not the start of the real code.

---

## Part 16. Decisions to confirm

| Decision | Proposal | Revisit when |
|---|---|---|
| Repositories | One workspace, many projects | A project needs different people or privacy |
| Editing | In the browser first | The workflow is stable and a window is wanted |
| Board storage | Diagram plus description file | Never without a migration |
| Publishing default | Private | Unlikely |
| Folder depth | Four levels | Real users hit it |
| Broken public board | Fail the whole build | It becomes a frequent nuisance |
| Name | onboard, package `onboard-cli` | Before the first release |
| Licence | Apache 2.0, to be confirmed | After the licence research |

---

## Sources

* GitHub Pages limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
* Draw.io developer wiki: https://github.com/jgraph/drawio/wiki

---

## Part 17. Review decisions and implementation guardrails

This review preserves the architecture above. It adds acceptance criteria and identifies open questions. It does not claim that untested behaviour works. The maintainer approves changes to the design before implementation.

### 17.1 Decisions to retain

* One workspace is one repository and one published site. Projects and folders live inside it. Separate workspaces handle different access requirements.
* A board consists of a Draw.io file and its metadata. IDs remain stable across moves. Paths remain readable. The catalog derives the tree from disk.
* Rust owns application rules and persistence. TypeScript owns the browser interfaces, built with Vite. Do not hand-build the application in plain HTML or CSS. Use only the minimal host markup and necessary styling that the chosen TypeScript tooling requires. Do not introduce a UI framework without approval.
* Draw.io provides the editor. Git provides history. GitHub Pages hosts the generated viewer. Do not replace these with custom implementations.
* Start with the browser, synchronous Rust and a single package. Add dependencies only with a concrete reason. Desktop packaging, live collaboration and other deferred features remain out of scope.
* Task 0 is an experiment. Do not begin production implementation until the maintainer reviews its evidence and approves the next task.

### 17.2 Collaboration and data integrity

The conflict matrix in Part 8 is a set of required tests, not a guarantee of Git behaviour. Test move versus edit, delete versus edit, simultaneous creation and conflicting metadata with real temporary repositories and two clones. Record the Git version and actual result. Never silently resolve a diagram conflict. Keep both sides recoverable before offering a choice.

A project commit must not include unrelated staged changes. Define and test how existing staged changes are handled before implementing commit. If isolation cannot be guaranteed, stop and explain rather than changing the index silently. A push sends branch commits, not one project. Show the outgoing commits and affected projects before asking for approval.

A save must compare the fingerprint with the current file, validate the diagram, and use a same-directory temporary file and replacement. Test stale fingerprints and interrupted writes. Do not claim crash durability beyond what the platform and tests establish. Preserve the editor buffer on a failed save. Switching boards must offer save, discard or stay when dirty. Browser close handling is best effort and must be tested.

### 17.3 Publication boundaries

The default is unpublished. A project publication action affects only boards present at that time. A public repository exposes unpublished files and history. Unpublishing does not erase history. A clean Git merge can still combine a publication flag with changed content. List changed public boards after pull and before push for human review.

Generate the site from the checked-out commit, not from uncommitted local files. Validate public boards before deployment. A failed build must not replace the last successful site. Verify this with a deployment test. Distinguish local commit, remote push and successful deployment in status output. Test both root and repository-subpath hosting.

### 17.4 Questions that require evidence

* Verify the pinned Draw.io release, its distribution terms, required notices and offline behaviour before choosing what to ship. Record the version, source and checksum. Do not assume that embedding a hosted editor provides offline operation.
* Verify multi-page load, save and viewing, message ordering and unsaved board switching. Document what the editor actually sends and receives.
* Verify Git rename and conflict behaviour, including the paired metadata file and stable IDs. If the desired behaviour is not automatic, document the manual recovery path.
* Confirm the release and packaging plan, name availability and licence before the first release. The earlier availability check is dated, not a permanent guarantee.
* Confirm Pages deployment and visibility constraints against current official documentation before implementing remote setup.

### 17.5 Acceptance and reporting

Each task needs a small plan, explicit scope, tests and a report of actual results. Separate observed facts, assumptions and untested behaviour. Include commands run, failures, files changed and remaining risks. Stop on a design conflict or an unsafe operation. Never silently change a core choice to make a test pass.

The maintainer approves risky commands, reviews the evidence and decides whether to proceed. The research partner investigates unresolved questions. OpenCode implements one approved task at a time. The design remains the reference; agent instructions govern execution.
