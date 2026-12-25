# Director Pattern starter

A Project Director stays in conversation, delegates useful bounded work and
retains whole delivery. The Director keeps exact sources and records, verification,
updates, supervision and project authority; it performs validated recording
operations itself and supervises workers.

The installer writes a marked Director block of about 9 KB into the project's
AGENTS.md, followed by a project-owned settings section. The block holds the role
gate, the ten standing duties, the first-reply check, the recovery steps and the
reading rule, because hosts restore AGENTS.md after a compaction and do not restore
files an agent read. Detail sits on nine cards in `.director/cards/`, each read
before the action the block's table names. The block's source is
[agents/block.md](agents/block.md) and the section's is
[agents/project-section.md](agents/project-section.md); neither is payload. Static
checks and the installer do not show that an agent follows the block after a
compaction.

The manifest's `starter_revision` (now 3.29) is a readable revision number bumped
with each published payload change; `starter_version` stays the install-format
number. An installed project updates through [UPDATES](payload/UPDATES.md): the block
and every payload file are swapped whole for the pinned published bytes, checked
against the published per-file hashes in [hashes.json](hashes.json); the manifest's
`seed` list names payload files installed only when missing and the project's from
then on, and its `removed` list names files an earlier revision installed. The
bundled store files are held, never replaced, when the section's `Request store`
line names another store, another writer for it or replacement manuals; so is a
learning or update-check helper that the section replaces with its own. Project values live on the project
section's lines and project rules in `.director/LOCAL.md`, so no pattern file needs
a local edit. The installed `.director/update.py` plans and applies that swap, reading
the incoming revision as data. Steps that depend on the revision a project comes from are in the
[migration notes](MIGRATIONS.md), read from the pinned incoming source during an
update and never installed.

A project that already has a tracker keeps it as canonical: integrate instructions
and an adapter by review; do not run the fresh installer or add a second ledger.
The store format is `director-request-bundles`; the helper rejects a populated store
in any other format without converting it.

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
or local instruction drift refuses. No migration from another store format is supplied.
The installer stages/verifies all selected bytes, creates config schema1/store2
`director-request-bundles`, validates its empty state and writes `.director/install.json`.
That exact technical receipt records managed hashes/source evidence and unrun native
startup/acceptance separately. A fresh UUID project identity is allocated once at actual install, independently of
the target path. A deterministic plan leaves it unallocated (config hash null).
Cloning/moving initialized work preserves its identity; never copy it as a template
for a different project. UUID event IDs support distinct cross-machine operations.

The manifest includes the worker foundation, the nine action cards, deferred
operational/record/learning guides, the request-store backend and its CLI,
canonical-note learning, update discovery, the update tool and the conversation-title
helper with its host adapters. Code on disk is not startup model context. `plan`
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
Workers and scoped child Directors skip this check. It reads no tracker history,
uses no network/checker actor, writes no startup checkpoint and initializes no store.
A later badge question performs the currently possible check, not just an explanation.
This local check does not prove native-host behavior or broader acceptance.
Mature projects state their exact receipt/config/selected-guard command in the
project section, with the structures in OPERATIONS;
a project with its own tracker uses its authoritative known contract, not invented JSON state.
The check also reports whether update discovery is due, whether the block still
matches its recorded baseline, and what to do next. An edited block, or a missing or
empty project section or one without a check command, blocks the check.

The block tells every role to repeat its startup after every compaction or session
resume (a summary is not a re-read): the Project Director's check, a Director's
recovery steps, a worker's WORKER.md and role file, and the card or manual the next
action needs. Recovery (find held work, reconcile it with current evidence, resume
ownership, report) is written in the block itself and also runs at the first project
action of every new conversation. Selected project guards and task/action
instructions remain binding before action.
The marker `director-starter:2` names the block interface, not a state version;
block wording can change between revisions under the same marker. The checker accepts
a block that names `.director/WORKER.md` and has the `director-project` section beside
it.
Actors have fitting **emoji Name** labels plus actual handles.
While delegated work is held, the Director tells the user when something changes and
answers status when asked, with **📋 SitRep** as the heading for a fuller status
report; no clock, timer or offline wakeup.
Where the host allows it, a Director also shows its state (active, waiting, action, done)
in its own conversation title, through `.director/session_title.py` and the
session-title card. A title the user wrote keeps their words. The helper uses no
hook, timer or model; `"session_title": {"enabled": false}` in `.director/config.json`
turns it off for a project.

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
The launcher supplies the backend its actual root.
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
preflight; the cards own staffing, tier and effort, requests, supervision, knowledge, update
discovery, privacy, the badge and conversation titles.
[UPDATES](payload/UPDATES.md) covers metadata discovery at each session start and
break, including failures; notify(default), explicit automatic, and off choices; exact
published pins, backups, the swap with set-aside of local edits, schema/privacy
preservation, rollback and the install record. The deterministic helper only checks
metadata/saves preferences; automatic application is actual scoped owner/worker work,
not unattended code execution. Missing transport/capability stays visibly pending.
A file check or CLI fixture is not fresh-host compliance, timely reporting, human
acceptance, release, or proof the method is universally cheaper.

The executable installer provisions tracked mode only. A project that keeps its own
tracker integrates by review, with that tracker's own retention promise and no
automatic new store. Do not drop open commitments to change mode.
