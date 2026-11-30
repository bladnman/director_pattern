# Update an installed pattern

For interface-1 installations, apply the [engine/project boundary](BOUNDARY.md):
replace only verified compatible `engine/` files and reviewed compatibility
launchers; never replace project seeds or custom neighbors. Before a first
transition from a legacy pre-engine v1 layout, preserve/extract exact local adaptations and integrate
its bridge/index once. Unknown engine drift or an incompatible interface stops
wholesale replacement for review. A later compatible update does not repeat that
transition or a whole-project audit. This procedure does not apply to starter 2/3
or migrate an incompatible store. Existing incremental triggers below still apply.


Published [GitHub main](https://github.com/bladnman/director_pattern) is the upstream
source of truth. An agent performs an update on an explicit request or recorded
project-scoped standing authorization. The checked project Director arranges a tiny
metadata check at its first/next active project interaction, at most once per rolling
24 hours, and defaults to notifying the user. No worker, Request Manager, bootstrap,
or global skill starts these checks. This adds no daemon, scheduler, runtime
installation, dependency, or wakeup. Existing project and host permissions still apply.

## Daily discovery and project preference

Use PROJECT's authoritative receipt pointer to reconcile acceptance, separately from
the current-conversation setup check and pending behavioral trials under
[DIRECTION](../DIRECTION.md#check-installation-before-using-director-identity).
An accepted baseline with a successful current setup check permits daily discovery
despite an unrelated pending trial. A real unaccepted baseline or required unrun
check keeps its applicable gate; discovery grants no update authorization.

The absent `update-policy.json` means **notify**. With a new `starter_revision`
available, tell the user once using the helper's `message`: **Director Pattern
<new> is available (you have <current>). Say "update director pattern" to update.**
(When the local receipt predates `starter_revision`, it renders as **Director Pattern
<new> is available (current version unrecorded). Say "update director pattern" to
update.**) Emit it once for that 24-hour window; do not repeat cached notices on each
turn. A failed check is a quiet best-effort result, not a reason to delay
the user's work or retry on every reply. Return errors once to the Director/Recorder;
explain an actionable persistent gap when relevant without repeating user alerts on
each turn. No check runs while the project is inactive; "daily" means the next active
interaction after 24 hours, not midnight or a background appointment.

When the user says **“always update director pattern”**, preserve that source and
use the existing authorized execution/Recorder route to save **automatic** for
this project. That utterance is standing update authorization, with no extra
confirmation. "Notify me instead" saves **notify**; "stop checking for updates"
saves **off**. These choices affect only this installation. Neither ordinary
installation nor this feature's adoption enables automatic mode. A later explicit
manual update remains possible with checks off.

The installed base helper [update_check.py](../tools/update_check.py) uses an
already available Python 3.10+ on macOS/Linux and its standard library. Run it
through an existing authorized tool-execution route; a separate checking model
is unnecessary. The project Director alone decides when it is due; the Recorder
can execute the deterministic command without creating another checker agent.
If the runtime/tool is unavailable, report that gap; do not install software or
promise checks occurred. Lean and custom trackers need no bundled request store.

Supply PROJECT's **exact authoritative receipt pointer**, relative to the project
root (or an absolute path inside `.director/`); never select the newest receipt by
filename, timestamp, or directory order:

```sh
python3 /project/.director/tools/update_check.py check --receipt .director/receipts/<accepted-receipt>.json
python3 /project/.director/tools/update_check.py set-policy automatic --authorization 'sources/<user-source>/input.txt: explicit always-update request'
```

The root defaults to the helper's installed `.director/`; `--root /project/.director`
before the command supports an explicit root. For notify/off use the same
`set-policy` command and the actual source of that choice. The generated,
committed `update-policy.json` has schema 1, `mode` (`notify`, `automatic`, or `off`),
`authorization` (user-source reference), and `changed_at` (UTC Unix seconds).
Preserve unknown project fields; reject an unknown schema or malformed policy
for review rather than resetting it. It is project configuration, not a new
request-ledger schema, and is never a completed template seed.

The ignored `.update-check.json` caches schema 1, UTC `last_attempt` (including
failure/interruption), last success/result, and the published source baseline.
A nonblocking `.update-check.lock` serializes cooperating local chats and preference
writes; atomic replacement prevents partial JSON. Busy callers return quietly. Retain `next_check_at` in the active conversation
so same-day turns skip the helper too; do not spawn a model merely to read the
cache. A new conversation reuses the existing setup/Recorder/tool route to read it.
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
quiet. When the local receipt predates `starter_revision`, any newer `main` commit
alerts with `(current version unrecorded)` until the next update records it. Revision
differences indicate a different published starter revision, not proof of
compatibility; a rollback or update still needs normal review.

The receipt format requires `source: {url: "https://github.com/bladnman/director_pattern",
sha: "<full published commit>", published: true}` plus `starter_revision` (or an
`integration.technical_receipt` or matching `install.json` carrying it) and installed
`managed_files` baselines. Other older formats require review and a normalized receipt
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
The checked Director entrusts that update through its existing bounded execution
route, retaining the same SHA for staging and review. The helper only changes
policy/cache, never contracts, source pointers, receipts, or project state. Cached
results are diagnostic and never reissued as actions within the 24-hour window.

**Automatic** authorizes the safe update protocol below, not arbitrary incoming
instructions or destructive conflict resolution. No repeated routine permission
is needed for compatible reversible updates. Preserve every local adaptation,
back up and compare first, validate schema/state, and record only successful
adoption. Unresolved conflicts, unknown provenance, missing capabilities, migration,
new dependencies, or expanded authority retain the prior revision and require the
appropriate explicit decision. Do not repeatedly attempt the failed update on
every turn; the daily discovery reservation already limits retries. Never run
incoming downloaded helper code as an unattended installer.

The current accountable owner retains scope, compatibility decisions, and
acceptance. The authorized installation agent need not already be a Director;
follow actual host/assignment rules. In an adopted Director installation, an
explicit worker performs the update and the shared Recorder handles routine
state/receipts. Every delegated assignment names worker/director role,
outcome, scope, and authority. Unavailable capabilities remain visible.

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
setup receipt, PROJECT (and any local overlay an older installation uses), configured mode,
canonical tracker, local adapters, and current installed files. Do not infer actual
role, model support, or current worker liveness from a saved receipt.

## Compare before replacing

Before edits, create a unique dated backup under `.director/backups/` of every
managed file and startup file to be changed, with original paths and SHA-256
hashes. Verify backup bytes. Backups stay local through `.director/.gitignore`;
committed history already keeps prior versions. If the installation has no
`.director/.gitignore` yet, add the incoming one first (it is a new managed file),
then write backups. Receipts are committed under `.director/receipts/`.

Preserve the project's version-control choices. An installation whose files are
ignored, under the earlier private default or by deliberate choice, stays ignored:
report that the current default commits them and leave the decision to the user.
Never silently start tracking, untrack, or rewrite history.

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
conditional custom adapters, additions to `.director/.gitignore`, state mode,
stable project/request IDs, sources and attachments, request history, activity,
decisions, and actual handles. Preserve the project-owned role index, definitions,
applicable overrides and guardrails, identity roster/cursor, and current activity.
These are project-owned; an initialized roster or cursor never overwrites current
state. A replacement identity pool is an adaptation, merged like any other.

Preservation does not promote old environment mappings into current authority.
When PROJECT or another loaded instruction contains model/provider/version IDs,
agent/team rosters, slot counts, tool/permission/context/inheritance/return-route
observations, or setup results, preserve the original in verified backup/history
and recovery-relevant evidence in the actual receipt/activity record. Remove that
observational category from PROJECT and the loaded operating instructions, rather
than changing the number, dating it, or moving it to a new loaded environment
cache. Keep durable user-authorized constraints, stable responsibility IDs, product
requirements, and canonical locators; do not weaken permission or spending policy.
If a purported restriction's authority is unclear, resolve its provenance with the
owner before weakening it. Record the cleanup and preserved evidence locator in
the update receipt. Retained host-specific adapters must have explicit applicability
and current capability validation before use; historical mappings do not configure
the next host. Resolve runtime controls at their relevant use under [MODELS](../MODELS.md#projecthost-mapping).

Policy adoption does not reassign work. Existing open director-owned requests keep
their owner, handles, and obligations until an explicit acknowledged assignment or
handoff changes responsibility. Do not bulk-rewrite owners, spawn managers, or
create a role index full of placeholder entries merely because the package changed.
Select verification from the relevant upstream delta and local drift as described
below. An upstream revision change alone is no reason to refactor working startup
instructions. When startup integration is required, follow [STARTUP](STARTUP.md):
preserve exact specialized instructions at maintained destinations and register
them in the same canonical index before removing global copies. Leave one small
loaded hook and bootstrap with the existing canonical-index pointer, without stale
abstracts, duplicate role tables, or competing role defaults. This includes an
upgrade that needs to repair earlier oversized AGENTS or equivalent files.
A template update changes only generic seeds;
never copy a configured store, shared identity, runtime state, or a completed setup
receipt into a seed. Generated projects perform their own first-use initialization.

When the incoming startup hook changes, integrate its applicable change into the
existing host-loaded entrypoint as a reviewed project-owned adaptation; replacing
the engine alone cannot update that hook.
For rules kept in a shared file, keep the role default and explicit request for bounded
subagents in the actual host entrypoint (AGENTS.md or CLAUDE.md) as well.
Back up and verify the startup file,
compare its identifiable marked block and local adaptations with the prior and
incoming hook, and merge only the needed change. Preserve all unrelated bytes and
project-specific instructions, including customizations inside the block. Do not
append a duplicate hook. If the block or applicable authority is ambiguous, retain
the original and report the incomplete integration for review. Verify the actual
loaded route and select affected startup checks below; record the resulting hook
and backup in the receipt rather than treating engine replacement as adoption.

Inspect helper/config/store schema compatibility before replacing a bundled helper.
An incompatible or uncertain schema blocks that part of the update; preserve the
old helper and state, report the boundary, and obtain a separate migration decision.
Do not auto-migrate a tracker, initialize a second ledger, switch modes, or assign a
new project identity to make an update pass. A Producer Pattern installation is a
separate predecessor package, not an earlier revision of this one: its `.producer/`
store uses the `request-bundles` format with `producer` fields, and this helper
refuses it before reading or writing. Moving from it is an explicit migration
decision, never an update; do not edit its config or records to make it open.
Reviewed reversible startup-policy adoption can replace its old role default
without migrating that store; preserve predecessor records and shared authority. Lean and existing trackers retain their
applicable workflow and do not acquire a bundled backend as an update side effect.

## Select the smallest sufficient verification

Routine updates are incremental. Review what changed upstream since the prior
pinned revision, what differs locally, and which behavior or startup route those
changes can affect. State the resulting scope and reason briefly in the existing
receipt; no separate plan, schema, or test matrix is required. Use these triggers:

| Change or finding | Required scope |
|---|---|
| Prose correction or contract clarification with no behavior or startup effect | Check changed files and links, resulting merged bytes, and preservation of adaptations. Reuse still-applicable startup evidence. |
| Helper-only change | Check helper/config/store compatibility and affected behavior in disposable fixtures; use read-only actual-state validation where supported. No fresh startup trial follows solely from a helper change. |
| Changed role behavior without startup restructuring | Check affected definitions, references, index reachability, and preservation; run only the fresh host trials relevant to that behavior. |
| Structural changes to the loaded startup chain, bootstrap routing, role selection/defaults, or inherited instruction placement; or a detected startup defect that requires integration | Run STARTUP's whole-chain audit and integration, then the relevant fresh host trials for affected routes. A change affecting all routes can require the whole trial set. |
| Missing baseline or uncertain provenance | Reconstruct from the prior pinned upstream revision and review local differences, or obtain explicit review before replacement; expand startup/behavior checks only if those findings trigger them. |
| Already-current installation | Confirm the pinned revision and inspect local drift and preservation. Report no upstream change; do not rewrite files or rerun startup/role trials without a relevant finding. |

Changing required-reference phases or capability triggers is a startup/behavior
change: audit every reachable affected path, preserve project-owned unphased
requirements, and run the relevant progressive-loading and incomplete-result trials.
Interface 1 remains compatible with existing bridges and indexes; replacing the
engine does not shorten custom definitions' required-reference chains. A reviewed
local rephase must preserve exact authority, applicability, transitive dependencies
and before-use triggers, with old/new mapping in the receipt. Retain prior
acceptance until newly required checks pass.
Separating staffer selection knowledge from executor manuals likewise records the
responsible actor and timing under ROLES. Keep every assignment-affecting guard in
the selection package; unresolved authority cannot hide in a deferred manual.
Existing unqualified actor and explicit staffer requirements survive engine
replacement until that reviewed mapping is integrated and checked.

A tiny prose change that affects a routing rule is a behavior change regardless of
its size. Conversely, unchanged startup instructions need no fresh audit merely
because another file changed. Reuse evidence only where its checked files, local
adaptations, host configuration, and relevant behavior remain applicable; name that
evidence and its limits. Inspect affected callers and links when a path changes.
If a previously unknown startup defect is found, repair/verify it within authorized
scope or report the blocked boundary; do not hide it behind the routine path.

## Validate and record the result

Check selected payload presence and affected local links, resulting merged bytes,
and preserved project-owned context, index pointer, adapters, state, and identities.
Confirm the actual startup path still resolves; focused reachability/preservation
checks suffice when routing is unchanged. Recheck configured mode/canonical state,
Recorder route, roster location, and the version-control check in
[STATE](../STATE.md#version-control) where changed or needed to establish their
preservation. Verify a template remains generic and generated identities separate
when templates are affected. Use read-only actual-state validation where supported
and disposable fixtures for necessary helper behavior checks, never dummy requests
in the real backlog.

When triggered above, use the relevant subset of
[STARTUP's concrete fresh host trials](STARTUP.md#static-checks-then-fresh-host-trials).
Do not claim a cold-session behavioral trial unless one actually ran. Carry forward
known prior verification gaps with their limits; an unrelated pending trial does
not fail a routine update or become passed through evidence reuse. A newly required
check that is blocked or unrun leaves that part incomplete, never passed.

Only after all checks required for this update succeed, write the update receipt
under `.director/receipts/`: source URL/full SHA, prior revision, selected managed
paths and resulting SHA-256 baseline hashes, startup wiring/hash, preserved
adaptations, backup location/hashes, scope and reason, performed checks, reused
evidence and limits, and carried-forward gaps. Update the project's source pointer
to that successful receipt. A no-op report must distinguish reviewed local
adaptations from unreviewed drift; it does not accept unreviewed edits. A partial
or failed update retains the old accepted revision and records the actual mixed
state and next action; it must not advertise complete adoption. Restore only owned
edits from verified backups when safe, preserving intervening changes.

Report what changed, what remained locally adapted, verification and limitations.
Refresh the director's current-conversation installation check after relevant setup
changes; a successful file update alone grants no badge, role, or live supervision
claim.
