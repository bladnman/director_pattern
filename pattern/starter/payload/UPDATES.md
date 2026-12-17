# Update the Director Pattern without replacing the project

An installation has two parts. The **engine** is the marked Director block in
AGENTS.md and every file the manifest's `payload` lists under `.director/`, apart
from seeds and held files (swap steps 2 and 3). Each is the published bytes: an
update replaces it whole, and nobody edits it locally. The rest is the
**project's**: seeds and held files, the `director-project` section,
`.director/LOCAL.md`, PROJECT and other guards, roles, adapters, config, the request
store, exact sources, receipts and backups. An update leaves those files alone,
except where a step below or a migration entry says otherwise. Project values live on
the section's lines and project rules in LOCAL.md, so no pattern file needs a local
edit.

Published [GitHub main](https://github.com/bladnman/director_pattern) is the upstream
source of truth. This project's Director, or an agent it authorizes within this
project, performs an update in this project's own conversation on an explicit
request or recorded project-scoped standing authorization; when no working Director
exists here, an agent the user directs in this project's own conversation performs
it. Before dispatching an update, the Director reads "Who updates, and when to
review", which also has the one outside case. The fresh installer
refuses an existing installation; never rerun it as an overwrite. A version or schema
change is not permission to migrate a canonical store.

## The swap

**With the update tool.** When `.director/update.py` is installed, it does the file
work of these steps and treats the incoming revision as data. After step 1, run
`python3 .director/update.py plan --source <staging> --pin <SHA>` and read the
result: each file set aside, each held file with the section line that held it
(overrule a wrong reading with `--hold` or `--no-hold`), each applicable migration
and whether it needs judgment, every dependency hit, and each section line whose
`--receipt` it will switch to `.director/install.json` (`section_changes`; leave those
lines for `apply`). Fix each hit where this project's authority allows and report the
rest, and do by hand each migration step that needs judgment. Rerun `plan` after your
fixes, then run `apply` with the same arguments and the new `plan_sha256`: it does
steps 2 to 4, 6, 8 and 9 and the listed section switches, restoring on a failed check,
and refuses a plan that changed since you read it. Steps 1, 10 and 11, the fixes of
step 5 and the judgment of step 7 stay yours ("The update tool").

Do these steps in order. Paths are project-relative; "the pinned source" is the
staging copy from step 1.

1. **Pin.** Resolve published `main` to one full commit SHA, fetch that exact commit
   into temporary staging, with the history an applicable entry needs to read earlier
   published bytes, and confirm the staged tree is that commit. Never combine files
   from a changing `main`, and never run fetched code as an installer. From the
   pinned source read `pattern/starter/manifest.json`, `pattern/starter/hashes.json`
   and each entry of `pattern/starter/MIGRATIONS.md` that applies to this
   installation's starting revision: the `starter_revision` in the record the check
   command reads (at its top level, otherwise under its `source`, where a generated
   project's setup receipt records it), otherwise in `.director/install.json`. An
   entry says where its steps fall among these; an entry that says stop ends the
   update. If the manifest's `state_schema` or `state_format` differs from this
   project's config, read "Store and schema changes" before going on. If the
   installation already holds the pinned revision and step 3 would change nothing,
   report that and stop.
2. **Back up.** Create a unique dated folder under `.director/backups/` and copy into
   it, under their original paths, AGENTS.md, `.director/install.json` and every file
   this update will change or delete, and note each file it will create. Verify the
   copies by SHA-256. Install each missing seed (the manifest's `seed` list, such as
   `.director/.gitignore`) first, so backups stay local; a seed is the project's once
   installed, and the swap never replaces it.
3. **Classify and replace.** First read the section's `Request store`,
   `Learning command` and `Update check` lines and `.director/config.json`, and
   identify the configured mode, the canonical tracker and any local adapters. A
   **held** file is the project's: never installed, replaced or set aside, and
   listed under `held` in the record. The bundled store files (`requests.py`,
   `request_store.py`, `API.md`, `RECORDS.md`, `TOOLING.md`) are held only when the
   `Request store` line names another store, another writer for the store (a helper
   other than `.director/requests.py`), or manuals in place of the bundled `API.md`,
   `RECORDS.md` and `TOOLING.md`. Naming the bundled store, its helper, its config or
   its manuals, a project rule for using it, an extra manual, or a read-only archive
   of an old tracker holds nothing. With no `Request store` line, they are not held
   when `.director/config.json` declares the bundled store and this step finds no
   other writer or tracker; otherwise hold them and report it.
   `canonical_learning.py` is held when the `Learning command` line names another
   helper, and `update_check.py` when the `Update check` line does. Naming a payload
   path in a command does not hold it, and a file the check hashes (WORKER.md,
   OPERATIONS.md, `startup_check.py` and the cards) is never held. For each other
   path in the incoming `payload` that is not a seed, hash the installed
   `.director/<path>`:
   - missing, or equal to a hash `hashes.json` lists for that path under any revision,
     or to the hash `.director/install.json` records for it: **upstream**. Replace it
     with the incoming bytes.
   - anything else: **a local edit**. Set it aside: its bytes are already in the
     backup; note its path for the record and the report; then replace it with the
     incoming bytes ("Set aside a locally edited file").
4. **Delete removed files.** For each path in the manifest's `removed` list that
   exists under `.director/`: if its hash is one `hashes.json` lists for that path,
   delete it. Otherwise it holds project content: leave it in place and report it;
   its owner moves that content to a project-owned file the section lists, then
   deletes it (until then, a check that blocks on it holds the update open). A file
   under `.director/` that neither list names stays in place.
5. **Search for dependencies.** For every path step 4 deleted and every path a
   migration entry removes or renames, search the whole project for references:
   product code, scripts, tests, fixtures, data files, docs, comments, role files,
   saved briefs and templates, not only Director files. Fix each one where this
   project's authority allows, and report the rest with file and line.
6. **Swap the block.** In AGENTS.md (or the hook source the check command selects),
   replace everything from the opening marker line through the closing marker line
   with the incoming `pattern/starter/agents/block.md`, byte for byte. A project that
   uses its own marker pair (`director-pattern:start` / `director-pattern:end`) puts
   its two marker lines in place of the incoming block's first and last lines and
   keeps the text between them byte for byte; the check accepts exactly one marker
   pair. Leave every other byte as it is, the project section included. If the
   installed block matches neither a published block hash (hash it with the standard
   marker lines in place) nor the record's `director_block_sha256`, set its text aside
   like a file, and move the project's own wording from it into the project section
   or the surrounding project text; report anything whose place is unclear. If the
   block lives outside AGENTS.md, CLAUDE.md holds Director text, or the instruction
   file grew, read "Startup files" first.
7. **Apply migrations.** Do the steps of each applicable MIGRATIONS entry that fall
   here, in revision order, under "Pin and inspect the incoming revision".
8. **Write the record.** Replace `.director/install.json` with the install record
   ("The install record and published hashes"); its previous copy is in the backup.
9. **Check.** Run the check command exactly as the project section states it. It must
   report `evidence_matched` and `director_block: unchanged`. Exercise a helper only
   in disposable fixtures, never with dummy requests in the real backlog. If the
   check fails, fix the cause or restore: delete each file this update created that
   still holds the bytes it wrote, put back the previous `install.json` (or delete it
   when there was none), restore from the backup each file this update changed that
   still holds the bytes it wrote, and put back each file it deleted whose path is
   still absent. Leave a file someone else changed since then as it is, and report
   it. A failed or partial update reports the actual state and next action, and is
   not reported finished.
10. **Review only when needed.** If a file was set aside, anything was merged, a
    migration needed judgment, or the store or its schema changed, get the independent
    review ("Who updates, and when to review"). Otherwise the update is finished on
    these checks.
11. **Commit and report.** Commit only under the project's own commit rules, staging
    the update's files by path and naming the previous and new revision; otherwise
    leave the Git index and history untouched. Tell the user the previous and new
    `starter_revision`, each file held, set aside or left in place, each migration
    applied, the dependency findings, the check result and each verification gap
    known before the update that is still open, with its limits. A conversation
    already running, including this one and the subagents it starts, may keep the
    instructions it loaded at its start, so the new block applies from the next new
    conversation.

Project text can restate a pattern rule that the incoming revision states
differently, such as an older rule copied into PROJECT, a role file or a template's
docs. A byte swap cannot catch that. When you meet one, report it to the Director
with file and line; do not keep it silently or rewrite it yourself.

Stop here when every step went cleanly. Read a section below only when a step sends
you there, or for update discovery.

END swap page

## The update tool

`.director/update.py` is the installed copy that runs; it reads the staged source's
manifest, `hashes.json`, MIGRATIONS headings, block and payload as data and never runs
a file from it. In the staging checkout it runs only read-only git queries (the pinned
tree and the pin's ancestry). It never edits LOCAL.md, other project-owned files, the
store or Git. In the project section it makes one change, and only as the plan lists
it under `section_changes`: where the `Check command` or `Update check` line passes
`--receipt` with a path other than `.director/install.json`, it replaces that path with
`.director/install.json` and keeps every other byte of the line, the label, the helper
path and the other arguments included. `apply` writes that switch with the block, in
the same backup, and runs the check with the switched command.

```sh
python3 .director/update.py plan --source <staging> --pin <full SHA> [--text]
python3 .director/update.py apply --source <staging> --pin <full SHA> --plan-sha256 <hash> [--allow-...]
```

Give `apply` the arguments of the plan you read; it recomputes the plan and refuses
one that changed. `source.published` is true only when `--pin` is given, the staged
checkout is at that commit, every file the tool reads has the pinned commit's bytes,
and the pin lies on its remote-tracking `main` where one exists. Three overrides are judgment, recorded under
`overrides`, and keep a plan from being clean: `--hold PATH` and `--no-hold PATH` overrule
step 3's reading for a bundled store file, `canonical_learning.py` or `update_check.py`,
and `--previous-record PATH` names the record the check command read before this update,
once a judgment step has changed that command's line; do such a step, and any other
judgment step that falls before step 9, before `apply`. `--max-hits N` lists more dependency hits, and
`--project ROOT` names the project when the tool runs from elsewhere.

The plan is JSON (`--text` prints a summary): `starting_revision` and where it came
from, `incoming_revision`, `source` (`sha`, `published`), `files` (each `path` with an
`action`: `current`, `upstream-replace`, `missing-install`,
`local-edit-set-aside-replace`, `held`, `seed-present` or `seed-install`), `held` (each
holdable path with the section `line`, the `reading` and whether it is `certain`),
`set_aside`, `removed` (`delete` for published bytes, otherwise `left-in-place`),
`block` (`status`: `current`, `published`, `record-matched` or `edited-set-aside`),
`section_changes` (each `line`, `check` or `update_check`, with its full text `from`
and `to`), `check_command` (the command step 9 runs, after any switch),
`previous_record` (the record the check read before this update),
`migrations` (each applicable entry, `mechanical` or not), `store`, `dependencies`
(`total`, and each hit's file, line and text; `record_hits` counts lines in receipts,
requests and sources, which stay as written; binary files and nested repositories are
listed as not searched; the project is walked only when a path was removed or renamed,
so `dependency-search-incomplete` can arise only then), `overrides`, `already_current`,
`clean`, `reasons`, `notes` and `plan_sha256`.

A plan is clean when `reasons` is empty. Each reason's `code` says what `apply` needs:
`set-aside` and `left-in-place` take `--allow-set-aside` (move a left file's content and
delete it first when the check blocks on it); `migration-judgment`, `migration-undeclared`,
`override-used`, `startup-files`, `older-incoming` and `setup-receipt` (the check reads a
generated project's setup receipt, and switching it to `.director/install.json` drops that
receipt's checks) take `--allow-judgment`, given after doing those steps by hand or
confirming the switch; `dependency-hits` and `dependency-search-incomplete` take
`--allow-dependency-hits`, given after fixing or reporting each hit;
`source-unpublished` takes `--allow-unpublished`; `store-change`,
`held-reading-uncertain` and `check-record` (a stale `--receipt` the tool cannot switch
unambiguously: two lines of that meaning, more than one `--receipt`, or a path not
written exactly once in the line) stop `apply` until the plan changes (an override then
makes it `override-used`); `start-route` and `tool-outdated` (an incoming
manifest key this tool does not know) stop it, and the update runs by hand. This
project's Director may apply with these flags, and step 10's review follows; the
outside swap passes none.

Exit codes: 0, a clean plan, or applied with the check passing (or already current);
1, a plan that is not clean; 2, an input error, nothing changed; 3, `apply` refused,
nothing changed; 4, the check failed and the update was restored; 5, it failed and the
restore left files someone else changed (`restore.left`); 6, `apply` stopped on an
error or interruption and the update was restored; 7, the restore itself failed:
restore by hand from the backup's `UPDATE-BACKUP.json`, which lists the saved, created
and deleted paths. The `apply` result names the
`backup`, the files `created`, `changed` and `deleted`, `section_changed` (the
`section_changes` it wrote), `held`, `set_aside`, `left_in_place`, the `check` result
and `review_required`.

The incoming manifest's `migrations` list declares each MIGRATIONS entry by its exact
`heading`, with `before` (it applies from any lower or unrecorded revision) and
`mechanical: true` only when the swap alone carries it out. The tool treats any other
entry, or one with a key it does not know, as needing judgment.

## Set aside a locally edited file

A managed file that matches no published hash and not its install-record hash holds
a local edit. The swap replaces it: the edited bytes stay in the backup, the
incoming file takes their place, and the report names the file and says
what the edit did, because its behavior is gone until it is moved. Move it where it
belongs, within this update when the project's authority allows, otherwise as the
owner's next step:

- a project value (a path, command, receipt or store manual): the matching line of
  the project section;
- a project rule: `.director/LOCAL.md`, under a heading that names the pattern file it
  adds to, with LOCAL.md listed under the section's "Read before named work";
- a project-owned helper kept at another path: leave it there, project-owned, and
  name its command on the section line that uses it;
- text that only restates an older pattern rule: nothing, since the incoming file
  states the current rule; report it;
- anything whose place is unclear: report it rather than guess.

Moving an edit never weakens a permission or spending policy; do not weaken
permission or spending policy to make an edit fit. When a restriction's authority is
unclear, resolve its provenance with the owner before weakening it. Never edit a
pattern file to put an edit back.

## Who updates, and when to review

Update each installation from its own project, through that project's Director. To
update another project's installation, ask that project's Director (or the agent the
user directs there) to update its Director Pattern in its own conversation, for
example by starting a session there with "update director pattern", then follow its
reports. Start a session in another project only when the user asked for that update,
and carry the user's request with it. If you cannot start a session in that project,
give the user the 🖐️ action to open it and say "update director pattern", then follow
its reports. A template or stencil without its own Director is updated only through
its maintainer's reviewed staging route. If no documented staging route exists,
report the gap; do not edit the template.

**The outside swap.** At the user's request, a session outside a project may run the
swap there when that project's installed `.director/update.py plan` reports a clean
plan: nothing to set aside, no migration that needs judgment, no store or schema
change and no dependency hit. It runs that project's installed tool, `plan` and then
`apply` with the plan's `plan_sha256`, and passes no `--hold`, `--no-hold`,
`--previous-record` or `--allow-` flag. It does not commit: it leaves the result for
the project's Director to review and commit, and tells the user so. Where that tool is
not installed, or its plan is not clean, the update runs in the project's own
conversation as above. A clean plan can include `section_changes` (the receipt switch
"The update tool" describes); the outside session reports each switched line with the
result it leaves for the project's Director. Never patch another installation's files
from outside in any other way, even by following this guide.

A clean swap is bounded, well specified and checked by the startup check. It is a
case where the [lighter-tier choice](cards/staffing.md) fits: for its execution,
choose a lighter capability tier at high effort, or the strong tier at medium effort,
and record the choice. Use the strong tier at high effort or above, with a recorded
reason, for set-aside files, migrations that need judgment, unknown provenance or
store and schema changes.

The independent review is required only when the update set a file aside, merged
anything, applied a migration that needed judgment, or changed the store or its
schema. By default it uses the strong tier at high effort and checks the result
against the backup and the pinned source. A swap with none of these is finished when
its checks pass.

The current accountable owner retains scope, compatibility decisions and acceptance.
The Director handles the record and delegates substantial update execution to a
bounded worker; each assignment names role, outcome, scope and authority. Report
unavailable capabilities. An update does not reassign work: open requests keep their
owner, handles and obligations. Do not bulk-rewrite owners or fill a role index with
placeholder entries because the package changed.

**Automatic** mode authorizes the swap at the pinned SHA, set-aside files included (a
missing payload file counts as upstream, except a held one), not arbitrary incoming
instructions or destructive conflict resolution, and not a migration entry that asks
for the owner's go-ahead. Unknown provenance, new dependencies, expanded authority or
a store or schema change keeps the prior revision and goes to the owner for an
explicit decision. An automatic update that stopped for the owner's decision is not
attempted again for that revision until the owner decides; its open request or
recorded gap holds it, and a newer revision is a new attempt. Do not retry any failed
update on every turn. Never run incoming
downloaded helper code as an unattended installer.

### Fresh host trials

A fresh host trial opens new sessions to watch the pattern's own text at work: a
first reply, a reply after a forced compaction, a worker start. Every installation
receives that text byte for byte from the published revision, so these trials are
the pattern maintainers' work: they run them on published revisions in their own
installation. They are not part of a project's update.

Updating to a published revision is finished when the swap's checks pass: every
managed file is upstream bytes, set-aside files are reported, each applied
migration's own checks pass, the check command reports `evidence_matched` with
`director_block: unchanged`, and the review is done where step 10 requires one. Do
not record fresh host trials as pending, hold the update open for them, or end the
report with a question about them.

A user who wants more assurance can have a deeper check. You may mention once, as a
plain statement rather than a question, that a fresh session can be opened to watch
its first reply and a worker start; run one only when the user asks, and record what
it showed. An unpublished or local candidate revision is not one the maintainers
have released, so their trials have not covered it; say so in the report. A startup
defect the update finds is repaired within authorized scope or reported; a fresh
session is one way to show a repair, not a requirement. Do not claim a cold-session
behavioral trial unless one actually ran.

Refresh the Director's current-conversation installation check after the update; a
successful file update alone grants no badge, role, or live supervision claim.

## Pin and inspect the incoming revision

Read `pattern/starter/MIGRATIONS.md` from the same pinned incoming source before
comparing or applying files. Use the applicable revision entries in the update plan,
including when skipping revisions. The notes are upgrade guidance in staging, outside
the installed payload; they hold every step that depends on the revision an
installation comes from. On an explicit same-revision update, revisit an applicable
entry only when existing evidence points to an outstanding migration (including a
matching issue with no recorded outcome). Use the pinned revision's update guidance
to plan, even when an older installed guide says otherwise; it never waives
project-owned rules or host restrictions. If such rules conflict, resolve that
boundary with the accountable owner.

Preservation does not make a saved model, roster or host observation current
authority. A retained host-specific adapter needs stated applicability and a current
capability check before use; a saved mapping does not configure the next host.
Resolve runtime controls at their use under [the staffing card](cards/staffing.md).

Preserve the project's version-control choices, including ignored files. Change an
ignore rule only as a migration entry says, or with the project owner's explicit
authorization for that rule and scope. `.director/.gitignore` is a seed: a revision
that needs a new ignore rule adds it through a MIGRATIONS entry that appends the rule
where it is absent.

## Store and schema changes

Inspect helper/config/store schema compatibility before replacing a bundled helper:
compare the incoming manifest's `state_schema` and `state_format` with this project's
config. An incompatible or uncertain schema blocks
that part of the update: keep the old helper and state, report the boundary, and
obtain a separate migration decision. Do not auto-migrate a tracker, initialize a
second ledger, switch modes, or assign a new project identity to make an update pass.
A project with its own tracker keeps it and its workflow, and does not acquire the
bundled backend as an update side effect: swap step 3 holds the bundled store files
when the `Request store` line names another store, another writer for it or
replacement manuals. A project whose section lines name its own helpers keeps them,
held the same way, and the section lines decide what runs. One store never gets two writers;
when the bundled writer differs from the project's own, the project's own stays the
only writer until its owner decides otherwise.

## Startup files

The block is managed text; the rest of AGENTS.md, and any CLAUDE.md, is the
project's. The project owns AGENTS.md: no size limit applies to it, to the block as
it stands there or to the project section, and none blocks the update. When the block
or the section grew, measure the result with `context_check.py` against the host's
instruction cap ([OPERATIONS.md](OPERATIONS.md#optional-context-budget-preflight)).
If the whole instruction file would pass the host's cap, report what would be cut and
let the owner choose; never trim project text silently.

When the incoming startup hook changes how an integrated project loads its
instructions, integrate its applicable change into the existing host-loaded
entrypoint as a reviewed project-owned adaptation; replacing the payload alone cannot
update that hook. Keep the role default, the explicit request for bounded subagents
and the marked block in AGENTS.md, or in the hook source the project's check selects,
even when other rules live in a shared file. When the host loads CLAUDE.md and
expands its imports into loaded text, make CLAUDE.md only import AGENTS.md (for
example `@AGENTS.md`) and move its other content into AGENTS.md; never keep a second
copy of the Director paragraph in CLAUDE.md. Where the host does not expand imports,
keep the role default and the bounded-subagent request in CLAUDE.md and report that
gap. Back up and verify each startup file the update changes, both AGENTS.md and
CLAUDE.md, compare the identifiable marked block and local adaptations with the
prior and incoming hook, and change only what is needed. Report, rather than move,
content whose ownership is unclear or that applies to only one host. Preserve all
unrelated bytes and project-specific instructions. Do not append a duplicate hook. If
the block or applicable authority is ambiguous, retain the original and report the
incomplete integration for review.

When an update has to restructure how startup instructions load, including to bring
an oversized AGENTS.md or equivalent file back within the host's cap, read
[OPERATIONS](OPERATIONS.md) first, then move each specialized instruction unchanged
to a maintained file and register it in the project's one role index or project
section before removing the loaded copy. Leave one marked block and the project
section's pointer to that index, with no stale abstract, second role table or
competing role default. A template update changes only generic seeds; never copy a
configured store, project identity, runtime state, or a completed setup receipt into
a seed. Generated projects perform their own first-use initialization.

## The install record and published hashes

`.director/install.json` is the one install record, at a fixed path. The installer
writes it and every update replaces it whole; the previous copy stays in that
update's backup, and the section's commands name the same path across updates. The
check and the update check read it by default. Outside tools recognize an
installation by the marked AGENTS.md block, present in every installation;
`install.json` is a secondary signal, present after a fresh install or any update
from 3.18 on (a generated project writes `.director/receipts/RECEIPT_setup.json`
instead). An update writes:

```json
{"format": "director-flat-starter", "starter_version": 3,
 "starter_revision": "<incoming>", "previous_revision": "<starting revision or unrecorded>",
 "source": {"url": "https://github.com/bladnman/director_pattern", "sha": "<full pinned SHA>", "published": true},
 "managed_files": {".director/<payload path>": "<sha256>"},
 "director_block_sha256": "<sha256>", "held": [".director/<path>"],
 "set_aside": [".director/<path>"],
 "backup": ".director/backups/<folder>/", "updated_at": "<UTC ISO-8601 time>"}
```

`managed_files` has one entry per payload path that is neither held nor a seed;
`held` lists the held paths (empty when none) for the report: the check skips a held
file because `managed_files` leaves it out, and step 3 derives held files afresh from
the section lines at every update, so a project that switches to the bundled store
gets the bundled files at its next update. `director_block_sha256` is the SHA-256 of
the block as it now stands in the file, from its opening marker line through its
closing marker line and newline, the project's own marker lines included. `set_aside`
lists the paths step 3 or 6 set aside (empty when none). `published` is true only for
a commit on published `main`; never guess or promote an unpublished SHA. Carry
`review_policy`, `project_id` and `version_control` (with any privacy-warning
delivery it records) forward unchanged, each from the record the check command read
before this update, otherwise from the existing `.director/install.json` (read it
before step 8 replaces it; the backup holds it too); when neither has a field, leave
it out and its default applies. Write nothing else there: what the update did goes in
the report, and in the update's request record where the project keeps one. Leave
older receipts under `.director/receipts/` and any pointer file of the project's as
they are; never rewrite recorded evidence, and never append update history to PROJECT
or another file read at startup.

`pattern/starter/hashes.json` in the pinned source lists published bytes. Its
`revisions` object maps each `starter_revision` (and `unrecorded`, for the earliest
commits) to `director_block`, a list of block hashes, and `files`, a map from each
installed path (`.director/<name>`) in the current `payload` or `removed` list to a
list of hashes. A file whose hash appears under its path for any revision holds
published bytes, whichever revision it came from.

## Update discovery and project preference

The Project Director runs a tiny metadata check at its first reply of a session and
after each break (a compaction or session resume), including on greetings and
discussion, and whenever the user asks to check for updates. It defaults to
notifying the user. No worker, optional outcome Director, bootstrap, or global skill
starts these checks. This adds no daemon, scheduler, runtime installation,
dependency, or wakeup. Existing project and host permissions still apply.

Keep `startup_check.py` itself local and read-only. It reports `update_check` from
the project's policy alone: `off` when checks are off, `unknown` when the policy
cannot be read, otherwise `due`. When it reports `due` or `unknown`, run
`update_check.py` once before replying—including on a greeting or discussion—either
directly or through a supported background route, so that reply can include any
update notice. (`off` needs no action.) If it cannot run yet, retain the due check in
context and run it at the next opportunity; do not invent execution.

Once the swap's checks pass (`startup_check.py` reports `evidence_matched` with
`director_block: unchanged` under [OPERATIONS](OPERATIONS.md#installation-evidence)),
`.director/install.json` is the one install record for both the startup check and
update discovery—no separate acceptance receipt is needed, and a fresh host trial,
pending or not, never holds discovery. A required check that has not passed keeps its
gate. Discovery grants no update authorization.

The absent `update-policy.json` means **notify**. With a new `starter_revision`
available, tell the user using the helper's `message`: **Director Pattern
<new> is available (you have <current>). Say "update director pattern" to update.**
Tell them once per conversation for a given new revision; do not repeat it on later
turns. A failed check is a quiet best-effort result, not a reason to delay the
user's work or retry on every reply; the next session or break checks again. Return
errors once to the Director; explain an actionable persistent gap when relevant
without repeating user alerts on each turn. No check runs while the project is
inactive.

When the user says **“always update director pattern”**, preserve that source and
use the existing authorized owner/execution route to save **automatic** for
this project. That utterance is standing update authorization, with no extra
confirmation. "Notify me instead" saves **notify**; "stop checking for updates"
saves **off**. These choices affect only this installation. Neither ordinary
installation nor this feature's adoption enables automatic mode. A later explicit
manual update remains possible with checks off.

The installed base helper [update_check.py](update_check.py) uses an
already available Python 3.10+ on macOS/Linux and its standard library. Run it
through an existing authorized tool-execution route; a separate checking model
is unnecessary. The project Director decides when it is due and can execute the deterministic
command directly. Do not create another checking model or actor.
If the runtime/tool is unavailable, report that gap; do not install software or
promise checks occurred. A project with its own tracker needs no bundled request store.

Run the command on the project section's `Update check` line. When the section has
none, run the default below; it defaults `--root` to its own `.director` directory
and `--receipt` to `.director/install.json` (pass `--receipt` from `Check command` if
that line names another record, and pass `--root` when invoking from another path).
Any explicit `--receipt` path is relative to the project root (or absolute inside
`.director/`); never select or guess a receipt by filename, timestamp, or directory
order:

```sh
python3 .director/update_check.py check
python3 .director/update_check.py set-policy automatic --authorization 'sources/<user-source>/input.txt: explicit always-update request'
```

For notify/off use the same `set-policy` command and the actual source of that choice. The generated project-scoped `update-policy.json` has schema 1, `mode` (`notify`, `automatic`, or `off`),
`authorization` (user-source reference), and `changed_at` (UTC Unix seconds).
Preserve unknown project fields; reject an unknown schema or malformed policy
for review rather than resetting it. It is project configuration, not a new
request-ledger schema, and is never a completed template seed.

The ignored `.update-check.json` is a diagnostic record, schema 1: `last_attempt`
(UTC Unix seconds), the last `result`, `last_success` and the published source
`baseline`. It answers when the project last checked and what came back; it gates
nothing, and every check reads the metadata. A nonblocking `.update-check.lock`
serializes cooperating local chats and preference writes; atomic replacement
prevents partial JSON. Busy callers return quietly. A cache the helper cannot read or
does not understand (another schema, a symlink, malformed JSON) does not stop the
check: the helper leaves it untouched for review and reports `cache_error`. Mention
that once and never reset the cache automatically. After review the owner may move
the unreadable cache aside; the next check writes a fresh one. The cache and lock are
local to one machine.

### Concrete metadata source and response

The helper performs bounded HTTPS-only reads (no redirects, 4-second per-read timeout,
65,536-byte response cap, and zero `api.github.com` calls so unauthenticated
installs do not hit GitHub's 60 req/hr/IP rate limit):

1. **Primary (1 request):** `https://director.metal-sole.com/version.json` → validates
   `schema_version: 1`, `source`, `source_sha`, and `starter_revision`. The site
   caches this response at its edge, so each check is one small read.
2. **Automatic fallback (if the primary fails):**
   `https://github.com/bladnman/director_pattern/info/refs?service=git-upload-pack`
   (Git smart-HTTP pkt-line `refs/heads/main` → `upstream_sha`). If `upstream_sha`
   matches the installed `source.sha` and `starter_revision` is recorded locally, it
   returns `current` in that single fallback request; otherwise it reads
   `https://raw.githubusercontent.com/bladnman/director_pattern/<upstream_sha>/pattern/starter/manifest.json`
   for `starter_revision`.

No source code is fetched or executed. Compare `starter_revision` (when recorded)
rather than whole-repository commit inequality: `site/`-only and `development/`-only
commits on `main` leave `starter_revision` unchanged and report `current`, staying
quiet. Revision differences indicate a different published starter revision, not proof of
compatibility; a rollback or update still follows this guide.

The helper reads `source: {url: "https://github.com/bladnman/director_pattern",
sha: "<full published commit>", published: true}` and `starter_revision` (top-level,
otherwise `source.starter_revision`) from the record it is given (or from an
`integration.technical_receipt` or matching `install.json` that carries the
revision). A record without them needs review and a
correct install record at the next update; never guess or promote an unpublished
SHA. Metadata equality alone never promotes source authority.

The helper returns JSON: `current`, `available`, `off`, `busy`, or `error`,
including `current_revision`, `upstream_revision`, `source_sha`, `upstream_sha` and
`metadata_source` (`cloudflare`, `github-git`, or `github-raw`), plus `cache_error`
when the cache was left untouched or could not be written. An available notify result has `action: "notify"` and the exact
`message`; an automatic result has `action: "request_safe_update"` and pinned
`upstream_sha`.
The Director entrusts that update through its existing bounded execution
route, retaining the same SHA for staging and review. The helper only changes
policy/cache, never contracts, source pointers, records, or project state. Cached
results are diagnostic and never reissued as actions.
An `available` automatic result is a real pending safe-update operation, not proof
of application. Execute it only when the current host can perform the swap;
otherwise retain the pinned pending operation and reason and inform the user of the
meaningful limitation.

## Provenance gaps

A fresh install records exact managed hashes and a technical file-check result, not
human or host acceptance. Installation from a canonical Git checkout records its
full HEAD, pattern tree, tracked local delta and known published base when locally
verifiable; it needs no install-time network. A transported source can carry a
verified receipt with exact payload hashes. Never label unknown or unpublished input
as accepted publication; the exact published base and an adapted or candidate
payload stay separate, even if their trees later become equal.

If no known published base exists, retain the provenance gap. At the next authorized
update, the swap's pin and published hashes establish it; discovery then runs at the
next session or break as usual. Do not reinstall, reset the cache or promote
acceptance to satisfy the checker. If transport or comparison is
unavailable, retain a visible pending gap with the actual failure and next
opportunity. Do not retry each turn or hide a permanent no-check state. Explicit
notify/automatic/off preferences remain honored, including offline handling and
manual update requests while checks are off.

END UPDATES.md
