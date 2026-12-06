# Select a Director Pattern installation

For a **new project**, including one with ordinary meeting notes/assets but no
conflicting startup/tracker, follow the [starter](starter/README.md). Its stdlib
installer plans, measures, installs and safely rolls back the manifested payload.
It performs no network/dependency-manager operation. The local helper requires
POSIX `fcntl`; unsupported hosts fail with guidance.

For a project with an **installed starter** (the Director block in its AGENTS.md
and a starter receipt under `.director/`), update from that project's own
conversation under its [update guide](starter/payload/UPDATES.md), with the pinned
revision's [migration notes](starter/MIGRATIONS.md). An update is a reviewed
operation, never a reinstall: it swaps the managed files for the pinned published
ones and leaves project-owned files alone. The receipt is normally the install
record `.director/install.json`. Files under `.director/engine/tools/` do not change
this: a project generated from a template keeps its request-store backend there.

For a project on the **engine layout** (no Director block; its startup hook reads
`.director/PATTERN.md`, which routes to the engine's files such as
`.director/engine/DIRECTOR.md`), a new starter revision is not an update. Stop: do
not copy the starter payload over it. The last engine files are in Git history at
commit `d6bf26c`. Moving to the starter is the reviewed integration below, and the
owner decides it; the migration notes' entry "From the engine layout" says how to
tell the two apart, what to report and how to quiet the update notice.

The installer refuses, and writes nothing, when the target already holds any of
`.director`, `.producer`, `.team`, `.program`, `requests`, `AGENTS.md` or
`CLAUDE.md`. It recognizes no other startup file or tracker. For those seven
names, and for any other tracker or startup instructions the project keeps: stop and
integrate by review, with backups and exact authority preservation. Existing
trackers, project policy, private data and local roles stay authoritative.
Removal/update authority is separate from reading a guide; preserve unfinished work
and exact history.
