# Upgrade notes by source revision

During an upgrade, use the notes at the incoming pin. Work through applicable
entries in revision order, including skipped releases. Compare version components
as numbers (`3.9 < 3.12`). If the installed revision is missing, check the manifest
at the verified prior pin. If it is still unknown, use local evidence to assess
applicability. This file is the one home for steps that depend on the revision an
installation comes from. It is read only during an update and is never installed.
Keep entries while supported upgrades need them. Follow
[UPDATES](payload/UPDATES.md) for same-pin retries, backups, the swap, review,
rollback and the install record. The manifest's `migrations` list declares each entry
below by its exact heading, with `mechanical: true` only when the swap alone carries it
out; `.director/update.py` treats every other entry as needing judgment.

**Every entry that removes or renames a file** needs a search of the whole project
for that path, as the swap's dependency step says: product code, scripts, tests,
fixtures, data files, docs, comments, role files, saved briefs and templates, not
only Director files. Fix each dependency where the project's authority allows, or
report it with file and line. A tool that recognizes an installation by a file the
pattern no longer ships keys on the marked AGENTS.md block instead, which every
installation has; `.director/install.json` is a secondary signal, present after a
fresh install or any update from 3.18 on (a generated project writes
`.director/receipts/RECEIPT_setup.json` instead).

## From the engine layout (the startup hook reads `.director/PATTERN.md`)

Tell the two layouts apart by the startup route, never by a directory. On the
engine layout the marked hook in the loaded entrypoint (AGENTS.md or a file it
imports) says to read `.director/PATTERN.md`. That bridge names `engine/PATTERN.md`
as its bootstrap, and the engine's contracts, such as `.director/engine/DIRECTOR.md`,
are the startup route. There is no Director block.

A starter installation has the marked Director block, which names
`.director/WORKER.md` (or `.director/START.md` before 3.3), and the starter receipt
its check command reads. It is not on the engine layout and updates normally under
the entries below, whatever sits under `.director/engine/tools/`: a project
generated from a template keeps its request-store backend there.

The engine layout's update check reads the starter's `starter_revision`, so it
announces each new starter revision, but taking one is not an update.

- **Stop.** Do not lay the starter payload over it, run the starter installer (it
  refuses a project that has `.director`) or apply the other entries here. Leave
  the installation, its tracker, roles, identities and receipts as they are.
  Automatic mode never starts this move.
- **Report.** Tell the owner that this revision ships no engine files; the last
  ones are in the source repository's Git history at commit `d6bf26c`. Moving to
  the starter is a reviewed integration under [INSTALL](../INSTALL.md), with
  backups and the existing tracker kept canonical, and the owner decides it.
- **Quiet the notice.** An owner who stays on the engine layout can say "stop
  checking for updates"; that saves **off** for this installation.

## From before 3.1, or when the receipt records no `starter_revision`

- **Notice.** The update check cannot name the installed revision. Its notice reads
  **Director Pattern <new> is available (current version unrecorded). Say "update
  director pattern" to update.**, and any newer commit on `main` raises it until an
  update records the revision.
- **Report.** When reporting the update to the user, give the previous revision as
  "unrecorded". The new install record has `previous_revision: "unrecorded"` and the
  incoming `starter_revision`.

## From before 3.3: move to the AGENTS.md block

An installation whose marked block still says to read `.director/START.md` makes
this move once, as part of its ordinary reviewed update. Afterwards the Director's
standing rules are the marked block in AGENTS.md itself, with a project-owned
section directly below it; detail lives on the cards in `.director/cards/`; the
check requires the block to name `.director/WORKER.md`; and START.md and DIRECTOR.md
are not part of the installation. Work in this order. Its steps fall among the
swap's: step 1 is swap step 2, step 2 is swap steps 3 to 5, step 3 is swap step 6,
steps 4 and 5 are swap step 7, step 6 is swap step 8 and step 7 is swap step 9; swap
steps 1, 10 and 11 run as usual.

1. Back up and verify AGENTS.md, CLAUDE.md if present, every managed file to be
   changed and the current receipt, as UPDATES says.
2. Compare and replace the managed payload as UPDATES says. New managed files:
   `.director/cards/` with `staffing.md`, `requests.md`, `supervision.md`,
   `knowledge.md`, `update-check.md`, `privacy.md` and `badge.md`. Delete
   `.director/START.md` and `.director/DIRECTOR.md`, and let OPERATIONS.md lose its
   staffing and privacy sections to the cards, only after any local addition to those
   files or sections is moved to a project-owned file the project section lists;
   never drop it.
3. In the hook source (AGENTS.md unless the check selects another file), replace
   everything from the `<!-- director-starter:2 -->` line through the
   `<!-- /director-starter:2 -->` line with the incoming block, byte for byte, from
   the pinned revision's `pattern/starter/agents/block.md`. Keep the block first in
   the file where the project's own layout allows. The block's text is managed: do
   not edit it. Move a project's own wording from inside the old block into the
   project section or the surrounding project text, and report anything whose place
   is unclear. A project using the `director-pattern:start` / `director-pattern:end`
   markers puts its two marker lines in place of the incoming block's first and last
   lines, around the same incoming text; the block's own marker lines are not kept
   inside them, because the check accepts exactly one marker pair.
4. Directly below the block, add the project section once, starting from
   `pattern/starter/agents/project-section.md`. Fill it from this project's reviewed
   state, not from defaults: its exact check command (existing `--receipt`,
   `--config`, `--backend-contract`, `--guard` and `--hook-source` arguments), the
   guard files to read before the work they govern, the request store's manuals if
   they are not the bundled ones, the role-file locator, and the roster. Where the
   project already has a role index, name that index in the section instead of
   copying it; never keep two role tables. Otherwise write one row per maintained
   role. Each row's Limits (or the index entry) must carry every assignment-affecting
   guard, because the staffer chooses from it; the staffer still reads the selected
   role file's selection and authority part before dispatch. List guard files in two
   groups: read before the first reply, and read before named work. A generated
   project that still awaits first use also lists FIRST_USE.md and its required reads
   before the first check. When a section already exists, never replace it; merge
   only what the update needs.
5. Measure the result with `context_check.py` against the host's instruction cap
   ([OPERATIONS.md](payload/OPERATIONS.md#optional-context-budget-preflight)). The
   project owns AGENTS.md: no size limit applies to it, to the block as it stands
   there or to the project section, and none blocks the update. If the whole
   instruction file would pass the host's cap, report what would be cut and let the
   owner choose; never trim project text silently.
6. Once the file checks above pass, write the install record `.director/install.json`
   (UPDATES, "The install record and published hashes"), with the new managed
   baselines and `director_block_sha256`, the SHA-256 of the block from its opening
   marker line through its closing marker line and newline (the project's own marker
   lines, when it uses them). The check command reads that record by default: give it
   no `--receipt`, or `--receipt .director/install.json`, and give the section's
   `Update check` line the same record. The check reads its baselines from this
   record, so it is written before the check of step 7. If step 7 then fails, fix the
   cause or restore the backup, record what happened, and do not report the move
   finished.
7. Run the check command exactly as the project section states it. It must report
   `evidence_matched`, `startup_hook.target` ending in `WORKER.md` and
   `director_block: unchanged`. An edited block, an empty project section or one
   without a check command, and a START.md or DIRECTOR.md left beside the block with
   its earlier text each block the check. When it passes, with the checks UPDATES
   names and its independent review, the move is finished; no fresh host
   trial is required (UPDATES, "Fresh host trials"). The block is the published text
   byte for byte, and the check shows it is in place, unchanged, in the file this
   project's check reads; UPDATES' "Startup files" covers how the host loads that
   file. A
   conversation already running, including this one and the subagents it starts, may
   keep the instructions it loaded at its start, so the new block applies from the
   next new conversation.

This move is typical work at careful thinking or above on the
[tier map](payload/cards/tiers.md), with the required independent review; it is not
moderate work. Automatic update mode never starts it unattended: when
an automatic result would bring this move, tell the owner what it changes and wait
for an explicit go-ahead.

Interrupted between steps 2 and 3, the old block points at a file that is gone, or
that holds no startup rules, and the check blocks with that gap: finish the move or
restore the backup; do not leave it mixed. An installation that keeps its START.md
route by a deliberate reviewed decision does not take the swap: it keeps its own
START.md, DIRECTOR.md and OPERATIONS.md, each of its updates stays a reviewed
integration under its owner, and it records that choice in its update report. The
check passes on that route while those files and the checker match their recorded
baselines and START.md is the full startup file.

## From before 3.10: fresh host trials listed as pending

A receipt from an earlier update that lists fresh host trials as pending needs
nothing more: leave it as written and do not carry those entries forward.

## From before 3.12, or when this issue remains outstanding

- **Find the rule.** If there is no Git worktree, record that finding and skip the
  edit. Use `git check-ignore -v --no-index` to locate effective rules, including
  excluded parents, and `git ls-files` to check the index. Leave already eligible
  files alone.
- **Narrow the rule.** Edit only a project-owned rule that verified prior installer,
  template, or setup history identifies as an obsolete default, or one the project
  owner expressly authorizes changing.
  Preserve deliberate and ambiguous rules without that authority. Review an
  explicit list of shareable workflow and configuration files for private content.
  Make only those files newly eligible, reopening parents as needed. Under the same
  authority, reconcile proven stale setup instructions that would restore the old
  rule. Automatic mode may inspect and record findings. An edit requires an explicit
  update instruction.
- **Verify the result.** Check that intended files are eligible and existing
  exclusions still protect requests, sources and attachments, receipts, state,
  activity, secrets, backups and scratch. Leave the Git index and history untouched.
  Record the disposition, rule and evidence in the update report (and the update's
  request record, where the project keeps one) as applicable.
  Report any remaining blocking rule and any unresolved privacy decision.

## From before 3.16: remove START.md and DIRECTOR.md

Revisions 3.3 through 3.15 installed `.director/START.md` and `.director/DIRECTOR.md`
as redirect stubs that carry no rules. The manifest's `removed` list names them, and
the check requires no baseline for them. An installation that makes the move above
in this update has already removed them. Work in this order:

- **Repoint.** Search the whole project for references to either file, as the rule at
  the top says: the project section, PROJECT, role files, overlays, saved briefs and
  templates, and also product code, scripts, tests and comments, such as a tool that
  detects an installation by `.director/START.md`. A worker reads
  `.director/WORKER.md`; a Director follows the AGENTS.md block and its assigned
  overlay; detail is on the cards; a tool keys on the marked AGENTS.md block, with
  `.director/install.json` as a secondary signal. Change each reference under the
  owner's authority for that file, and report any whose place is unclear. Remove a
  `--guard` argument that names either file from the project section's check command:
  the check blocks on a guard file that is gone.
- **Delete.** After the payload is replaced, so that the incoming checker is in place
  (the checker of 3.3 through 3.15 blocks when a stub is missing), back up and delete
  each of the two files that is still the installed stub, byte for byte; the swap's
  step 4 does this. The stubs' SHA-256 are
  `32647265a44812b9d390311ebd2188fa1c7ea2afa7e5a40d2760aa388de14e87` for START.md and
  `8de2c7a1b1996d9f7a07d1f65c42d5d21545e384af5a6bbe3c4f98a690d29f75` for DIRECTOR.md.
  A file with any other bytes holds project text: the swap leaves it in place and
  reports it; move that text to a project-owned file the project section lists, then
  delete the file; never drop it. Automatic mode deletes a stub only when nothing
  project-owned still points at it; otherwise it leaves the stub and reports the
  references.
- **Verify.** Run the check command last. It passes with an unchanged stub still
  present or with both files gone, and blocks on a START.md or DIRECTOR.md beside
  the block with any other bytes. Confirm that neither file remains, or report why
  one does.

## From 3.17 or earlier: move local edits out, then replace

Through 3.17 an update merged upstream changes into locally edited pattern files and
recorded the merged bytes as their baseline, so an older receipt can record adapted
bytes. This update moves every local edit out of the engine once; afterwards each
update is the swap alone.

- **Classify by published hashes alone.** In swap steps 3, 4 and 6, a file or block
  counts as upstream only when its hash is one `hashes.json` lists for its path.
  Ignore the hashes in older receipts and in `.director/install.json`. Seeds and the
  files swap step 3 holds are not classified.
- **Move each local edit out, then replace.** For each other managed file that matches
  no published hash, compare it with the published bytes of the revision it came
  from (swap step 1 fetches the pinned source with enough history to read them) and
  place each difference before swap step 3 replaces the file:
  - a project value (the command or path for the check, the update check, the
    learning helper with its `--store`/`--helper`, the store's manuals or a receipt)
    goes on the matching section line: `Check command`, `Update check`,
    `Learning command`, `Request store` or "Read before named work";
  - a project rule added to a manual or card goes in `.director/LOCAL.md`, under a
    heading that names that file; list LOCAL.md on the section's "Read before named
    work" line, before acting under the files it names;
  - a rebinding to a project-owned or held-back helper (under `tools/`, `adapters/`,
    `engine/tools/` or elsewhere) keeps that helper where it is, and its command goes
    on the section line that uses it;
  - wording that only restates an older pattern rule is dropped and reported;
  - anything whose place is unclear is set aside and reported (UPDATES, "Set aside a
    locally edited file").
  A file that carried an edit makes this a migration that needed judgment, so the
  update gets the independent review.
- **Switch the pointers once,** in swap step 7. The record is now
  `.director/install.json`. The section's `Check command` and `Update check` lines
  read it. An installation at 3.17 or earlier has no installed `.director/update.py`.
  Its Director may run the swap with the installed `.director/update.py` of another
  installation already at the pinned incoming revision, after checking that its bytes
  match the pinned source's `pattern/starter/payload/update.py`, passing `--project`
  with this project's root; never run the tool from the staged or fetched source.
  Moving local edits out stays this project's judgment step. Without such a copy the
  swap runs by hand, and step 7 switches both lines after the starting revision is
  read. When the tool runs the swap, its `apply` makes this switch: leave both lines
  as they are before `plan`. The plan lists each `--receipt`
  it will switch under `section_changes` and reads the starting revision and the
  carried fields from the old record; `apply` replaces that path with
  `.director/install.json`, keeping every other byte of the line, and runs the check
  with it; switch a line by hand only when the plan reports `check-record` for it
  (then rerun `plan`, with `--previous-record` naming the old record when the line
  was the `Check command`). A hand switch gives the check command `--receipt
  .director/install.json` (or no `--receipt`) and keeps its other arguments, and gives
  the `Update check` line `--receipt .director/install.json` (or no `--receipt`),
  keeping the project's own helper path if the line names one. Carry
  `review_policy`, `project_id` and `version_control` into the new record as UPDATES,
  "The install record and published hashes", says. Leave older receipts,
  `UPSTREAM.json` and any other pointer file as they are: they are history, and
  neither check reads them now. Search the whole project, as in swap step 5, for
  anything else that reads them for the installed source or revision, such as
  scripts, tests and sync checks; repoint each to `.director/install.json`, which
  carries `source.sha` and `starter_revision`, or report it.
- **Section labels.** Read section lines by meaning, not by exact label: a line
  labelled "Learning commands" or "Update-check command" is the `Learning command`
  or `Update check` line. Keep the project's label when you change such a line.
- **Ignore rules.** The record now lives at `.director/install.json`, outside
  `.director/receipts/`. If the project ignores `receipts/` while
  `.director/install.json` is Git-eligible (check with `git check-ignore`), report
  that, so the owner decides whether to track the record; change no rule.
- **Generated projects.** `.director/PROVENANCE.json` and the setup receipt under
  `.director/receipts/` are creation evidence. The project section lists first use
  only while that setup receipt is absent, so after first use the startup route does
  not read them. Leave both unchanged, entries for removed files included:
  the setup receipt must keep matching the provenance it was made from. A template
  re-derives its own provenance through its maintainer's staging route.
- **Automatic mode** applies this entry unattended only when every managed file that
  is neither held nor a seed, and the block, match a published hash, so that only the
  pointer switch remains. Otherwise it tells the owner which files carry local edits
  and waits for an explicit update request.
- **Verify.** The check command passes reading `.director/install.json`, the update
  check runs with the new record, and LOCAL.md and every changed section line are
  listed in the report.

## From before 3.23: conversation title markers

The swap alone carries this entry.

- **New files.** `.director/session_title.py`, `.director/session_title_hosts.py`, the four
  `.director/session_title_host_*.py` adapters and `.director/cards/session-title.md`
  arrive with the payload, and the block gains one table row naming the card. No
  existing file is removed or renamed, and the project section is unchanged.
- **On by default.** After the update, Directors show their state in their own
  conversation title wherever the host allows it. The helper creates
  `.director/.session-title/` on first use, holding a `.gitignore` of `*`, so its
  machine-local ledger stays out of Git whatever the project's own ignore rules say.
- **Turning it off.** A project that does not want this adds
  `"session_title": {"enabled": false}` to `.director/config.json`; the helper then
  answers `off` and changes nothing. Tell the owner this choice exists when reporting
  the update.

## From before 3.24: a host counts only if it runs this process

The swap alone carries this entry.

- **New file.** `.director/session_title_ancestry.py` arrives with the payload,
  beside the other conversation-title files. No file is removed or renamed, and the
  block, the cards' table and the project section are unchanged.
- **What changes.** The conversation-title helper reads its own chain of parent
  processes and counts a host only when that host's own process runs it, so host
  markers inherited from another program no longer pick the conversation to rename.
  When no detected host runs it, or the chain cannot be read and markers of several
  unrelated hosts are present, it answers `unsupported` and writes nothing. That
  leaves the rename to the Director's own harness, which names the Director's
  conversation directly rather than through markers a process inherited.
  `set` output gains a `passed_over` list and `probe` gains `ancestry`, `detected`
  and `passed_over`; nothing that reads `result` needs to change. The session-title
  card now tells a Director to mention, in one line, a `skipped` result whose reason
  names a subagent's or child's run.
- **Nothing to do.** The config switch and the ledger folder stay as they are.

## From before 3.25: update checks follow sessions, not a clock

The swap alone carries this entry.

- **What changes.** `.director/update_check.py` reads the published metadata each
  time it runs: it no longer waits 24 hours between checks, and its results no longer
  carry `throttled` or `next_check_at`. `.director/startup_check.py` reports
  `update_check` from the update policy alone (`due`, `off` or `unknown`; `not_due`
  is gone) and no longer reads the cache. The block and the update-check card run the
  check at the first reply of a session, after each break and whenever the user
  asks, with no 24-hour re-check.
- **The old cache needs no step.** Leave `.director/.update-check.json` as it is. The
  helper keeps it as a record of the last check, whatever its `last_attempt` says.
  A cache the helper cannot read or does not understand is left untouched and
  reported as `cache_error`; it no longer blocks the check.
- **Nothing else moves.** No file is added, removed or renamed, and the project
  section, including an `Update check` line, is unchanged. Project text that restates
  the old 24-hour rule (in PROJECT, a role file or a template's docs) is the kind of
  restated rule the swap page asks you to report.

## From before 3.28: action state, first-contact ownership and worktree ledger

The swap alone carries this entry.

- **What changes.** `.director/session_title.py` and `.director/cards/session-title.md`
  separate `action` (`🖐️`) from `waiting` (`❓`), clarify when a turn leaves no hold
  (`done`), treat an unmarked first-contact title on hosts that record no author as
  host-generated while preserving post-first-contact manual renames and
  already-marked or unreadable-ledger safety, and share the main checkout's
  `.director/.session-title/` ledger from linked Git worktrees. The AGENTS.md block's
  session-title row is tightened to match.
- **Existing ledger entries.** Conversations already recorded in
  `.director/.session-title/ledger.json` keep their existing owner as recorded; new
  conversations use the updated first-contact rule and the `action` state.
- **Nothing else moves.** No file is added, removed or renamed, and the project
  section and config switch are unchanged.
