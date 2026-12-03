# Flat Director starter 3 — preserved records, fewer compulsory actors

A Project Director stays in conversation, delegates useful bounded work and
retains whole delivery. No mandatory manager, Recorder, identity-pool, setup-check
or learning actor. Flat orchestration does not remove exact source/record/lifecycle,
verification, update, supervision or project-authority obligations.

**Starter 3 is the current source correction candidate**, not a release tag or an
installation in other projects. Its `director-request-bundles` backend is incompatible
with starter-2 state.json; read the [unsupported-2 recovery notice](unsupported-v2.md)
before recovering that format. Existing mature trackers remain canonical and need
reviewed instruction/adapter integration, not a fresh installer or second ledger.
The [design-obligation matrix](https://github.com/bladnman/director_pattern/blob/main/development/BEHAVIOR_PARITY.md) explains the
old reasons, revised routes, evidence and remaining verification limits.

The manifest's `starter_revision` (now 3.15) is a readable revision number bumped with
each published payload change; `starter_version` stays the install-format number.

Revision 3.3 changes where the Director's rules live. The installer writes a marked
Director block of about 8 KB into the project's AGENTS.md, followed by a
project-owned settings section. The block holds the role gate, the ten standing
duties, the first-reply check, the recovery steps and the reading rule, because hosts
restore AGENTS.md after a compaction and do not restore files an agent read. Detail
sits on seven cards in `.director/cards/`, each read before the action the block's
table names. START.md and DIRECTOR.md remain only as redirect stubs. The block's
source is [agents/block.md](agents/block.md) and the section's is
[agents/project-section.md](agents/project-section.md); neither is payload.
An installation at revision 3.2 or earlier moves through its own reviewed update:
[UPDATES](payload/UPDATES.md), "Move to the AGENTS.md block". Static checks and the
installer do not show that an agent follows the block after a compaction.

Revision 3.4 keeps that route and adds four rules:

- A judgment, draft or rule in a roster role's domain goes to that role, even in chat.
- At closure or a retro the Director asks what recurring work has no role and which
  steps cost more than they return, and proposes each change to the user.
- A step not earning its cost is recommended for a cut once, as a ❓, and kept until
  the user chooses.
- A quiet stretch with work out does not pause the SitRep cadence.

An installation already on the block takes it through [UPDATES](payload/UPDATES.md),
"Update an installed block".

Revision 3.5 drops the byte budgets the starter applied to a project's files. The
project owns its AGENTS.md: the installer, the check and the update guide no longer
refuse, block or stop over a size the pattern sets for that file, the block as it
stands there or the project section. The update guide still reports when the file
would pass the host's own instruction cap, and the check still reports the
section's size, for information.

Revision 3.6 says that several Directors and other actors may work in one project
at the same time, often unaware of each other. The block's role paragraph tells
every role to notice where its work meets theirs and work it out together. The
supervision card has the accepting Director check the combined result, and restore
stepped-on work from its request. The store guide now describes its cooperating
writers in the plural.

Revision 3.7 says that other projects may have their own Director. The requests
card has a Director take a question or task that belongs to another project to that
project's Director as a peer, without waiting for the user to say so, naming its role
when it opens a session there. That Director decides how to work, including saving
the request and writing in its own project; the asker limits only what it sends and
what it needs back. The staffing card says another project's Director is a peer, not
your worker. The block's duty 1 and role gate carry the same intent, since most
Directors make this choice before they open a card.

Revision 3.8 says that a session or agent is a worker only when this project's
Director, the user or an explicit assignment names it one. Any other reader is the
Project Director, whoever or whatever started it, even one expected to report back: a
Director another agent started is still a Director. So the staffing card has every
brief tell a worker it is one, and the requests and update-check cards say that a
session opened in another project without a named role is still that project's
Director. A brief that leaves out the role now starts a Director, so name every worker.

Revision 3.9 puts that duty on the agent that starts a session. The block's duty 5
has every brief tell each worker it is one, since any agent a Director starts
unnamed, even a host helper whose type the host defines, counts as a Director under
the block, though it may not act as one. The staffing card's Role line says the same
holds for helpers and lookups.

Revision 3.10 says that people update to get the latest version, not to test the
pattern. A project's update to a published revision is finished when its quick
checks pass: the files compare cleanly, adaptations are preserved, and the check
reports `evidence_matched` with the block unchanged. That includes the one-time move
to the AGENTS.md block. Fresh-session trials test the pattern's own text, so its
maintainers run them on published revisions in their own installation; a project's
Director may mention one as a deeper check, but never holds an update open for it.
Backups, comparison, migrations, conflicts, authority and the independent review
stay as they were.

Revision 3.11 points Directors and workers to the privacy card when deciding
which `.director/` files to commit. Configuration and workflow files belong in
project history by default, subject to the project's privacy choices.

Revision 3.12 adds [migration notes](MIGRATIONS.md) read from the pinned incoming
source during an upgrade. The first entry reconciles obsolete setup defaults that
hide shareable workflow files from Git while preserving project privacy choices.

Revision 3.13 moves daily update discovery off GitHub's rate-limited API and runs a
due or unknown check before the first reply, including on a greeting or discussion.
The helper reads the published metadata file first and falls back to GitHub's Git
refs and SHA-pinned raw manifest, comparing `starter_revision` so website-only or
development-only commits stay quiet, and includes the installed and incoming revision
in its notice. The block, update-check card and update guide pass the project
section's explicit `--receipt` path rather than guessing by filename.

Revision 3.14 clarifies tier and reasoning-effort dispatch across hosts with coarse
tier presets. Duty 3 in the block and the staffing card now state that inheriting
your model fits strong-tier work unless your session is lighter, since coarse host
presets can route below the parent; pick a tier to step down or up, and set exposed
effort controls. Leaving a control unset still requires a host constraint, and when
execution metadata shows a worker ran on a noticeably weaker model than intended, the
Director surfaces that mismatch plainly to the user and adjusts subsequent strong-tier
dispatches rather than logging it silently.

Revision 3.15 retires the five-minute 📋 SitRep clock. While delegated work is out,
the Director tells the user when something changes (a return evaluated, a blocker, a
decision needed, a finish) and answers status when asked, so the user need not ask
what happened; a quiet stretch needs no report, and no timer is set to send one. A
child Director reports to its parent. The 📋 SitRep heading and suggested shape stay
for a fuller status report. This replaces duty 6 in the block, the SitRep clause of
Recovery step 4, the last-SitRep-time item in Summaries and the cadence and timer
paragraphs of the supervision card, including revision 3.4's quiet-stretch rule. The
supervision card also notes that resuming a worker suits rework of its own result,
while an unrelated addition usually goes to a fresh worker with a small brief. The
update guide says where the project's source pointer lives and that update history
stays in the receipts.

## Install beside ordinary notes and assets

Python3.10+ on POSIX with stdlib `fcntl` (macOS/Linux); current executed checks are
macOS. Windows runtime/locking is unsupported and refuses with an actionable error.
No package manager, network, service, daemon or scheduler is installed. Source and
installer guides are not startup; only the selected manifest payload is installed.

```sh
python3 pattern/starter/install.py plan --target /path/to/project
python3 pattern/starter/install.py install --target /path/to/project
```

Ordinary files survive. Existing `.director`, `.producer`, `.program`, `.team`,
`requests`, AGENTS or CLAUDE conflict causes a no-write refusal. Repeat identical
install is a no-op preserving records, optional roles, policy, the project section
and the project's own AGENTS.md text; changed package, an edited Director block
or local instruction drift refuses. No starter-2/legacy-store migration is supplied.
The installer stages/verifies all selected bytes, creates config schema1/store2
`director-request-bundles`, validates its empty state and writes `.director/install.json`.
That exact technical receipt records managed hashes/source evidence and unrun native
startup/acceptance separately. A fresh UUID project identity is allocated once at actual install, independently of
the target path. A deterministic plan leaves it unallocated (config hash null).
Cloning/moving initialized work preserves its identity; never copy it as a template
for a different project. UUID event IDs support distinct cross-machine operations.

The manifest includes the worker foundation, the seven action cards, deferred
operational/record/learning guides, the established backend, thin CLI, canonical-note
learning and daily discovery. Code on disk is not startup model context. `plan`
reports exact per-file and total bytes, the standing block and project-section bytes
and each card's bytes, for information; no size limit applies to a project's
AGENTS.md, block or section. Existing privacy choices are preserved. Fresh
config/request records/exact sources/receipts are Git-eligible by default so a clone
can recover the same work. The owner warns once for a public/unknown remote and
records actual delivery; exact pushed messages remain readable after deletion.
Existing privacy opt-outs/parent ignore rules remain unchanged; Git eligibility
is not an automatic commit or push.

Local Git provenance records full checkout/published-base SHA, pattern-tree identity
and dirty/candidate delta separately when the canonical origin/main evidence exists.
This is offline evidence, not a latest-network check or adoption. A transported
package may supply `--source-receipt FILE` with `source` (canonical url/fullsha,
publication evidence) and `payload_sha256` for every exact manifest payload name;
all hashes must match. Caller attestation is not authentication. Unknown provenance
stays explicit and the active owner resolves/reviews it under UPDATES before safe
replacement; a copied folder is not silently called published/accepted.

```sh
python3 pattern/starter/install.py rollback --receipt /path/to/project/.director/install.json
```

Rollback takes the native writer lock and removes only unchanged owned bytes. It
preserves ordinary files and refuses new records/roles/cache/policy, changed config,
active writer or instruction drift. It stops no actor and refreshes no existing chat.
Preserve/reconcile changed work before a separately reviewed removal.

## Use and maintenance

Before the Project Director's first ordinary reply, including hello/identity, the
standing block has it run the project section's check command, by default
`python3 .director/startup_check.py`.
This bounded read-only evidence plus the actor's actual role/guard/backend evaluation
permits 🎬; missing facts give a specific gap and normal answer without a badge.
🎬 no longer claims that a chain of startup files was read.
Workers and scoped child Directors skip this check. It reads no tracker history,
uses no network/checker actor, writes no startup checkpoint and initializes no store.
A later badge question performs the currently possible check, not just an explanation.
This local check does not prove native-host behavior or broader acceptance.
Mature projects state their exact receipt/config/selected-guard command in the
project section, with the structures in OPERATIONS;
lean/manual routes use their authoritative known contract, not invented JSON state.
The check also reports whether daily update discovery is due, whether the block still
matches its recorded baseline, and what to do next. An edited block, a missing or
empty project section or one without a check command, or a changed redirect stub
blocks the check.

The block tells every role to repeat its startup after every compaction or session
resume (a summary is not a re-read): the Project Director's check, a Director's
recovery steps, a worker's WORKER.md and role file, and the card or manual the next
action needs. Recovery (find held work, reconcile it with current evidence, resume
ownership, report) is written in the block itself and also runs at the first project
action of every new conversation. Selected project guards and task/action
instructions remain binding before action.
The marker `director-starter:2` is the retained block interface, not a state version;
block wording can change between revisions under the same marker. The checker accepts
a block that names `.director/WORKER.md` and has the `director-project` section beside
it; a block that still names `.director/START.md` passes only with its earlier full
startup files.
Actors have fitting **emoji Name** labels plus actual handles, without identityfiles.
While delegated work is held, the Director tells the user when something changes and
answers status when asked, with **📋 SitRep** as the heading for a fuller status
report; no clock, timer or offline wakeup.

The Director chooses current capability/effort/verification for risk, preserves
specialist discovery/authority and independent testing, records exact originals and
addenda before dependent work, plans every finishable obligation and supervises
actual handles through evaluation/rework. Parent/requirement/evidence traces stay
compact and recoverable. Canonical source/history and local assets survive folder
moves/recovery. State does not prove liveness, human approval or true evidence.

```sh
python3 .director/requests.py status --limit 5 --max-bytes 12000
python3 .director/requests.py current REQ-... --max-bytes 12000
python3 .director/requests.py --help
```

Read deferred [API](payload/API.md), [TOOLING](payload/TOOLING.md) and
[RECORDS](payload/RECORDS.md) before state actions. Bounded current views omit history
but validate underlying original sources internally; follow snapshot continuations.
The direct backend API is unchanged; the thin launcher supplies its actual root.
No human/OS authentication or cross-host atomicity is claimed.

[LEARNING](payload/LEARNING.md) uses typed canonical notes, not another store. At
meaningful evaluation, three pending incidents make one bounded review due under
the default owner/closure policy; actual dispatch or durable real deferral required.
Review output+proposals save atomically before explicit incident IDs are consumed.
The owner evaluates scoped decisions and next matching work loads accepted knowledge.
Explicit source-backed user rules apply immediately without threshold/review. No
incident/review count creates authority or a department. Existing project policy
wins; install flags `--review-initiator`, `--review-when`, `--review-min-incidents`
set only the initial receipt's policy. Touched current role/runbook/artifact upkeep
is a separate closure duty even when no learning review is due.

[OPERATIONS](payload/OPERATIONS.md) owns the check's structures and the context-budget
preflight; the cards own staffing, requests, supervision, knowledge, update
discovery, privacy and the badge.
[UPDATES](payload/UPDATES.md) restores rolling24h active-session metadata discovery
including failures; notify(default), explicit automatic, and off choices; exact
published pins, backups, baseline/current/incoming adaptation comparison, schema/
privacy preservation, rollback and receipt. The deterministic helper only checks
metadata/saves preferences; automatic application is actual scoped owner/worker work,
not unattended code execution. Missing transport/capability stays visibly pending.
A file check or CLI fixture is not fresh-host compliance, timely reporting, human
acceptance, release, or proof the method is universally cheaper.

Starter3's executable installer provisions tracked mode only. An explicit lean
choice remains available through the [legacy v1 guide](../INSTALL-v1.md#select-and-copy-only-the-payload)/real existing-tracker
route, with its actual smaller retention promise and no automatic new store. Do
not call this installer lean-compatible or drop open commitments to change mode.
