# Upgrade notes by source revision

During an upgrade, use the notes at the incoming pin. Work through applicable
entries in revision order, including skipped releases. Compare version components
as numbers (`3.9 < 3.12`). If the installed revision is missing, check the manifest
at the verified prior pin. If it is still unknown, use local evidence to assess
applicability. This file is the one home for steps that depend on the revision an
installation comes from. It is read only during an update and is never installed.
Keep entries while supported upgrades need them. Follow
[UPDATES](payload/UPDATES.md) for same-pin retries, backups, comparison, review,
rollback and receipts.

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
  "unrecorded". The new receipt records the incoming `starter_revision`.

## From before 3.3: move to the AGENTS.md block

An installation whose marked block still says to read `.director/START.md` makes
this move once, as part of its ordinary reviewed update. Afterwards the Director's
standing rules are the marked block in AGENTS.md itself, with a project-owned
section directly below it; detail lives on the cards in `.director/cards/`; the
check requires the block to name `.director/WORKER.md`; and START.md and DIRECTOR.md
are not part of the installation. Work in this order:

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
6. Once the file checks above pass, write the update receipt with the new managed
   baselines (WORKER.md, OPERATIONS.md, startup_check.py, each card and the other
   payload files) and `director_block_sha256`, the SHA-256 of the block from its
   opening marker line through its closing marker line and newline (the project's
   own marker lines, when it uses them). Point the project section's check command
   at that receipt with `--receipt`, and use the same receipt for `update_check.py`.
   The check reads its baselines from this receipt, so it is written before the
   check of step 7. If step 7 then fails, fix the cause or restore the backup,
   record what happened, and do not report the move finished.
7. Run the check command exactly as the project section states it. It must report
   `evidence_matched`, `startup_hook.target` ending in `WORKER.md` and
   `director_block: unchanged`. An edited block, an empty project section or one
   without a check command, and a START.md or DIRECTOR.md left beside the block with
   its earlier text each block the check. When it passes, with the checks UPDATES'
   table selects and its independent review, the move is finished; no fresh host
   trial is required (UPDATES, "Fresh host trials"). The block is the published text
   byte for byte, and the check shows it is in place, unchanged, in the file this
   project's check reads; the table's trace covers how the host loads that file. A
   conversation already running, including this one and the subagents it starts, may
   keep the instructions it loaded at its start, so the new block applies from the
   next new conversation.

This move is strong-tier work at high effort, with the required independent review;
it is not a lighter-tier case. Automatic update mode never starts it unattended: when
an automatic result would bring this move, tell the owner what it changes and wait
for an explicit go-ahead.

Interrupted between steps 2 and 3, the old block points at a file that is gone, or
that holds no startup rules, and the check blocks with that gap: finish the move or
restore the backup; do not leave it mixed. An installation that keeps its START.md
route by a deliberate reviewed decision keeps its own START.md, DIRECTOR.md and
OPERATIONS.md too, and records that choice in its receipt. The check passes on that
route while those files and the checker match their recorded baselines and START.md
is the full startup file.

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
  Record the disposition, rule and evidence in the update receipt as applicable.
  Report any remaining blocking rule and any unresolved privacy decision.

## From before 3.16: remove START.md and DIRECTOR.md

Revisions 3.3 through 3.15 installed `.director/START.md` and `.director/DIRECTOR.md`
as redirect stubs that carry no rules. From 3.16 they are not part of the
installation, and the check requires no baseline for them. An installation that
makes the move above in this update has already removed them. Work in this order:

- **Repoint.** Search project-owned text (the project section, PROJECT, role files,
  overlays, saved briefs and templates) for references to either file. A worker reads
  `.director/WORKER.md`; a Director follows the AGENTS.md block and its assigned
  overlay; detail is on the cards. Change each reference under the owner's authority
  for that file, and report any whose place is unclear. Remove a `--guard` argument
  that names either file from the project section's check command: the check
  blocks on a guard file that is gone.
- **Delete.** After the payload is replaced, so that the incoming checker is in
  place (the checker of 3.3 through 3.15 blocks when a stub is missing), back up and
  delete each of the two files that is still the installed stub, byte for byte. Its
  SHA-256 is then the baseline the current receipt records for it:
  `32647265a44812b9d390311ebd2188fa1c7ea2afa7e5a40d2760aa388de14e87` for START.md and
  `8de2c7a1b1996d9f7a07d1f65c42d5d21545e384af5a6bbe3c4f98a690d29f75` for DIRECTOR.md.
  A file with any other bytes holds project text: first move that text to a
  project-owned file the project section lists; never drop it. Automatic mode
  deletes a stub only when nothing project-owned still points at it; otherwise it
  leaves the stub and reports the references.
- **Record.** Leave both files out of the new receipt's managed baselines. The check
  reads the baselines of the replaced payload from the new receipt, so write that
  receipt and point `--receipt` at it before the check command runs, as UPDATES
  says. Until then the check blocks on a baseline mismatch; that is the unfinished
  update, not a fault to repair in the receipt.
- **Verify.** Run the check command last. It passes with an unchanged stub still
  present or with both files gone, and blocks on a START.md or DIRECTOR.md beside
  the block with any other bytes. Confirm that neither file remains, or report why
  one does.
