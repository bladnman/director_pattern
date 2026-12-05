# Update the Director Pattern without replacing the project

Only the manifest-selected foundation/helper files and the marked Director block in
AGENTS.md are managed. Project authority, the `director-project` section, roles,
adapters, state, exact sources and discovery pointers stay project-owned.
The fresh installer refuses existing installations; a compatible update is an actual
reviewed operation below, never rerunning it as an overwrite. A version/schema
change is not permission to migrate a canonical store.

Published [GitHub main](https://github.com/bladnman/director_pattern) is the upstream
source of truth. This project's Director, or an agent it authorizes within this
project, performs an update in this project's own conversation on an explicit
request or recorded project-scoped standing authorization; when no working Director
exists here, an agent the user directs in this project's own conversation performs
it. Read this whole guide before planning an update. The Project Director runs a tiny
metadata check on the first turn of an active session when due or unknown (including
greetings and discussion) and once 24 hours pass in a long session, at most once per
rolling 24 hours, and defaults to notifying the user. No worker, optional outcome
Director, bootstrap, or global skill starts these checks. This adds no daemon,
scheduler, runtime installation, dependency, or wakeup. Existing project and host
permissions still apply.

## Daily discovery and project preference

Keep `startup_check.py` itself local and read-only. When it reports `update_check` as
`due` or `unknown` (and on a later turn in a long session once `next_check_at` / 24
hours passes), run `update_check.py` once before replying—including on a greeting or
discussion—either directly or through a supported background route, so the first reply
of the day can include any update notice right away. (`not_due` and `off` need no
action.) If it cannot run yet, retain the due check in context and run it at the next
opportunity; do not invent execution.

Use the project's authoritative receipt pointer (fresh default `.director/install.json`) to reconcile acceptance, separately from
the current-conversation installation check under
[OPERATIONS](OPERATIONS.md#installation-evidence).
An accepted baseline with a successful current setup check permits daily discovery;
a fresh host trial, pending or not, never holds it ("Fresh host trials" below). A
real unaccepted baseline or required unrun check keeps its applicable gate;
discovery grants no update authorization.

The absent `update-policy.json` means **notify**. With a new `starter_revision`
available, tell the user once using the helper's `message`: **Director Pattern
<new> is available (you have <current>). Say "update director pattern" to update.**
Emit it once for that 24-hour window; do not repeat cached notices on each turn. A
failed check is a quiet best-effort result, not a reason to delay
the user's work or retry on every reply. Return errors once to the Director;
explain an actionable persistent gap when relevant without repeating user alerts on
each turn. No check runs while the project is inactive; "daily" means the next active
interaction after 24 hours, not midnight or a background appointment.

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

Pass the `--receipt` path from the project section's `Update check` line, or when none
is listed, the `--receipt` path from its `Check command` line (for example
`.director/install.json` on a fresh starter install, or `.director/receipts/update-...`
after an update), relative to the project root (or an absolute path inside `.director/`);
never select or guess a receipt by filename, timestamp, or directory order:

```sh
python3 /project/.director/update_check.py --root /project/.director check --receipt <receipt-from-project-section>
python3 /project/.director/update_check.py --root /project/.director set-policy automatic --authorization 'sources/<user-source>/input.txt: explicit always-update request'
```

Always supply `--root /project/.director` before the command. For notify/off use the same
`set-policy` command and the actual source of that choice. The generated project-scoped `update-policy.json` has schema 1, `mode` (`notify`, `automatic`, or `off`),
`authorization` (user-source reference), and `changed_at` (UTC Unix seconds).
Preserve unknown project fields; reject an unknown schema or malformed policy
for review rather than resetting it. It is project configuration, not a new
request-ledger schema, and is never a completed template seed.

The ignored `.update-check.json` caches schema 1, UTC `last_attempt` (including
failure/interruption), last success/result, and the published source baseline.
A nonblocking `.update-check.lock` serializes cooperating local chats and preference
writes; atomic replacement prevents partial JSON. Busy callers return quietly. Retain `next_check_at` in the active conversation
so same-day turns skip the helper too; do not spawn a model merely to read the
cache. A new conversation reuses the existing owner/tool route to read it.
A policy change retains the daily attempt window. Clock rollback stays throttled
until that timestamp plus 24 hours. Corrupt/unknown caches fail closed without
network or automatic reset; preserve them for review. Do not delete/reset a cache
to force another routine check. The cache/lock are local to one machine; separate
checkouts can each check once a day. This is no cross-machine scheduler or lock.

### Concrete metadata source and response

The helper performs bounded HTTPS-only reads (no redirects, 4-second per-read timeout,
65,536-byte response cap, and zero `api.github.com` calls so unauthenticated
installs do not hit GitHub's 60 req/hr/IP rate limit):

1. **Primary (1 request):** `https://director.metal-sole.com/version.json` → validates
   `schema_version: 1`, `source`, `source_sha`, and `starter_revision`.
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
compatibility; a rollback or update still needs normal review.

The receipt format requires `source: {url: "https://github.com/bladnman/director_pattern",
sha: "<full published commit>", published: true}` plus `starter_revision` (or an
`integration.technical_receipt` or matching `install.json` carrying it) and installed
`managed_files` baselines. Any other receipt format requires review and a normalized receipt
through the existing recording route; never guess or promote an unpublished SHA. Keep a
local candidate delta labeled separately from its authoritative published base. A
candidate later publishing still needs normal comparison/review and a new accepted
receipt; metadata equality alone never promotes source authority.

The helper returns JSON: `current`, `available`, `throttled`, `off`, `busy`, or
`error`, including `current_revision`, `upstream_revision`, `source_sha`,
`upstream_sha`, `metadata_source` (`cloudflare`, `github-git`, or `github-raw`), and
`next_check_at`. An available notify result has `action: "notify"` and the exact
`message`; an automatic result has `action: "request_safe_update"` and pinned
`upstream_sha`.
The Director entrusts that update through its existing bounded execution
route, retaining the same SHA for staging and review. The helper only changes
policy/cache, never contracts, source pointers, receipts, or project state. Cached
results are diagnostic and never reissued as actions within the 24-hour window.

**Automatic** authorizes the safe update protocol below, not arbitrary incoming
instructions or destructive conflict resolution, and not a migration entry that asks
for the owner's go-ahead. No repeated routine permission
is needed for compatible reversible updates. Preserve every local adaptation,
back up and compare first, validate schema/state, and record only successful
adoption. Unresolved conflicts, unknown provenance, missing capabilities, migration,
new dependencies, or expanded authority retain the prior revision and require the
appropriate explicit decision. Do not repeatedly attempt the failed update on
every turn; the daily discovery reservation already limits retries. Never run
incoming downloaded helper code as an unattended installer.

The current accountable owner retains scope, compatibility decisions and acceptance.
This project's Director, or an agent it authorizes within this project, performs
the update, following its actual host/assignment rules; when no working Director
exists here, an agent the user directs in this project's own conversation performs
it. The Director handles bounded validated records/receipts and delegates
substantial update execution to a bounded worker. Each assignment names role,
outcome, scope and authority. Report unavailable capabilities.

Update each installation from its own project, through that project's Director. Only
that Director knows the project's layout, roles, adaptations, tracker, records and
acceptance gates. To update another project's installation, ask that project's
Director (or the agent the user directs there) to update its Director Pattern in its
own conversation, for example by
starting a session there with "update director pattern", then follow its reports.
Start a session in another project only when the user asked for that update, and
carry the user's request with it. If you cannot start a session in that project,
give the user the 🖐️ action to open it and say "update director pattern", then
follow its reports. Never patch another installation's files from outside, even by
following this protocol. A template or stencil without its own Director is updated
only through its maintainer's reviewed staging route. If no documented staging
route exists, report the gap; do not edit the template.

An ordinary compatible update is bounded, well specified and checked by the
required independent review. It is a case where the
[lighter-tier choice](cards/staffing.md) fits: for its
execution, choose a lighter capability tier at high effort, or the strong tier at
medium effort, and record the choice. Keep the required independent review; by
default it uses the strong tier at high effort. Use the strong tier at high effort or above, with a
recorded reason, for unresolved conflicts, migrations, unknown provenance or
ambiguous project adaptations.

## Pin and inspect the incoming revision

Resolve the published repository's `main` to one full commit SHA using the available
Git/API transport. Fetch that exact revision into temporary staging and inspect its
manifest and relevant contract/helper changes before applying them. Recheck the
staged revision matches the pinned SHA; never combine files from changing `main`
URLs. Fetching is not permission to execute downloaded code, migrate data, publish,
or copy repository history into the target. Only the manifest-selected payload
belongs under `.director/`; maintainer docs, tests, and private material do not.

Use this pinned revision's reviewed update guidance to plan the operation, even
when the installed protocol requires an audit on every upgrade or has no update
procedure. Read that installed protocol for local adaptations; adopting revised
upstream guidance never waives project-owned rules or host restrictions. If such
rules conflict, resolve that boundary with the accountable owner.

Identify the actual project root and loaded startup wiring. Read the existing
setup receipt, PROJECT (and any local overlay), configured mode,
canonical tracker, local adapters, and current installed files. Do not infer actual
role, model support, or current worker liveness from a saved receipt.

Read `pattern/starter/MIGRATIONS.md` from the same pinned incoming source before
comparing or applying files. Use the applicable revision entries in the update
plan, including when skipping revisions. The notes are upgrade guidance in staging,
outside the installed payload; they hold every step that depends on the revision
an installation comes from. On an explicit same-revision update, revisit an
applicable entry only when existing evidence points to an outstanding migration
(including a matching issue with no recorded outcome).

## Compare before replacing

Before edits, create a unique dated backup under `.director/backups/` of every
file to be changed, including applicable migration paths, with original paths and SHA-256
hashes. Verify backup bytes. Backups stay local through `.director/.gitignore`;
committed history already keeps prior versions. If the installation has no
`.director/.gitignore` yet, add the incoming one first (it is a new managed file),
then write backups. Receipts live under `.director/receipts/` and follow the project's existing privacy/version-control choice.

Preserve the project's version-control choices, including ignored files. Follow the
pinned migration entry to narrow a proven obsolete setup default in a manual update.
Change a deliberate or uncertain local policy only with the project owner's explicit
authorization for that policy and scope. Leave the Git index and history untouched.

A managed file the incoming manifest does not list stays in place unless a pinned
migration entry says to remove it; then follow that entry.

Compare three versions for each selected managed path:

- **Baseline:** bytes/hash installed after the last successful setup or update.
- **Current:** actual local bytes, including intentional project adaptations.
- **Incoming:** the selected file from the exact reviewed upstream revision.

A current/baseline match means no new edits since the last setup; it does not
mean the file has no persistent local adaptation. Also compare the prior upstream
file to the installed baseline and review recorded adaptations. Whole-file
replacement is safe only when that baseline matches prior upstream and no required
adaptation is lost, or an explicit reviewed result preserves those adaptations.
Otherwise merge the upstream delta into adapted current bytes, even when current
matches baseline. Any new current/baseline differences also need preservation and
review. Never choose the newer file wholesale merely because its hash is unchanged
since installation. PROJECT/context and project-owned adapters are never wholesale
replaced by upstream. Retain the prior upstream SHA and adaptation notes so that
this comparison remains possible.
If a previous receipt lacks baselines, reconstruct a safe comparison from its pinned
upstream revision and inspect local differences, or require explicit review. Unknown
provenance is a review requirement, never evidence that replacement is safe. Missing
baselines alone do not require a full startup audit or fresh-agent trial.

Preserve enduring project context/overlays, authorized budget/authority policy,
conditional custom adapters, additions to `.director/.gitignore` that are outside
the reviewed migration scope, state mode,
stable project/request IDs, sources and attachments, request history, activity,
decisions, and actual handles. Preserve the project-owned role index, definitions,
applicable overrides and guardrails, and current activity.
Review any migration-specific change to project-owned instructions on its own
merits, including in the project section if it contains the affected rule. Apply
only the authorized change, trace its loaded route and record it in the receipt.
Replacing the managed block does not itself change project-owned wording.

Preservation does not make a saved model, roster or host observation current
authority. When PROJECT or another loaded instruction holds observations of one
environment (model, provider or version IDs, agent or team rosters, slot counts,
tool, permission, context, inheritance or return-route findings, setup results),
keep the original in the verified backup and the recovery-relevant evidence in the
receipt or activity record, and remove that category from PROJECT and the loaded
instructions; do not renumber it, date it or move it to another loaded file. Keep
durable user-authorized constraints, stable responsibility IDs, product
requirements and canonical locators; do not weaken permission or spending policy.
When a restriction's authority is unclear, resolve its provenance with the owner
before weakening it. Record the cleanup, and where the preserved evidence is, in
the update receipt. A retained host-specific adapter needs stated applicability and
a current capability check before use; a saved mapping does not configure the next
host. Resolve runtime controls at their use under [the staffing card](cards/staffing.md).

An update does not reassign work. Open requests keep their owner, handles and
obligations until an explicit acknowledged assignment or handoff changes
responsibility. Do not bulk-rewrite owners or fill a role index with placeholder
entries because the package changed. Select verification from the relevant upstream
delta and local drift as described below. An upstream revision change alone is no
reason to refactor working startup instructions. When an update does have to
restructure how startup instructions load, including to bring an oversized AGENTS.md
or equivalent file back within the host's cap, read [OPERATIONS](OPERATIONS.md)
first, then move each specialized instruction unchanged to a maintained file and register it in the project's one role index or
project section before removing the loaded copy. Leave one marked block and the
project section's pointer to that index, with no stale abstract, second role table
or competing role default. A template update changes only generic seeds;
never copy a configured store, project identity, runtime state, or a completed setup
receipt into a seed. Generated projects perform their own first-use initialization.

When the incoming startup hook changes, integrate its applicable change into the
existing host-loaded entrypoint as a reviewed project-owned adaptation; replacing
the payload alone cannot update that hook.
Keep the role default, the explicit request for bounded subagents and the marked
block in AGENTS.md, or in the hook source the project's check selects, even when
other rules live in a shared file. When the host loads CLAUDE.md and expands its
imports into loaded text, make CLAUDE.md only import AGENTS.md (for example
`@AGENTS.md`) and move its other content into AGENTS.md; never keep a second copy
of the Director paragraph in CLAUDE.md. Where the host does not expand imports,
keep the role default and the bounded-subagent request in CLAUDE.md and report
that gap.
Back up and verify each startup file the update changes, both AGENTS.md and
CLAUDE.md, compare the identifiable marked block and local adaptations with the
prior and incoming hook, and merge only the needed change. Report, rather than
move, content whose ownership is unclear or that applies to only one host.
Preserve all unrelated bytes and project-specific instructions, including
customizations inside the block. Do not append a duplicate hook. For the standing
Director block, follow "Update an installed block" below: its text is managed, and
a project's own wording moves to the project section instead of being lost. If the block or
applicable authority is ambiguous, retain the original and report the incomplete
integration for review. Verify the actual loaded route and select affected startup
checks below; record the resulting hook and backup in the receipt rather than
treating payload replacement as adoption.

### Update an installed block

The Director's standing rules are the marked block in AGENTS.md (or in the hook
source the project's check selects), with the project-owned section directly below
it. A block change arrives as part of an ordinary reviewed update:

1. Back up and verify the hook source, every managed file to be changed and the
   current receipt, as above.
2. In the file the check selects, replace everything from the opening marker line
   through the closing marker line with the incoming `pattern/starter/agents/block.md`,
   byte for byte. A project that uses its own marker pair (`director-pattern:start` /
   `director-pattern:end`) puts its two marker lines in place of the incoming block's
   first and last lines and keeps the text between them byte for byte; the check
   accepts exactly one marker pair. Keep the block first in the file where the
   project's own layout allows. Leave all other text untouched, including the
   `director-project` section, except the `--receipt` paths that step 3 changes. The
   block's text is managed: if the installed block differs from its recorded
   baseline, first move the project's own wording from it into the project section
   or the surrounding project text, and report anything whose place is unclear;
   never drop it. Never replace an existing project section; merge only what the
   update needs. When the block or the section grew, measure the result with
   `context_check.py` against the host's instruction cap
   ([OPERATIONS.md](OPERATIONS.md#optional-context-budget-preflight)). The project
   owns AGENTS.md: no size limit applies to it, to the block as it stands there or to
   the project section, and none blocks the update. If the whole instruction file
   would pass the host's cap, report what would be cut and let the owner choose;
   never trim project text silently.
3. Once the file checks pass, write the update receipt with the new baselines of each
   changed card and payload file and the new `director_block_sha256`: the SHA-256 of
   the block as it now stands in the file, from its opening marker line through its
   closing marker line and newline, the project's own marker lines included. Change
   the `--receipt` path in the project section's check command, and in its
   update-check command if it states one, to the new receipt. The check reads its
   baselines from this receipt, so it is written before the check of step 4. If that
   check fails, fix the cause or restore the backup, record what happened, and do
   not report the update finished.
4. Run the check command exactly as the project section states it. It must report
   `evidence_matched` and `director_block: unchanged`. An edited block, or an empty
   project section or one without a check command, blocks the check. When it passes,
   with the checks the table below selects, the block update is finished; no fresh
   host trial is required. A conversation already running, including this one and
   the subagents it starts, may keep the instructions it loaded at its start, so the
   new block applies from the next new conversation.

Inspect helper/config/store schema compatibility before replacing a bundled helper.
An incompatible or uncertain schema blocks that part of the update; preserve the
old helper and state, report the boundary, and obtain a separate migration decision.
Do not auto-migrate a tracker, initialize a second ledger, switch modes, or assign a
new project identity to make an update pass. A project with its own tracker keeps it
and its workflow, and does not acquire the bundled backend as an update side effect.

## Select the smallest sufficient verification

Routine updates are incremental. Review what changed upstream since the prior
pinned revision, what differs locally, and which behavior or startup route those
changes can affect. State the resulting scope and reason briefly in the existing
receipt; no separate plan, schema, or test matrix is required. Use these triggers:

| Change or finding | Required scope |
|---|---|
| Prose correction or contract clarification with no behavior or startup effect | Check changed files and links, resulting merged bytes, and preservation of adaptations. Reuse still-applicable startup evidence. |
| Helper-only change | Check helper/config/store compatibility and affected behavior in disposable fixtures; use read-only actual-state validation where supported. No fresh startup trial follows solely from a helper change. |
| Changed role behavior without startup restructuring | Check affected definitions, references, index reachability, and preservation. The behavior itself is the published revision's, which the pattern's maintainers test in fresh sessions; no fresh host trial is required here. |
| Structural changes to the loaded startup chain, bootstrap routing, role selection/defaults, or inherited instruction placement; or a detected startup defect that requires integration | Trace the actual host-loaded hook through complete selected role/project guards, check missing/truncated reads and applicable authority, and run the check command. Repair a detected defect within authorized scope, or report it. No fresh host trial is required (see "Fresh host trials" below). |
| Missing baseline or uncertain provenance | Reconstruct from the prior pinned upstream revision and review local differences, or obtain explicit review before replacement; expand startup/behavior checks only if those findings trigger them. |
| Applicable migration | Use its focused checks and the normal comparison, backup and independent review. Record the disposition in the existing update record. |
| Already-current installation | Confirm the pinned revision and inspect local drift and preservation. Report no upstream change and any separately verified outstanding migration work; do not rewrite files or rerun startup/role trials without a relevant finding. |

Changing required-reference phases or capability triggers is a startup/behavior
change: audit every reachable affected path and preserve project-owned unphased
requirements. A reviewed local rephase preserves exact authority, applicability,
transitive dependencies and before-use triggers, with the old and new mapping in the
receipt; keep every assignment-affecting guard where the staffer chooses from
([the staffing card](cards/staffing.md)). Retain prior acceptance until newly
required checks pass.

A tiny prose change that affects a routing rule is a behavior change regardless of
its size. Conversely, unchanged startup instructions need no fresh audit merely
because another file changed. Reuse evidence only where its checked files, local
adaptations, host configuration, and relevant behavior remain applicable; name that
evidence and its limits. Inspect affected callers and links when a path changes.
If a previously unknown startup defect is found, repair/verify it within authorized
scope or report the blocked boundary; do not hide it behind the routine path.

### Fresh host trials

A fresh host trial opens new sessions to watch the pattern's own text at work: a
first reply, a reply after a forced compaction, a worker start. Every installation
receives that text byte for byte from the published revision, so these trials are
the pattern maintainers' work: they run them on published revisions in their own
installation. They are not part of a project's update.

Updating to a published revision is finished when the checks this guide selects
pass: the files compare cleanly, adaptations are preserved, the focused checks the
table names pass, and the check command reports `evidence_matched` with
`director_block: unchanged`. Do not record fresh host trials as pending, hold the
update open for them, or end the report with a question about them.

A user who wants more assurance can have a deeper check. You may mention once, as a
plain statement rather than a question, that a fresh session can be opened to watch
its first reply and a worker start; run one only when the user asks, and record what
it showed. An unpublished or local candidate revision is not one the maintainers
have released, so their trials have not covered it; say so in the report. A startup defect the update finds is still
handled as above; a fresh session is one way to show a repair, not a requirement.

## Validate and record the result

Check selected payload presence and affected local links, resulting merged bytes,
and preserved project-owned context, index pointer, adapters, state, and identities.
Confirm the actual startup path still resolves; focused reachability/preservation
checks suffice when routing is unchanged. Recheck configured mode/canonical state,
owner route, preserved identity history, and the version-control check in
[RECORDS](RECORDS.md#persistence-and-interruption-recovery) where changed or needed to establish their
preservation. Verify a template remains generic and generated identities separate
when templates are affected. Use read-only actual-state validation where supported
and disposable fixtures for necessary helper behavior checks, never dummy requests
in the real backlog.

Fresh host trials are optional for an update ("Fresh host trials" above). Do not
claim a cold-session behavioral trial unless one actually ran. Carry forward
known prior verification gaps with their limits, apart from the fresh host trials
above; an unrelated pending trial does
not fail a routine update or become passed through evidence reuse. A newly required
check that is blocked or unrun leaves that part incomplete, never passed.

Write the update receipt under `.director/receipts/` only after every other check
required for this update succeeds. The check command reads its managed baselines
and `director_block_sha256` from the receipt its `--receipt` names. So when the
update changed the block or a file the check hashes (WORKER.md, OPERATIONS.md,
startup_check.py or a card), write the receipt and point `--receipt` at it just
before that command runs, and run it last; if it then fails, fix the cause or
restore the backup, record what happened, and do not report the update finished.
The receipt records the source URL/full SHA, prior revision, selected managed
paths and resulting SHA-256 baseline hashes, startup wiring/hash, preserved
adaptations, backup location/hashes, scope and reason, performed checks, reused
evidence and limits, and carried-forward gaps. Update the project's source pointer
to that successful receipt. That pointer is the `--receipt` path in the AGENTS.md
project section's check command and update-check command, plus any pointer file the
project keeps of its own; replace the old value there, and leave update history in
the receipts instead of appending it to PROJECT.md or another file read at startup.
A no-op report must distinguish reviewed local
adaptations from unreviewed drift; it does not accept unreviewed edits. A partial
or failed update retains the old accepted revision and records the actual mixed
state and next action; it must not advertise complete adoption. Restore only owned
edits from verified backups when safe, preserving intervening changes.

Record the incoming manifest's `starter_revision` in the update receipt, and name
the previous and new `starter_revision` when reporting the update to the user.
Report what changed, what remained locally adapted, verification and limitations.
Refresh the director's current-conversation installation check after relevant setup
changes; a successful file update alone grants no badge, role, or live supervision
claim.

## Provenance and operational check result

Fresh `install.json` records exact managed hashes and a technical file-check result,
not human/host acceptance. Installation from a canonical Git checkout records its
full HEAD, pattern tree, tracked local delta and known published base when locally
verifiable; it needs no install-time network. A transported source can carry a
verified receipt with exact payload hashes. Never label unknown/unpublished input
as accepted publication. The exact published base and adapted/candidate payload
are separate, even if their trees later become equal.

If no known published base exists, retain the provenance gap. At the next authorized
update or active project-work opportunity, resolve an exact canonical upstream pin,
compare installed payload/provenance to that revision, and record the reviewed
published baseline through the normal recording route, separately from local deltas.
Then run discovery subject to its existing daily window. Do not reinstall, reset
the cache or promote acceptance to satisfy the checker. If transport
or comparison is unavailable, retain a visible pending provenance/check gap with
the actual failure and next opportunity. Do not retry each turn or hide a permanent
no-check state. Explicit notify/automatic/off preferences remain honored, including
offline handling and manual update requests while checks are off.

An `available` automatic result is a real pending safe-update operation, not proof
of application. Execute only when the current host can perform the scoped protocol;
otherwise retain the pinned pending operation/reason and inform the user of the
meaningful limitation. No invented backend, daemon or unattended downloaded code.

END UPDATES.md
