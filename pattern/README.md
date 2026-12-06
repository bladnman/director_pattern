# Director Pattern package

**The pattern is the [starter](starter/README.md):** a Project Director with
bounded workers, a small install and an explicit bounded learning review. Ordinary
notes and assets may already exist in the project; a conflicting startup file or
tracker needs reviewed integration.

The installer writes two things into the project's AGENTS.md: a managed Director
block (the role gate, the Director's every-turn duties, the first-reply check, the
recovery steps and the read rules) and, below it, a project-owned settings section
(check command, guard files, roster). Detail sits on seven cards in
`.director/cards/`, each read before the action the block names; workers read
`.director/WORKER.md`. The block's source is
[starter/agents/block.md](starter/agents/block.md); it is installer input, not
payload.

```sh
python3 pattern/starter/install.py plan --target /path/to/project
python3 pattern/starter/install.py install --target /path/to/project
```

Only the starter manifest, the Director block and the project section are selected
for that operation. Its source guides and installer are not startup payload. Its
portable role guidance and POSIX local helper have separate limits; see its guide
for exact runtime prerequisites, reversal, privacy, pending review and actual-host
verification boundaries.

**Updating an installation:** begin in the project's own conversation with
"update director pattern" and follow its installed update pointer. An update swaps
the Director block and the payload files whole for one pinned published revision and
leaves project-owned files alone. If that pointer
is absent or unusable, resolve published `main` to one exact commit and read its
[update guide](starter/payload/UPDATES.md) in staging. Steps that depend on the
revision an installation comes from are in the
[migration notes](starter/MIGRATIONS.md) of that same pinned revision, read only
during an update. Do not copy the starter over a project on the engine layout (no
Director block; its startup hook reads `.director/PATTERN.md`) or over a mature
template; for those a starter revision is not an update. A project with the
Director block is a starter installation and updates normally, whatever sits under
`.director/engine/tools/`.

**Recognizing an installation:** every starter installation has one marked
Director block in its AGENTS.md (between `<!-- director-starter:2 -->` and
`<!-- /director-starter:2 -->`, or a project's own `director-pattern:start` /
`director-pattern:end` pair). Outside tools should key on that block. The install
record `.director/install.json` is a secondary signal, present after a fresh install
or any update from 3.18 on; a generated project writes
`.director/receipts/RECEIPT_setup.json` instead. Do not key on any other file under
`.director/`.

Use [INSTALL.md](INSTALL.md) to choose between a fresh install, an update and
reviewed integration. No repository history, tests, private conversations or
authoring instructions belong in the runtime payload. No source guide itself
confers installation or release authority.
