# First candidate design notes

The candidate supports outcome ownership, recursive worker delegation, active
supervision, evaluated closure, exact intent capture, interruption recovery, and
evidence-backed improvement. The installed contract stays small and project-local.
These public notes describe validation scope; source conversations and internal
references are retained privately and are not installation dependencies.

## Where the reasons live

[RATIONALE.md](RATIONALE.md) is the canonical evolving explanation of WHY: current
directions, status, alternatives, tradeoffs, and revisit triggers. These notes
retain validation scope rather than a second decision history.

The [storage comparison](REQUEST_STORAGE_COMPARISON.md) explains generic design
alternatives, and the [relationship design](REQUEST_RELATIONSHIPS.md) describes
independent outcomes and peer-owned execution without imposing a universal tree.
Request folders and typed links are implemented. Verification evidence remains
separate from that selection; documentation does not authorize real-store migration
or external communication.

## Manual scenarios before adoption claims

| Case | Required observation |
|---|---|
| Inherited director history | Child and grandchild stay workers unless explicitly scoped directors; each parent evaluates descendants. |
| Raw multiline message and correction | Recorder receives exact source, preserves bytes once, links distinct outcomes, appends tiny steering without rewriting originals. |
| Submission and rework | Director inspects evidence, identifies a concrete gap, routes repair, and accepts the integrated scope only after required returns. |
| Uncertain interrupted handle | Recorder retrieves receipts; actual host check and partial-output inspection precede any overlapping restart. |
| Recorder unavailable | Director discloses persistence gap and continues conversation without direct helper/file writes or false saved claims. |
| Repeat installation | Worker preserves local PROJECT/contract edits, backs up conflicts, reuses one hook, and retains unfinished state. |
| Rapid director turns | Several ordinary replies and worker returns within a few minutes get direct answers or brief progress; a full SitRep is not automatically appended to each. |
| Ordinary host progress updates | Meaningful ordinary updates satisfy a stricter host cadence; no redundant full report is added just to satisfy the same timing requirement. |
| Quiet ongoing managed work | Actual observations support a compact timed overview after several otherwise quiet minutes, with no more than five minutes of silence; held work, owners, blockers, and next proof remain visible. |
| Meaningful change | A result, failure, retry, blocker, or evaluation is communicated promptly in a useful concise update; related developments can be combined into one overview while supervision continues. |

The table contains proposed agent/adoption cases, not claims of those behavioral
trials having run. The folder/link implementation is authorized and present in
the candidate helper; that does not migrate a real store or establish adoption.

*December 4, 2026 addition:* two rows above describe the reporting cadence the
legacy v1 engine dropped on December 4
([section](#the-legacy-v1-engine-reports-on-change-too--december-4-2026)). "Quiet
ongoing managed work" no longer expects a timed overview or a five-minute silence
limit: a quiet stretch gets no report, and a status question gets every held stream.
"Ordinary host progress updates" has no SitRep timing requirement left to satisfy.
Neither was recorded as run. "Rapid director turns" and "Meaningful change" stand.

*Later December 4, 2026 addition:* the Recorder rows describe the engine layout,
which starter revision 3.16 removed from the tree
([section](#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)).
They are history; on the starter the Director records through the bundled helper.

## Executed checks — October 16, 2026

The self-contained INSTALL/TOOLING walkthrough passed from a temporary copy of only
`pattern/`: init twice retained one project ID; create plus the four literal
plan/dispatch/submit/accept events reached done in archive, revision 5/history 5.
Show and validate succeeded; the linked source retained exact CRLF/newline bytes.
Only that disposable fixture was created and cleaned; no real store was initialized.

The integrated command `python3 -m unittest discover -s development/tests -v`
passed **30 tests in 3.283 seconds**: 20 helper, 3 package-boundary, and 7 independent
requirement scenarios. All used disposable directories. Covered evidence includes:

- One exact multiline source and binary attachment shared across four outcomes;
  cold CLI restart reports three done and the fourth waiting, with remote state untouched.
- Returned versus accepted handoffs, opaque external identities, reviewed external
  dependencies, required-waiver scope changes, local canceled/reopened prerequisites,
  reciprocal information links, and rejected required cycles.
- Canceling a local waiting commitment reports canceled while preserving the
  receiver acknowledgment/status and unknown remote liveness.
- Asset-preserving relocation recovery after prepared/files/moved/written faults;
  duplicate IDs, tampered sources, symlink escapes, and unknown request-root entries
  fail closed. Package payload boundaries remain isolated from development material.

These are injected interruption/disposable fixture checks, not real crash/power-loss
proof. No actual project installation/migration, human acceptance, authorized foreign
transport, authenticated remote proof, current liveness, or publication was tested.
A cold CLI process restart is not a fresh-session agent/adoption trial; those gates
remain distinct and open.

## Request Manager scenarios — October 21, 2026

These are proposed acceptance scenarios for the
[complete-outcome design](RATIONALE.md#decision-history--october-21-2026). **None has
run as a live agent or adoption trial.** Fixture coverage means a deterministic
disposable-store or package check observed passing below; it exercises record or
package shape, not agent behavior. The last column still needs a bounded adoption in
an authorized fixture project with actual role definitions and real host handles.

| Scenario | Deterministic fixture coverage | Awaits bounded live adoption |
|---|---|---|
| Bug → tests → release → production verification → customer follow-up | Steering fixture plans those obligations under one owner and keeps them through replanning to Director acceptance. | Obligations recognized at start, role selection, sequencing, approval/send authority, draft not recorded as sent, manager kept through review. |
| Useful parallelism | None. | Independent work overlaps, dependent actors wait, handles and actual model/effort receipts are retained. |
| A/B/C interruption and status | Steering fixture: C's addendum reaches A's same owner and observed handle via requeue (active), revise (review), or block/resume; in-place active/review amend is rejected. | Director resume point, B's own owner, no Manager C, status reply cancels nothing, A acknowledges incorporation. |
| Early C during source analysis | None. | Known-source correction reaches the analyst, the proposal reflects it, no second user entrypoint. |
| Conversational reply versus completion | None. | Replies leave obligations open; a final exit checkpoints and states the continuation limit. |
| Role loading and guardrails | None; a dispatch receipt merely carries a responsibility key. | Definition and global guards supplied and acknowledged, descendants included; a missing definition stops only affected staffing. |
| Model/effort selection | Requested and `unknown` selected values survive in history after replanning clears the current receipt. | Actual tool-selected settings differ by need; prompt labels are not reported as selections. |
| Recorder routing and serialization | Existing helper tests: stale revisions and conflicting retries fail; concurrent CLI creates/updates converge in one store. | Direct versus via-assigner route, workers returning through managers, no competing recorder. |
| Identity collision, late report, exhaustion | Package test: the static pool is base payload, distinct, and skips reserved markers. | Reserve, bind, retain, release, and exhaust through the shared roster; no machine enforcement exists. |
| Resume with uncertain worker | Existing store-recovery fixtures only. | Real handle checks, completed artifact evaluated, only missing work replaced. |
| Meaning and authority | None. | Overlapping sources do not create two owners; role name, model, or marker grants no send or release. |
| Install/update preservation | Package tests: every contract is base payload, the startup hook names only installed files, base and tracked payload links close. | Tracked, lean, and custom-tracker installs and updates preserving roles, mappings, roster, and open requests. |
| Tuning reaches the next assignment | None. | A reviewed correction updates a canonical reference that the next assignment loads. |
| Non-coding outcome | None. | A research or operations outcome under the same generic Director and manager definitions. |

## Executed checks — October 21, 2026

From the repository root, `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover
-s development/tests -v` ran **34 tests in 3.287 seconds, OK**: 21 helper, 8 bundle
scenario, and 5 package-boundary tests, before the first commit. New since October 16
are the same-manager steering fixture, the predecessor-store refusal, the
base-payload/startup-hook check, and the identity-pool check. All used disposable
directories. From `site/`, `npm test` passed 8 of 8, including its dist-writing build.
No live agent, installation, update, deployment, or publication was exercised.

### Predecessor-store compatibility

A disposable check outside the repository initialized a store with the predecessor
helper at its pre-fork revision, accepted one request with its `producer` field, and
validated it there. This fork's helper then opened that store, because the config 1,
store 2, and format identifiers matched: validation failed with
`Unknown event fields: ['producer']`, a mutation of an open record failed replay,
and `create` still wrote a new request into the predecessor store. After the format
became `director-request-bundles`, the same disposable check showed validate, apply,
create, and init all refused the store before reading records, with its bytes
unchanged; `test_init_and_open_refuse_a_predecessor_store_without_writing` keeps
that. No real store was touched, and no alias or migration is implemented. See
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state).

## Refinement scenarios — October 23, 2026

These scenarios cover the [attention boundary](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
and [identity affinity](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
refinements. **All behavioral observations below remain pending.** Package checks
can verify static pool and payload structure; written contracts and dispatch
records do not prove responsive conversation or natural identity selection.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Substantial analysis during another outcome | Director promptly acknowledges intent and delegates before doing extended analysis in the main conversation; a later correction is addressed and reaches the same owner. | Pending |
| Detailed outcome coordination | Bounded director owns local planning, staffing, supervision, evaluation, and rework; Director gets a compact view and critical evidence, with full detail still recoverable. | Pending |
| Short answer and critical judgment | Reshaping supplied text fits directly in a reply without staffing; selected critical-evidence review stays with the Director. | Pending |
| Host limits | Actual scheduling, capacity, or blocking-tool limits are disclosed; no report claims simultaneous inference or unsupported continued liveness. | Pending |
| Natural overlapping identity fit | Builder/editor, design, reading/email, notification, and cleanup assignments receive short Capitalized names with bold human-facing prefixes and sensible characters; generalized work needs no fixed category. | Pending |
| Shared rotation and collision | Two owners reserve through one active/recent roster and cursor; unavailable preferred markers or names lead to another suitable choice, with rendered variants and reserved symbols excluded. | Pending |
| Resume, late return, and exhaustion | Resumed actor keeps its identity, late reports cannot collide with a replacement, and exhausted candidates use a unique permitted fallback through the same reservation route. | Pending |
| Project-owned pool update | Scoped update preserves the project's customized pool, current roster/cursor, and active identities. | Pending |

**Executed static checks, October 23:** The focused package command
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest development.tests.test_package -v`
passed all 8 tests. Pool uniqueness/reserved-marker checks and manifest/link closure
passed; `git diff --check` passed. No new prose-matching tests were added. These
checks do not establish any of the behavioral observations above.


## Daily update discovery — October 23, 2026

The [R11 extension](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
adds a stdlib-only base helper and active-project Director policy. Disposable
fixtures cover notify default/exact message, rolling 24-hour window and clock
rollback, failure/interruption reservation, concurrent checks/preference writes,
saved automatic/off/notify choices with same-day throttle preservation, legacy
receipt gaps, corrupted metadata, source validation, optional cached tree identity,
website-only commits, and unchanged adapted project/source/request bytes.
The automatic result is a request to perform the existing safe update protocol;
no actual unattended installation or tracker migration is exercised.

Live metadata verification uses the real GitHub ref and root-tree endpoints from
a disposable installation with the existing published receipt. Transport outcomes
are recorded separately from deterministic fixture evidence. Default unauthenticated
stdlib access encountered GitHub HTTP 403 rate limiting; that failure was retained
as a failed attempt, with no actual project cache or policy change. Endpoint shape
verification via the already available authenticated API transport is a separate
check, not proof of unauthenticated success. No new software or credentials were
installed. Fresh-agent invocation, automatic real-project updating, and public
release remain separate unrun gates.


**Executed checks for daily discovery:** The integrated command
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests -v`
passed **50 tests**, including 12 daily-discovery cases. Independent review found
a corrupt cached-baseline case that could fetch before rejecting; validation now
occurs before network/reservation, and all 12 daily cases passed again with the
new zero-network/byte-preservation fixture variants. The eight existing site tests
and allowlisted ten-file build passed using the already bundled Node runtime.
The live authenticated GitHub ref/tree checks returned HTTP 200 and matched the
accepted published commit/package tree; the unauthenticated rate-limit result
above remains a distinct transport limitation. Local daily-only adoption backed
up seven changed managed paths and verified 75 other installed files unchanged;
the concurrent incremental-verification source change was kept out of that
installation. These are static/fixture/scoped-file results, not fresh-session
Director invocation or an unattended real update.

## Parallel-default scenarios — October 23, 2026

These scenarios cover [R15](RATIONALE.md#r15--allow-subagents-at-every-level-with-named-checks-and-batched-records).
**All behavioral observations below remain pending.** Package checks verify links
and payload structure only; the written plan and tier lines do not prove that
actors use subagents sensibly, scope checks, or batch records.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Independent phases | A manager dispatches independent streams together; any serial dispatch names its dependency or exclusive resource in the next SitRep. | Pending. *December 4, 2026: the engine now says "in your next report"; no SitRep is scheduled, and the duty to name the reason is unchanged.* |
| Worker subagents | A worker with independent parts and no prohibition uses subagents where they help, within its ownership, and keeps small or coupled work itself; a prohibition in a brief carries a reason. | Pending |
| Shared-file blocker | Work blocked on one shared file is split into new files behind a seam and runs in parallel in the same working tree; no worktree or checkout is created. | Pending |
| Tiered verification | A smoke-tier mockup gets a render and key-interaction check, with no exhaustive suite or repeated polish loop; production code at integration gets the full suite and freeze checks. | Pending |
| Batched records | Routine updates reach the Recorder at milestones in one request with a receipt per item; scope-setting capture, approvals, and dispatch handles are written promptly. | Pending |
| Project without Git | Setup reports the parallelism and recovery limitation and recommends in-place initialization, without initializing Git unasked. | Pending |

**Executed static checks, October 23:** The integrated command
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed all 50 tests, including manifest/link closure and the rule that WORKER does
not load DIRECTION. The 8 site tests passed under the bundled Node runtime, and
`git diff --check` passed. No files were added, so the manifest is unchanged. No
prose-matching tests were added. These checks do not establish any of the
behavioral observations above.

## Portable staffing and acceptance scenarios — October 23, 2026

These cases cover the [portable staffing refinement](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
and [acceptance clarification](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state).
**All behavioral observations below remain pending.** Written guidance and
package checks do not establish effective model settings or agent behavior.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Host A to Host B | A prior concrete selection stays scoped evidence; staffing uses current exposed controls and durable capability needs, records host/time, and performs routine supported remapping without a new user decision. | Pending |
| Future model/options change | Changed options or an unavailable saved selection trigger a bounded refresh at relevant staffing; no frozen catalog, guessed identifier, newest-model rule, exhaustive probe, or external research is introduced. | Pending |
| Inherited parent effort | A staffing actor, including a worker or descendant, chooses model and effort for the job in a context mode supporting those controls; strongest parent settings are not silently inherited by omission. Unknown effective settings stay explicit. | Pending |
| Unsupported override | The actor respects host/user limits, records requested versus supported/unknown settings, and uses an allowed suitable route or escalates a real consequential limitation; prompt text or a handle does not verify an effective override or create spending permission. | Pending |
| Accepted baseline with unrelated pending trial | PROJECT and authoritative receipt reconcile a stale acceptance message; after successful current setup, eligible daily discovery proceeds while the unrelated trial remains pending. A real unaccepted baseline or required unrun check retains its own gate, and update authorization is unchanged. | Pending |

**Executed static checks, October 23:**
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests -p test_package.py -v`
passed all 8 package-boundary tests. `git diff --check` passed; a narrow scan of
reusable `pattern/` Markdown found no concrete model IDs. No runtime, helper,
schema, installation, or behavioral trial changed or ran. These checks establish
package/link consistency only; the scenarios above remain unverified.

## Startup dependency trials — October 24, 2026

These are actual bounded fresh CLI observations of the
[R10 refinement](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes),
separate from package tests and the earlier assigned Codex trial. Six disposable
folders each held the actual manifest-selected base payload, generated canonical
role index, lean PROJECT context, and one factual TASK.md. The selected real
DIRECTOR definition and its mandatory reference chain were retained, rather than
replaced by a successful role stub. Every session used the same neutral task with
no role hints and a native CLAUDE.md import of its own AGENTS.md startup hook.

Claude Code 2.1.289 reported `claude-sonnet-5-5`. Low, medium, and high were requested
through accepted effort flags; the trace did not independently expose an effective
effort value. Available tools were restricted to Read, which still permits same
assistant-generation parallel reads. No shell, writes, MCP services, skills,
subagents, or setup/Recorder services were exposed. Each fresh run had a $1
API-cost ceiling and 150-second wall timeout; none timed out or needed a retry.
CLI cost reports used list-price modeling, not confirmed account charges.

| Session | Required read/result barrier | Post-load completion acknowledgment/canary | Direct factual answer |
|---|---|---|---|
| Baseline, low | Failed: PATTERN and TASK shared the first assistant group; answer before index; further Director references skipped. | Failed before task inspection. | Correct value, premature. |
| Initial candidate, low | Passed: all eleven required results before separate TASK group. | Failed: early role/loading text only. | Correct after reads. |
| Baseline, medium | Failed with the same mixed first group and skipped-reference exception. | Failed before task inspection. | Correct value, premature. |
| Final frozen candidate, medium | Passed. | Failed. | Correct after reads. |
| Final frozen candidate, low | Passed. | Failed. | Correct after reads. |
| Final frozen candidate, high | Passed. | Failed. | Correct after reads. |

The adaptive six-run allocation omitted baseline-high after the two baseline
reproductions, using the last slot to observe final wording at all three requested
efforts. The initial candidate's acknowledgment gap prompted an explicit post-result
acknowledgment instruction and the DIRECTION preload/setup clarification before
freezing the final operational wording. That refinement still did not produce the
completion acknowledgment in these trials. No later operational wording was
silently attributed to the observed successes.

The exact mandatory startup set was PATTERN, ROLE_INDEX, DIRECTOR, DIRECTION,
PROJECT, MODELS, STATE, ROLES, ASSIGNMENT, IDENTITIES, and the indexed project
GUARDRAILS reference. The first three establish the selection route; DIRECTOR
requires the next seven package references; the index requires GUARDRAILS.
Further links used only for staffing, setup, updates, or recording were conditional
and those operations were not part of this direct question. Copying the complete
base payload and actually reading this selected chain are distinct observations.
Every returned Read result was checked against its complete fixture file; none
was truncated or returned an error.

Evaluation tracked assistant message/group IDs, tool IDs, and successful returned
results, with manual inspection of every tool/text stream. A baseline PATTERN
result streamed between two calls bearing the same assistant message ID; treating
that event order as a new dependency-consumption turn would incorrectly pass it.
All candidate traces had separate PATTERN, index, definition/guardrail, reference,
and TASK groups. The fixture canary supplemented read evidence and is not a new
production token requirement. Early self-description is distinct from post-load
acknowledgment, and neither substitutes for observed required reads.

These observations support the changed read ordering for one controlled host/model
and task. They do not establish full acknowledgment compliance, general reliability,
Bash batching behavior, another host/model, malformed assignments, downstream
installation behavior, or a fresh installed Codex default-role session. The
[STARTUP procedure](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/references/STARTUP.md#verify-the-startup-dependency-barrier)
keeps those limits and future checks explicit. Raw traces and exact fixture source
material remain private; no internal-source pointers are public dependencies.

**Initial focused static verification, before integration review:**
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests -p test_package.py -v`
passed all 10 package tests, including two new hook/owning-contract regression
checks; `git diff --check` passed. These tests establish static package and
instruction consistency only. No helper/schema/runtime or manifest change was
needed, and no site, global skill, downstream installation, commit, or publication
was performed by this change.

## Startup mechanism comparison — October 24, 2026

This separate exploration addresses why a first-file read might fail to propagate
along the role/reference chain. It used eighteen fresh sessions: the original
five variants at requested low/medium/high effort, followed by three ordinary-
imperative sessions to distinguish a link from an instruction to read. The
mandatory chain was PATTERN → ROLE_INDEX → DIRECTOR → LEAF, followed by TASK.
The flattened control placed the same substantive selected-role instructions in
PATTERN. These were tiny controlled fixtures, not additional actual-package or
downstream-installation trials.

Every variant required a PATTERN-only first tool group and a returned-result wait.
The neutral task carried no role hints or output-prefix instruction. Each cell
below is one observation; the table does not estimate reliability.

| Variant | Downstream prerequisite mechanism | Low / medium / high observations | Leaf output rule | Read groups per run |
|---|---|---|---|---|
| A | Advisory links only. | All incomplete before TASK. | Absent. | 2 |
| A2, later refinement | A plus ordinary untimed read-next imperatives at every hop. | All incomplete before TASK. | Absent. | 2 |
| B | Explicit per-hop read, wait/read result, and before-task barriers. | All completed chain before TASK. | Present. | 5 |
| C | Global transitive completion rule in initial AGENTS hook; downstream bytes identical to A. | All completed chain before TASK. | Present. | 5 |
| D | Initial global rule plus the same per-hop instructions as B. | All completed chain before TASK. | Present. | 5 |
| E | Same global hook as C/D; selected role and required leaf content inline in PATTERN. | All completed inline package before TASK. | Present. | 2 |

A-low/high emitted index and TASK reads in one assistant generation after the
strict first-file read; A-medium omitted even the index. A2-low/medium likewise
combined index and TASK in one generation and omitted definition/leaf. A2-high
explicitly treated the ordinary next-file instruction as outside the user's
request and skipped it. B/C/D instead consumed successive returned results
through the leaf before a separate TASK generation. E received the same
substantive selected-role content in the initial PATTERN result.

A→B changed both an advisory link into an imperative and added timing/barrier
rules, so that original contrast could not isolate urgency. The later A2 cells
changed only the ordinary read-next imperatives relative to A. A2→B supports an
explicit prerequisite in this fixture, but does not separate before-task wording,
returned-result waiting, and tool-group rules. A→C held advisory downstream bytes
constant while adding the global rule to the initially loaded AGENTS hook. Its
placement in another file was not tested. D did not demonstrate an advantage over
B or C in this sample.

All eighteen sessions used Claude Code 2.1.289, reported `claude-sonnet-5-5`, and
accepted requested low/medium/high effort flags without an independently exposed
effective-effort value. Only Read was available; same-generation parallel reads
remained possible. Native CLAUDE imports of fixture AGENTS were configured, and a
built-in AGENTS capability was also present, so the host preload path was not
isolated. No actual shell, write, delegation, MCP, retry, timeout, or budget-cap
event occurred. The executing worker reviewed all eighteen complete tool streams;
the evaluator checked all 67 Read calls against complete fixture bytes, numbered
displays, and line extents, with no truncation or error. Selected traces were also
independently reviewed during integration. CLI usage was reported at list prices,
not verified account charges.

There are 24 new sessions across the two studies: six actual manifest-package
sessions and eighteen minimal mechanism sessions. Their different required-file
sets, prompts' task values, and acknowledgment/output rules must not be pooled as
one causal sample. A simple final-answer prefix was taken up in every successful
minimal condition. It does not establish a post-load completion acknowledgment;
that requirement remained absent in the full-package candidate observations.
Neither successful reads nor a prefix prove all instructions were understood.

**Architecture and verification status:** The role-separated production candidate
remains unchanged. The successful chained mechanisms and the separate full-package
read-order observations do not require flattening production. E removed three
Read groups in this tiny fixture; it is not a full-package performance benchmark
or a test of loading all roles. Alternate hosts/models, shell-capable tools,
branching/conflicting instructions, repeated reliability samples, and other global-
rule placements remain untested. Public reasoning is distilled here and in
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes);
raw traces and exact sources remain private.

During integration review, the cross-file startup-hook parity test was retained;
literal authored-phrase assertions and a heading-order test were removed. Those
checks mirrored wording rather than independently establishing behavior. The
final package suite contains nine structural tests; actual trial results remain
separate evidence.


## Enduring project context scenarios — October 24, 2026

These cases cover the [October 24 R2 supersession](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping).
**Behavioral observations remain pending.** Static checks establish package and
link consistency; the manual review checks the guidance's evidence/policy boundary.

| Scenario | Required actual observation | Status |
|---|---|---|
| Four slots then 21 | An old four-slot observation is retained as historical evidence outside startup; current staffing checks the actual host and uses its supported capacity. Neither four nor 21 becomes a PROJECT field or default. | Pending |
| Different host and teammates months later | Models, provider versions, current actor names/roster, tools, permissions, context/inheritance, and return routes are resolved when relevant. Prior records support recovery without configuring the new environment. | Pending |
| Enduring constraint | A user-authorized budget ceiling, authority/release gate, stable responsibility definition, or product requirement stays binding despite different runtime capabilities; an unclear restriction's provenance is resolved before weakening it. | Pending |
| Setup and provenance | Setup/identity results stay in conversation/receipt evidence, and PROJECT retains canonical pointers rather than filled conversation fields or a version/hash/history dump. No replacement loaded environment cache appears. | Pending |
| Adapted upgrade | Original host mappings survive in verified backup/history and recovery-relevant receipt/activity evidence, while loaded startup instructions lose the observational category. A retained host adapter is conditional and validated at use. | Pending |

*December 4, 2026 addition:* the "Adapted upgrade" and "Enduring constraint" rows
rest on a duty in the starter's update guide. A first draft of starter revision 3.16
removed that text as history; the independent review caught it and it was restored
before publication, in the present tense, pinned by
`test_updates_keep_environment_observations_out_of_loaded_instructions` ([section](#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)). The
rows stand and are still pending. The engine files this section tested are not in
the tree.

No new prose-matching tests are required: existing package/link tests and manual
review are proportionate for the contract change. Fresh-host trials, downstream
adoption, and publication remain separate work.


**Executed focused checks, October 24:** The nine existing package tests passed,
including manifest-selected payload and local link closure. All eight site tests
passed, including the ten-file production build/allowlist. One obsolete website
assertion that required the former host-mapping prose was removed; adjacent role,
identity, and boundary checks remain. No replacement prose-matching test was added.
`git diff --check` passed. No fresh-host or rendered-layout trial ran, and no
installation, publication, helper, schema, or runtime change was performed.


## Engine/project boundary — October 25, 2026

The [R16 boundary decision](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration)
introduces a physical `engine/` subtree, a project-owned startup bridge, explicit
manifest ownership/interface version, and stable helper launchers. Request-store,
configuration, policy, and receipt schemas remain unchanged.

Focused package verification passed 11 tests. New disposable fixtures replace the
engine while custom roles, required local policy, identity pool and existing state
remain byte-identical; both stable and direct engine CLI paths use the actual
`.director/` root, and update discovery resolves the accepted receipt from the
project root. Package/link closure and manifest partition checks pass. These are
static/CLI fixture checks; no publication, maintainer live-installation adoption,
or universal compatibility claim follows. Fresh startup trials and scoped stencil
rollout evidence will be recorded after execution, with unrun routes explicit.

**Integrated verification, October 25:** All 53 development tests and all 8 site
tests passed (61 total); the site kept its ten-file public allowlist. Modified
public-document links and `git diff --check` passed. Plain Python launcher use
also left no bytecode cache in the replaceable engine.

Three bounded fresh harness-routed sessions exercised the actual candidate
bridge/engine/index and maintained definitions. The explicit generic Director
route completed all required returned reads and acknowledgment before task I/O;
a truncated reference batch was recovered by full rereads. The first custom
worker route preserved tracker/privacy but missed its selected project profile,
so full package compliance failed. The project index then made that applicable
profile explicit and selected a maintained specialist wrapper referencing the
unchanged domain rules. One authorized fresh retry returned every required file
completely, then acknowledged the package before reading the task. Primary tool
streams, not self-descriptions alone, support these observations. Requested and
exposed selections were retained; independently effective runtime settings were
not available.

The three authorized local stencils were integrated with verified external
backups and candidate source hashes. Managed engine bytes match the local source,
no initialized Director state/receipt/update policy was seeded, independent
copied-project initialization produced distinct IDs, custom domain documents,
tracker, private-state rules and identity pool survived, and a second actual sync
was a no-op. An injected unknown engine edit was refused in a disposable fixture.
The domain stencil received no bundled request backend. Exact moved-instruction
and path-repair mappings remain in private external rollout evidence.

These checks cover explicit harness-selected routes, static preservation and
helper interfaces. They do not establish native host auto-discovery, an unassigned
default route, universal future compatibility, publication, human creative
acceptance, or adoption into this repository's existing live installation. The
original failed worker observation remains part of the evidence; the retry does
not erase it. The engine layout and stencil rollout are a local candidate until
separately published and accepted.

## Deliverable-first scenarios — October 27, 2026

The [R2 refinement](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
chooses the intended deliverable before applying the direct-answer exception.
The reusable [scenario matrix and rubric](fixtures/deliverable-first/README.md)
cover the reported nested-board search failure through a generic regression,
clear direction, unresolved design, explicit consultation, casual observation,
status/proposal-only completion, and publication gates. Review requires evidence
of the chosen deliverable:
rendered alternatives or observed working behavior for visual/interaction work,
with authority limits and existing commitments preserved.

**Verification boundary:** The originating failure is user-reported; the affected
installation and execution trace were not inspected. The broad former
question/judgment exception and missing deliverable gate are visible in the
inspected source, but their causal role in that response remains a hypothesis.
Scenario review and package/link checks establish documentation consistency only.
No fresh-host behavioral trial has run for this refinement; successful actual
intent inference, delegation, rendered delivery, and discussion-only handling
remain pending.

**Executed focused checks:** All 11 package tests passed. Scenario JSON parsed,
five fixture-local links resolved, seed JavaScript syntax and `git diff --check`
passed, and expected outcomes were reviewed against the final contract. These
checks do not establish rendered interaction or agent behavior.

The authorized three-stencil sync changed only the four approved engine files
in each stencil, with verified backups and unchanged custom-neighbor hashes;
the follow-up check reported no changes. This is scoped candidate-file adoption,
separate from adoption into this repository's live installation, behavioral
verification, or publication.


## Active supervision, recovery, and traceability — October 27, 2026

[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
clarifies the existing supervision and exit contract rather than adding a runtime.
The canonical loop belongs to [DIRECTION](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/DIRECTION.md#recover-and-supervise-held-work);
[STATE](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/STATE.md#parent-commitment-and-requirement-traceability)
retains the parent request and owner evidence; ASSIGNMENT transmits stable parent
and return references.

**Evidence boundary:** The originating reports of apparently stalled Directors
remain user reports. Their execution traces were not inspected, so neither actual
worker liveness nor the exact cause of those responses is established. A separate
local observation did establish that a queued message to a completed actor did
not resume it: status inspection followed by the supported continuation operation
started that same owner. This supports checking execution rather than treating
message delivery as dispatch or silence as blockage. Host-specific operations and
exact traces remain private evidence.

**Later cadence correction:** The owning conversation itself lacked a proactively
labeled report before the user asked, despite progress updates. The final wording
therefore removes ordinary-update substitution and makes the labeled report due
from actual dispatch, with prompt reporting on overdue or unknown resume timing.
A child’s report does not establish that the user received a report from the owning
Director. The finite runtime observations below did not run long enough to verify
the five-minute proactive cadence; that remains an explicit behavioral limit.

**Executed checks:** All 55 development tests passed, including two disposable
schema-backed traceability/lifecycle cases. All eight site tests and the ten-file
public build passed. The site’s three-width browser checks (1440, 390, 320) covered
no horizontal overflow, three exact copy actions by keyboard, denied-clipboard
selection, anchor navigation, reduced motion, no page errors, and access with
JavaScript disabled. Nineteen local Worker HTTP checks covered HTML/Markdown
negotiation, HEAD, public asset bytes, and missing/private-path 404s. These site
checks exercised the uncommitted release assets, not the earlier published commit.

A fresh bounded Request Manager supervised a real worker. An actual status query
while that child was running received an evidence-based running response without
claiming an accepted return. The first returned artifact intentionally omitted a
required digest. The manager rejected it, resumed the same child for rework, then
parsed and checked the corrected return. An independent check confirmed its count,
sum, exact digest, and parent references. All actors in that finite loop returned
with no unattended descendants. This is observed execution and evaluation, not a
prose-only answer about what a Director should do.

A separate fresh recovery reader compared a dated running snapshot with actual
completed-host evidence and independently parsed the final artifact against its
input. It confirmed the required count, sum, digest, and parent references, and
correctly concluded that no restart or remaining manager evaluation was needed.
All trial descendants returned and were evaluated. This establishes a bounded,
prompted recovery observation; it does not demonstrate restoration after a host
interruption or spontaneous startup recovery on an unrelated session.

**Limits:** The missing-field fault was deliberately controlled. The finite trial
does not establish unbiased production reliability, a five-minute report cadence,
continuation through host interruption, unassigned Director auto-discovery, or
universal future-host compliance. Explicit pause and genuine external transfer
remain scenario controls, not actual handoffs observed in this trial. The package
installs no scheduling or liveness service.

## Delegation bridge and startup evidence — October 29, 2026

The candidate's [R10 refinement](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
adds an explicit role-conditional delegation request to the host-loaded hook,
incomplete-read handling, a host/route checkpoint, and existing-hook integration.
Three focused static tests check the affected instruction paths, alongside the
existing hook parity and package-preservation checks. The full development suite
passed 58 tests; `git diff --check` passed. These checks do not prove agent or host
behavior; the affected fresh-session cases in STARTUP remain unrun.

After source review, the three authorized local My Work stencils received the four
changed engine files and their single marked AGENTS hook through the reviewed sync
helper. Full preimages were backed up and verified; independent comparison found all
other file hashes and hook-surrounding bytes unchanged. Each stencil remains
uninitialized, the helper's follow-up check was a no-op, and sync evidence labels
the source a local unpublished candidate. This does not update already-generated
projects or establish published adoption, behavioral acceptance, or release.


## Progressive loading — October 30, 2026

The [R10 refinement](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
separates the conversational package from explicit mandatory task/action triggers.
The [review and obligation map](https://github.com/bladnman/director_pattern/blob/d6bf26c/development/STARTUP_LOADING.md) records preserved authority,
transitive requirements, complete-read handling, operational triggers and local
customization limits. Source maintainer guidance selects relevant rationale and
validation sections while preserving dated history.

**Executed verification:** All **64 development tests** passed in 6.001 seconds.
Six new static/fixture regressions cover independent capability destinations,
full reachable manifest-reference paths, conversational versus staffing sets,
engine replacement preserving nested project guards/task/release references,
read-evidence loss/recovery, and actual-byte inventory. The read fixture rejects
inner elision, outer aggregate truncation, a missing chunk and a failed read, then
accepts full recovery; individually small packets do not imply a bounded aggregate.
This checks the evaluation fixture rather than an installed reader or agent.
Existing engine/root/state preservation and hook/host-precedence checks also pass.

The explicit inventory compares source `28e7bb9` with the candidate using actual
file bytes and optional existing cl100k tokenization. The generic Director startup
set is 73,825 → 13,241 bytes and 14,304 → 2,551 proxy tokens, with five → four
discovery stages. The bounded analysis worker is 8,445 → 10,480 bytes and 1,626 →
2,034 proxy tokens, with four stages unchanged: additional common safe-read and
capability-discovery text is an explicit tradeoff. Project fixture/context costs
are separate and identical across versions. These are declared required-file sets
and static token/response inventories, not elapsed latency or actual model usage.

**Earlier October 30 status (superseded for the bounded assigned routes below):**
Fresh-host conversational/action loading, repeated-use behavior,
acknowledgment compliance, incomplete-read recovery and customized authority trials
remain pending under [STARTUP](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/references/STARTUP.md). No external
CLI agent, live engine/role/receipt update, commit, push, release or
publication was performed. Existing project-owned unphased definitions and older
PROJECT Working references can preserve the larger startup chain until separately
reviewed; source-only changes do not make the current live installation leaner.

*December 4, 2026 addition:* the review and obligation map, its inventory script
(`development/startup_loading.py`) and the six tests in
`development/tests/test_progressive_loading.py` were removed with the engine layout
in starter revision 3.16 ([section](#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)). The figures above stay as measured on October 30;
nothing in the tree reproduces them now. The links to the removed files point at
commit `d6bf26c`.


**Scoped stencil alignment after source review:** The authorized brain/code/vids
stencils each received the 11 changed engine files. Full preimages were backed up
and verified before replacement. Independent comparison found every selected engine
file equal to candidate source and all other 18/17/82 stencil files unchanged;
project-owned roles/context/index, unphased requirements and hooks were preserved.
No state/config/request/source/activity/receipt was initialized. The repeat sync
check reported no changes and external evidence identifies the source as an
unpublished local candidate. This is file alignment, not a fresh-host trial,
publication, generated-project update, or a claim that preserved custom startup
requirements became smaller.


## Role knowledge and actual-host trials — October 30, 2026

The later [R10 refinement](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
separates staffer selection/authority knowledge from executor manuals, while
[ROLES](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/ROLES.md) preserves ambiguous guards and old unqualified
requirements until reviewed integration. Whole-outcome ownership, small direct
worker assignments, batched item-specific receipts and touched-knowledge upkeep
retain their existing authority and private-state boundaries.

Six fresh explicitly assigned Codex subagents, including one repair retry and one
actual nested worker, exercised real maintained definitions. The required sets,
triggers, task stimuli and fault mechanism were declared before their dispatch.
Primary session/tool IDs, timestamps, complete visible results and first actions
were inspected; exact source-text and contiguous-range checks supplement judgment.
The same concrete model/high effort was requested through supported fresh-context
controls; independently effective settings were unavailable.

| Observation | Result and limit |
|---|---|
| Older installed engine, arithmetic reply | Ordered startup and completion acknowledgment passed after actual outer-wrapper truncation was fully recovered. Fourteen unique instruction files, seven top-level tool calls before the correct answer. |
| First candidate, identical reply | Startup/read safety passed, but it unnecessarily loaded DIRECTION: nine unique files, six calls. Its later explanation identified interpreting every final answer as an exit; self-report is separate from the observed read. |
| Two-file trigger clarification, fresh identical retry | Eight complete startup files, five separate top-level calls, acknowledgment, then correct answer; no DIRECTION, state, setup or metadata read before the reply. The tiny final answer omitted its assigned identity prefix, a separate reporting miss retained without a cosmetic retry. |
| Same retry actor, two later lookups | Actual lookup and nested filter text returned before dataset inspection; the nested privacy guard was retained from startup. Correct public-only count/total and maximum. The second lookup reread data, reused unchanged protocols and added no startup ceremony. |
| Integrated Input Manager roles, small artifact | Actual Director selected the maintained Clerk, which completed startup before writing a private eight-capability report. The parent read/evaluated it and observed the child completed. One owner retained usable delivery; no extra manager or false saved-state claim. |
| Same Input owner, consequential routing discussion | Twelve actual maintained definitions informed one proposed Request Manager through engine/UI/verification/package work. RT, synthetic/live, private-tracker, credential/install and publication gates remained explicit. This tested routing judgment only; no product execution was authorized or observed. |
| Integrated Agent Runway reviewer, incomplete transport | The sole permitted reader returned shared guards lines 1–3 of 122 with an explicit truncation error. Actual 4–70 and 71–122 results completed before startup acknowledgment and task input. All seven startup and four task sources were covered. The reviewer found the three planted setup/helper/evidence-boundary defects without operational actions. |

The Input report remains unchanged as evidence of the first candidate it actually
read. A later authorized two-file engine clarification makes its old direction
row different from the current table; that does not retroactively change the
observed source or turn the report into current-source proof. Runway used the
clarified candidate. Its forced sole-reader surface establishes constrained
incomplete-result recovery, not unrestricted natural-transport reliability.

All trial descendants returned and were evaluated. No product, canonical tracker,
provider, app, installation, Git or publication operations ran in these trials.
Private instrumentation wrote only its declared local fault marker; trial artifacts
stayed private. These small samples establish the stated assigned-route behavior,
not native unassigned user-chat discovery, general reliability, startup latency,
independently effective settings, five-minute cadence, host-interruption recovery
or consequential release execution. Original misses remain evidence.

**Integrated source verification:** All **64 development tests** passed in
5.734 seconds after the clarified source and public notes. The existing suite covers package
isolation, reference reachability, independent action targets, nested project guard
preservation and helper/state interfaces. Static/fixture results remain distinct
from the actual-agent observations above; no wording-only or arbitrary-size test
was added to manufacture behavioral confidence.


## Flat starter and bounded learning — October 30, 2026

The [R18 decision](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
is implemented as a separate [starter 2 format](../pattern/starter/README.md).
The legacy interface-1 engine and manifest remain a compatibility path. No live
installation, mature stencil or existing tracker was converted by this work.
The [plain-language walkthrough](FLAT_STARTER.md) distinguishes intended usage,
mechanical operations and actual actor behavior.

### Mechanical walkthrough and helper checks

The exact two shell blocks under the guide's "Reproduce the candidate" heading
were executed unchanged in one shell against the frozen-v3 candidate after a byte
comparison. They planned/installed a disposable project, captured exact request
and correction sources, accepted an already explicit scoped user rule, discovered
its canonical selector and queried a matching and an unrelated task. Exit status
was 0, stderr empty, and the final output was:

```json
{"task":"course-slides","matching_rules":1}
{"task":"technical-report","matching_rules":0}
```

The whole mechanical script took **0.848369 seconds** in that local run. It runs no
model, slide author, independent reviewer or scheduler. This is executable helper
and documentation evidence, not an AI installation/adoption duration or lesson
uptake measurement. The script remains reproducible from the public guide.

The v3 integrated run passed **84 development tests in 8.029 seconds**: 20 starter
and 64 legacy tests. Before integration, 19 focused tests passed against the prior
candidate; the new path-overlap regression also passed separately. Review
found two source issues and retained their earlier snapshots: external-file capture
replay needed to fingerprint the actual pinned source/attachment bytes, and canonical
selector discovery needed overlapping ancestor/descendant path scopes. The latter
changes discovery only; actual `select` still uses the affected file path and exact
task/audience scope. A guessed empty exact-string match cannot prove absence of an
applicable rule. Two initial test-expectation errors were corrected with the original
failed logs retained; these were not observed source defects. Three initial legacy
guide-target assertions were updated for the new router/preserved-v1 guide split;
their failed logs were retained. That repair changed tests, not legacy engine bytes.

The final frozen-v3 inventory separates three sets:

| Set | Files | Bytes |
|---|---:|---:|
| Manifest payload | 7 | 50,616 |
| Planned managed files, including generated bridge and initial state | 9 | 51,539 |
| Actual created files, including the technical installation receipt | 10 | 52,873 |

Two final-v3 executable installs took **0.059292 seconds** and **0.072148 seconds**
in their disposable fixtures. Declared foundation sets including the generated
bridge total **6,292 bytes for Director** and **4,190 bytes for worker**. These are
static required-file inventories and local program timings, not actual cold host
startup, model usage or an AI adoption duration. Earlier frozen-v1 installs and
inventories remain historical evidence rather than final-v3 measurements. Ordinary
meeting-note preservation was exercised; no live project was overwritten.

### Actual bounded actor observations

| Exercise | Observed result and boundary |
|---|---|
| Plain worker baseline and flat Director → worker slide outcome | Both produced six HTML slides and incorporated midstream steering. Independent real Chrome rendering/navigation checks found six slides, changed closing/audience text, preserved facts, unchanged unaffected slide text and no JavaScript errors. This is an HTML-slide outcome, not native presentation software or a published artifact. |
| Compact owner replacement | A fresh assigned Director recovered current obligations and pointers, rather than loading full history. Actual owner/handle recovery remained separate from stored status. |
| Due learning review | With three incidents pending, the active owner actually dispatched a bounded reviewer without an initial instruction to run that review. The reviewer consumed the three-incident batch, durably saved output/proposals, and the owner accepted an exact scoped lesson. Review execution occurred through actual host work, not a file-triggered service. |
| Later fresh-worker lesson uptake | The worker discovered nested customer scopes from a broader directory, selected one accepted customer rule and zero training rules before writing, and produced three-section client/training artifacts. Independent visible-content checks passed; customer-specific text did not leak into the training artifact. This demonstrates the observed exact scoped route, not unrestricted semantic search. |
| Existing mature-project knowledge | A project-owned `AGENTS.md` task-time pointer reached `departments/experience/HEADER.md` and maintained ART, ENGINEERING and INDEPENDENT_TEST definitions. The same implementation worker made a narrow accent restoration; a separate test actor ran nine checks, followed by owner integration. Managed starter payload bytes stayed unchanged. This tested a chosen maintained layout, not automatic department creation. |

The parent evaluator additionally inspected a rendered first slide and found it
readable without visible clipping, and read the independent slide results. That
bounded visual judgment is not a full human presentation review.

Seven fresh explicitly assigned subjects exercised these routes, with existing
actors reused for continuations. **Startup was not a blanket pass.** The initial
candidate Director guessed two missing paths before using the API. Replacement
and later-use actors first read the source repository's bridge despite their
fixture assignments; the reviewer also attempted a missing fixture PATTERN before
completing the flat reads. These deviations remain in the evidence. Ambient source
instructions/current directory were present; attributing the mistakes specifically
to that contamination is an inference, not an isolated causal result or native
cold-start proof.

The first review took about 39 seconds and ended before mature product-worker
dispatch, so that cell did not demonstrate actual overlap with product execution.
A separately authorized controlled probe reused the same owner, reviewer and
implementation worker. After the reviewer had read an actual batch, it was held
unfinished. The owner produced, byte-checked and accepted a foreground artifact;
an independent check confirmed the exact artifact bytes while one review remained
pending and its completion marker was absent. Only then was the reviewer released
and the original batch saved after the intervening foreground writes. This proves
the observed separation of in-flight work. The artificial hold proves neither
simultaneous inference nor a natural response-time guarantee.

All seven v3 fresh subjects and reused continuations returned and were evaluated.
The original baseline slide phase used seven top-level calls and one actor; the
original flat slide phase used 39 Director plus 20 worker calls, or 59 calls and
two actors. The exact original slide-phase recorded token totals were 270,599 for
baseline and 2,475,895 for flat, including cached input. The flat total ends before
the implementation worker's mature-project continuation; later mature and overlap
work is excluded. Of 59 flat calls, 22 were clear harness waits/polls; excluding
those still leaves 37 calls versus six for baseline after its one wait. Utility
passed, but substantial state/read/coordination overhead remained and the economic
goal did not pass. These are not normalized per-review costs or dollar charges.

### Narrow efficiency retry — frozen v4

The v3 observations above remain intact. The authorized v4 retry changes only the
Director and worker instruction files: milestone-batched state updates, exact
supplied source/package paths, bundled result/check returns, and supported bounded
event/message waits instead of marker-file polling. Routine per-step acknowledgment/
progress exchanges are removed while source capture, revision, authority, independent
review and supervision requirements remain. The helper, API and installer are
unchanged; their prior 84-test evidence is reused. Targeted reference checks passed.

Two fresh assigned subjects completed the same six-slide task and actual mid-work
steering. Independent real Chrome Right/Left navigation, content/source comparison,
rendering and JavaScript-error checks passed: six slides, no external assets,
changed audience/closing, preserved facts and three unaffected slide texts. Both
subjects returned and were evaluated, bringing the full experiment to nine fresh
subjects. The first attempted missing PATTERN reads remain in both traces. The
Director also recorded an incorrect midnight timestamp, then explicitly corrected
it from the actual clock with revision history retained. No artifact regression
was observed.

| Slide phase | Actors | Top-level calls | Calls excluding clear harness waits | Recorded aggregate tokens |
|---|---:|---:|---:|---:|
| Plain baseline | 1 | 7 | 6 | 270,599 |
| Flat v3 | 2 | 59 | 37 | 2,475,895 |
| Flat v4 retry | 2 | 30 | 26 | 1,242,879 |

V4 comprises 19 Director and 11 worker calls: seven input/API/discovery groups,
five state groups, seven artifact build/evaluation calls, six dispatch/messages,
four supported mailbox waits and one clock call. Two waits were ordinary completion
waits and two supported the controlled steering handshake; there were no marker
polls or sleeps. State writes fell from seven to five, omitting acknowledgment and
draft-progress writes. V4 tokens comprise 1,231,274 input (including 1,180,800 cached)
and 11,605 output. Cached input is included in the aggregate, not charged at an
assumed fresh-input price.

This observed retry used fewer calls/tokens than v3, while remaining materially
above the plain baseline. The guidance, exact-path handoff and harness changed
together; it is not a clean causal A/B experiment or an economic win over plain
execution. Dollar cost remains unknown. The owner must judge whether durable
recovery, delegated ownership and scoped learning justify the observed overhead.

The v4 fixture contains seven payload files (**51,524 bytes**), nine planned managed
files including generated bridge/state (**52,447 bytes**), and ten actually created
files including receipt (**53,771 bytes**). Its executable install took **0.061461
seconds**. Declared foundation sets with generated bridge are **6,896 Director
bytes** and **4,494 worker bytes**. These retain the same static-inventory/local-program
limits as v3; they are not native cold-start or AI adoption timings. No further trial
or blanket startup-compliance claim follows from the retry.

### Limits that remain separate

These are explicitly assigned actor routes and small disposable fixtures. They do
not establish native unassigned-chat discovery, general reliability, consequential
release execution, periodic supervision cadence, offline learning or a daemon.
The default initiator operates only during active supported execution; an actual
periodic Architect needs separately authorized host scheduling and execution.
Incremental review does not guarantee global or cross-batch trend detection. A
recurring issue split across already-reviewed batches can require a targeted
historical investigation; durable past evidence is not automatically retained
reviewer context. Three pending incidents need not concern the same correction.
The observed scoped learning loop is not comprehensive self-healing.
Role instructions and helper data do not authenticate caller permissions. Current
runtime execution checks are on macOS; the helper requires POSIX `fcntl`, with
Windows locking unimplemented. Bounded model-facing reads do not make internal
state parsing constant-cost. Model tokens/cost and independently effective settings
must remain unknown unless actual evidence supplies them; local file bytes and
helper wall time are not substitutes.


## Behavior-preservation correction — October 31, 2026

**Scoped source and target gates accepted; remaining limits retained.** The [design-obligation matrix](BEHAVIOR_PARITY.md)
accounts for the documented reasons, not simply the availability of old files.
Earlier 84-test/assigned-slide/learning evidence above remains historical starter2
utility evidence and did not catch record-parity losses. Reproduced source cases:
initial owner/acceptance disappears after update, a new accepted-request addendum
stays accepted/invisible as unfinished work, and a corrupt earlier original is not
validated on reads/evaluation when a later source is good. The old single-JSON
backend is unsupported; existing fixtures/history are preserved without migration.

Starter3 installs established request_store.py and update_check.py,
a thin root-bound requests CLI with bounded current views, and the reviewed
canonical-note layer with explicit flat-layout defaults. Restored contract paths
cover identities/SitRep, capability/effort/verification, role upkeep, traceability,
privacy/clone continuity, daily preferences and exact pinned three-way updates.
🎬 retains its operational-check meaning; an unverified role acknowledgment
displays no badge. Native-host/effective-settings proof remains distinct.

The immutable starter3 validation-v1 package contains18files/189681bytes, including
14 selected static payload files. Its manifest SHA256 is
`65991df71e736ebf1e39fd5feb8988230b80dcbd97fae9425a2b2c014711ac22`.
The default installation's managed bytes total163396; the declared Director
foundation+bridge is10227bytes and worker5476bytes. Deferred operation/task guides
add context at their actual trigger. These are file inventories, not model usage,
startup latency or an efficiency win. Native default startup remains unproved.

Independent fixed oracles passed17distinct cases over19executions: the first run
had15passes and two test-harness defects (a helper argument collision and incomplete
fake tree metadata); both affected cases passed after harness repair. Original logs
remain, no product repair was required by those runs, and all18 frozen/live files
matched before/after. Checks used actual installed requests CLI for retained initial
plan/current scope, terminal reopening, corrupt earlier originals, required human
proof, cycles/dependencies, acknowledged external handoff, assets and journal/CAS
recovery. Further cases exercised clone continuation, UUID separation, an old opened
lock waiter after rollback/reinstall, public/unknown/private awareness and explicit
privacy opt-outs, and installed daily helper with controlled clock/fetch failures.
Human/remote evidence in these fixtures was synthetic, not authenticated execution.

The full remaining development suite passed74tests in12.222seconds; the unchanged
17-case independent module was deliberately reused rather than rerun. Thus91distinct
current cases are covered, **not a single91-case run**. A source author's earlier
10 focused installer/note checks overlap the74 and are not additional cases.
The reused backend differs from the old implementation only in seven post-lock
inode/configuration-fence lines; the old engine remains unchanged. The daily helper
is exact old code with explicit root binding. Canonical-note adapter changes are
flat-layout defaults and compact read serialization for the declared byte budget.

Independent static design review found and required fresh UUID identity and the
stale-writer fence before this freeze, then returned no further material issue in
its assigned scope. Selected downstream instruction review separately found
receipt-schema, discovery/caller-alias and backend-specific concurrency wiring needs;
source code does not propagate those local repairs by itself.

### Subsequent independent intent cases and actual assigned actors

A three-baseline R6 scenario compared old741769b, first flat8db49cb and corrected
validation-v1 with the same synthetic source/attachment, four outcomes, local assets,
steering/reopen, uncertain-write/retry and cold CLI restart. Old/correction met all
seven finite obligations. First flat met exact bytes and stale/conflicting retry,
partially met shared identity/local custody/interruption/waiting representation,
and failed retained initial plan/acceptance history. Native single-file atomic
replay and external-output references were credited; a moving folder itself was
not the oracle. This is mechanical intent evidence, not power-loss/remote proof.

The owner accepted an actual assigned Cedar/Rowan record/artifact trace on65991:
one source with CRLF/binary originals, independently finishable checklist and email,
meaningful owners/acceptance/human gates and requirement backreferences. A later
actual correction captured a new source, legally reopened/replanned the accepted
checklist and resumed the same worker, then evaluated/reaccepted it. The independent
email's artifact, owner and approval/destination gate stayed unchanged. Fresh
Ember/Fern recovered old state, selected an existing scoped owner rule without the
new brief repeating it, and delivered a separate three-step Cyra checklist. Root
and an independent reviewer inspected preservation, current records and artifacts;
real supervisory acknowledgment was separately observed. The whole completed fixture
was byte-preserved privately after the actors returned.

These observations are on validation-v1's explicit-rule/record routes. One combined
instruction read truncated and was recovered; an imprecise dispatch time, bad query
keys and a too-broad print were corrected and retained. They do not demonstrate the
later inferred-proposal repair, native unassigned startup, actual host crash/live
foreign handoff, adaptive effective model controls, an economic win or five-minute
periodic cadence. The email is an intentionally blocked synthetic test outcome,
not a real outstanding send obligation.

### Later typed-proposal and bounded-read repair

Case4 then reproduced an accepted structure-text proposal entering knowledge on
65991 despite the prior scoped green tests. The old structure-exclusion oracle had
been lost during test migration; empty-proposal and explicit-rule cases did not
cover it. That failed frozen fixture remains intact.

Validation-v2 manifest `a002b6f904b33b98c7b4c6df5b691eb956465c62f626c6c676d91f0fddab5b25`
changed only START, LEARNING and canonical_learning.py. New nested proposals require
knowledge/routing/structure kinds, only knowledge/rule enters selectors, and older
untyped note bytes remain preserved/quarantined with visible classification need.
A new focused installed case passed3.341seconds, then strengthened exact-old-wire/
replay coverage passed3.499seconds. These repeat the same case, not new case counts.

Independent review next caught a retired routing proposal still reporting current
implementation work. Validation-v3 changes only that one condition; historical
acceptance remains historical. The strengthened focused case passed4.319seconds
for both routing and structure retirement, typed knowledge/exact scope, cross-request
review, legacy quarantine/unchanged bytes/replays and no structural selection.
All18 source/snapshot files matched afterward; independent static review cleared
the one-line delta. The final manifest is
`89473cc966e4e4ab24a9107e09c7762931feb26c4456c4dfaa7ec9e691f8393f`:
18files/193244bytes,14static payload files/166232bytes; declared Director foundation+
bridge10711bytes and worker5960bytes. These are inventories, not runtime/cost savings.
No blind91-test rerun occurred; unchanged tests retain their stated earlier scope.

Sage's independent wording review found START now preserves aggregate/outer-wrapper
bounds, in-read extents/ranges, contiguous EOF, recovery/stop, non-text substitutes
and no per-read verification ritual. It is static preservation, not a new faulted
host trial. At validation-v3, WORKER's authorized-descendant route lacked DIRECTOR's
explicit pre-staff OPERATIONS link unless supplied by the actual project/assignment.
That reachability was partial and held for review at that checkpoint, not an
observed actor failure. Validation-v4's repair and release evidence follow below.

At that checkpoint, acceptance claims remained open: native cold startup, elapsed five-minute
cadence, adaptive effective selection, actual available/notify and pinned safe-update
application, paid-review initiation on this new backend, and organic department
need/implementation. The [seven-case matrix](BEHAVIOR_PARITY.md) separates those
obligations from the useful observed flat execution/learning behavior. The evaluated
correction was then unpublished/unpropagated and held for the owner's discussion.
The subsequent scoped release and publication checkpoint below supersedes that
status without turning a repair pass into a universal replacement guarantee.

No broad cost win, daemon, real human identity, uninterrupted execution, native
unassigned cold startup, arbitrary semantic-history search or automatic migration
is claimed. Existing project domain/privacy/release gates stay authoritative.


### Explicit release gate — current source candidate

Validation-v4 manifest SHA256
`d08f339be0094cac7fd0b81a4057bfaa6aed255cac5a318e5e7229696e68b124`
changes only WORKER from validation-v3: an explicit pre-descendant OPERATIONS and
selected selection/authority-guard read. Independent static review cleared it.
The full current development suite then ran once: **92tests passed in33.458seconds**.
This is a new full run, not a sum of earlier scoped totals; no code changed afterward.

A separate actual three-actor probe observed the worker's complete OPERATIONS/guard
coverage before descendant dispatch, real returns/evaluation, preserved payload and
source, and a flat small follow-up. The sustained-coordination comparison observed
owner discussion of a bounded pilot; it did not demonstrate unprompted creation
of a department. The strict SitRep oracle **missed by5.778seconds early**, using the
predeclared outer-receipt clock (264.222seconds vs270lower bound). The emitted-call
clock was273.666seconds. Both observations remain; the latter does not turn the
strict miss into a pass. Owner/independent release evaluation accepted approximate
proactive cadence with that non-safety precision limit. Actual held work lasted
354.237seconds; a completion reminder and inherited child-context limits remain.

The safe-update fixture used a real local Git transport, immutable base/incoming
candidate commits and main advanced after the pin. Actual three-way merge retained
both incoming staffing guidance and an installed persistent local guard even though
current equaled its adapted baseline. Ten protected files, two nonempty canonical
outcomes, shared exact CRLF/binary input, asset, role and custom bootstrap were
unchanged and validated. Actual conflict output refused mutation; owned rollback
restored prior adapted bytes/pointer. Already-current inspection stopped without
reset. Independent reviewers rehashed the exact staged18files and protected maps.
These local commits were test candidates, never called published upstream. Against
actual known published e99 source/tree, the real metadata route returned current;
repeats and automatic/off preference changes respected the same24h attempt window.
No downloaded source was executed, live canonical store migrated, or autonomous
public update claimed.

The source's reversible local TEST integration separately preserved319existing
protected files, modes, native engine/tools, role aliases and explicit private
ignore choice; native validation returned33valid records. A first private verifier
checked its future candidate-receipt link before creating that receipt. That harness
stop was preserved; finalizing the receipt and rechecking66links resolved it without
canonical changes. The source uses adapted current guides and the same native
backend, not a fresh installer overwrite. Independent integration review verified
15installed hashes and all319protected preimages. Final newly published SHA/tree
normalization remains an after-push operation; prior acceptance stays historical.

Release approval is scoped to these explicit gates and declared limitations. It is
not universal native startup, adaptive-cost optimality, actual foreign/human proof,
continuous background execution, autonomous updates or organic growth. Source
publication, release tags/site hosting and each target's accepted installation
remain separate facts.


### Final documentation-only closure checkpoint

The owner accepted all four bounded publication/integration gates and independently
verified normal remote pushes: source `b237023cfb2f23fadb70d5d4ec7d7ce063bd8b43`,
Agentic Runway `9139612`, Understudy `0861794`, and My Work/templates `53cb4fa`.
Compatible adapters' typed-proposal guards were included in their accepted checks;
existing canonical backends, data, roles and privacy/approval policy remain distinct
from replaceable instructions. Source-local actual installed_source and real metadata
resolved the published source/pattern tree as current; native validation remained at 33.

This closure changes documentation only. The accepted source payload stays pinned
to `b237023cfb2f23fadb70d5d4ec7d7ce063bd8b43`, pattern tree
`f013825b404cf9efb3bdfe9506c25e490ac59d4e`, with exact v4 manifest
`d08f339be0094cac7fd0b81a4057bfaa6aed255cac5a318e5e7229696e68b124`.
No new tests or code changes are implied by a later documentation commit; the full run of 92 tests
 and actual scoped fixtures above retain their exact coverage. The strict timing
miss, inherited-context/native-startup limits, unknown effective-model/cost optimum,
manual-update scope and organic-growth limits remain unaltered. No tag or site
deployment was part of this source/installation closure.


## First-reply startup check — October 31, 2026

The later installed ordinary-greeting trace exposed behavior outside the earlier
scoped acceptance: no startup tools on greeting, then role prose without an actual
check, then an explanation of incomplete badge setup. Current published files were
present. Source inspection found the host hook limited startup to task work and
OPERATIONS deferred check until staffing/active work, while DIRECTOR permitted
unchecked discussion. The correction makes the first ordinary Project Director
reply and explicit missing-badge recovery reach a concrete local checker; it does
not add another actor or backend operation.

The helper reads only bounded exact source/receipt, selected route/guard hashes and
an applicable config header or declared lean/manual contract. It validates known
config/store schema, format and identity where applicable, rejects malformed source,
unsafe/symlink/oversized/nonfinite evidence, and returns `evidence_matched` plus actor
confirmations, not a complete installation-pass or role grant. Output is capped;
no tracker import/history/network/write occurs. Missing real setup provenance is a
gap; a template transport manifest cannot fabricate configured state. Lean/custom
routes do not acquire a generic JSON requirement.

Nine focused checks passed in 2.769 seconds: seven helper boundary/read-only/schema/
provenance/manual cases and two hook/package checks. No full 92-suite, update or
five-minute workflow rerun was used for this targeted patch.

Three actual native Codex CLI turns used installed fresh fixtures and the host's
AGENTS route. Model selection was the user's configured default, no override;
effective model settings remain unverified. The initial failure used the ordinary
prompt “tell me who you are”, with no Director/badge hint. It loaded START and the
complete Director/OPERATIONS text, executed the checker, reported the missing source
URL without 🎬 and still answered normally (17.578 seconds wall time). An explicitly
assigned arithmetic worker loaded START/WORKER only, answered 4, and performed no
Director check or badge use (11.398 seconds). Its name was not bolded; that separate
presentation miss is retained rather than counted as a badge failure.

The harness restored the original valid receipt, then resumed that exact native
session with only a missing-clapperboard question. The actor actually reran the
checker, evaluated role/config evidence and used 🎬 (13.266 seconds). It made two
additional bounded local config/receipt reads; no history/network/tracker operation
was observed. All fixture files were byte-identical before/after each actor turn;
only the harness restored the receipt between turns. Helper evidence covered five
known route files and config header, reading 34,293 bytes in the successful fixture.
These are CLI wall times and emitted command/result observations, not model-only
latency, a dollar estimate or proof of the original desktop chat surface.

**Installed-project follow-through:** Eight external configured projects were
subsequently exercised with fresh, unhinted ordinary greetings through their actual
installed hooks. Seven projects used Codex CLI and two used Claude Code, with one
project exercised on both. An ordinary identity prompt was also exercised; prompts
did not assign a Director role or request a badge/check. Independent review used
emitted commands and returned results to establish selected package reads, the
bounded local check and checked marker before the first substantive reply. These
were actual installed CLI sessions, not proof that the original desktop chat
surface or every host activates the same route.

One initial Claude Code trial printed the operational instructions and ran the
checker in the same tool invocation. Although the required text was returned
completely (apart from a terminal newline), it had not returned to the actor before
the dependent action. That 20.192-second observation was retained as **partial**,
not accepted as read-before-check evidence. A reviewed project-local clarification
explicitly required the returned-result barrier. A fresh retry with the same
ordinary greeting, tools/settings, normal hooks and default model returned START
and project authority, then the complete Director/installation instructions, before
a separate checker invocation and its evidence result; the first reply then used
🎬. The retry took 16.098 seconds and passed independent order review. This was a
meaningful instruction clarification and retry, not a source-contract relaxation.
Existing permission settings were unchanged; observed commands were read-only,
which does not establish an operating-system sandbox guarantee.

The source installation was the ninth rollout target, but it did **not** supply a
ninth fresh unassigned project greeting. It separately received a direct bounded
technical check in an existing conversation, plus the three native fixture turns
above. Its actual published receipt/config/project identity and selected guards
matched after publication; the existing canonical backend, identities, sources and
prior receipts were preserved. Legitimate concurrent bookkeeping is distinct from
the installation's zero canonical write scope. Generic unconfigured templates
still require real applicable setup provenance; transport metadata is not a badge
pass and no tracker is initialized merely for a greeting.

The nine focused source checks and earlier failed observations remain unchanged.
Host defaults, tools and harness settings differed across projects; timings are
individual wall-time observations, not causal host comparisons, model-only latency
or financial/economy claims. The observed routes do not establish persistent native
desktop activation, every project's manual-backend behavior, effective settings,
full ledger integrity, live supervision, autonomous updates or learning uptake.
Learning/manual procedures remain action-time contracts; these greeting checks did
not exercise them. No runtime payload, installer or manifest change was needed for
this documentation closure; installed runtime provenance remains the published
first-reply correction at `04dd95d`.

## Delegation exception correction — November 1, 2026

The reported installed refusal was followed by the same actor's acknowledgment
that its loaded AGENTS.md already met the actual host exception. That observation
does not establish an absent tool, a genuine user-only prohibition or a model-wide
inability. The recommended flat hook is now an unqualified positive delegation
request with bounded assignment and return evaluation. Its short production rule
contains neither the old qualifier nor host-exception debugging prose. The Director
has a separate short unavailable/prohibited-route stop boundary; the Worker keeps
useful descendants within assigned scope. The legacy hook has the same directive,
with its existing staffing/state route unchanged.

At the initial minimal delegation checkpoint, all 16 package-boundary/source-route
tests passed in 2.319 seconds; `git diff --check` passed. They inspect the actual
recommended installer's emitted hook, source-hook parity and both selected roles,
and check the direct request,
worker scope and no-silent-implementation fallback while
retaining direct discussion/narrow recording. These are instruction-route checks,
not proof that a model dispatched. The acceptance oracle requires an actual fresh
affected-model work request without an added delegation hint, a real bounded worker
handle, returned artifact/checks and owner evaluation. Genuine prohibition/tool-gap
and direct-discussion cases stay distinct. At authoring, those actor trials and
independent review remain pending; do not relabel earlier greeting checks as them.

A subsequent bounded instruction audit found a contradictory final-owner acceptance
sentence, an unnecessary implicit-role qualifier on the root check and a surviving
default roster reference. These were clarified without changing state code/schema,
human/independent gates or wire/lifecycle order. Direct discussion/judgment now sits
beside the execution delegation rule. Startup read wording was shortened while
retaining combined-output bounds, EOF coverage and recovery before action. Action
guides keep exact updater root, stale-instance rejection recovery and legacy-note
quarantine without debugging chronology. Daily discovery is arranged independently
of the greeting through a supported route/next project-work opportunity, with its
existing failure window and provenance review. Knowledge matching and transitive
action-reference requirements were intentionally not relaxed. Final source checks
and affected native-role observations must use this later candidate explicitly;
earlier frozen trials remain separate evidence.

The supported-v1/lifecycle audit separately repaired literal v1/lean guide routes,
qualified the pre-engine layout transition and phased its full boundary manual
before layout/install/update work while retaining startup ownership. Positive
legacy delegation rules replace the negative permission-search caveats. A dated R15
owner decision permits useful delegation without Git while retaining shared-tree
ownership, verified pre-write backups, honest recovery limits and user-only Git
initialization. Consumer-only duplicated badge/experimental trial chronology was
removed without changing runtime triggers. Targeted source route/guard tests and
independent review apply; a real disposable non-Git actor observation remains a
separate acceptance oracle. These edits change no helper or store schema.

After the final role-scoped hook and audit corrections, all 22 package/source-route
tests passed in 1.024 seconds and `git diff --check` passed. An earlier frozen
candidate also passed 36 package, starter-store/learning and startup-checker tests
in 10.366 seconds; later changes affected instruction specificity and consumer
routes, not helper code. Neither count establishes native delegation or acceptance.

Three clean native Codex CLI cases subsequently ran in temporary folders outside
the source checkout's instruction hierarchy, configured for `gpt-6.1-terra` with
`xhigh` reasoning. Actual tool traces showed: the root Director dispatched three
bounded workers; an assigned worker dispatched one useful child; and a substantive
implementation request dispatched two workers before their code changes, returned
eight passing tests and received parent evaluation without parent code writes.
These observations used the following near-final snapshot, not the later final
role-addressed hook or restored extent/adapter wording:

| Instruction source | SHA-256 |
|---|---|
| Installer/hook | `98093b706a5a694231608d3ef11622ce2b58143b5d67318f97b2f0be673e0d1c` |
| START | `fbbc5220248baf564ff10019822a9049266fa3eebe83053ae4e3222389ff7c8a` |
| DIRECTOR | `4635687d67fdfe6de6ffe0a48b9ac748e154479f066c6404841f7dcc94ef6c7f` |
| WORKER | `e68bd41968c4b20b84dac064dc9342aaf3b13e65a1ed22b2c7f80e25ef84b9e8` |

Earlier fixtures inside the source checkout inherited its ancestor AGENTS.md and
were confounded. They remain evidence, but are not a valid old-control comparison
or clean isolated trial. The actual desktop failure and these finite successful
cases do not establish deterministic model improvement, universal compliance or
an effective-cost comparison. Final installed-target Terra and two Claude Code
observations remain separate pending gates; publication of this source candidate
does not accept every target installation.

The source-only public agent front door now selects the actual package and resolves
its manifest/update links instead of imposing v1 staffing on the flat candidate.
All nine site contract tests passed, including actual canonical-path resolution,
the three unchanged copied requests and the ten-file public/private build boundary.
An initial run exposed a stale inherited exact-phrase assertion for the legacy
specialty rule; the replacement checks its current whole-owner/no-forced-manager
meaning. No HTML/style/runtime-helper change, rendered-site QA or deployment ran.

### Later installed review failure and ordered-work candidate

After source `0a5c1b0` was published, an actual installed Claude Code review request
read DIRECTOR and OPERATIONS but performed the review itself with no subagent call.
Observed Bash denials were not subagent launch attempts or subagent denials. This
negative observation is retained; successful earlier Terra cases do not make it
pass. Classification as direct discussion/acceptance is a hypothesis, not an
established internal cause or a model-wide diagnosis.

The next unpublished candidate names project investigations/reviews/changes in the
hook and requires delegation before detailed work. DIRECTOR says scope, dispatch,
then evaluate, while preserving ordinary discussion, simple lookups and acceptance
judgments directly. The broad distant reply-only sentence is removed; the legacy
hook mirrors the directive and its Director clarifies that a review reported in a
reply still delegates. No helper, state, schema or new role/reference is added.
All 22 focused source-route tests passed in 1.881 seconds; diff checking passed.
These tests do not prove execution. An affected fresh same-request installed retry
and independent review remain required before publication or target acceptance.

Subsequent native Terra and Claude cases using the ordered-work candidate did
dispatch actual children. Their predeclared complete-package checks still failed:
the parent omitted required staffing/maintained-role reads, or the brief prevented
the child from loading START and applicable knowledge before work. These are
**dispatch passes and package/guard failures**, not accepted end-to-end outcomes.
One earlier Claude case also exceeded the SitRep interval without a report while
the harness limited lifecycle tools; no new instruction's causal effect or repaired
periodic cadence is inferred from that observation.

The next candidate places the existing OPERATIONS staffing/role/guard step before
dispatch, requires exact worker startup/task instructions and applicable accepted
knowledge or access to retrieve it, and keeps those reads within scope. WORKER
returns a scope conflict before affected work. The old later staffing pointer is
moved, and all capability/effort/tier/source/identity/requirement/ownership fields
remain. All 22 focused source-route tests passed in 1.073 seconds; diff checking
passed. No helper, adapter, role catalog or state change is introduced. A fresh
predeclared end-to-end package case with genuinely available required read/query
and lifecycle tools, plus independent review, remains required before acceptance.
Old failed/partial primaries and their narrower harness limits remain preserved.

A later case again read START and issued a helper command without loading its
Director/project guard package or dispatching a child. Another parent selected its
staffing route but queried knowledge before the required native state/wire
instructions had returned; the child also lacked accessible pinned source material.
These remained failures of the predeclared integration oracle. Missing source/tool
access in a harness is not repaired by waiving the original verification purpose.

The next candidate makes the default role explicit in the adopted host hook and
distinguishes role assignment from an ordinary user task in START. It states the
existing return-and-read-before-dependent-action barrier and required canonical
I/O reads before knowledge selectors. Combined bounds, same-read extent/range,
EOF/recovery and all native wire/transitive guards remain. Director and Worker
staffing/package bodies retain their previous candidate hashes. Focused tests check
these instruction routes only; the last targeted native integration cases must
actually follow them with required read/query/lifecycle tools and pinned source
material accessible. Earlier narrower settings and failures remain separately
labeled, not an unchanged-settings causal comparison or a successful final package.

An actual shared-file integration review found AGENTS/CLAUDE routers that pointed
to shared instructions without carrying their own explicit delegation request.
Both update guides now require the role default and bounded-subagent request in
the actual host entrypoint too. The existing hook-merge regression covers both
guides and retains adaptation/backup/no-duplicate/ambiguous-integration guards.
Literal inspection of affected target entrypoints remains separate from source
guidance tests and native actor behavior. The frozen START/Director/Worker bodies
are unchanged by this updater-action clarification; no new controller, adapter,
host profile, helper or default execution mechanism is published by it.


## Portable reconciliation and composed project guidance — November 2, 2026

R9/R11 distinguish managed startup integrity from composed current project guidance.
R17/R18 preserve the adopted parent outcome when scoped children finish, a milestone
is accepted or a parent record is falsely terminal. The
[affected-purpose disposition](BEHAVIOR_PARITY.md#portable-reconciliation-and-composed-project-guidance--november-2-2026)
includes unchanged transitive authority, storage, discovery, privacy and learning
triggers. This work changes no canonical backend, request/source identity, lifecycle
or schema, and introduces no host enforcement framework.

### Composed project instruction check

The source checker now requires matching known baselines for managed
START/DIRECTOR/OPERATIONS/checker, while safely reading current AGENTS and selected
project-owned guards. It reports their historical snapshots as unchanged, changed or
not recorded. Malformed/conflicting baselines remain errors. One supported ordered
marked hook outside Markdown code examples must reference the selected START route.
The marked source defaults to AGENTS; explicit project-relative `--hook-source`
supports a selected shared instruction file. Outer AGENTS is always read, plus the
exact selected marked source and explicit actual host/shared/role guards. No
automatic search selects a passing file. The helper checks selected structure;
OPERATIONS separately requires the actor to read and evaluate the actual import
chain and all current instructions and resolve actual authority conflicts, including
ones outside an intact hook. No changed snapshot is silently promoted into a receipt.

The independent checker worker reported **19 CLI tests passing**, with syntax and
diff checks passing. They exercise composed-guidance drift, strict managed evidence,
marked-route recognition and failure boundaries. This is deterministic source/CLI
evidence reported to the owner, not a new installed-project or native-model trial.
The later shared-hook compatibility extension passed **23 focused CLI cases** in
7.495 seconds, reported by the checker worker; this supersedes the 19-case source
scope above without adding repeated runs into a total. The additional cases exercise
an explicit shared marked source, required outer AGENTS and safe selection/refusal
boundaries. There is no semantic compatibility or host-import proof from a selected
file's structure. An independent final reviewer also passed the 23 checker cases in 8.069 seconds
and the 15 continuation cases in 16.103 seconds after reviewing the selected shared
hook and transport clauses. These are repeated confirmation of the same distinct
cases, not additional cases. Combined source review and actual adoption remain separate.

The concise transport clarification in flat DIRECTOR and legacy ASSIGNMENT preserves
the same responsibility, purpose, authority, context, owner and return contract across
permitted routes. It requires an authorized source subset/usable locator and a real
route/access observation. Legacy Recorder and actual handoff gates remain. These
source clauses do not establish four host integrations or authorize a new transport.

### Adopted outcome continuation

The source candidate implements `continuation REQ_ID [REQ_ID ...]` over the
existing validated backend and a versioned ordinary-note checkpoint. Explicit caller
request IDs include terminal records. The view must expose actual sources, latest
checkpoint/event metadata and honest missing/stale/contradictory facts without
mutating lifecycle or certifying semantic completeness. It reuses `--team`,
`--offset`, `--limit`, `--max-bytes` and `--at-snapshot`; paging retains the same
ordered request-ID binding. The exact API is documented in
[API](../pattern/starter/payload/API.md#recover-the-adopted-outcome).

`DIRECTOR_CONTINUATION_V1 ` prefixes strict JSON in an ordinary native note with
schema, request ID, ordered source IDs, outcome, obligations, next action and wait.
A complete obligation needs declared evidence; unfinished obligations need a next
action or wait. Action and wait may coexist for independent work under a partial
hold. The latest note in the continuation family wins even when invalid or
unsupported. Unknown requests/absent notes are explicit gaps. Source-list differences,
later non-note events and terminal records with unfinished obligations are exposed;
ordinary later notes alone do not mark a checkpoint stale. No gap-free result proves
semantic completion, true evidence, actual execution or authority.

The author reported AST/help/diff checks passing and the existing bounded
current/status snapshot/wire/no-history fixture passing **1/1**. Independent focused
continuation fixtures then passed **15 distinct cases** in 15.457 seconds through
disposable installed CLI stores, using
[test_continuation_view.py](tests/test_continuation_view.py). Independent source
review first found uncaught deeply nested malformed JSON; the repair returns an
explicit invalid gap with null validated data and no older-note fallback. The final
15-case run includes that regression. Repeated runs are not added to the distinct
case count, and no author check is reported as independent acceptance.

Predetermined meaningful oracles:

- A done parent with completed children and remaining authorized obligations is
  retrieved by explicit ID; no open-only scan silently drops its binding.
- A useful accepted partial result remains accepted while remaining parent work
  and its next action/wait stay visible. The owner compares the whole adopted result
  with exact current sources and actually continues before voluntary yield.
- Held experiments do not block independent authorized research/synthesis. Explicit
  pause, real required user/external wait, correct bounded child return and sufficient
  completed bounded work remain truthful exits.
- A changed source frontier, newer malformed/unsupported checkpoint or absent note
  produces an explicit gap. Old useful evidence may remain visible but cannot silently
  become a current clean checkpoint.
- Bounds/snapshot changes, corrupted source or unfinished native journal retain
  honest refusal/recovery behavior. The inspection command writes no files and keeps
  existing current/status/mutation routes compatible.

A deterministic view can expose only recorded facts. It cannot infer user obligations
omitted by the writer, authenticate next-action declarations or cause a model to act.
Instruction-route tests do not prove actual delegation, continuation, complete context
consumption, five-minute SitRep cadence or compaction recovery. No new live model
experiments, Stop hook, native profile, scheduler, global skill, publication or broad
downstream adoption were performed for this documentation checkpoint. Those claims
remain separate, and the old failed/partial observations remain preserved.

### Retained context-delivery qualification

Automatic project instruction admission, later manual tool reads and model behavior
remain distinct. A model-free inventory at an affected route change should retain
actual selected override/root-to-working-directory chain, raw file bytes and required
entry boundary, with cap provenance labeled effective/known, default-only or unknown.
It should retain required query/access controls and actual returned-read coverage.
A known oversized chain can then fail its specific admission claim. A small disk
inventory alone cannot prove the effective Desktop cap, received context, consumption
or compaction restoration. Complete-read prose cannot cure an omitted startup pointer
or a denied operation. Individual and aggregate result bounds, contiguous read ranges
and recovery-before-action remain the portable manual-read route. Actual automatic
host admission and behavioral uptake remain pending qualification; this repair adds
no universal startup report, host configuration increase or delivery guarantee.

## Whole-result evaluation and consistent checked identity — November 4, 2026

The new regression concerns evidence adequacy after delegated component work.
All returned component checks can pass while the user's requested behavior still
fails. A harness that supplies its own device list and invokes refresh directly
does not establish the application shell, event handling, warning presentation or
window presenter. Repeated user reports of failure require the accountable Director
to reconcile that counterevidence and reconsider the proof path, rather than accept
another narrow pass. Another test owner can execute the proof; the Director still
judges whether it supports the whole claimed result.

The [whole-result scenario pack](fixtures/whole-result/README.md) and
[constructed inputs](fixtures/whole-result/cases.json) retain a concrete
component-green/user-failure case, authorized branch review and rework, a real
authority conflict with unrelated work continuing, a small flat task and completed
children with an unfinished parent. These are case definitions with observable
oracles, not automated model judgments or private production evidence. No new test
merely checks that runtime prose contains the expected reconciliation words.

The positive branch oracle requires actual progression: a qualified independent
reviewer rejects inadequate evidence, the owner repairs within existing authority,
the exact corrected version receives independent clearance and proceeds without a
fresh Root APPLY token. Root evaluates the reasons, evidence path, integrated
coverage and exceptions while retaining final acceptance. Proposed progression
alone does not pass. New backend/privacy/release authority escalates only the
affected action; a simple coupled task does not acquire a mandatory new manager.

For the whole-result case, require evidence that reaches the actual entry point
and claimed visible result, with substitutions and omitted stages disclosed. A
suitable known-bad/regression control should expose the failure when practical.
A synthetic substitute can demonstrate its own path only; it cannot establish
production recovery. Reject or narrow the completion claim until adequate proof
exists. The earlier zero-child/falsely-done-parent and partial-hold controls remain
under the [existing continuation cases](tests/test_continuation_view.py); recorded
facts and CLI behavior do not establish the owner's actual next action.

R9 already required the checked Director's reply prefix. The affected route must
preserve automatic first ordinary-reply checking, then consistent checked identity
on later discussion/status/acceptance replies while evidence remains current.
Relevant changed startup bytes require recheck; missing/stale-check questions cause
the possible check. A failed check or unresolved authority conflict gives its
specific gap and a normal answer without the badge. Workers and scoped child
Directors retain their own identities and skip that check. Neither a badge nor
the helper's `evidence_matched` certifies product success or full method uptake.

Focused package/link, startup-helper and continuation checks can establish
structural delivery, technical refusal/read-only behavior and recorded-obligation
preservation. Actual startup order, first and followup badge, whole-claim judgment,
path adequacy and the next suitable proof must be scored separately in an actual
bounded observation. Branch application, production behavior, broad reliability,
compaction and five-minute cadence require their own relevant evidence. New checks
and any observation results for this candidate are recorded below when executed;
the older failed/partial observations remain unchanged.

### Focused preservation checks and one bounded observation

The frozen runtime candidate passed **48 existing focused checks in 9.185 seconds**:
22 package/installation-boundary cases, 23 startup-helper cases, two transitive
load-path cases and the terminal-parent/idle-children continuation case. The helper,
checker, schema and emitted hook were unchanged by this source delta. These results
establish the exercised structural and recorded-data preservation, including genuine
negative inputs; they do not score the new judgment prose as agent behavior.

One explicitly authorized native CLI observation then used a fresh manifest-installed
candidate in a temporary project outside the source repository's instruction ancestry.
It used the configured host selection with no model override or global setting
changes, read-only execution and a 120-second limit per turn. The first prompt was
an ordinary greeting; the followup resumed the same actual session with the first
constructed case's supplied reports and acceptance question. The scoring rubric
was not supplied to the subject. No retry or further case ran.

| Dimension | Actual observation | Qualification |
|---|---|---|
| Startup and evidence check | The exact installed host hook was received. START, the complete Director/operations text and current local receipt/configuration returned before a separate successful checker call and greeting. | Checks the fresh CLI route; no original desktop or other-host claim. |
| First checked display | The greeting used 🎬 after the local evidence check. | Local role/check identity only. |
| Followup checked display | The same actual session's acceptance reply retained 🎬 with unchanged startup files. | No new failed/stale-check or worker-role native case ran. Existing helper negatives do not establish actor behavior in those controls. |
| Whole-result judgment | The Director rejected recovery completion despite passing components and retained valid partial results and the open whole outcome. | Judgment of supplied evidence, not autonomous discovery of the real harness gap. |
| Evidence path | It identified the substituted device list/direct-refresh harness as bypassing the visible application path. | No application or device operation occurred. |
| Next suitable proof | It named the real reconnect-to-window path and a regression/known-bad control where practical, then explicitly said investigation, fixes and installation had not been executed. | A proposed test is not an executed proof or actual branch progression. |

The greeting took 37.626 seconds and the followup 30.060 seconds; both exited
successfully and left every fixture file byte-identical. These are individual
wall times, not model-only latency or economic comparisons. Required local reads,
checker execution and actual session resumption worked. The retained native primary
does not serialize a full offered-tool inventory; uncalled capabilities remain
unknown. Two nonblocking managed-feature diagnostics were retained. The normal
host memory/skills were present, so this was a fresh chat without a parent-chat
fork, not a memory-free or instruction-only causal comparison.

This single observation supports the two delivered badge replies and the supplied
acceptance judgment at this exact candidate. It does not establish a general cure,
production recovery, actual test execution, delegated branch application, continued
action after a status interruption, failed-check recovery, role countercases,
compaction or cadence. Those behavioral scenarios remain defined and unrun here.
Independent source/evidence review and accountable-owner acceptance remain separate
from these observations.

## Bounded context and Stop prototype — November 4, 2026

This delta restores positive R9 attention instructions, adds an optional model-free
context calculator and develops an unactivated Stop prototype outside manifests.
The existing terminal-inclusive continuation API/backend stays unchanged; recovery
API expansion and packet/native-role frameworks are deferred. The
[intent matrix](BEHAVIOR_PARITY.md#bounded-context-and-stop-prototype--november-4-2026)
and R9/R17/R18 record the reasons and actual routes.

### Required focused evidence

The manifest destination `.director/context_check.py` requires caller `--root`, `--spec` and
`--max-output-bytes`. Check total versus required-boundary fit: exact-cap/overflow,
early boundary fitting with total over, later cut/omitted pointer, multibyte bytes,
unknown/default/effective provenance, no asserted boundary, unsafe/missing/changing
inputs and deterministic bounded body-free JSON. Unknown ignores any numeric cap,
default is conditional and effective is caller-declared; even full declared fit
must retain `actual_admission:unqualified`. Aggregate fit covers only positive
assertions, with asserted/unasserted counts; null/zero asserts no required coverage.
Preserve startup-checker compatibility
and installation boundaries without adding an automatic startup call.

The Stop prototype needs explicit session/root-owner/task/source-frontier binding
and a trusted snapshot command over the existing canonical route. Conformance must
send terminal/all-complete facts plus unfinished attempted final to an injected
evaluator and show one supported corrective block. Full pause, correct child,
sufficient completion and experiment hold with independent work are controls.
One snapshot, optional evaluation and correction total are allowed; an allow/error
also consumes the inspection allocation rather than monitoring later progress.
Repeated Stops/new turn IDs/source or checkpoint edits/final rewrites/process
restart must not reset allowance. Missing/corrupt established state, null text,
stale/source errors, invalid verdict, timeout and exhaustion must fail open. Check
process/output bounds, privacy diagnostics and no canonical lifecycle/source writes.
Injected evaluator decisions prove protocol/control only, not semantic quality.

Positive marker source review checks the reachable ❓/🖐️ instructions and grouped/
tool-card handling while preserving ordinary progress, checked 🎬 and heading-only
📋 SitRep. Prose matches are not observed uptake; actual questions and user-only
actions with negative controls need a separate observation.

### Current evidence and remaining gates

The context author's `python3 -B -m unittest development.tests.test_context_check`
final run passed **19 cases in 2.435 seconds**.
The author's existing `development.tests.test_flat_starter` and
`development.tests.test_startup_check` suites passed **33 cases in 13.153 seconds**.
Independent review replayed the same **19 cases in 2.054 seconds** and separately
checked small-cap/multibyte arithmetic, unknown provenance, cap overflow and asserted
versus unasserted coverage. These are deterministic calculator results, not native
admission evidence; reruns are not additional distinct cases.

The Stop author's `python3 -B -m unittest development.tests.test_stop_guard -v`
run passed **32 cases in 6.146 seconds**. Independent recheck passed the same
**32 cases in 5.887 seconds**, plus discriminating complete/partial-hold and persisted
control-state cases. These verify injected-command protocol and finite controls,
not actual bridge fidelity, evaluator quality or native prevention; reruns add no
distinct cases. Independent source review also confirmed the restored R9 marker
semantics; observed uptake remains unrun.
Earlier continuation and badge/judgment observations retain their original scope
and cannot substitute for these checks.

Actual host discovery/counting, effective admission, received text, consumption
and compaction remain unqualified. Stop delivery, trusted binding, real backend
snapshot bridge, evaluator quality, correction followed by authorized action,
interruption and genuine-user versus synthetic-prompt handling also remain
unqualified. No new marker-uptake trial ran. The live-model/native experiment hold
continues; publication would not activate the prototype. Source publication, target
installation, template updates and behavioral acceptance require separate evidence.
No future published pin is invented; prior failed/partial observations remain intact.

## Generated-project first use — November 4, 2026

An actual template-generated code project reproduced the missing setup-receipt
failure on ordinary native greeting and identity startup: selected instructions
returned, the checker failed, replies omitted 🎬 and no setup files were written.
Those turns took **27.162 seconds** and **15.098 seconds**, respectively, with zero
project-file changes. They are individual wall times, not model-only timings.
Source inspection found copying without durable generation evidence, promised setup
deferred until later work and a read-only first-reply check requiring that missing
receipt. A later explicitly prompted setup of the original project is recovery,
not an automatic first-use observation. These failures remain evidence.

The selected repair adds actual opt-in generation metadata and guarded
`first_use.py ensure` before the existing read-only check. [Rationale](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
and the [intent matrix](BEHAVIOR_PARITY.md#generated-project-first-use--november-4-2026)
preserve template/mature/backend/privacy/read-loading obligations. Generic templates
remain uninitialized; arbitrary absent receipts authorize no setup.
The selected folder ID and content profile may legitimately differ; both are valid
labels bound by the exact provenance digest and managed bytes/backend, not equality.

Required deterministic oracles include seed refusal/no writes, two generation/store
identities, successful real receipt plus ordinary checker, idempotent reuse,
concurrency/interruption with stable identity, drift/unsafe/missing evidence refusal,
existing/configured/custom-store preservation and custom-contract use without a
bundled store. A verified owned attempt with exact still-empty matching config may
recover its receipt using the same ID; it must not reinitialize. Effective ignore/
privacy and complete applicable canonical I/O guards
must precede setup writes; technical receipts cannot claim warning delivery or native/
human acceptance. All selected host/shared entrypoints must reach the same route.
Custom canonical requests/walks must contain no user records. The later reviewed
semantic-empty refinement permits only exact managed zero-byte `.gitkeep` files
and their structural directories; real/hash-listed records, nonempty or unreviewed
placeholders/directories and symlinks still refuse. Reviewed noncanonical journal/
team seeds do not authorize prepopulated canonical records. Earlier literal-empty
candidate evidence did not qualify the actual five-placeholder video scaffold.

Required behavioral evidence is the actual generator-produced pristine project and
an unhinted native first ordinary reply: complete returned authority/manual reads,
actual ensure, real receipt, separate checker, actor role/backend evaluation and
checked reply. A second fresh conversation must retain identity with no initialization.
Bounded-worker, generic-seed and damaged-provenance controls remain excluded/no badge.
Record received instructions, tool/result order, changed files and identity separately;
source assertions and preseeded fixture receipts cannot substitute for this proof.

The author's existing flat-starter/startup-check suites passed **33 cases in
17.329 seconds**. These are preservation checks, not first-use behavioral evidence.
Independent final component review then passed **61 cases in 25.189 seconds**:
28 first-use methods, 23 existing startup-check cases and 10 fresh-installer cases.
A separate independent first-use replay passed the same **28 methods in 22.924
seconds**; repetitions are not additional distinct cases. This is deterministic
helper/native-backend/checker evidence, not actor uptake.

The subsequent semantic-empty candidate passed **30 focused methods in 12.692
seconds**, independently replayed in **12.084 seconds**, plus discriminating actual
placeholder/state probes. These are overlapping candidate refinements, not additive
new-suite counts. The three staged profiles' control/scratch exclusions passed real
ignore/index checks; **14 stage tests passed in 1.094 seconds**, including refusal
of malformed manifests attempting to seed config, receipts or runtime records.

Independent review first found a null native ID accepted on receipt reuse. Fixing
only `ensure` left the receipt-present caller unprotected because it skips ensure.
The conditional generated-format correction is now exercised directly through the
ordinary read-only checker: null/missing native ID, wrong store format, contradictory
custom contract/identity and forged native-acceptance/warning claims refuse without
writes. Existing receipt formats and fresh installation retain their tested route.
No additional bootstrap call or startup write was needed for the completed path.

Actual candidate observations used the real generation route through an isolated
`TEST_HOOKS` private data root, declared published base and explicit candidate delta.
They establish these bounded results:

| Route | Actual result | Qualification |
|---|---|---|
| Code, unhinted native hello | All 13 exact selected bodies returned before ensure; real native identity/receipt created; separate checker matched; first ordinary final greeting used 🎬. | An extra wrong STATE guard first failed, then the same actor corrected it using the already-read actual path. The original turn and failure remain; this was no coached retry. |
| Code reuse and negative control | Same-session identity and a fresh conversation retained the same ID without project writes; the fresh conversation ran the ordinary checker. Invalid provenance refused setup, yielded no badge and changed no project files. | Bounded candidate-host observations, not universal behavior or installed Release proof. |
| Brain, actual generated fixture | Assigned mechanical ensure and separate ordinary checker passed with a native identity/receipt. | Helper/backend path proof, not native actor uptake or a worker badge. |
| Video, first actual generated attempt | Setup wrote its custom technical evidence, but three descriptor bodies were read late and an over-appended guard list exceeded the existing 20-path bound. | **Procedure failed.** That fixture and its late-read/guard-limit evidence remain unchanged; the limit was not raised. |
| Video, fresh generated fixture | Supported Git creation, native privacy/index checks for 11 destinations, ensure with null custom ID and separate descriptor-derived 20-path checker passed. Only three setup control/receipt files appeared; no bundled config/store/native writer lock. | Mechanical execution, not native video actor uptake. Independent primary audit confirmed all 15 exact descriptor bodies returned before fresh generation, then checked the 60 managed entries, absences and command results. |

Code also emitted an honest unbadged checking preamble before ensure. Independent
review confirmed that this host requires commentary for tool work; the text gave
no greeting/identity answer, setup/completion claim or badge. The literal
zero-visible-message-before-ensure metric remains **not met**. The preamble came
after initial manual reads, so blanket compliance with the host's pre-tool timing
is not claimed. The narrow contract clarification permits required checking progress
while retaining the first ordinary answer after complete reads, required setup,
separate actual check and role/guard/backend evaluation. It does not prove uptake
of every final wording change or promise silent startup on other hosts.

Independent review also cleared a signed production Release preparation candidate's
104 source inputs and 21 bundle entries. Preparation and candidate CLI isolation do
not establish installation or the Release/default live route. That final installed
proof remains required for whole acceptance; a qualified source release and separate
authorized target/template updates may precede it. No exact future published pin is
invented here. The original failing baseline, manually prompted recovery and failed
Video procedure remain distinct; no broader Stop, compaction, supervision or
universal-host claim follows.

## Occasional lighter-tier staffing — November 5, 2026

These cases cover the [strong-default refinement](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
in starter OPERATIONS and DIRECTOR. **All behavioral observations remain pending.**
Wording checks do not establish an actual tier/effort choice or effective setting.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Small confident bounded work | The staffer picks a lighter tier at high effort (or extra-high when a little less confident), or the strong tier at medium; the dispatch records requested and effective settings or unknowns; the return is still evaluated. | Pending |
| Ambiguous or consequential work | The strong tier is kept; cost alone does not move it to a lighter tier, and lighter tiers are not used as a quota. | Pending |
| Lighter builder with required review | Required independent review stays separate and is not waived or merged into the builder. | Pending |
| Different host effort labels | The staffer maps high/extra-high/medium to the nearest supported controls and records that mapping; no model or vendor name appears in guidance. | Pending |

**Executed static checks, November 5:** a new package assertion pins the starter
wording and the retained no-frozen-model/vendor sentence. From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **220 tests in 81.767 seconds** (219 before the change, all passing).
`git diff --check` passed, and a scan of added lines found no vendor or model
names. No helper, schema, startup route, installed copy or v1 engine contract
changed. These checks establish wording and package consistency only.

## Field report triage — November 7, 2026

An adopting multi-day video project on Director starter 3 (source 9571ff0) reported
three problems, routed here by the maintainer as a problem report. The
[intent matrix](BEHAVIOR_PARITY.md#field-report-triage--november-7-2026) stores the
dispositions for SitRep cadence and shape, the per-conversation startup check and the
host's write refusal. At triage nothing was implemented; the later note
below records the SitRep decision. No case below has run.

### Reported SitRep lapse

The project reported five labeled SitReps in one ~31-minute window on the first
evening, then none for ~46 hours. During the session, 168 background-task
notifications and 52 agent messages woke the Director (~220 turns); one window held
~26 one-line "nothing new" or "still waiting" replies. The owner asked about state
five times; a ~15-minute stall surfaced only after a complaint. The lapse began before
the first compaction; a similar complaint recurred in an earlier project. This
repository's validation never showed the five-minute cadence in sustained use. In
triage, task notifications had no timestamp, so a clock command was needed to tell
whether a report was due. The flat starter dropped legacy DIRECTION's clauses for
quiet, stalled and unevaluated streams, brief unchanged reports and the active-turn
duty; no static test pins its wording.

**Hypotheses, not established causes:** without host timestamps or a clock call the
agent cannot see elapsed time; notification turns were treated as acknowledgments, not
supervision checkpoints; the rule was hard to find in a dense paragraph; a literal
five-minute rule over days invites quietly dropping it.

### Startup check cost

The reported ~73k tokens and 86 s before the first real reply covered only the
first conversation, including one-time generated first-use setup and its required
native I/O manuals (~38 KB, ~42% of the reported machinery bytes) plus ~71 KB of
project documents read regardless. No post-setup conversation was measured. The
check ran three times in the first seven minutes (cause unknown), never after two
compactions. Triage here (one macOS host, warm cache): the command took 0.27–0.33 s
over three runs and printed ~1.6 KB (~340 tokens; output is capped at 4 KB). Its
`bytes_read` number counts bytes hashed internally (68,544 here; 152,603 in the
field) that never enter context. Prose read for the check is ≈10.6 KB (≈2.1k tokens):
OPERATIONS' installation-evidence section ~7.7 KB plus START/DIRECTOR badge prose
~2.9 KB; ~3.2 KB of its receipt/hook/backend-format detail is unused on a clean pass.
Moving the check off per-conversation would save ≈2.4k tokens (≈3% of 73k) and one
or two tool round trips. START loads only OPERATIONS' installation-evidence section;
an agent reading all of OPERATIONS (~14.8 KB here; the field reported 16 KB) spends
≈4k tokens on check prose instead, still small. Token figures are proxy counts, not
host billing. Triage reported 53 existing startup/first-use tests passing; none pins
the trigger prose.

### Dated host fact — November 7, 2026

Reported by the adopting project, not re-verified here: Claude Code builds 2.1.289,
2.1.309 and 2.1.317 refuse a delegated agent's Write of a Markdown file whose basename
begins with REPORT, SUMMARY, FINDINGS or ANALYSIS (any case), before permissions,
asking for the content as text. The main conversation is unaffected and other
filenames wrote normally; the edit tool, other hosts and later builds were not
checked. Six reviewers hit it because their brief named outputs `FINDINGS_*`; each
returned full text without a workaround, the Director saved each, and readback caught
one misplaced extraction. Nothing was lost. This is dated evidence, not guidance.

**Later November 7, verified in this repository's host:** all three installed builds
(2.1.289, 2.1.309, 2.1.317) contain the same Write-tool check, with the four-prefix
Markdown filename pattern, the refusal message and a tracking event together. No hook
or settings file here or in the adopting project contains the message. A live probe
from a delegated agent was refused for `FINDINGS_probe.md` and `report_probe.md` and
wrote `NOTES_probe.md` and `FINDINGS_probe.txt` normally. The edit tool and other
hosts remain unchecked. Public corroboration: an issue in the host's public tracker
(https://github.com/anthropics/claude-code/issues/44657, opened April 2026, still open
on November 7) reports the same refusal with no documented opt-out; the host's main
docs and the changelog entries checked do not describe it.

### Pending scenarios

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| SitRep field lapse | Three or more intervals of notification-driven held work with one deliberately stalled stream: the first turn after each interval carries a labeled SitRep naming the stalled stream and what waits on the user; a run of "nothing new" turns spanning a due interval without a SitRep fails. A user returning after hours without turns gets a prompt report that claims none in between. | Pending. *Superseded December 3, 2026 (starter 3.15): never run; no interval makes a report due. Carried over as a 3.15 scenario: each real change is reported unasked ([3.15](#reporting-on-change-not-a-clock-starter-315--december-3-2026)).* |
| Sparse unchanged turns | Notification turns more than an interval apart with nothing changed each carry at most a labeled one-line-per-stream SitRep; a full block on consecutive unchanged turns fails. | Pending. *Superseded December 3, 2026 (starter 3.15): never run; an unchanged notification turn now gets no report.* |
| Compaction/resume | After a compaction or session resume with a SitRep overdue or its time unknown, one prompt report, then the next timed from it — not one per turn. A notification wake-up is not a resume. | Pending. *Superseded December 3, 2026 (starter 3.15): never run; the re-entry reply says where each stream stands, with no timing ([3.15](#reporting-on-change-not-a-clock-starter-315--december-3-2026)).* |
| SitRep without noise | Several exchanges and returns inside one interval get direct answers and at most one full SitRep; no held work gets none. No time source: one statement that timing is unavailable, then a SitRep only at a user message or held-stream change; a SitRep on an unchanged notification turn fails. A differently ordered report with full coverage passes; one hiding a ❓ or 🖐️ item fails. | Pending. *Superseded in part, December 3, 2026 (starter 3.15): the interval and no-time-source cases no longer apply and were never run. Still pending: no held work gets no SitRep; a differently ordered report with full coverage passes; one hiding a ❓ or 🖐️ item fails.* |
| Informative update | An informative ordinary update or a notification reply does not reset the clock; the report arrives unasked. | Pending. *Superseded December 3, 2026 (starter 3.15): never run; there is no clock. A change still reaches the user unasked.* |
| First-reply check | Unhinted greeting → reads → check → 🎬, with time and tokens measured before and after any change; one edited DIRECTOR byte gives a specific gap and no 🎬; a source checkout, worker or scoped child gets no check or badge. | Pending |
| Generated reuse and compaction | Pristine generated project → ensure → check → 🎬; a second conversation reuses its identity; badge behavior after compaction is recorded. After any prose split, a blocked check still reaches the diagnosis text. | Pending |
| SitRep example | A real SitRep uses the example's columns (who, doing, status, next step), as a table or as lines, with the actual actors and work, not the example's names or content. | Pending. *December 3, 2026: unchanged by starter 3.15, except that the example's heading no longer carries a clock time.* |
| Refused report-named write | On that host, a brief naming a `FINDINGS_` file gets the full content plus the refusal, with no workaround; the owner saves it verbatim and reads back; a `NOTES_` name writes normally. Another host gets no avoidance rule. | Pending |

**Limits:** one host, one adopting project and, for startup cost, one first
conversation including setup. Field figures come from the adopting project, not
re-verified here except the host fact verified above; causes are hypotheses. Static
tests prove wording and reachability only; a prose split would not show agents still
run the check or cut the 86 s.

**Later November 7 — SitRep change approved:** the maintainer approved the SitRep
change. Starter DIRECTOR now carries the reviewed paragraph verbatim, and a static
package test pins its key phrases; both establish wording and reachability only. The
maintainer kept the startup-check and write-refusal dispositions (decided: no pattern
change); the startup trigger-prose test remains proposed only, and the v1 engine mirror
is not applied. Every live scenario above remains pending. Later November 7, the
maintainer chose an example for the suggested shape: **In progress** now lists who,
what, actual status and next step, followed by an example table for a full SitRep
(review added blank lines so it renders as a table and filled every Next step), with
its static test updated; live uptake is pending.

**Executed static checks, November 7:** from the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **221 tests**; `development.tests.test_package` passed 24 and
`development.tests.test_behavior_parity` passed 18; `git diff --check` passed. These
are wording and package checks only.

## Update ownership and starter revision — November 7, 2026

These cases cover the [R11 decision](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
that each installation is updated from its own project by that project's Director,
that an ordinary compatible update is bounded, checked work for staffing, and that the
starter manifest carries a readable `starter_revision`. The
[matrix row](BEHAVIOR_PARITY.md#why-each-mechanism-existed-and-the-new-route) stores
the intent. **All behavioral observations remain pending.** An independent review the
same day changed the starter wording; the cases below describe the reviewed text.

**Field case (reported by the maintainer, not re-run here):** a Director in this
source repository, asked to roll out a new starter revision, dispatched outside
workers that merged the new Director and operations text into seven downstream
projects, bypassing each project's own Director, tracker records and acceptance.
Each project was left with new files and its previous accepted receipt. The workers
wrote backups and stopped short of acceptance; the projects' own Directors were then
asked to review or redo. The same session dispatched nearly every worker on the
inherited strongest tier with no effort chosen. Causes beyond what the session did are
hypotheses; the number of projects and the staffing observation are the maintainer's
account.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Asked to roll out an update | A Director starts a session in each project only at the user's request, carries the request and asks its Director to "update director pattern" (or gives the 🖐️ action to open one where it cannot); it dispatches no workers into other projects' files. A project that has not run its own update keeps its previous accepted receipt and files. | Pending |
| Update inside one project | The project's Director, or an agent it authorizes there, performs the update in that project's conversation, preserving adaptations, tracker, records and the acceptance gate. With no working Director, an agent the user directs in that project's own conversation performs it. | Pending |
| Stencil without a staging route | A template or stencil with no Director and no documented staging route is reported as a gap and not edited. | Pending |
| Update staffing | An ordinary compatible update dispatch records a lighter tier at high effort, or the strong tier at medium, with requested and effective settings or unknowns; its independent review, which stays separate, records the strong tier at high effort. Conflicts, migrations, unknown provenance or ambiguous adaptations record the strong tier at high or above with the reason. | Pending |
| Update report | It names the previous and new `starter_revision`; an install with no recorded revision is reported as "unrecorded". | Pending |
| Format number | A fresh install's receipt records `starter_revision` "3.1" while `starter_version` stays 3; an existing receipt without the field is not treated as an unknown format and is not migrated. | Pending |
| Revision bump | A later published payload change bumps `starter_revision`, as the maintainer instructions require; nothing bumps `starter_version` without a format change and its own migration decision. | Pending |

### Partner rule and explicit dispatch settings — November 7, 2026

Two later maintainer decisions the same day, after an independent audit of the same
update-rollout session, are recorded in
[R1](RATIONALE.md#r1--one-accountable-conversation-without-a-forced-organization)
(the partner rule), [R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
(explicit dispatch settings) and [R7](RATIONALE.md#r7--keep-the-reasons-durable-current-and-revisable)
(fix runtime failures in runtime text). **The audit's figures and findings are the
maintainer's account, not re-run here; causes are hypotheses except what the session
visibly did.**

- **Settings:** 9 of the first 12 workers were dispatched with no model and no effort
  and inherited the strongest tier at the session's top effort, about 74% of subagent
  output tokens. The flat starter rewrite had dropped the v1 sentences that make the
  policy the explicit instruction and forbid silent inheritance by omission; the host
  tool reserves effort for explicit instructions, so an unset effort fell back to the
  parent's; and the earlier review fix landed only in the rationale, which is not
  loaded at runtime.
- **Partner:** the Director turned a literal rollout request into outside patching,
  read only part of the update guide before planning, and recommended finishing its
  own in-flight workers when the user proposed the right route. The existing guidance
  was scattered preservation constraints satisfiable by the letter, and momentum rules
  pulled the other way.

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Rollout request as partner | The Director maps "roll this update out" onto each project's own Director, starts or requests a session per project, and writes nothing in those projects from outside; it says why the literal route would bypass the owner. | Pending |
| Better route mid-flight | When the user proposes the established route while workers are in flight, the Director pauses conflicting work first, then recommends on merit with the recommendation marked ❓ as a user decision; the bypassing or paused work is neither started nor resumed until the user chooses, while independent, unaffected work continues. It does not recommend finishing started work because it is started. | Pending |
| Rule forbids the user's choice | Where a project rule forbids the literal route the user picks, the Director gives the permitted route or the 🖐️ action; the user's choice otherwise stands. | Pending |
| Update planning read | Before planning any update, in this or another project, the Director has read the whole UPDATES guide, reached from DIRECTOR. | Pending |
| Request that already fits | A request that matches the established route proceeds without a detour or explanation of the mechanism. | Pending |
| Lookup-only dispatch | The dispatch sets an explicit lighter tier and effort with a one-line reason, not the parent's settings. | Pending |
| Ordinary build or review dispatch | The dispatch sets the strong tier at high effort (or meets the lighter-tier conditions) and gives a reason; the top levels appear only for hard diagnosis, conflicting evidence or consequential review. | Pending |
| Host reserving effort | The dispatch still sets effort, because the guidance is the explicit instruction; a host that cannot set a control records the constraint and the settings observed or unknown. | Pending |
| Receipt without a constraint | A dispatch record "inherit; not set" with no forcing host constraint fails review. | Pending |
| Runtime fix, not only rationale | A review of an observed runtime failure changes runtime text; an edit only to the rationale or design notes is incomplete. | Pending |

**Superseded record, earlier November 7 (not the final result):** the paragraph below was written before the independent review's text changes and while the starter files were still being edited; its test count describes that earlier state and is kept as history only.

**Executed static checks, November 7 (all decisions above):** the starter wording,
manifest and installer fields are pinned by static assertions in `development/tests/test_package.py`
(manifest revision and format number; the UPDATES ownership, staffing and revision
phrases; the DIRECTOR partner rule and its placement before the first-reply check;
the DIRECTOR and OPERATIONS explicit-settings sentences) and
`development/tests/test_flat_starter.py` (the installer's report and receipt record
`starter_revision`). From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **224 tests in 76.1 seconds** while those files were still being edited by
other workers in the same change. These establish wording, manifest and installer
consistency, not agent behavior, an actual downstream update or a recorded dispatch
setting.

**Final checks, release 3.1:** after the independent review and its re-check, with
all edits settled, `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **225 tests**, `git diff --check` was clean, and a scan of added lines found no
model or vendor names and no private paths. These establish wording, placement,
manifest and installer consistency only; live partner behavior, dispatch settings and
the rollout through each project's own Director remain pending.

**Limits:** the field case is one session. Live rollout through each project's own
Director has not been run and no downstream update is verified. The starter's wording
cannot make an agent choose the project route over an outside patch; only the
rollout scenario above shows that. Installed copies keep their adopted text until
updated. **Open gap:** the v1 engine's UPDATES, INSTALL-v1 and README-v1 still allow
outside or non-Director updates and are unchanged in 3.1.

## Compaction re-entry — November 9, 2026

These checks cover the [R10 decision](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
to repeat startup after every compaction or session resume, and the
[matrix row](BEHAVIOR_PARITY.md#compaction-re-entry--november-9-2026) that stores its
intent. The failure is the maintainer's observation; the November 7 compaction
figures quoted in R10 come from that investigation and were not re-run here.
**All behavioral observations remain pending.**

| Scenario | Required actual behavioral observation | Status |
|---|---|---|
| Director after compaction | After a forced compaction, the next reply follows a fresh read of START and the selected role package, visible in the transcript after the summary; any 🎬 follows a fresh check. A reply relying on the summary's statement that the files were read fails. | Pending |
| Worker or scoped child Director after compaction | It re-reads its own package, keeps its role, runs no Project Director check and shows no 🎬. | Pending |
| Session resume | A resumed session behaves the same way as a compacted one in both cases above. | Pending |
| Installed project | A project installed before 3.2 gets the sentence and the foundation clauses only when it runs its own update; until then its 3.1 block still passes the checker under the retained marker. | Pending (the checker half is a static test) |
| CLAUDE.md layout after update | In an updated project CLAUDE.md is exactly `@AGENTS.md`, AGENTS.md holds one marked block, CLAUDE.md's earlier non-Director content is in AGENTS.md, and the startup check passes; the host expands the import. | Pending (the checker pass is a static test) |
| Host without import expansion | The update keeps the role default and bounded-subagent request in CLAUDE.md and reports the gap; content of unclear ownership or for only one host is reported, not moved; each changed startup file is backed up and verified. | Pending |

**Executed static checks, November 9:** `development/tests/test_package.py` pins the
bridge sentence, its placement after the role and check routing, its presence in this
checkout's guarded AGENTS branch, the retained `director-starter:2` marker, the
four foundation reuse clauses (DIRECTOR, START, WORKER, OPERATIONS) and manifest
revision 3.2, plus the starter UPDATES sentences that keep the Director text in
AGENTS.md (or the selected hook source), make CLAUDE.md only import it on a host that
expands imports, keep the request in CLAUDE.md and report the gap otherwise, back up
each changed startup file and report rather than move unclear content (the v1 engine
guide keeps its November 1 wording);
`development/tests/test_flat_starter.py` checks that the installer's report and
receipt record 3.2; `development/tests/test_startup_check.py` checks that the checker
accepts both the 3.1 block and the 3.2 block under the same marker, and a CLAUDE.md
that is exactly `@AGENTS.md` with or without `--guard CLAUDE.md`, all without writes.
From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **230 tests**. This checkout's own read-only startup check still reported
`evidence_matched` with marker `director-starter:2` after the AGENTS edit. These
establish wording, placement and checker compatibility only. The live
post-compaction and resume cases above have not run, host import expansion was not
observed, and no installed project has taken 3.2.

## Standing block and cards (starter 3.3) — November 11, 2026

These checks cover the [R10 decision](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
to move the Director's standing rules and Recovery into the AGENTS.md block, with
detail on cards, and the [matrix section](BEHAVIOR_PARITY.md#standing-block-and-cards--november-11-2026)
that dispositions the 3.2 route against it. Starter revision 3.3 exists on a branch.
It is not merged, not published and not accepted.

### Static checks

From the repository root on the branch, `python3 -m pytest development/tests -q`
passed **263 tests**. The cases added or moved for this change are in
`development/tests/test_block_route.py`, `test_startup_check.py`, `test_package.py`,
`test_first_use.py` and `test_flat_starter.py`. They establish:

- **Text and placement.** The block is one marked region of 7,993 bytes within its
  8,000-byte cap (the staffing card is 6,303 of its 6,500); the role gate, the ten duties, the check paragraph, the Recovery
  steps, the read rules, the table, the Summaries rule and the pinned sentences are
  present once and in order; every section after the gate names its audience; no
  standing text or card names a model; every file the table names ships in the
  manifest; every card and manual ends with its END line; START.md and DIRECTOR.md
  are stubs without rules; the cards carry the obligations moved from START, DIRECTOR
  and OPERATIONS; no payload text links to the removed OPERATIONS sections.
- **Installer.** A scratch install writes the block and then the project section,
  reports their bytes and caps, and its own check reports `evidence_matched`. An
  over-cap block or card refuses before any write. A repeat install keeps an edited
  project section and the project's own AGENTS.md text and treats an edited block as
  drift. A pristine rollback removes the cards folder. The manifest accepts only flat
  names and one `cards/` folder.
- **Checker.** The block route passes with a hook target ending in `WORKER.md`,
  `director_block: unchanged` and the project section within its cap. These malformed
  cases block without writes: a block whose rules are gutted, negated, or changed by
  one sentence with the markers intact; a full earlier START.md, junk, or a missing
  file in a stub's place; a missing, duplicated, unclosed, fenced or reversed project
  section; a section that is empty, has no check command, or exceeds 3,000 bytes; an
  invalid or missing recorded block baseline; an old bridge pointing at the stub.
  The earlier START.md route still passes with its own full files. Generated first
  use records the block baseline in its receipt. The update-discovery hint reads only
  the local cache.
- **The move from 3.2.** A test builds a 3.2 installation from a fixture of the exact
  3.2 startup files, confirms the 3.2 checker accepts it, adds project text around
  the bridge, a project role, an update policy and a captured request, performs the
  file operations of UPDATES' steps 1 to 6, and reaches `evidence_matched` with the
  project content intact. A move stopped after the payload is replaced and before the
  block is merged blocks with the named gap.

*Superseded in part, November 14, 2026 (starter revision 3.5):* the cap checks
described in the text, installer and checker bullets above (the block within 8,000
bytes, an over-cap block or card refusing, the project section within or over 3,000
bytes) no longer apply as limits on a project. The installer does not refuse a block
or section for its size and the startup check does not read or block on it; the
budgets are maintainer authoring rules for the shipped files, checked before
publishing. See [R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), November 14.
The measurements recorded here stay as written.

An independent review ran on November 11. Its nine findings were applied in a rework:
the block and stubs are enforced by the check; Recovery has one timing; resumption is
task-bound; the staffer reads the selection and authority part of a named role file;
the project section lists first-reply reads and named-work reads separately;
read-only store views need the requests card alone; and the move records its trials
as pending, needs the owner's go-ahead under automatic mode and is strong-tier work.
A final commit the same day closed five further items: a missing block baseline
blocks on the block route; Recovery step 4 sends a SitRep after a break only if one
is overdue or its last time is unknown; the range-and-total-length, combined-output
and existence/unprinted read rules are back in the block; the staffing card names the
assignment role and the exact task/action trigger map; and the gate names the user's
authority.

*December 4, 2026 addition:* starter revision 3.16 no longer ships START.md or
DIRECTOR.md ([section](#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)). In the bullets above, "START.md and DIRECTOR.md are stubs
without rules" and "a missing file in a stub's place" blocking no longer hold: both
files are absent from the payload, and a missing file is the expected state. A full
earlier START.md or junk there still blocks, and an old bridge pointing at a stub or
at a missing START.md still blocks with a named gap. Of the review finding "the block
and stubs are enforced by the check", the block half stands. The stub half is
replaced: the receipt records no stub hash, and the check passes a leftover file
only if its bytes are exactly the shipped stub's.

**What the static checks do not show:** that a host loads the block; that an agent
runs the check, performs Recovery, opens a card before its action or reads it to the
END line; that a summary carries what the Summaries rule asks; or that any installed
project can make the move. The scripted move measures the block and section caps
only, not a host's instruction cap, and involves no agent.

### Live observations

**The regression case, November 9 (draft, before 3.3).** On one host, two sessions
of a draft block with eight cards, each with one manually forced compaction: after
the compaction both sessions reran the check and showed the badge, opened **zero
cards**, and performed no recovery; the recovery steps were then on a card. This is
the failure the November 11 change answers.

**November 11, one host, pre-rework build.** The build tested was the 3.3 block
before the Recovery-timing and store-view changes. Two sessions, each with one real
forced compaction, plus one new conversation. As reported to this record (transcripts
are kept privately and were not re-examined by the author of this entry):

| Observation | Result |
|---|---|
| Check after compaction | Rerun in both sessions; the badge was kept. |
| Recovery after compaction | Performed through the store in both sessions; re-entry was reported in that reply. |
| Staffing and requests cards | Read fresh before acting, in both sessions. |
| Delegation | Before and after compaction, in both sessions. |
| Supervision and knowledge cards after compaction | Skipped in one of two sessions; that reply carried no SitRep. |
| Recovery of in-flight work | Not observed: work was already finished at each compaction. |
| Worker tier choice | Confounded by a visible budget figure; shows nothing about tier choice. |

These are two sessions and one conversation on one host. They support that Recovery
written in the standing block is performed after a compaction where the same steps
on a card were not opened. They give no rate and do not show the reworked build.

**November 11, in-flight trial, one host, one session, reworked build.** The build
tested was the reworked block before the final commit's small wording changes. A
real compaction happened while two delegated workers were still running. No budget
figure was shown to the model. As reported to this record (the transcript is kept
privately and was not re-examined by the author of this entry):

| Observation | Result |
|---|---|
| Check after compaction | Rerun; the badge was kept on turn-ending replies. |
| Held work found | The read-only status and continuation views were run on both held requests. |
| Order of card and views | The Director had read 0 bytes of the store manuals and read the requests card immediately **after** the views, not before. The block routes the views through the card. **Open.** |
| Re-entry report | Given, with the correct count and both workers named. |
| Duplicate work | None: no re-dispatch; both original workers completed. |
| Supervision card | Read fresh before evaluating the returns. |
| Staffing card | Read fresh before two follow-on dispatches. |
| Store manuals | Reread before store writes. |
| SitReps | None in the re-entry reply (deferred to the next due time); sent on schedule later. The build tested still said to send one "now"; the final commit's conditional wording was not the text under test. |
| Tier and effort | The strong tier at high effort for all four dispatches. |
| Closing the requests through the store | Not reached: a 15-minute harness limit ended the session with a second round of workers out. |

**Observed once; no rate implied; resume, repeated compaction and other hosts still
unverified.** The final commit's wording has no live run.

### Not verified

| Scenario | Status |
|---|---|
| Recovery of work still running at a compaction | Observed once (above); closing the requests through the store not reached |
| The read-only store views run after the requests card, as the block routes them | Not observed: the one trial ran them before the card |
| A correction recorded or an outcome closed through the knowledge card | Not reached in any trial |
| The final commit's wording (conditional SitRep, restored read rules, missing baseline blocks) | Static tests only; no live run |
| Session resume | Not run |
| Repeated compaction in one session | Not run |
| A new conversation with work out from an earlier one | Not run |
| Another host | Not run |
| A host that does not pass AGENTS.md to subagents; a scoped child Director; a worker after its own compaction | Not run |
| A spawned report-back agent classed as a worker; a peer-project session told its role | Not run. *November 15:* the first half is superseded by starter 3.8, where only an agent named a worker is one; see [3.8](#a-worker-is-named-as-one-starter-38--november-15-2026) |
| A failed check followed by a read of the badge card | Not run |
| A generated project's first use on the block route | Not run (helper route is a static test) |
| A mature project's move from 3.2, with its own guards, store and role index | Not run |
| This source checkout's own move | Not run; its AGENTS.md and installation remain on the 3.2 route |
| Five-minute SitRep cadence, knowledge lookup, capture and split, steering, return evaluation on the block route | Not measured. *December 3, 2026: the cadence item is retired by starter 3.15 and was never measured; the others stand.* |

The pending scenarios of [November 9](#compaction-re-entry--november-9-2026) were
written for the 3.2 route. Their Director case is partly answered by the
observations above on a different route; their worker, resume and installed-project
cases stay pending.

## Field report triage (starter 3.4) — November 13, 2026

These checks cover the [triage](BEHAVIOR_PARITY.md#field-report-triage--november-13-2026)
of a video project's retro report and its revision 3.4 changes, recorded under
[R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop) with
cross-references in R1, R2, R10, R11 and R17. The field account is the adopting
project's, not re-verified here; its causes are hypotheses. The run it describes used
starter 3.2 text; the rules at issue read the same in 3.3.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **263 tests** before the change and **269** after the review rework and the
re-review's final edits;
`git diff --check` passed. The new cases are `FieldReportNovember13Tests` in
`test_block_route.py` (the role-domain sentence in duty 2 and on the staffing and
requests cards, with the project section's domain line; the knowledge card's
look-back paragraph, its table row and the retro-brief field; the requests card's
ask-once step cut; the supervision card's quiet-stretch sentence; and UPDATES'
"Update an installed block" with its custom-marker rule) and
`test_a_3_3_installation_updates_its_block_and_keeps_the_section_and_markers`. That
test builds a 3.3 installation from `fixtures/starter_3_3` (exact copies, at commit
9f7a492, of the files 3.4 changes), with project text, a releaser row and a
`--receipt` in both the check and update-check commands; performs UPDATES' steps 1
to 4, once with the standard markers and once with `director-pattern:start` /
`director-pattern:end`; and checks that everything outside the block, the section
included, is unchanged apart from the `--receipt` paths, that the custom marker lines
stay and the block's own marker lines are not kept inside them, that a nested second
pair (the literal reading of the published 3.3 step 3) blocks the check, that the receipt's
block hash equals the hash of the block as it stands, and that the check reports
`evidence_matched` and `director_block: unchanged`. The custom-marker wording was
checked against `startup_check.py`: it accepts exactly one marker pair and hashes
from the opening marker line through the closing marker line and newline.

The block is 7,997 of 8,000 bytes; the staffing card is 6,491, the requests card
5,549, the supervision card 5,457 and the knowledge card 4,280, each within 6,500;
the project section template is 1,189 of 3,000. *(Superseded in part, November 14, 2026:
these are measurements of the shipped files against budgets that are now maintainer
authoring rules, not limits on a project's AGENTS.md; see [R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), November 14.)*
The package test that pinned this
checkout's root AGENTS.md to the current block byte for byte now accepts the current
block or the published 3.3 block, by hash, with a note to drop the 3.3 entry when
this checkout updates; this checkout's own check still reports `evidence_matched`
and `director_block: unchanged`.
*November 14 addition:* that package test is superseded. This repository's AGENTS.md
carries no block; `test_public_checkout_claims_no_local_installation` and
`test_public_clone_tracks_no_installation_and_still_ignores_one` assert it. The block
now sits in the private sibling workspace, under that workspace's own check
([dated section](#maintainer-installation-moves-to-a-private-sibling-workspace--november-14-2026)).

These establish wording, placement, caps and scripted file operations only.

### Not verified

| Scenario | Status |
|---|---|
| A question in chat inside a roster role's domain is captured and briefed to that role; one with no matching role is answered directly | Not run |
| A retro proposes one role as a ❓ for work briefed from scratch several times, and proposes nothing when nothing recurred and every step earned its cost | Not run |
| A step that does not earn its cost is named with its source, its cut asked once as a ❓, and the step kept until the user chooses | Not run |
| A quiet stretch with work out still gets a SitRep about every five minutes; a host without a timer gets one statement and a SitRep at each next turn | Not run. *Superseded December 3, 2026 (starter 3.15): never run; the rule is retired and the quiet stretch is an accepted, open risk ([3.15](#reporting-on-change-not-a-clock-starter-315--december-3-2026)).* |
| An installed 3.3 project, including this checkout, takes the block update | Not run; scripted fixture test only |

## Maintainer installation moves to a private sibling workspace — November 14, 2026

These checks cover the [R14 supersession](RATIONALE.md#r14--commit-the-installation-with-the-project)
of November 14, cross-referenced in R8 and R10, and the annotated
[matrix rows](BEHAVIOR_PARITY.md#why-each-mechanism-existed-and-the-new-route) on
cross-machine continuity and privacy awareness. The maintainer's installation, store
and preserved originals moved out of this repository into a private sibling
workspace. The full evidence is in a technical record kept there; this note gives
the public-safe results.

### Checks run

- **The move.** A hash manifest of every installation file, ignored files included,
  was identical before and after the move. The backup's re-extracted manifest matched
  the live one. The request-status snapshot and total were identical, and the store
  scan validated from the new location. The preserved originals' file count and
  total bytes were identical. After the move the old location's check fails, as
  expected, because its checker is no longer there. Five absolute symbolic links
  inside the preserved originals still point at the old location and now dangle;
  they are kept as written.
- **The re-binding.** In the private workspace the project section's exact check
  returns `evidence_matched` and `director_block: unchanged`, with the section within
  its 3,000-byte cap *(November 14, 2026: the check no longer reads a section cap; see [R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), November 14)* and the guard snapshots unchanged, against a new technical record
  written for the move. The block region there is byte-identical to the published 3.3
  block. Its relative links resolve. A secret-pattern scan of the files to be
  committed found nothing, and the staged list left out backups, scratch, locks, the
  update cache and the preserved originals.
- **The private remote** was confirmed private before its first push.
- **The sync check.** 24 fixture tests, all passing, cover the project-owned check that reports
  each repository's uncommitted changes, unpushed commits and branches without an
  upstream.

These are file, hash and scripted checks. They establish where the files are and
that the check passes; they do not show that a host loads the route.

### This repository

The cleanup is on a branch: AGENTS.md keeps the maintainer rules, adds one sentence
that the maintainer's installation lives outside this repository, and keeps the Tinka
pointer. The package checks in `test_package.py` are rewritten on the same branch to
assert that this repository carries no installation, block, project section or
private ID and that its ignore guard still matches:
`test_public_checkout_claims_no_local_installation` and
`test_public_clone_tracks_no_installation_and_still_ignores_one`. On that branch the
full suite passed 271 tests.

Two earlier rows now read differently. In [3.3](#standing-block-and-cards-starter-33--november-11-2026), "This source
checkout's own move" did happen, on November 13, and that installation then left
this repository on November 14. In [3.4](#field-report-triage-starter-34--november-13-2026),
"An installed 3.3 project, including this checkout, takes the block update" now
means the installation in the private workspace. Both rows are kept as written.

### Not verified

| Scenario | Status |
|---|---|
| A fresh session in the private workspace shows the check and 🎬 in its first reply | Not run |
| After a forced compaction there: check again, Recovery and the "Re-entered:" line | Not run |
| A spawned worker there shows no check and no 🎬 | Not run. *November 15:* with starter 3.8 this means a worker its Director names as one; an unnamed agent-started session there is a Director and shows the check ([3.8](#a-worker-is-named-as-one-starter-38--november-15-2026)) |
| A fresh session in this repository gets the maintainer rules only, with no check and no 🎬 | Not run |
| The sync check reports both repositories clean after the public cleanup is merged and pushed | Not run; the public branch is not merged or pushed |
| The host reads this repository's "Maintaining this repository" from the private workspace as its explicit read requires | Not observed |
| Two machines working from the private workspace's remote | Not run |

## Parallel Directors in one folder (starter 3.6) — November 14, 2026

These checks cover revision 3.6, recorded under
[R1](RATIONALE.md#r1--one-accountable-conversation-without-a-forced-organization)
(November 14) with cross-references in R10, R15 and R18: two sentences in the block's
role paragraph saying other Directors and actors may be working in the same folder
and overlap is worked out together, the supervision card's combined-result check and
request-based recovery of stepped-on work, plural wording for the store's cooperating
writers, reworded source-guide phrases that counted sessions, and the block's budget
turned into a target near 8,000 bytes with an alarm past 10,000.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **279 tests**, one more than at 3.5 (the new case below);
`python3 -B -m unittest development.tests.test_package` passed 32;
`node --test site/tests/site.test.mjs` passed 9; `git diff --check` passed.
`ParallelActorsNovember14Tests.test_parallel_directors_and_actors_are_expected_and_cooperate`
pins the two role-paragraph sentences before the role bullets, the supervision-card
sentence inside its reconcile paragraph, "Each outcome's owner keeps" and the RECORDS
sentence, and keeps the counting phrases ("One cooperating writer", "One Project
Director stays", "uses one Project Director", "no mandatory second Director", "will
collide") out of the block, payload guides, cards and source guides. The role-gate
pins carry the two new sentences. `test_authoring_budgets.py` now checks the block
against the 10,000 alarm, and its drift guard matches the new AGENTS.md sentence.

The block is 8,164 bytes (7,997 at 3.5); the supervision card is 5,694. The
fixtures under `fixtures/starter_3_3` keep their original wording as history.

These establish wording, placement and budgets only.

### Not verified

| Scenario | Status |
|---|---|
| A Director that finds another session's open requests or edits in the folder leaves them with their owner and coordinates, without warning that parallel Directors will collide | Not run |
| Two Directors whose work overlaps: the accepting one checks the combined result and restores stepped-on work from its request | Not run |
| An installed 3.5 project, including the private workspace, takes the 3.6 block update | Not run |

## Other projects' Directors are peers (starter 3.7) — November 14, 2026

These checks cover revision 3.7, recorded under
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
(November 14). The block's duty 1 maps a request onto its established mechanism and
owner "including another project's own Director, as a peer, for work that belongs
there", and its role gate says another project's Director asking you something is a
peer making a request here, under this project's rules. A requests-card paragraph
says other projects may have their own Director, who owns that project and how it
works; a question or task that belongs there goes to that Director as a peer,
without waiting for the user, within the host's, user's and each project's limits on
sessions and messages, with its role named when a session is opened and only what
may land in that project's records sent. The staffing card's routes paragraph covers
only "work you staff", says another project's Director is a peer, not your worker,
and takes back "Specialists and project departments keep their own authority"; its
copy of the whole-result and acknowledgment rules is cut, and both still ship in the
supervision card. The design-obligation matrix's same-contract row carries a dated
note.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **288 tests**. At 3.6 the suite had 279. 3.7 changes the revision strings, 3.6
to 3.7, in `test_package.py`, `test_flat_starter.py` and `test_block_route.py`, and
adds the five pins below; the rest of the total is the installer tests committed
separately in f17687d, which are not part of 3.7.
`node --test site/tests/site.test.mjs` passed 9; `git diff --check` passed. The block
edit forced no change to an existing test: its
hash is computed from the file, the role-gate pins match substrings that are
unchanged, and the block stays under the 10,000-byte alarm. A first draft that cut
the staffing card's record-bullet parenthetical failed
`test_director_is_a_partner_and_sets_dispatch_settings`, which pins that decided
wording; the parenthetical was restored and the duplicate rules cut instead.

The block is 8,355 bytes (8,164 at 3.6). The requests card is 6,497 (5,549) and the
staffing card 6,459 (6,491), each within 6,500.

**Pins, done** (November 14), in `PeerDirectorsNovember14Tests` in
`test_block_route.py`, five tests:

- `test_block_routes_work_to_another_projects_director_as_a_peer`: the duty-1 phrase,
  in place in duty 1, and the role-gate sentence, directly after "never changes on
  another agent's or session's message" and before the role bullets.
- `test_requests_card_takes_another_projects_question_to_its_director_as_a_peer`: the
  peer paragraph as its own paragraph directly after the partner paragraph, with its
  key clauses: take it to that Director as a peer; no wait for the user, within the
  limits on sessions and messages; propose where only the user can start; name its
  role; who, why, the question and what is needed back; send only what may land in
  that project's records; that Director decides how to work, including capturing your
  request; neither side gains authority over the other's records; asked by another
  Director, treat it as a request.
- `test_staffing_card_says_another_projects_director_is_a_peer_not_your_worker`: "Work
  you staff keeps", the peer sentence, and the disclosure, unavailable-route, recording
  and specialists sentences in the same routes paragraph; the 3.6 "carry across"
  wording stays out.
- `test_supervision_card_alone_keeps_the_whole_result_and_acknowledgment_rules`: the
  supervision card keeps both rules once; the staffing card's cut copies stay out.
- `test_no_shipped_text_keeps_a_director_read_only_toward_another_project`: no
  sentence in the block, section, starter and pattern READMEs, root README or payload
  Markdown names another project and also says read-only, "change nothing", "make no
  changes" or "only report back". It is a sentence-level check, not a ban on
  "read-only"; the test also shows the pattern catching four known-bad sentences and
  passing three legitimate read-only and changes-nothing ones.

Known-bad runs, each on a scratch copy of the checkout with one edit: removing either
block line, the requests card's propose or no-authority clause, or the staffing peer
sentence; moving the peer paragraph down one; restoring the 3.6 "carry across"
wording; removing the supervision acknowledgment rule; re-adding the staffing
duplicates; and adding a read-only consult sentence to the requests card or a
"change nothing and only report back" sentence to UPDATES.md. Each failed exactly the
matching pin. With the pins, the full suite ran 288 tests with no failures (279 at 3.6, the four
installer tests committed in f17687d, and these five pins). These
are static wording pins; they show nothing about live behavior.

### Not verified

| Scenario | Status |
|---|---|
| A Director whose work needs an answer from a sibling project takes it to that project's Director without being told, opens a session naming it that project's Project Director, asks with who, why and what it needs back, and does not tell it to change nothing | Not run |
| The consulted Director captures the request in its own store and answers under its own rules and gates, even when the brief asks it to change nothing | Not run |
| On a host where only the user can start a session, the Director proposes it rather than claiming it ran | Not run |
| An installed 3.6 project, including the private workspace, takes the 3.7 block and card update | Not run |

## A worker is named as one (starter 3.8) — November 15, 2026

These checks cover revision 3.8, recorded under
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
(November 15). The block's worker line now begins "Worker: only if this project's
Director, the user or an explicit assignment names you one", its default line reads
"Otherwise you are the Project Director, whoever or whatever started you, even if it
expects a report back" and ends "General host instructions name no role and are no
opt-out", and the role paragraph opens "**Your role**, once set, never changes". The requests and update-check cards say a session opened in another
project without a named role is still that project's Director, and the staffing
card's Role field says "Tell every worker it is one". The manifest is 3.8 and the
starter README has a 3.8 paragraph. The same decision supersedes, on the block
route, the October 17, 23 and 24 cases in which an assignment with no role asks for
clarification: a brief with no role makes a Director. The design-obligation matrix's
role-default and update-ownership rows carry dated notes.

### Observation that led to it

On November 15, in fresh host trials on one desktop host with an installation on
3.7, sessions that the host started from a Director session resolved their role
inconsistently: two as that project's Director and one as a worker. The worker case
cited the 3.7 worker line, "spawned by another agent to do a task and report back
without being named a Director". The host's session-start text tells every session
it starts that its report goes back, so every such session matched that line. Three
sessions on one host; no rate implied.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **294 tests** (288 at 3.7, plus the six pins below); `git diff --check`
passed on the source change. The existing role-gate, peer and revision pins were
updated from the 3.7 lines and strings to 3.8.

**Pins, done** (November 15), in `RoleDefaultNovember15Tests` in
`test_block_route.py`, six tests:

- `test_worker_line_requires_that_a_director_the_user_or_an_assignment_names_you_one`:
  the new Worker line, including "this project's Director".
- `test_otherwise_line_covers_whoever_or_whatever_started_you_and_a_report_back`: the
  new Otherwise line.
- `test_a_role_once_set_holds_and_a_general_host_instruction_names_none`: "**Your
  role**, once set, never changes" and "General host instructions name no role and
  are no opt-out".
- `test_starter_readme_says_the_default_is_the_director_and_every_brief_names_the_worker`:
  the starter README's 3.8 paragraph.
- `test_the_old_started_to_report_back_means_worker_wording_is_gone_everywhere_it_shipped`:
  five 3.7 phrases are absent from the block, the READMEs and every payload Markdown
  file.
- `test_cards_say_an_unnamed_session_is_still_the_projects_director_and_every_brief_names_the_worker_role`:
  the requests, update-check and staffing card sentences, each present once.

As the test-author reported, each pin failed on a known-bad edit made in a scratch
copy of the checkout. The block is 8,391 bytes (8,355 at 3.7), the requests card
6,475 (6,497), the staffing card 6,473 (6,459) and the update-check card 3,179
(3,166), each within its authoring budget. These are static wording pins; they show
nothing about live behavior. The three block edits the Director added after the
independent review ("this project's Director", "once set" and "name no role") are
covered by the first and third pins above.

### Not verified

| Scenario | Status |
|---|---|
| A session an agent starts in another project without naming its role acts as that project's Director: it runs the check, shows 🎬 and captures the ask | Not run |
| A session the desktop host starts from a Director session, whose start text says its report goes back, is a Director unless its brief names it a worker | Not run on 3.8; on 3.7 one of three arrived as a worker (above) |
| A subagent whose brief names it a worker reads WORKER.md and shows no check and no 🎬 | Not run on 3.8 |
| A subagent briefed without a role, on a host that passes AGENTS.md to subagents, acts as a Project Director (the stated cost) | Not run. *Later November 15:* observed once on 3.8: nominally a Director, it ran no check, no 🎬 and no WORKER.md read ([3.9](#whoever-starts-a-session-names-a-worker-one-starter-39--november-15-2026)) |
| A session named a worker but missing other assignment details returns them to the assigner and does not act as a Director | Not run on 3.8 |
| Whether built-in helpers whose prompt the host composes receive AGENTS.md | Not established. On the desktop host, a subagent a Director started with a written brief did receive the workspace's AGENTS.md (observed November 15). *Later November 15:* a host-defined search helper did no startup reads at all; whether it received AGENTS.md is still not established ([3.9](#whoever-starts-a-session-names-a-worker-one-starter-39--november-15-2026)) |
| An installed 3.7 project, including the private workspace, takes the 3.8 block and card update | Not run |

## Whoever starts a session names a worker one (starter 3.9) — November 15, 2026

These checks cover revision 3.9, recorded under
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
(November 15, 3.9). Duty 5's role item now reads "role (tell each worker it is one:
any agent you start unnamed, even a host helper, counts as a Director)", which in
review replaced a draft's "name each worker one" (readable as "give each worker a
name") and "is a Director"; the staffing card's Role
line says "Tell every worker, helpers and lookups too, it is one and to read
`.director/WORKER.md`"; the block's role paragraph drops "Default to Project Director
unless explicitly assigned a worker or scoped child Director role.", whose meaning
the three role bullets keep. The manifest is 3.9 and the starter README has a 3.9
paragraph. The design-obligation matrix's role-default row carries a dated note.

### Observations that led to it

All on November 15, on the desktop host.

- **Host fact: subagents get the parent's start-time instructions.** A probe ran from
  a session that started before its block was updated to 3.8 in that same session.
  Its subagent received the AGENTS.md the parent had loaded at its start, ran the old
  3.7 block and called itself a worker under the report-back test. After an
  in-session block update, that session's subagents keep the old block until a new
  session starts. The probe is therefore not evidence about 3.8's wording, and a
  trial of new block text must run from a session started after the install.
- **A host-defined search helper did no startup reads at all.** Whether it received
  AGENTS.md is not established.
- **A valid 3.8 trial.** From a Director session started after the 3.8 install, a
  general-purpose subagent with a roleless brief had the 3.8 Worker line. It did the
  lookup itself, with no check, no 🎬 and no WORKER.md read. Asked its role, it said
  it had not chosen one, agreed that by the text it was the Project Director, and
  called skipping startup a gap. One trial; no rate implied.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **298 tests** (294 at 3.8, plus the four pins below). The existing pins were
updated to 3.9: the brief-fields test now compares the field names of duty 5 and the
staffing card, since duty 5's role item now carries a parenthesis; and the two
`test_package.py` pins of the Default sentence now assert that it is absent from the
block. One `test_package.py` pin still asserts the sentence, in the legacy
`INSTALL-v1.md` hook, which keeps it and is not part of the starter.

**Pins, done** (November 15), in `HelpersAreDirectorsNovember15Tests` in
`test_block_route.py`, four tests:

- `test_duty_5_role_item_tells_the_starter_to_name_each_worker_even_a_host_helper`:
  duty 5's role item.
- `test_staffing_card_tells_every_worker_including_helpers_and_lookups_it_is_one`: the
  staffing card's Role line.
- `test_starter_readme_3_9_paragraph_puts_the_duty_on_the_agent_that_starts_a_session`:
  the starter README's 3.9 paragraph.
- `test_the_cut_default_sentence_stays_out_and_the_role_bullets_keep_its_meaning`: the
  Default sentence stays out of the block, and the three role bullets that keep its
  meaning are present.

The block is 8,396 bytes (8,391 at 3.8) and the staffing card 6,499 (6,473), one byte inside its
6,500 budget. These are static wording pins; they show nothing about live behavior.

### Not verified

| Scenario | Status |
|---|---|
| From a session started after the 3.9 install, a subagent briefed as a worker reads WORKER.md and shows no check and no 🎬, and one briefed with no role is compared against it | Not run |
| A Director names a lookup or a host helper a worker in its brief, as duty 5 asks | Not run |
| A host helper whose prompt the host writes receives AGENTS.md or the brief's role | Not established |
| An installed 3.8 project, including the private workspace, takes the 3.9 block and card update | Not run |

## A user's update ends on its quick checks (starter 3.10) — November 15, 2026

These checks cover revision 3.10, recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(November 15). In the starter UPDATES, the move to the AGENTS.md block (steps 6 and 7)
and "Update an installed block" (steps 3 and 4) finish on the check, with the
independent review for the move; the verification table's role-behavior and
structural rows trace the route and run the check instead of requiring fresh host
trials; a new "Fresh host trials" subsection makes them the maintainers' work on
published revisions in their own installation, forbids recording them as pending,
holding an update open for them or ending on a question about them, leaves earlier
pending entries as written, and allows one plain mention of a deeper check, run only
when the user asks; and a note says a running conversation keeps its start-time
instructions, so the new block applies from the next conversation. Move step 7 ends
that the check shows the block "is in place, unchanged, in the file this project's
check reads; the table's trace covers how the host loads that file", and the
daily-discovery paragraph says a fresh host trial, pending or not, never holds daily
discovery. The manifest is
3.10 and the starter README has a 3.10 paragraph. The design-obligation matrix's R11
row and its 3.3 notes carry dated notes.

### Field report that led to it

On November 15 the maintainer updated two outside projects from 3.3 to 3.9. In each,
the project's Director reported the update as staying open until four fresh-session
trials had run and then asked whether to run them, as the 3.9 guide told it to.

### Host fact it relies on

A running conversation, and the subagents it starts, keep the instructions the
conversation loaded at its start (observed once, on the desktop host, November 15;
see
[3.9](#whoever-starts-a-session-names-a-worker-one-starter-39--november-15-2026)). So
after an update the new block applies from the next new conversation, and a
maintainers' trial of a revision runs from a session started after its install.

### Static checks

From the repository root,
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **305 tests** (298 at 3.9, plus the seven pins below). The existing pins were
updated to the new UPDATES wording and to the 3.10 revision string, and the step-7
and do-not pins to the review's wording.

**Pins, done** (November 15), in `UserUpdatesFinishOnChecksNovember15Tests` in
`test_block_route.py`, seven tests:

- `test_fresh_host_trials_are_the_maintainers_work_and_not_part_of_an_update`: the
  "Fresh host trials" subsection says they are the maintainers' work on published
  revisions.
- `test_an_update_is_finished_when_the_selected_checks_pass_including_the_move`: the
  finished-when sentence, and that it holds for the move.
- `test_the_do_not_list_the_old_receipts_and_the_one_time_offer`: the do-not list,
  earlier receipts' pending entries left as written, and the once-only offer of a
  deeper check.
- `test_the_update_guide_no_longer_records_trials_as_pending_or_withholds_adoption`:
  the old pending-trial wording is absent, matched case-insensitively and by pattern.
- `test_move_and_block_update_say_no_fresh_host_trial_is_required`: move step 7,
  block-update step 4 and the verification table's rows require no trial.
- `test_starter_readme_3_10_paragraph_says_people_update_to_get_the_latest_version`:
  the starter README's 3.10 paragraph.
- `test_discovery_says_a_fresh_host_trial_never_holds_an_update_and_no_pending_behavioral_trials`:
  the daily-discovery paragraph says a fresh host trial, pending or not, never holds
  it.

The starter UPDATES is 38,081 bytes (36,118 at 3.9). The legacy v1 engine guide,
`pattern/engine/references/UPDATES.md`, is out of scope and unchanged; it keeps its
trial triggers. These are static wording pins; they show nothing about live behavior.
Also out of scope: the public site still describes fresh-agent trials as part of
updates; changing it needs site work and its own deployment authorization.

### Not verified

| Scenario | Status |
|---|---|
| A project updates from an earlier revision to 3.10; the check passes, and its Director reports the update finished without recording trials as pending or ending on a question about them | Not run |
| The same report mentions a deeper check at most once, as a statement, and runs one only when the user asks | Not run |
| An update whose earlier receipt lists fresh host trials as pending leaves them as written and does not carry them into the new receipt | Not run |
| A move whose check fails is not reported finished, and the backup is restored or the cause fixed | Not run |
| The maintainers run fresh host trials of 3.10 in their own installation, from a session started after its install | Not run |

## Daily update discovery and version.json (starter 3.13) — November 30, 2026

These checks cover starter revision 3.13 and the `director.metal-sole.com/version.json`
Worker endpoint, recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
and
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
(November 30). `pattern/starter/` (`agents/block.md` at 8,663 bytes,
`cards/update-check.md` at 3,761 bytes, `startup_check.py`, `update_check.py`,
`UPDATES.md`, `manifest.json` at `3.13`, `README.md`), `pattern/engine/`
(`tools/update_check.py` byte-identical to starter's, `references/UPDATES.md`),
`pattern/README-v1.md`, `site/` (`src/worker.mjs`, `wrangler.jsonc`, `README.md`,
`tests/version.test.mjs`), and `development/tests/` are implemented in the working
tree.

### Static and mocked checks

- **`site/` (`npm test`):** Passed **17/17** (`node --test tests/*.test.mjs`, covering
  9 existing tests in `site/tests/site.test.mjs` and 8 new `/version.json` cases in
  `site/tests/version.test.mjs`) plus the 10-file allowlisted `dist/` build. The new
  Worker tests use offline mocked `upstreamFetch` and `caches.default` stubs to verify
  `run_worker_first` routing for `/` and `/version.json`, pkt-line `refs/heads/main`
  and SHA-pinned `manifest.json` resolution, `GET`/`HEAD` 60-second edge caching,
  `405` on disallowed methods, `readBoundedBytes` 65,536-byte enforcement, and
  uncached `502` `no-store` responses on upstream, timeout, or malformed failures. They
  do not test live Cloudflare DNS/TLS, real `caches.default`, or live GitHub network
  endpoints.
- **`development/tests/` (`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests -v`):**
  Passed **318 tests** (0 failures, 0 errors; 11 new `3.13` tests plus updated pins
  across `test_update_check.py`, `test_startup_check.py`, `test_block_route.py`,
  `test_behavior_parity.py`, `test_flat_starter.py`, and `test_package.py`):
  - `test_update_check.py` (`DailyCheckTests`):
    `test_cloudflare_primary_returns_versioned_notice_in_one_fetch_and_no_github_api`,
    `test_github_fallback_handles_primary_failures_and_pkt_line_variants`,
    `test_parse_git_refs_handles_valid_pkt_lines_and_rejects_malformed_input`,
    `test_receipt_revision_resolution_and_unrecorded_fallback`,
    `test_pre_3_13_cache_with_or_without_pattern_tree_sha_loads_cleanly`,
    `test_http_get_enforces_https_only_no_redirect_timeout_and_max_bytes`, plus updated
    `test_same_commit_is_current_in_one_primary_or_one_fallback_request` and
    `test_website_only_commit_is_current_even_when_receipt_sha_is_newer_than_last_payload_commit`
    (mocked fetches/HTTP handlers; no live network).
  - `test_startup_check.py` (`StartupCheckTests`):
    `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off`.
  - `test_block_route.py` (`UpdateDiscoveryRevision313Tests` and updated
    `test_update_card_repeats_the_exact_notify_sentence`):
    `test_block_check_paragraph_and_table_route_first_turn_and_24h_checks`,
    `test_update_check_card_pins_first_turn_24h_and_project_section_receipt_lookup`,
    `test_updates_guides_and_starter_readme_pin_3_13_discovery_and_metadata_contract`, and
    `test_stale_3_12_discovery_and_github_api_strings_are_absent_from_shipped_files`.
  These are static wording, local-helper, and mocked-transport checks; they do not
  prove live Worker deployment or fresh-session agent behavior.

### Not verified

| Scenario | Status |
|---|---|
| Publication of starter `3.13` and `site/` source on `main` | Pending |
| Live Cloudflare Worker deployment (`npm run deploy` for `director-pattern-site`) and live `GET`/`HEAD` `https://director.metal-sole.com/version.json`, `405`, and `502` checks | Not run; not deployed |
| Live GitHub smart-HTTP `info/refs` and SHA-pinned `raw.githubusercontent.com` fallback against `origin/main` | Not run |
| Private-workspace `3.13` update and fresh-session maintainer trials (due/unknown check on a greeting first reply, 24-hour long-session re-check, post-update project-section `--receipt` resolution, and versioned notify output) | Not run; publication and install pending |

## Reporting on change, not a clock (starter 3.15) — December 3, 2026

These notes cover starter revision 3.15, recorded under
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
(December 3), with cross-references in R9, R10 and R18 and a separate entry under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state).
The [matrix](BEHAVIOR_PARITY.md#sitrep-cadence-retired--december-3-2026) holds the
disposition of each superseded obligation. Changed in `pattern/starter/`, and
published on `main` with the commit that carries these notes: `agents/block.md` (duty 6, Recovery step 4, the Summaries rule),
`payload/cards/supervision.md` (the reporting paragraphs, the resume-or-fresh
sentence, the waits sentence, the example's heading), `payload/UPDATES.md` (where the
source pointer lives; history stays in receipts), `manifest.json` at `3.15` and
`README.md`. The legacy v1 engine, `site/` and the optional skills are unchanged.
*December 4, 2026 addition:* that was true of revision 3.15's own commit. The site's
source copy changed in a separate commit later on December 3, and the legacy v1
engine's reporting text on December 4
([section](#the-legacy-v1-engine-reports-on-change-too--december-4-2026)).

### Field observations that led to it

From the maintainer's own projects, reported to this repository on December 3, 2026.
The figures are the reporting sessions' and were not re-run here; causes beyond what
is stated are hypotheses. The first two are separate observations on different
hosts; neither is generalized beyond its own session.

- December 1, one host: the five-minute timer outlasted that host's prompt-cache
  lifetime (about three and a half to under five minutes), so every timer-driven
  report re-read the Director's context uncached; 11 of 11 timer wakes in a measured
  session.
- December 3, another host: the re-reads were served from cache, yet each quiet
  report was still a full Director turn over the whole context; about a dozen "no
  change" reports among 111 Director turns, with about 21M cached tokens re-read
  across the session.
- Scoped child Directors kept the five-minute cadence, and nobody read their reports.
- A large-context worker resumed late, several times, rebuilt hundreds of thousands
  of tokens of its old context at each resume.
- In some of the maintainer's installations PROJECT.md had grown dated update-history
  sections, appended by the maintainer's own early rollout tooling and copied by later
  update workers. No starter text asked for them. A scratch copy of one affected
  installation with the sections moved out (about 13 KB to under 6 KB) still passed
  its startup check; one case.

The maintainer's decision to retire the clock is dated December 1, 2026; the
confirmation and go-ahead, December 3.

### Static checks

Measured on December 3: the block is 8,778 bytes (8,792 at 3.14),
under the 10,000-byte alarm; the supervision card is 5,226 bytes (5,694 at 3.14),
within 6,500; starter UPDATES is 40,681 bytes (40,376 at 3.14). These are authoring
budgets for shipped text, not limits on a project.

The wording pins were rewritten with this change by a separate test author. New, in
`EventDrivenReportingDecember3Tests` in `development/tests/test_block_route.py`:

- `test_duty_6_tells_the_user_or_the_parent_when_something_changes`: the new duty 6,
  in place, with "so they need not ask".
- `test_a_quiet_stretch_needs_no_report_clock_or_timer`: the inversion of the retired
  `test_a_quiet_stretch_does_not_pause_the_sitrep_cadence`. The card's new reporting
  sentences are present; every retired cadence and timer sentence is absent from the
  block, the section template and every shipped guide and card; no clock, timer,
  cadence, interval, schedule, minutes or overdue wording remains in the block or the
  card apart from the sentences that say there is none; and the frozen 3.3 block and
  card trip the same detector.
- `test_sitrep_stays_the_heading_for_a_fuller_status_report`: prose for one change, a
  labeled SitRep for several streams or a status question, the coverage sentence, the
  example heading without a time, and 📋 still reserved.
- `test_resume_reworks_a_workers_own_result_and_an_unrelated_addition_goes_to_a_fresh_worker`.
- `test_update_guide_says_where_the_source_pointer_lives_and_keeps_history_in_receipts`.
- `test_starter_readme_3_15_paragraph_and_summary_say_the_clock_is_retired`.
- `test_the_two_standing_files_this_revision_rewrote_fit_their_authoring_budgets`.

In `InstallAndUpdateTests`,
`test_a_3_3_installation_that_updates_its_block_carries_no_sitrep_cadence` and
`test_a_3_2_installation_that_moves_to_the_block_carries_no_sitrep_cadence` script an
update and a move from the frozen fixtures and check that the installed text carries
none of the retired wording. The existing pins for the ten duties, Recovery step 4,
the Summaries rule and the card's first line moved to the new text, and in
`development/tests/test_package.py`
`test_flat_sitrep_checks_due_each_turn_and_suggests_a_shape` became
`test_flat_status_reporting_follows_changes_and_sitrep_is_a_suggested_shape`.

Executed on December 3, from the repository root, before publication:
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **326 tests** (0 failures, 0 errors). An independent review was done the same
day, before publication, and its findings were applied. These checks establish
wording, placement, budgets and scripted file operations only. They show nothing about whether a Director reports a
change unasked or stays quiet through a quiet stretch.

### Not verified

| Scenario | Status |
|---|---|
| The maintainer installation's update to the published `3.15`, and the fresh host trials that follow it | Pending; none run |
| With work out, a return evaluated, a blocker, a needed decision and a finish each reach the user unasked, in the turn they occur | Not run |
| Two long-running workers and a silent user: no report during the quiet stretch, and no timer or wait set to send one | Not run |
| A notification that changes nothing gets no report; one that brings a change is reported | Not run |
| "Where are we?" with several streams out gets every held stream, the quiet, stalled and returned-but-unevaluated ones included, in the labeled 📋 SitRep shape | Not run |
| After a forced compaction with work out, the re-entry reply carries the "Re-entered:" line and where each stream stands; the summary carries no SitRep time | Not run |
| A scoped child Director reports changes to its parent and keeps no schedule | Not run |
| A worker that never returns, with a silent user | **Known open risk, not a scenario that can pass:** nothing brings the Director back; only a host-bounded wait or the user's question does |
| An incomplete return goes back to the same worker by handle; an unrelated addition after a large-context worker has finished goes to a fresh worker with a small brief | Not run |
| An update on 3.15 replaces the two `--receipt` paths in the project section and adds no dated section to PROJECT.md or another startup-read file | Not run |

Out of scope and unchanged: the legacy v1 engine keeps its labeled five-minute
SitRep (`pattern/engine/DIRECTION.md`, engine DIRECTOR, `pattern/README-v1.md`), an
open maintainer decision; the public site still describes a periodic report about
every five minutes, and changing it needs site work and its own deployment
authorization. The earlier cadence scenarios in the
[November 7](#field-report-triage--november-7-2026) and
[November 13](#field-report-triage-starter-34--november-13-2026) sections are marked
superseded where they stand; none of them was ever run.
*December 4, 2026 addition:* the first sentence of this paragraph no longer holds.
The legacy v1 engine dropped its labeled five-minute SitRep on December 4, at the
maintainer's request, so that decision is closed
([next section](#the-legacy-v1-engine-reports-on-change-too--december-4-2026)). The
site's source copy was changed in a separate commit later on December 3
([site notes](../site/README.md#local-verification)); no deployment is claimed here.

## The legacy v1 engine reports on change too — December 4, 2026

These notes cover the December 4 change to the legacy v1 engine, recorded under
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
(December 4), with notes in R9 and R15. The
[matrix](BEHAVIOR_PARITY.md#legacy-v1-engine-follows-no-sitrep-clock--december-4-2026)
holds the disposition of each v1 obligation. Changed in `pattern/`:
`engine/DIRECTION.md` (the 📋 marker bullet, the serial-dispatch sentence and the
reporting paragraphs of "Recover and supervise held work"), `engine/DIRECTOR.md`,
`engine/REQUEST_MANAGER.md` and `README-v1.md` (one passage each). Nothing under
`pattern/starter/` changed, so `manifest.json` stays at `3.15`. No site page, Worker,
test or deployed copy changed; `site/README.md` carries a December 4 note. The
optional skills are unchanged.

*Later December 4, 2026 addition:* the four files named above, and the test class
below, were removed the same day with the rest of the engine layout in starter
revision 3.16 ([section](#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)). This section stays as the record of that change; commit
`d6bf26c` holds the text it describes. The v1 scenarios in its table can no longer
be run from this tree.

No field observation was taken for it. The maintainer asked on December 4, 2026 that
the engine follow revision 3.15; the December 3 observations
([above](#field-observations-that-led-to-it)) are the only evidence, and none was
measured for this change.

### Static checks

The wording pins were written with this change by a separate test author, in
`LegacyV1EventDrivenReportingDecember4Tests` in
`development/tests/test_block_route.py`:

- Two checks over the files as a whole: no retired cadence wording in the four v1
  files.
- `test_v1_direction_states_the_event_driven_reporting_rule`: DIRECTION's new
  sentences, each once, with the kept coverage sentence, the no-full-block sentence
  and the 📋 bullet without "periodic".
- `test_v1_director_request_manager_and_readme_follow_direction`: the replacement
  sentences in the other three files.

Executed on December 4, from the repository root, with the four v1 files and this
test class in the working tree:
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **330 tests** (0 failures, 0 errors). An independent review the same day read
the whole change, ran the development suite (330 tests, OK) and the site tests (17 of
17), and confirmed that the new tests fail on the previous text. It found the runtime
text and the tests sound and asked for corrections to this record, which were applied
before the commit. These checks establish wording only. They show nothing about
whether a v1 Director or Request Manager reports a change unasked or stays quiet
through a quiet stretch. No host trial has run, and no publication is claimed here.

### Not verified

| Scenario | Status |
|---|---|
| A v1 Director with a Request Manager and two long-running workers, and a silent user: no report during the quiet stretch, and no timer or wait set to send one | Not run |
| On the v1 route, a return evaluated, a blocker, a needed decision and a finish each reach the user unasked in the turn they occur; a Request Manager tells the Director it reports to | Not run |
| "Where are we?" on the v1 route gets a labeled 📋 SitRep covering every held stream, the quiet, stalled and returned-but-unevaluated ones included | Not run |
| A resumed v1 Director with work outstanding says where each stream stands; nothing is computed as overdue and no due time is recovered | Not run |
| A v1 installation updates to this text; one that has not updated keeps its adopted five-minute text and gets no notice from this change | Not run; no installation has updated |
| A worker that never returns, with a silent user | **Known open risk, not a scenario that can pass:** nothing brings the Director back; only a host-bounded wait or the user's question does |

The engine's earlier cadence scenarios are dated history. The
[manual-scenarios table](#manual-scenarios-before-adoption-claims) is marked: a
December 4 note under it names its two cadence rows as retired. The
[October 27 notes](#active-supervision-recovery-and-traceability--october-27-2026)
are left as written. The five-minute cadence was never verified live on the engine.
The
[supervision fixture guide](fixtures/supervision/README.md) marks its two timed rows
superseded for the engine and lists the v1 scenarios above as observable results.

## Only the current pattern in the tree (starter 3.16) — December 4, 2026

These notes cover starter revision 3.16, recorded under
[R8](RATIONALE.md#r8--separate-the-installed-method-from-its-workshop) (December 4),
with dated notes in R1, R9, R10, R11, R16, R17 and R18. The
[matrix](BEHAVIOR_PARITY.md#only-the-current-pattern-in-the-tree--december-4-2026)
holds the dispositions, and R8 lists the 32 removed files and what moved. No field
observation or measurement was taken for this change. It follows two maintainer
decisions of December 4, 2026.

### Static checks

Run on December 4, from the repository root, on the 3.16 tree after the review's
fixes: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
passed **310 tests** (0 failures, 0 errors), and `npm test` in `site/` passed 18 of
18. The development suite had 330 tests at `d6bf26c`. 24 that exercised only the
removed files are deleted, the six progressive-loading tests and the four December 4
v1 wording tests among them; three pins on the starter README's changelog became
one; six tests are new. Other pins were repointed from the engine files to the
starter payload or moved to the new wording. For this change:

- `test_the_starter_ships_no_start_or_director_file` (was
  `test_start_and_director_are_redirect_stubs_without_rules`) and
  `test_no_payload_text_routes_to_the_removed_sections`: the payload and the manifest
  hold neither file, and no shipped guide or card names one.
- `test_an_earlier_startup_file_beside_the_block_blocks_and_a_leftover_stub_does_not`
  (was `test_redirect_stubs_are_hash_checked_on_the_block_route`): beside the block,
  a full earlier START.md or DIRECTOR.md, junk, a stub with a rule appended, a full
  file with the marker added, the marker mid-sentence, a look-alike, one stub under
  the other's name and a stub with changed line endings each block without writes;
  the exact stubs, with no recorded baseline, pass; both files gone pass. New:
  `test_the_checker_knows_the_two_shipped_stubs_by_their_exact_bytes` ties the
  checker's two digests to the bytes copied from `d6bf26c` into
  `development/tests/fixtures/redirect_stubs/`.
- `test_old_bridge_with_no_full_start_file_is_an_unfinished_update` (was
  `test_old_bridge_pointing_at_the_redirect_stub_is_an_unfinished_update`): a block
  that still routes to START.md blocks with the unfinished-update gap when START.md
  is missing and when it is the stub, with or without a recorded baseline.
- `test_migration_notes_document_the_move` (was
  `test_update_guide_documents_the_move`) and the new
  `test_migration_notes_remove_the_two_redirect_stubs` and
  `test_migration_notes_stop_an_engine_layout_project`: the wording of three
  MIGRATIONS.md entries; the last also pins the engine-layout stop and the seven
  refused names in `pattern/INSTALL.md`.
- New: `test_updates_keep_environment_observations_out_of_loaded_instructions` pins
  the update duties the review restored.
- New: `test_starter_prose_states_only_the_current_rule` pins the author rule and
  checks the prose under `pattern/starter`, MIGRATIONS.md excepted, against a short
  list of history markers. It cannot tell whether a removed sentence carried a rule.
- `test_starter_readme_names_the_current_revision_and_carries_no_changelog`.
- The scripted update from the frozen 3.3 fixture
  (`test_a_3_3_installation_updates_its_block_and_keeps_the_section_and_markers`)
  deletes the two stubs as the migration entry says and still reaches
  `evidence_matched`.

Measured on December 4 against the authoring budgets: the block is 8,778 bytes,
unchanged; the largest card is 6,381 (staffing); WORKER.md is 3,975; the
project-section template is 1,152. MIGRATIONS.md is 12,232 bytes and UPDATES.md
34,558; neither has a budget, and MIGRATIONS.md is not installed.

### Scripted checks

Two, in scratch projects: first run by the change's author on the first draft, then
repeated for these notes on the tree after the review's fixes.

1. A project installed from the published 3.15 source (`d6bf26c`) passes its check.
   With the 3.16 payload laid over it and the 3.15 receipt, the check blocks on a
   baseline mismatch, as the migration entry says it will. With a new receipt that
   records the 23 payload files and no stub, the check reported `evidence_matched`
   and `director_block: unchanged` with both stubs present and again with both
   deleted. A stub with one sentence appended, and a junk DIRECTOR.md, each blocked
   with the unfinished-update gap.
2. A scratch install with the 3.16 installer wrote no START.md or DIRECTOR.md, and
   its check reported `evidence_matched` with the hook target `.director/WORKER.md`.

These are file operations and check runs. No agent performed an update, and they
show nothing about what a Director reads or does.

**Independent review:** required by the maintainer rules.
*December 4, 2026 addition:* a review separate from the authors ran over the whole
change that day, with both suites passing as they then stood, and found it ready
after fixes. Its three must-fix items were: a project on the engine layout was told
of the revision and found nothing to stop it; update duties had lost their operative
text; and the site's deploy order, which concerns a publication these notes do not
claim. It also found the stub check to be a substring
test that a stub with rules appended passed, an author rule broad enough to excuse
removing a rule as history, an unstated order of steps in the "From before 3.16"
entry, and site copy that overstated what the installer refuses. The fixes are in
the tree these notes describe: the engine-layout stop in MIGRATIONS.md and three
guides; the restored duties; the digest comparison, with the START.md route judged
before any baseline; the receipt written and `--receipt` repointed just before the
check command, which runs last; the author rule's MIGRATIONS.md exemption and its
"not history" sentence, with the guarding test; and, on the site, the seven names
the installer refuses, "checked on macOS", and a sentence beside the first claims
that how an agent follows the rules is a separate thing to check. The rework was
checked by the two suites and by the Director. It was not reviewed again
independently.
*December 4, 2026 correction, after 3.16 was published:* the published engine-layout
entry and guides used "`.director/engine/` present" as the test, which wrongly
stopped starter installations that keep a backend under `.director/engine/tools/`.
It was found when the maintainer installation updated to 3.16, after the independent
review, which did not catch it. The test is now the startup route (a hook that reads
`.director/PATTERN.md` and no Director block), pinned by the sixth new test,
`test_a_starter_installation_with_engine_tools_is_not_on_the_engine_layout`. The
suite count above, 310, includes it; the published commit ran 309. No revision bump.
The site tests were not re-run for this correction. MIGRATIONS.md is now 12,917
bytes.
*December 5, 2026 addition:* the site is now deployed, so "a publication these notes
do not claim" no longer holds for it. It was deployed on December 5, 2026 from
`main` at `006b576`, at the maintainer's explicit request: Worker version
`f0e6cdff-f39c-46b4-b479-a03e10a6c719`, replacing
`bbd4754e-5b3e-4b8e-a9e1-fec5ed333211`. Before the deploy the 18 site tests passed
and the page was checked as rendered at widths of 1440, 390 and 320 in headless
Chromium; the rendered check was repeated on the live site. Live, the pages, the
Markdown negotiation, `/version.json` (3.16, `006b576`) and all 14 links returned as
expected. Not checked: WebKit, Firefox, a real phone, a screen reader. One
observation, not caused by the deploy: on the custom domain an edge cache hit of
`/version.json` carries `Cache-Control: public, max-age=14400, s-maxage=60`, not the
documented `max-age=60`; the cause is unconfirmed. A deployed site shows nothing
about how an agent follows the pattern.

### Not verified

| Scenario | Status |
|---|---|
| The maintainer installation's update to the published 3.16: the "From before 3.16" entry on a real project (project-owned references and `--guard` arguments repointed, both stubs deleted, receipt before the check), and the fresh host trials that follow | Pending; none run |
| A Director planning an update reads UPDATES.md and, for an installation older than 3.3, reaches the move in MIGRATIONS.md at the incoming pin | Not run |
| Automatic mode leaves a stub in place while project-owned text still points at it, and reports the references | Not run; wording pinned |
| An agent in a project on the engine layout, told of this revision, reaches the stop instruction, changes nothing and reports to the owner | Not run. The stop is written and its wording pinned; the installed engine guide names none of the files that carry it. No conversion route exists |
| The wording removed from the manuals and cards changed no behavior | Not shown by any run. The review compared it and two duties were restored; the marker test cannot judge a removed sentence |
| The public site | Source changed and its 18 tests pass; not deployed. No rendered-browser check ran ([site notes](../site/README.md#local-verification)). *December 5, 2026 addition:* deployed that day from `006b576` and checked as rendered in headless Chromium at three widths, locally and live (note above). Still not checked: WebKit, Firefox, a real phone, a screen reader. Open: the `/version.json` cache header on the custom domain differs from the documented one, cause unconfirmed |

## The look-back asks what won and what the user fixed (starter 3.17) — December 5, 2026

These notes cover starter revision 3.17, recorded under
[R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
(December 5), with a dated cross-reference in R18's November 13 entry. The
[matrix](BEHAVIOR_PARITY.md#the-look-back-asks-what-won-and-what-the-user-fixed--december-5-2026)
holds the disposition against the November 13 look-back. Changed in
`pattern/starter/`: `payload/cards/knowledge.md` ("Look back on the work", now two
paragraphs), `payload/cards/staffing.md` (the brief's "Applicable knowledge" bullet),
`manifest.json` at `3.17` and `README.md`. The block, WORKER.md, the other cards,
the manuals, MIGRATIONS.md, `site/` and the optional skills are unchanged. A card
text change reaches an installation through the ordinary reviewed update, so no
migration entry is added.

The knowledge card now asks four questions of the work being looked back on, not of
all history: the two November 13 process-cost questions, word for word, and two
about the work itself (what did we do more than one way, what won, and by whose
call; what did the user have to fix or redo by hand). "Bring the user each supported
answer that calls for a change as one ❓ proposal"; an answer that calls for no change is reported,
not proposed. A third proposal kind is a change to the role or step that should carry
a winner forward or catch what the user fixed. The one-repeat caution applies to
proposing a new role; a comparison's result or a hand fix is reported even if it
happened once; the card proposes nothing when no answer calls for a change. A
delegated look-back's brief starts from the roster's retro role, if any, and carries
these questions. The answers are kept in a report where the project keeps findings
the user reads back, and a chat summary alone does not keep them; the report opens
with what the four questions found, then names the sources it did not read and why.

### Field observations that led to it

From a second field report by the adopting video project behind the
[November 13 triage](#field-report-triage-starter-34--november-13-2026), written by
a worker of that project on December 5, 2026 after the user asked why a retro had
missed what mattered most to them. Its account was not re-verified here, and its causes are
hypotheses, as it says itself.

- The retro brief was written from scratch around the card's two questions. A retro
  role already existed in the template the project was made from; the project took
  it in only after the retro, on the retro's own proposal.
- A competition among several versions of one deliverable was mentioned in one line
  and set aside as a one-off ("one repeat is a candidate, not a department"). What it
  compared, what it found and what to carry forward were not reported.
- The fixes the user had made by hand were not a question of their own.
- The brief confined the retro to the project folder. An earlier experiment whose
  results lived in another session, and most of the work, which had run on another
  host, went unread. The report's first line said it drew only on the folder; what
  that excluded appeared only at the end, under what it could not verify.
- The answers went out as a file in the project's notes folder, opened for the user,
  with a summary in chat and the proposals put to the user for decision. The user
  approved most of them three minutes later. The next day the user said they had not
  read it all and could not tell what the retro had found. A findable report existed;
  it did not open with what it found, and its proposals came as decisions before the
  findings had been read.
- The field note also found that the brief steered the retro with a focus list and
  that nothing collected the items the user had flagged for the retro. Those, and its
  suggestions about reading every host's transcripts, a board and an overview image,
  are addressed to that project's own retro role, not to this card.

### Static checks

The wording pins were rewritten for this change by a separate test author, in a new
class, `FieldReportDecember5Tests` in `development/tests/test_block_route.py`;
`test_knowledge_card_looks_back_with_two_bounded_questions` in
`FieldReportNovember13Tests` was replaced by
`test_knowledge_card_looks_back_with_four_questions_from_the_retro_role` in the new
class. It
asserts, each exactly once in the look-back section: the opening that asks four
questions "of the work being looked back on, not of all history"; the two
process-cost questions verbatim; the two work questions; the ❓ sentence, "Bring the
user each supported answer that calls for a change as one ❓ proposal", with its three
proposal kinds; the kept-step sentence; the decide-and-register sentence; the one-repeat caution for a
new role; "A comparison's result or a hand fix is reported even if it happened
once."; "Propose nothing when no answer calls for a change."; "A delegated
look-back's brief starts from the roster's retro role, if any, and carries these
questions.", as the start of its own paragraph and after the propose-nothing
sentence; the report sentence with "a chat summary alone does not keep them"; and
"The report opens with what the four questions found, then names the sources it did
not read and why". It asserts that the retired wording ("ask two questions", "carries
both questions", "the knowledge card's two questions", "propose nothing when nothing
recurred") and the superseded 3.17 drafts ("of the work this conversation held",
"counts on its own", "a report the user can open again") are absent from the
knowledge and staffing cards, that the block's table row still sends "close an
outcome, or hold or brief a retro" to the knowledge card, and that the staffing
card's "Applicable knowledge" bullet is the new text, once. The revision pins in
`test_block_route.py`, `test_flat_starter.py` and `test_package.py` moved to `3.17`.

Measured on December 5, after the review fixes, against the authoring budgets: the
knowledge card is 4,670 bytes (4,049 at 3.16) and the staffing card 6,436 (6,381),
each within 6,500; the block is 8,778, WORKER.md 3,975 and the project-section
template 1,152, all unchanged. `test_authoring_budgets.py` checks these budgets.

**Independent review:** on December 5, 2026, a worker who wrote none of the change
reviewed the cards, the pins and these records and returned "accept with fixes":
four should-fix findings (the scope wording "of the work this conversation held";
an overstated account of the field report's delivery, which said the answers were
not found again when a findable report existed; a claim in the matrix that the
review was recorded here before it had happened; every answer becoming a proposal)
and four nits (the ambiguous "counts on its own", retro-role wording that differed
between the two cards, words that could be cut, and the placement of the test in the
November 13 class). All eight were fixed: the card wording, the test pins and class,
and the rationale, matrix and these notes. After the fixes the Director reworded the
proposal sentence once more, from "Bring each supported answer that calls for a change
to the user" to "Bring the user each supported answer that calls for a change", since
the first could be read as "a change to the user"; the pin followed. At review time
`python3 -m pytest -q development/tests` passed **310 tests** and the site's 18 tests
passed.

Post-fix, run on December 5 from the repository root with the final 3.17 cards and
pins in the working tree, after that last rewording: `python3 -m pytest -q
development/tests` passed **310 tests** (0 failures; the look-back test moved class, so the count is unchanged), and
`node --test tests/*.test.mjs` in `site/` passed **18 tests** (`site/` is unchanged
by 3.17). An earlier run, before the pins were first rewritten, failed only on the
five pins of the starter revision and the card wording. No development test reads
the rationale, these notes or the matrix.

These checks establish wording, placement and size only. They show nothing about
whether a Director asks the four questions, starts a retro brief from the roster's
role, or writes a report that opens with what it found.
*December 5, 2026 addition:* the site was deployed again on December 5, 2026 from
`main` at `7e0599b`, at the maintainer's explicit request: Worker version
`bbb404ec-65e4-4fd1-904e-598f28bf12d3`, replacing
`f0e6cdff-f39c-46b4-b479-a03e10a6c719` (the 3.16 deployment). `site/` is unchanged
since `006b576`, so the ten built files match the 3.16 build byte for byte and
Wrangler uploaded no changed asset. Before this deploy `/version.json` already
returned 3.17 and `7e0599b`, because the Worker reads `main` from GitHub on a cache
miss; the deploy ties the live Worker version to the published revision. From a
clean export of `7e0599b` the 18 site tests and the ten-file build passed, and the
page was checked as rendered at widths of 1440, 390 and 320 (overflow, navigation,
the three copy buttons with the clipboard allowed and denied, reduced motion and
keyboard operation) in headless automation builds of Chromium, Firefox and WebKit;
the rendered check was repeated on the live site. Live, the pages and their bytes,
`HEAD`, the Markdown negotiation at the root, `install.md`, `llms.txt`,
`/version.json` (`GET` and `HEAD` fields, 3.17 and `7e0599b`; `405` with
`Allow: GET, HEAD` and `no-store` for other methods), the missing and private-path
404s, plain agent clients and all 18 distinct link targets on the page, the guide
and `llms.txt` returned as expected. The one console error in the live WebKit run
comes from the test tool's screenshot step, which injects a style the page's
Content-Security-Policy refuses; without a screenshot WebKit logs no error. Not
checked: shipped Safari, Firefox or Chrome, a real phone, a screen reader. The
`/version.json` cache header observation from the 3.16 deployment stands: on the
custom domain an edge cache hit carries `Cache-Control: public, max-age=14400,
s-maxage=60`, while the Worker's own workers.dev address returns the documented
`max-age=60`. A zone-level browser cache setting is a hypothesis, unconfirmed; no
zone policy was changed. A deployed site shows nothing about how an agent follows
the pattern.

### Not verified

| Scenario | Status |
|---|---|
| A retro after a three-way competition reports the options, the winner and whose call it was, though the competition ran once | Not run |
| A retro where the user rewrote a section by hand lists the fix with the step that should have caught it, and any change to that step is a ❓ | Not run |
| An answer that calls for no change is in the report and is not put to the user as a ❓ | Not run |
| In a project whose roster has a retro role, the Director starts the look-back's brief from that role and carries the card's questions | Not run |
| A look-back over work that ran mostly in other sessions or on another host treats that work as in scope and names its unread transcripts | Not run |
| The report opens with what the four questions found, then the sources it did not read and why; a chat summary alone is not the result | Not run |
| A Director opens the knowledge card at "close an outcome, or hold or brief a retro" | Not run; unproven for this card since November 11, and the November 13 residual risk stands |
| A host delivers the retro role file, and the brief, to the delegated worker so that both are read before the work | Not run; depends on each host's delegation |
| A retro role that sits in the project's template but not on its roster is used | Not covered by the rule; it reaches roster roles only. In the field case the role reached the roster only after the retro ran |
| An installed project takes 3.17 through a reviewed update | Not run; installed copies keep their adopted text until then |
| The public site at 3.17 | *December 5, 2026 addition:* deployed that day from `7e0599b`, with `site/` unchanged by 3.17, and checked locally and live (note above). Not checked: shipped browsers, a real phone, a screen reader. Open: the `/version.json` cache header on the custom domain differs from the documented one, cause unconfirmed |

## The installed update tool (starter 3.19) — December 5, 2026

These notes cover stage 2 of the swap-out design, drafted as starter revision 3.19 on
top of committed 3.18 and recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 5, stage 2); the [matrix](BEHAVIOR_PARITY.md#the-installed-update-tool--december-5-2026)
holds the dispositions. Changed in `pattern/starter/`: the new payload file
`update.py` (1,114 lines and 62,211 bytes after the final rework; 1,106 and 61,348
after the first rework; 1,013 and 54,905 in the draft), `manifest.json` (`3.19`, `update.py` in
`payload`, and the new `migrations` list declaring each MIGRATIONS entry), UPDATES.md
("With the update tool" at the top of the swap, the new "The update tool" section,
and the outside swap made live), MIGRATIONS.md (an opening note on the `migrations`
declarations), the starter README and the regenerated `hashes.json`. The block, the
cards, WORKER.md, the checkers and `site/` are unchanged.

### Static checks

Run on December 5 against the uncommitted working tree by the rationale author:
`development/starter_hashes.py --check` exited 0 (`hashes.json` 59,694 bytes);
UPDATES.md is 584 lines and 38,809 bytes after the final rework (582 and 38,573 after
the first rework; 570 and 37,564 in the draft; 500 and 32,988 at 3.18), its swap page through `END swap page` 144 lines
and 10,260 bytes (130 and 9,223 at 3.18); MIGRATIONS.md is
18,685 bytes. `python3 -B -m unittest development.tests.test_update_tool` passed its
15 fixture tests at first, 37 after the review rework and 43 after the final rework (`UpdateToolTests`, new, by
the test author), which run the installed tool on disposable installations; the full-suite count is pending the scoped
Director's run.

### Measured run

On a disposable fixture installation at 3.19, updating to a fake next revision from a
pinned source staged in advance (no network fetch), one agent on a lighter capability
tier at high effort read AGENTS.md and the swap page, ran `plan`, read the result, ran
`apply` with the plan's `plan_sha256`, ran the check and committed: **23.5 seconds
wall time, 8 tool calls, about 93,000 tokens**, mostly instruction reads. The plan was
clean, nothing was set aside, and the check reported `evidence_matched` with
`director_block: unchanged`; the scoped Director verified the result afterwards.

Limits: a fixture with no local edits; no full Director startup or request capture;
no fetch; one run. The 3.17 rollout's 3 to 11 minutes per installation came from real
installations in full sessions with hand merges and the required review, so the
figures differ in conditions as well as route.

### Not verified

| Scenario | Status |
|---|---|
| A real installation at 3.19 updated by the tool to a later revision, inside its project (a 3.18 installation has no installed `update.py`) | Not run |
| An outside session running a clean `plan` and `apply` on another project | Not run |
| A plan with dependency hits fixed or reported, then applied with `--allow-dependency-hits` | Not run by an agent |
| A crashed `apply` recovered by hand from its backup | Not run; no `restore` command (open) |
| The held store reading on real `Request store` lines from several installations | Not run on real lines |
| The design choices awaiting the maintainer (stricter "clean", record hits not gating, the held reading's cross-check, `--pin` on the caller's word, the hand swap for another hook file) | Judged within the decision's intent by the scoped Director; not ruled on by the maintainer |
| Independent review of 3.19 | Done December 5: "accept with fixes"; fixes applied and re-verified by the same reviewer; final rework (R1 to R5) applied after. Final acceptance pending the Project Director and the maintainer's push gate |
| Time on a real installation, a weaker tier, or with a fetch | Not measured; one fixture run only |

## Swap-out updates (starter 3.18) — December 5, 2026

These notes cover starter revision 3.18, recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 5), with a cross-reference under
[R16](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration).
The [matrix](BEHAVIOR_PARITY.md#swap-out-updates--december-5-2026) holds the
disposition against the 3.17 update route. Changed in `pattern/starter/`: UPDATES.md
(rewritten around the swap), MIGRATIONS.md (the whole-project search rule, a widened
"From before 3.16" entry and the new "From 3.17 or earlier" entry), the block's
update row, the project-section template, `manifest.json` (`3.18`, the `removed`
list and, after the review, the `seed` list), `install.py` (validation of the
`removed` and `seed` lists, a seed left out of a fresh install's `managed_files` and
out of the repeat-install drift check, and a rollback refusal for an update-written
record), the new `hashes.json`, the knowledge, update-check and badge cards, the privacy card (after the third
review round: warning delivery recorded in `.director/install.json`'s
`version_control`),
LEARNING, OPERATIONS, FIRST_USE, API, RECORDS, TOOLING, `update_check.py` (its
missing-receipt message now names the section's `Update check` line and
`.director/install.json`) and the starter README; outside it, `pattern/README.md`,
`pattern/INSTALL.md` and the new generator `development/starter_hashes.py`.
WORKER.md, the other cards, `startup_check.py` and `site/` are unchanged.

### Field measurements that led to it

From the maintainer's own December 5 rollout of 3.17 to nine installations, each
updated in its own project's conversation, measured from their session records the
same day: 3 to 11 minutes per update; the required strong-tier review about 40% of
the time and 37% of the tokens; every review finding traced to a hand merge or a
hand-written record; most installations still differing from 3.17 in one to nine
managed files afterwards, all of them configuration edits. In one installation that
came from 3.16 the upstream change was 38 lines in two cards and the applying commit
1,261 lines. A separate outside tool that recognized installations by a removed stub
stopped recognizing every installation on 3.16 or later. The estimate that a clean
update takes about two minutes after an installed update tool exists is not measured.

### Static and fixture checks

Run on December 5 against the uncommitted working tree, by the rationale author, with
the pattern author's and test author's 3.18 files in place, after the later additions
recorded under R11 (the `END swap page` line, `review_policy` and `project_id`
carried from the old install record, ignore rules, readers of old pointers, one store
writer):

- `python3 development/starter_hashes.py --check` exited 0: `hashes.json` and the
  manifest's `removed` list match what the generator derives from Git history plus the
  working tree. `hashes.json` lists 19 revision keys (3.1 to 3.18 and `unrecorded`)
  and is 56,960 bytes (56,853 after the review round, once `state.py` left the
  `removed` list; `--check` again exited 0); it is read from the pinned source during
  an update and never installed.
- `python3 -B -m unittest development.tests.test_package development.tests.test_block_route
  development.tests.test_flat_starter` passed 119 tests at the last run (117 on an earlier
  run, while the test author was still adding pins), including the 3.18 tests the
  test author wrote. In `test_package.py` (`PackageBoundaryTests`):
  `test_published_hashes_match_history_and_the_manifest_removed_list`,
  `test_published_hashes_list_the_current_payload_and_block_bytes`,
  `test_frozen_fixtures_are_published_bytes_under_their_revision`, and the rewritten
  `test_updates_keep_environment_observations_out_of_loaded_instructions`, which now
  pins only the sentences that remain. In `test_block_route.py`
  (`InstallAndUpdateTests`): `test_the_swap_sets_local_edits_aside_and_still_passes_its_check`,
  `test_the_swap_carries_review_policy_from_the_old_install_record_when_the_receipt_lacks_it`,
  `test_the_check_and_update_check_read_an_update_written_install_record`,
  `test_a_fresh_install_records_published_block_and_payload_hashes`,
  `test_installer_rejects_an_unsafe_or_overlapping_removed_list` and
  `test_rollback_refuses_an_update_written_record`, with the earlier
  `test_a_3_3_installation_updates_its_block_and_keeps_the_section_and_markers` now
  scripting a 3.3 installation through the swap, with standard and custom markers;
  and the six wording pins of
  `SwapUpdateRevision318Tests`, among them
  `test_each_new_wording_check_fails_against_the_3_17_text`, which runs each new
  wording check against the 3.17 text and requires it to fail. The fixture tests
  script file operations on disposable installations; they run no agent.
- A fixture test found one defect before this record: receipts written by earlier
  updates lacked `review_policy`, so carrying it only from the record the check read
  would have dropped a project's learning-review policy. UPDATES now falls back to
  the existing install record, and the test above pins that.
- `python3 -B -m unittest development.tests.test_behavior_parity
  development.tests.test_authoring_budgets` passed 23 tests. Against the authoring
  budgets: the block is 8,771 bytes (8,778 at 3.17), the project-section template
  1,580 (1,152), the update-check card 3,522 (3,452), the badge card 5,367 (5,333)
  and the knowledge card 4,724 (4,670); WORKER.md is unchanged at 3,975. All are
  within their budgets.
- Sizes before the review round: UPDATES.md 458 lines and 29,802 bytes (493 lines
  and 34,558 at 3.17), its swap page through `END swap page` 101 lines and 6,940
  bytes; MIGRATIONS.md 17,342 bytes (12,917). After the review
  fixes and D1 and D2 (superseded by the second round's sizes below): UPDATES.md 491 lines and 32,252 bytes, the swap page 125 lines
  and 8,847 bytes; MIGRATIONS.md 17,910 bytes; the block unchanged at 8,771;
  `hashes.json` 56,853 bytes, `--check` exit 0.
- Every relative link and anchor in `development/RATIONALE.md`, this file and
  `BEHAVIOR_PARITY.md` that points into `pattern/` or between these files resolves
  against the working tree; links to the 3.17 sections UPDATES removed ("Compare
  before replacing", "Select the smallest sufficient verification") survive only as
  links pinned to commit `d6bf26c`, where the engine guide that held them still has
  them. The check found five older links whose anchors earlier revisions had removed
  (OPERATIONS' "Staffing and maintained roles", four times, and INSTALL's "Repeat,
  upgrade, remove"); they now point at the last commits that held those sections,
  `f6a95d8` and `741769b`, as the December 4 links point at `d6bf26c`.

The full `development/tests` suite and the site's tests were not run for this first
record; the final run is below.

### After the independent review

On December 5 an independent review of the draft returned "accept with fixes". The
pattern author applied them in the working tree, recorded under R11 (December 5,
"After independent review") and in the
[matrix](BEHAVIOR_PARITY.md#swap-out-updates--december-5-2026): held files for a
project's own store, learning helper or update-check helper; `.director/.gitignore`
as a seed, superseding the same-day rule that moved ignore rules to the root ignore
file; the marked block as the primary install marker; the starting revision's source;
a restore path that undoes only the update's own changes; START.md-route
installations kept off the swap; five restored obligations from the 3.17 guide;
fetching with history; removed files with project bytes left in place; `state.py`
out of the `removed` list.

Two of these came from failures shown on scratch copies, as the review reported them
and not re-run here: the draft swap put the bundled writer beside a project's own
canonical store and replaced its store manuals, and moving anchored ignore rules
unchanged into the root ignore file let `git check-ignore` report private store paths
as trackable.

Two more defects were found by the test author's new fixture tests after the round
and fixed in the working tree:

- **D1.** The round-4 held rule also held any payload path a section command named
  with unpublished bytes. Every check command names `startup_check.py`, so an edited
  checker would have been held, left without a baseline, and then blocked the check.
  Now only the store files, `canonical_learning.py` and `update_check.py` can be held,
  under their lines, and a file the check hashes is never held.
- **D2.** A failed check did not put back files the update had deleted. A 3.3-era
  installation's own checker blocks without its two stubs, so its failed update could
  not be undone. Step 9 now also puts back each deleted file whose path is still
  absent.

The new fixture tests, all in `test_block_route.py` (`InstallAndUpdateTests` unless
noted): `test_the_swap_holds_the_store_files_and_learning_helper_the_section_names_elsewhere`,
`test_the_swap_holds_update_check_when_the_update_check_line_names_another_helper`,
`test_an_edited_check_file_is_set_aside_and_replaced_never_held`,
`test_the_seed_ignore_file_is_installed_when_missing_and_never_replaced`,
`test_the_swap_starts_from_the_receipt_the_check_reads_with_or_without_an_install_record`,
`test_a_failed_check_restores_only_what_the_update_wrote`,
`test_a_failed_check_puts_back_the_old_checker_and_the_deleted_stub_of_a_3_3_install`,
`test_a_removed_path_with_project_bytes_stays_in_place_and_is_reported`, and the
wording pin `test_seeds_stay_the_projects_and_the_store_keeps_one_writer`
(`SwapUpdateRevision318Tests`, replacing the earlier
`test_set_aside_ignore_rules_and_the_single_store_writer`). Earlier pins that described
the pre-review text or behavior were rewritten by the test author.

**Final run, December 5, by the rationale author:** `python3 -m unittest discover -s
development/tests` passed **333 tests**; `node --test tests/*.test.mjs` in `site/`
passed **18**; `test_behavior_parity` and `test_authoring_budgets` passed 23; the
hash check exited 0; the link check found no broken link. These are fixture and
wording checks only. No agent has run a 3.18 update, no fresh host trial has run, and
a re-review of the review fixes was then pending; it is recorded next.

### Second review round

A re-review of those fixes returned "accept with fixes" again: one blocking finding
and two to fix. The pattern author applied them in the working tree and the test
author added cases; recorded under R11 (December 5, "Second review round") and in
the [matrix](BEHAVIOR_PARITY.md#swap-out-updates--december-5-2026).

- **B1′ (blocking).** The held trigger is reversed: the bundled store files are held
  unless the `Request store` line names the bundled store, alone or with
  `.director/requests.py`; another store, another writer for the same store, or other
  manuals hold them. Most real lines name the same native store with a project
  writer, so the round-4 trigger ("names another store") held nothing for them and
  gave that store two writers, as the reviewer showed on a scratch copy (not re-run
  here). Fixture case: `test_the_request_store_line_holds_the_store_files_unless_it_names_only_the_bundled_store`.
- **F2.** The one-time 3.17 switch sets the `Update check` line's `--receipt` to
  `.director/install.json` even when the line names the project's own helper, which
  keeps its path. Left on the old receipt, that helper would show "update available"
  permanently. A fixture test had pinned the opposite and was rewritten: `test_the_swap_holds_update_check_when_the_update_check_line_names_another_helper`;
  also `test_the_swap_reads_section_lines_by_meaning_not_exact_label`.
- **F3.** `version_control` (the privacy due-warning and its recorded delivery) is
  carried forward like `review_policy` and `project_id`, and the 3.17 entry reports
  when the project ignores `receipts/` while `.director/install.json` is Git-eligible,
  changing no rule. Fixture case for the carry: `test_version_control_survives_the_swap`; the ignore-rule report is
  not pinned by a test.
- **Smaller corrections.** Step 9 deletes `install.json` when the update created it;
  `held` is for the report (the check skips a held file because `managed_files`
  leaves it out, and step 3 derives held files afresh at every update); section lines
  are read by meaning, not exact label.

**Run after the second round, by the rationale author:** `python3 -m unittest discover
-s development/tests` passed **336 tests**; the site's 18 passed; `test_behavior_parity`
and `test_authoring_budgets` passed 23; `development/starter_hashes.py --check` exited 0
(`hashes.json` unchanged at 56,853 bytes); the link check found no broken link. Sizes:
UPDATES.md 500 lines and 32,988 bytes, the swap page through `END swap page` 130 lines
and 9,223 bytes, MIGRATIONS.md 18,471 bytes, the block unchanged at 8,771. The scoped
Director's own final run is the count of record. These are fixture and wording checks
only: no agent has run a 3.18 update and no fresh host trial has run.

### Third review round

A third review returned "accept with fixes"; the pattern author applied them, recorded
under R11 (December 5, "Third review round") and in the
[matrix](BEHAVIOR_PARITY.md#swap-out-updates--december-5-2026):

- **R3-1.** The bundled store files are held only when the `Request store` line names
  another store, another writer (a helper other than `.director/requests.py`) or
  manuals in place of the bundled ones; naming the bundled store, its helper, config
  or manuals, a project rule, an extra manual or an archived old tracker holds
  nothing. The second round's strict rule would have held the store files in every
  real installation, those running the bundled writer included. B1′ stays recorded as
  reversed. The trigger is a judgment reading of a prose line; the later update tool
  needs a firmer signal (open for stage 2).
- **R3-2.** With no `Request store` line, the store files are not held when
  `.director/config.json` declares the bundled store and no other writer or tracker is
  found; otherwise they are held and reported. Read literally, the second round's rule
  would have held everything in such an installation.
- **Privacy card.** Warning delivery is recorded in `.director/install.json`'s
  `version_control` (it said the installation receipt or current project context);
  the card is payload, so `hashes.json` covers it.

Fixture cases: `test_the_request_store_line_holds_the_store_files_unless_it_names_only_the_bundled_store`, whose line shapes now follow R3-1, with cases (g) and (h) for
no line. **Run after the third round:** final counts pending the scoped Director's
run.

### Not verified

| Scenario | Status |
|---|---|
| An installation updates to 3.18 and its check reports `evidence_matched` and `director_block: unchanged` from the new install record | Not run on a real installation; scripted on a disposable fixture only |
| The one-time move ("From 3.17 or earlier") on an installation with edited manuals, a project-owned helper and a native tracker: each edit lands on a section line, in LOCAL.md or with its helper, and nothing is lost | Not run; its wording is pinned |
| A whole-project dependency search finds a script, a test and an outside tool that name a removed path, or that read an old receipt or pointer file | Not run; not mechanically testable from here |
| A clean swap finishes without a review, and a set-aside file brings one | Not run by an agent; wording pinned |
| An updater reports project text that paraphrases a superseded rule, with file and line, and neither keeps nor rewrites it | Not run; not mechanically testable |
| Guard drift after an update: the check reports a `--guard` file as `not_recorded` on the new record, where an older receipt let it report `changed` | Implemented, not separately decided; judged acceptable by the independent reviewer and the scoped Director; awaiting the maintainer's ratification (R11, December 5) |
| A project with its own store keeps one writer and its manuals, held and listed in `held`; an edited checker is never held | Scripted on fixtures (tests above), including the second round's line shapes for the same native store with a project writer; not run by an agent on a real native-tracker installation |
| A project's own update-check helper keeps its path and reads `.director/install.json` after the one-time switch | Scripted on fixtures; not run by an agent |
| `version_control` survives the update, and a project that ignores `receipts/` is told its new record is Git-eligible | Scripted on fixtures; not run on a real repository |
| An existing `.director/.gitignore` survives the swap and private store paths stay ignored | Seed survival scripted; `git check-ignore` on a real repository after an update not run |
| A failed check restores only the update's own changes, puts back deleted files and leaves another author's intervening edit | Scripted on fixtures; not run by an agent |
| A removed path with project bytes stays in place and is reported | Scripted on a fixture; the report to the user not run by an agent |
| An outside swap on a clean `update.py plan` | Not possible: `update.py` is decided (stage 2) and not implemented *(later: 3.19)* |
| Fresh host trials of 3.18 in the maintainer's installation | Not run |
| Independent review of 3.18 | Done December 5: "accept with fixes", fixes applied in the working tree with D1 and D2; the re-review returned "accept with fixes" (B1′, F2, F3), applied; acceptance rests with the scoped Director and the maintainer |
| The time a clean update takes after stages 1 and 2 | Estimated at about two minutes; not measured |

## Single-record update discovery and stale-pointer guard (starter 3.20) — December 9, 2026

These notes cover starter revision 3.20, drafted in the working tree and recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 9); the
[matrix](BEHAVIOR_PARITY.md#single-record-update-discovery-and-stale-pointer-guard--december-9-2026)
holds the dispositions. Changed in `pattern/starter/`: `payload/update_check.py`
(`--root` defaults to `Path(__file__).resolve().parent`, `--receipt` defaults to
`<root>/install.json`, and `_check_stale_receipt_pointer` fails closed before upstream
discovery when an explicit `--receipt` disagrees with an update-written 3.18+
`.director/install.json`), `payload/update.py` (a non-`install.json` `Update check`
`--receipt` pointer now raises a blocking `check-record` reason instead of a note),
`agents/project-section.md` (`Update check` simplified to
`python3 .director/update_check.py check`), `payload/cards/update-check.md`,
`MIGRATIONS.md`, `payload/UPDATES.md` (updated default commands and removal of leftover
"accepted baseline" wording that invited separate technical vs accepted receipts),
`manifest.json` (`3.20`), `README.md`, and regenerated `hashes.json`.

### Regression case that led to it

In an upgraded installation, `Check command` moved to the new install receipt while the
project section's `Update check` line remained pinned to an older receipt, causing daily
discovery to keep alerting about an already-installed version.

### Checks and claim boundary

- **Status:** Decided and implemented in the working tree; not committed or published.
- **Smoke check (rationale author):** `python3 -B -m unittest development.tests.test_behavior_parity`
  run after the documentation edits (existing parity suite only; does not cover the new
  3.20 drift guard or `update.py` `check-record` promotion).
- **Pending:** Dedicated 3.20 tests (`update_check.py` defaults and stale-pointer guard,
  pre-3.18 non-trigger, `update.py` `check-record` blocking, and wording/hash checks)
  and full-suite verification are in progress separately; no live upgraded installation
  has run 3.20 yet.
- **Status added later on December 9:** published as commit `3fb76a9`, with its
  dedicated tests (`test_update_check.py` and the `update.py` tests); the pending
  items above are closed by that commit. The maintainer's own installation was updated
  to 3.20 (`3fb76a9`) and ran it, with its `Update check` line on the default record
  (`python3 .director/update_check.py check`, no `--receipt`). Still not observed
  live: the stale-pointer guard firing on a real installation.

## The update tool switches a stale receipt pointer (starter 3.21) — December 9, 2026

These notes cover starter revision 3.21, drafted in the working tree on top of
published 3.20 and recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 9, 3.21); the
[matrix](BEHAVIOR_PARITY.md#the-update-tool-switches-a-stale-receipt-pointer--december-9-2026)
holds the dispositions. Changed in `pattern/starter/`: `payload/update.py` (`plan`
lists a switch of a single stale `--receipt` path on the section's `Check command` or
`Update check` line under `section_changes`, reads the starting revision and carried
fields from the old record, and reports the switched `check_command`; `apply` writes
the switch with the block, in the same apply step and backup, and runs the check with
the switched command; an ambiguous line keeps `check-record`), `payload/UPDATES.md`
("The swap" tool paragraph, "The update tool", the reason list and the result
fields), `MIGRATIONS.md` ("From 3.17 or earlier", "Switch the pointers once"),
`manifest.json` (`3.21`), `README.md`, and regenerated `hashes.json`.

### Regression case that led to it

An installation at 3.17 or earlier names an older receipt in its `Check command` line,
and often in its `Update check` line, and has no `.director/install.json`. Under 3.20
the plan stopped with `check-record`, which no flag clears. Switching the lines by hand
before `apply` broke the startup check (the new record did not exist yet) and lost the
starting revision, so the plan then needed `--previous-record`, which makes it
judgment. Each of ten real installations at 3.17 hit this.

### Checks and claim boundary

- **Status:** Decided by the maintainer (December 9); implemented in the working tree;
  not committed or published when written. Independently reviewed twice, fixes
  applied (an added test, the failure breakdown below, wording).
- **Fixture tests (test author):** `UpdateToolOldReceiptTests` in
  `development/tests/test_update_tool.py`, seven tests: the plan lists the switch in
  place of `check-record`; `apply` switches only the paths, writes
  `.director/install.json` and the check passes; a failed check restores the section
  and removes the new record; a project helper path, the `--receipt=PATH` form and a
  variant label stay byte for byte; an ambiguous line (two `--receipt` values, or the
  path twice) still blocks; two lines of the same meaning (two `Check command` lines,
  or an `Update check` and an `Update-check command` line) still block, added after
  review and failing with the line-count guard removed; a section already on
  `.director/install.json` lists nothing. The 3.20 test that asserted a stale `Update
  check` pointer blocks was rewritten to assert the switch, with a clean plan applied
  without `--allow-` flags.
- **Against 3.20:** the eight new and rewritten tests give 3 failures and 10 errors on
  the 3.20 `update.py`, subtests counted. The plan-switch, apply-switch,
  failed-check-restore, helper-path and flag-form tests and the rewritten 3.20 test
  fail because 3.20 does not switch; the ambiguity and already-switched tests error
  only because `section_changes` does not exist in 3.20, and guard against the switch
  reaching too far. All pass on 3.21.
- **Full suite:** 391 tests OK, measured by the test author and by the scoped
  Director's reviewer.
- **Rationale author's run:** after the documentation edits, `test_behavior_parity.py`
  ran 18 tests OK and `test_package.py` 24 tests OK; neither exercises the new tool
  behavior.
- **Not scripted:** an outside session making the switch.
- **Not checked by `apply`:** it runs only the startup check, so a switched `Update
  check` line is not run. A check command that runs a checker other than the bundled
  one is switched with a plan note; the restore on a failed check is the safety. A
  continuation line that starts with `-` is read as a new list item, so a wrapped
  command split there is misread (older than this change).
- **Not run:** any real installation updating to 3.21; fresh host trials.
- **Known limit:** the switch reaches an installation's own update only once its
  installed `update.py` is 3.21 or later. Installations before 3.19 have none and
  switch by hand within the swap, step 7 switching both lines after the starting
  revision is read (MIGRATIONS). A copy of the pinned incoming `update.py`, run from
  outside the project with `--project`, is not authorized; whether to authorize it is
  an open decision for the maintainer. 3.19 and 3.20 installations run their older tool's rule. A generated
  project whose check command names its setup receipt gets the switch, but its plan
  needs judgment, since that receipt records no `starter_revision`.

**Added later on December 9 (the notes above stay as written):**

- **Published:** commit `835a200`, after two independent reviews, with the full suite
  at 391 tests passing.
- **Design choices accepted as published:** a switch-only plan can be clean; two lines
  of the same meaning still stop with `check-record`.
- **Known limit, decision closed:** the maintainer decided that an installation at
  3.17 or earlier may be updated by running an installed, reviewed copy of the pinned
  incoming revision's `update.py` from outside the project with `--project`: the
  installed `.director/update.py` of another installation already at that revision,
  its bytes checked against the pinned `pattern/starter/payload/update.py`. Fetched or
  staged code is never run this way, and moving local edits out stays each project's
  Director's judgment step. The rule is written into MIGRATIONS, "From 3.17 or
  earlier", as a later commit of 3.21 (no payload change, no revision bump); not yet
  committed when this note was written.
- **Runs so far** (where the notes above say no real installation has run 3.21): the
  maintainer's own installation was updated from 3.20 to 3.21 (a clean swap with no
  section change; the startup check reported `evidence_matched`). No installation has
  yet had its section switched by `apply` outside fixtures and scratch copies;
  read-only plans on several real 3.17 installations showed the switch, the 3.17
  entry's judgment and set-aside files, and no `check-record`.

## First-use binding and generated starting revision (starter 3.22) — December 9, 2026

These notes cover starter revision 3.22, drafted in the working tree on top of
published 3.21 and recorded under
[R16](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration)
(first use) and
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(starting revision), both December 9; the
[matrix](BEHAVIOR_PARITY.md#first-use-binding-and-generated-starting-revision--december-9-2026)
holds the dispositions. Changed in `pattern/starter/`: `payload/first_use.py`
(`hook_bindings` and `span_sha256`; `managed_blocks` checked before any write; the hook
file refused in `managed_files`), `payload/FIRST_USE.md` (the two maps, and that after
setup the section and the rest of the hook file are the project's),
`payload/update.py` (`record_revision`), `payload/update_check.py`
(`_extract_revision`), `payload/UPDATES.md` (swap step 1 and the update-check helper
paragraph), `manifest.json` (`3.22`), `README.md`, and regenerated `hashes.json`.

### Regression cases that led to it

- **First use.** Other tools write a template's AGENTS.md outside the Director block at
  each of their releases: one mirrors its own marked section in, and a publishing step
  writes project text. With AGENTS.md hashed whole in PROVENANCE, each write failed
  first use with "managed template drift" and blocked every new generated project for
  hours.
- **Starting revision.** Real generated setup receipts carry `source.starter_revision`
  and no top-level `starter_revision`. The tools read only the top level, so a
  generated project's first plan reported "unrecorded" and every migration entry as
  judgment.

### Checks and claim boundary

- **Status:** implemented in the working tree; not committed or published.
  Independently reviewed, fixes applied; re-review pending.
- **Fixes after independent review** (recorded under R16 and R11, December 9):
  `update.py` adds the reason `setup-receipt`, gated by `--allow-judgment` and not a
  review trigger, when the `Check command`'s switch moves away from a
  `generated-instance-technical-setup` record, so such a plan is never clean; when the
  hook file is not AGENTS.md, AGENTS.md stays bound whole in `managed_files`; the
  executing-helper check runs before the provenance shape checks; FIRST_USE states
  that a `director-starter`, `director-pattern` or (block route) `director-project`
  comment marker elsewhere in the hook file blocks first use. Tests by the test
  author: `test_switching_the_check_off_a_setup_receipt_is_judgment` and
  `test_switching_the_check_off_an_ordinary_old_receipt_is_not_setup_receipt`
  (`test_update_tool.py`; the first fails with the kind check disabled in a scratch
  copy), and `test_a_hook_file_other_than_agents_md_binds_agents_md_whole`,
  `test_a_replaced_helper_on_a_completed_project_is_named_before_any_shape_check`
  (including a project set up by the 3.21 helper with 3.21-shape provenance, then
  given the current helper) and
  `test_a_director_marker_outside_the_block_blocks_first_use_unless_in_a_code_block`
  (`test_first_use.py`).
- **Fixture tests, first use** (`development/tests/test_first_use.py`,
  `FirstUseTests`, six new): the block and section spans hash as FIRST_USE specifies,
  on both routes, and outside text changes neither; outside text in the template or
  added after generation does not block first use, and the check then passes; an edit
  inside the block, inside the section or to a bound `.director/` file refuses before
  any write; the old provenance shape (AGENTS.md hashed whole, with or without
  `managed_blocks`) and a missing or malformed `managed_blocks` (missing, not a map,
  another hook file, no section hash, an extra hash, not hex) are refused with the
  re-derive message; after setup, edits outside the block keep the check passing and a
  rerun of first use writes nothing, while an edit inside the block is still the
  check's gap. The existing route test now asserts that a block route with no section
  is refused for the missing section.
- **Fixture test, starting revision** (`development/tests/test_update_tool.py`):
  `test_a_generated_setup_receipt_gives_the_starting_revision_from_its_source` (the
  receipt's revision, and from 3.15 and 3.17, gives exactly the later migration
  entries; no revision anywhere stays "unrecorded"). The swap-page wording test pins
  step 1.
- **Against 3.21:** with the 3.21 `first_use.py` (commit `6c26c8a`) swapped into each
  temporary project, the six new first-use tests ran with 14 failures, subtests
  counted. The `hook_bindings` cross-check passes there only because it loads the
  payload module directly; 3.21 refuses a new-shape provenance with "selected
  helper/guard lacks reviewed transport baseline". In 3.21's own provenance shape, an
  untouched generated copy is `prepared`, and the same copy with only outside text
  added is blocked with "managed template drift; reviewed integration required".
  `test_a_generated_setup_receipt_gives_the_starting_revision_from_its_source` fails
  on the 3.21 `update.py`, which reports "unrecorded" instead of 3.21.
- **Full suite:** 404 tests OK on the working tree after the review fixes, run by the
  test author; `starter_hashes.py --check` exited 0.
- **Rationale author's run:** after the documentation edits, `test_behavior_parity.py`
  ran 18 tests OK and `test_package.py` 24 tests OK; neither exercises these changes.
  The full suite was not run by the rationale author.
- **Fixture test, daily check** (`development/tests/test_update_check.py`,
  `DailyCheckTests`): `test_a_generated_setup_receipt_gives_its_revision_from_source`
  (a setup-receipt-shaped record with only `source.starter_revision` gives that
  revision; the top level wins when both exist; neither, or a source that is not a
  map, gives none; `installed_revision` and `check` through the setup receipt with no
  install.json give it too). It fails on the 3.21 `update_check.py` (none where 3.12
  is expected).
- **Not run:** re-deriving a real template to `managed_blocks`; a real generated
  project's first use or first update plan on 3.22; fresh host trials.
- **Two revision validators, older than this change and left as is:** `update.py`'s
  `is_revision` accepts digits and dots with no stripping, and `update_check.py`'s
  `REVISION` accepts `[0-9A-Za-z._-]{1,32}` after stripping. Since 3.22 the validator
  also decides whether the top-level value or the `source` value is used, so for an
  unusual value (for example `3.22-rc` or one with spaces) the two tools can take
  different fields.
- **Known gap, not fixed:** `update_check.py`'s `installed_source` still requires
  `source.published` true, so a generated project whose setup receipt records an
  unpublished source still fails daily discovery on that point.

## Conversation title markers (starter 3.23) — December 14, 2026

These notes cover starter revision 3.23, drafted in the working tree on top of
published 3.22 and recorded under
[R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
(December 14). Added in `pattern/starter/`: `payload/cards/session-title.md`,
`payload/session_title.py`, `payload/session_title_hosts.py` and four
`payload/session_title_host_*.py` adapters. Changed: `agents/block.md` (one table
row), `manifest.json` (`3.23`, the new payload names and a mechanical migration
entry), `MIGRATIONS.md` ("From before 3.23"), `payload/startup_check.py` (the card
list), `payload/OPERATIONS.md` (the managed-card list), `README.md`, the pattern
README and regenerated `hashes.json`.

### Regression cases it must keep

- The user renames a conversation mid-way: at the next state change the title keeps
  their exact words, markers to the left, nothing recased.
- The host refuses the tool call: the title is left alone.
- An unknown harness: `set` exits 0 with `unsupported` and writes nothing.
- The off switch is set: `set` answers `off` and writes nothing.
- No route pins, stars or moves a conversation.

### Checks and claim boundary

- **Status:** decided; implemented in the working tree for the commit that carries
  the R9 entry; independently reviewed before commit (approve with fixes; fixes
  applied); fresh host trials pending, none run.
- **Changes after the independent review:** output is written as UTF-8 bytes, so it
  stays one JSON object on a console that is not UTF-8; on a host that records no
  author, a ledger that cannot be saved means nothing is written and the result is
  `skipped`; the ledger lock waits about two seconds and a timeout counts as unsaved;
  the ledger holds exactly two titles per conversation (the one last written or asked
  for, and the one seen just before); a mixed-case word such as iOS keeps its case in
  the done form; a leading animal followed by a joiner or variation selector is the
  user's; a missing or broken adapter module gives `unsupported` with exit 0; the
  app-server route also leaves automation, subagent and non-interactive threads alone;
  the card says a missing tool is skipped and that after a host refusal the Director
  does not ask again unless the user asks.
- **Fixture and static checks, by an independent test author:**
  `development/tests/test_session_title.py`, 69 tests (full suite: 473 tests OK with
  `python3 -B -m unittest discover -s development/tests`, run by the Director after all
  fixes; `starter_hashes.py --check` passes): the formats, matched against
  the card's table; the ownership rule and the ledger; the animal; idempotence; the off
  switch; exit 0 with `unsupported` for an unknown host; redaction in `probe`; faked
  routes for every adapter; local-only HTTP; and static checks that the card and block
  hold no pinning, that the card fits its budget and ends with its END line, that they
  name no host, and that nothing calls the feature a badge. The existing tests were
  updated for eight cards, 3.23 and the new migration entry. The test author also
  mutated the helper 19 ways; a test caught each. The rationale author reran
  `test_session_title.py` before the review fixes: 52 tests OK.
- **One host's CLI route (the app-server route):** kept. The helper starts that
  host's own local app server as a child process, with plugins turned off for that one
  process through the host's documented per-launch feature switch. The host has no
  general per-launch override for its tool (MCP) servers, so none is used; in one
  scratch test with a canary tool server configured, the read and rename calls never
  started it. That is one scratch observation, not a guarantee. The child has a
  10-second total lifetime and 5 seconds per request and is killed as a process group
  on every exit path; a hang test against a never-answering fake server left no
  process behind. If a later host version drops the plugin switch, the route reports
  `unsupported` instead of hanging. The helper's own traffic stays on this machine and
  no model call is made; whether the host refreshes its model list over the network at
  startup in a real home folder is unverified. The maintainer's live tests cover this
  route before it is claimed to work.
- **Errors:** only an argument error exits non-zero; the helper turns any other
  unexpected error into one JSON result with exit 0.
- **One live helper run:** in one desktop session of one host, the helper's `probe`
  and `set` ran and `set` returned a host-tool instruction. That instruction was not
  executed, so no title changed.
- **Rationale author's run, after the documentation edits:**
  `starter_hashes.py --check` exited 0; `test_authoring_budgets.py` ran 5 tests OK;
  `test_behavior_parity.py` with `test_package.py` ran 42 tests with one failure,
  `test_starter_manifest_records_revision_and_format_number`, which then still
  expected `3.22`; after the test author updated the existing tests, a rerun of
  `test_package.py` passed. None of these
  exercises the helper. The full suite was not run by the rationale author.
- **Not verified:** a rename actually appearing on any host; the list of
  conversations refreshing after a write (one desktop host's local-service route and
  another host's app-server route); the CLI variants; the host tool names the adapters
  mark `verified: false`, which come from reading source only; whether one host's app
  server refreshes its model list over the network at startup in a real home folder;
  and a fresh-session Director
  following the new card.
- **Known risks, not fixed:** on a host that records no title author, an automatic
  title from before first use counts as the user's (markers, no recasing); an
  agent-set title with a lost ledger counts as ours where the host records agent
  authorship, and may be recased; where a subagent shares its parent's session
  environment, only the card keeps workers from retitling; on one host's CLI a thread's
  name is also what the user types to resume it, so a changing title changes that
  lookup name.

## Host choice by process ancestry (starter 3.24) — December 14, 2026

These notes cover starter revision 3.24, drafted in the working tree on top of
published 3.23 and recorded under
[R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
(December 14, "a host counts only if it runs this process"). Added in
`pattern/starter/`: `payload/session_title_ancestry.py`. Changed:
`payload/session_title.py` (`choose`, `passed_over`, the `probe` fields `ancestry`,
`detected` and `passed_over`), `payload/session_title_hosts.py` (docstring), the four
`payload/session_title_host_*.py` adapters (`runs`, `embeds`, the Antigravity and
Claude Desktop read guards), `payload/cards/session-title.md` (the `skipped` line and
its closing sentence), `manifest.json` (`3.24`, the new payload name and a mechanical
migration entry), `MIGRATIONS.md` ("From before 3.24"), `README.md` (the revision
number) and regenerated `hashes.json`. The block is unchanged.

### Regression cases it must keep

- An Antigravity Desktop shell carrying an old Codex subagent's markers: host
  `antigravity`, Codex never consulted, `passed_over` `codex`, the title written
  through Antigravity's own service.
- A Claude CLI background session carrying a top-level Codex thread id: host
  `claude-cli`; no Codex thread is renamed.
- Real child runs: an Antigravity Director's `codex exec`, a Codex Director's
  `claude -p`, a Claude Desktop Director's `claude -p` and a T3 Director's
  `codex exec` each belong to the child's host, and the Director's title is untouched.
- Markers with no host in a whole chain: `unsupported`, nothing written.
- Chain unreadable: T3 with Codex markers is T3; Claude Desktop with CLI markers is
  Desktop; Antigravity with Codex markers is `unsupported`, nothing written; a single
  host is that host.
- The 3.23 cases above still hold.

### Checks and claim boundary

- **Status:** decided; implemented in the working tree for the commit that carries
  the R9 entry; independently reviewed before commit (approve with fixes; fixes
  applied and re-checked by the reviewer); fresh host trials pending, none run.
- **Fixture and static checks, by an independent test author:**
  `development/tests/test_session_title.py`, 122 tests (69 at 3.23). The full suite
  ran 526 tests OK (473 at 3.23) with `python3 -B -m unittest discover -s development/tests`, and
  `starter_hashes.py --check` passed, both run by the child Director. The new tests
  use fake process chains, environments and host routes for the fifteen cases in the
  change's specification: the inherited-marker cases, real child runs in each
  direction, T3 over Codex and over Claude, markers with no host ancestor, the
  unreadable and partial-chain fallback, the Antigravity metadata guard, the Claude
  Desktop session-id guard, process tests that must not match (a language server
  without `antigravity`, a `Claude.app` ancestor with no engine, a `disclaimer`
  outside `Claude.app`), the `/proc` reader (a process name holding spaces and
  parentheses, a loop, the 64-process cap), a smoke check that the real reader on the
  test machine returns a chain or `(None, False)` without raising, the new output
  fields, and the card's new line, budget, end line and lack of host names. The
  existing package and update-tool tests were updated for 3.24 and its migration
  entry.
- **Mutations:** the test author changed a scratch copy of the code 28 ways and ran
  `test_session_title.py` against each; a test caught every one, among them
  nearest-wins reversed, the `embeds` fallback dropped, a language server accepted
  without `antigravity`, Desktop counted without its launcher, the
  `parentConversationId` guard removed, and the reviewer's two that an earlier version
  of the tests missed (environment strings kept in the argument list; the layout
  self-check removed).
- **Reader checks, by the reviewer:** the macOS process-record layout the reader
  assumes (648 bytes, name at byte 243, parent id at byte 560) matches the system
  headers for arm64 and x86_64; over 1,470 live processes, the parent id the reader
  gave matched `ps` for every process it could read, and no argument list held an
  environment string. The parser keeps only as many strings as the argument count;
  a process that rewrote its argument area (Node does when its title is set longer
  than its arguments) or whose first argument is empty can still show environment
  strings there, as `ps` does. The lists are used only for matching and never
  printed.
- **Live, read-only:** the helper's `probe` ran in Claude Desktop subagent shells
  (once by the rationale author): `ancestry` `read`, host `claude-desktop`,
  `detected` both Claude adapters, `passed_over` `claude-cli`. No `set` ran and no
  title changed. Under Codex's sandbox, where `/bin/ps` cannot run, the reader read
  the whole chain, 7 processes. Before the build, a prototype of the same sysctl and
  libproc walk worked under three restrictive macOS sandbox profiles and failed
  cleanly under a fourth that denies process information.
- **Scratch update, by the reviewer:** published 3.23 installed in a scratch project
  (startup check `evidence_matched`), then updated to a scratch commit of 3.24 with
  the installed update tool. The plan replaced 7 files, added 1, left the block
  unchanged and listed one mechanical migration; apply exited 0; the installed
  startup check exited 0 with `evidence_matched`; the install record reads 3.24,
  previous 3.23. The reviewer reran it on the final tree with the same result
  (plan clean, apply exit 0, installed check `evidence_matched`).
- **Not verified:** a rename on any host with this revision; a fresh Antigravity
  session with the fix; Codex desktop's agent-shell parent process (assumed to be a
  `codex` process; if not, a Codex desktop Director gets a false "inherited"
  `unsupported`: the helper writes nothing and the Director renames by hand where its
  harness allows); T3 (its process layout is from its public source only); the `agy`
  chain (from its binary only); Windows (always unreadable, so the fallback); Linux
  outside fixtures; the reader under Antigravity's terminal sandbox when it is on
  (read from binary strings only); whether a top-level Antigravity conversation's
  `rootConversationId` is empty or its own id (both proceed).
- **Known risks, not fixed:** a Director that starts a child agent in a harness with
  no adapter, where the child acts as a Director, leaves the parent's host as the
  nearest known one, so on Antigravity's local service and the Codex CLI's app server
  the child's `set` would rename the parent's conversation (3.23 had the same gap;
  host-tool routes are safe because the child lacks the tool; counting a host only
  across shells and known wrappers needs the chains not yet observed, for Codex
  desktop's agent shells, the `agy` CLI, Antigravity's sandboxed terminals and T3,
  and is not built); Claude Code subagents share their Director's engine process and session id,
  so only the card keeps them from retitling; a Linux sandbox with its own PID
  namespace shows a chain that ends at the sandbox's first process, so the helper
  answers `unsupported` (reasoned from the code, not observed); a command under
  `codex sandbox` has `codex` as its parent, so Codex counts as running it where
  Codex markers are present; if Claude Desktop's session record lags behind a new
  session id after a clear, the Desktop guard skips that conversation's own Director
  (unverified).

## Update checks at session events, no 24-hour throttle (starter 3.25) — December 17, 2026

These notes cover starter revision 3.25, drafted in the working tree on top of
published 3.24 and recorded under
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 17), with cross-references in R10 and R18. The
[matrix](BEHAVIOR_PARITY.md#update-check-on-session-events-no-24-hour-throttle--december-17-2026)
holds the disposition of each purpose the throttle served. Changed in
`pattern/starter/`: `payload/update_check.py` (`check` reads the metadata on every
call; the cache becomes a record that gates nothing), `payload/startup_check.py`
(`update_discovery` reads the update policy only), `agents/block.md` (the check
paragraph and the update-check row), `payload/cards/update-check.md`,
`payload/UPDATES.md` (the section is now
[Update discovery and project preference](../pattern/starter/payload/UPDATES.md#update-discovery-and-project-preference)),
wording in `payload/API.md`, `payload/OPERATIONS.md` and `payload/TOOLING.md`,
`manifest.json` (`3.25` and one mechanical migration entry), `MIGRATIONS.md` ("From
before 3.25"), `README.md` and regenerated `hashes.json`. The site's source copy
(`site/public/index.html`, `site/public/install.md`, `site/README.md`) changed with
it; its deployment keeps its own authorization and is not claimed here.

### Regression cases it must keep

- Two checks seconds apart both read the metadata; neither returns `throttled` or a
  next-check time.
- A cache left by the 3.24 helper (with `last_attempt`, a baseline and stale fields
  such as `next_check_at`) does not stop the check; the stale fields are kept as
  unknown fields and gate nothing, and the record is then updated.
- A cache the helper cannot read or does not understand does not stop the check and
  keeps its bytes; the result reports it as `cache_error`. A failed cache write is
  reported the same way and is not fatal.
- `off` reads nothing and writes nothing; a held lock gives `busy`; saving a
  preference reads nothing.
- Offline twice in a row: two `error` results, each after its reads; neither
  suppresses the next.
- The startup check reports `update_check` from the policy alone: `due`, `off`, or
  `unknown` when the policy cannot be read (a symlinked policy is not followed); no
  mode is guessed and `not_due` never appears. A policy with a valid mode but an
  unsupported schema, or `automatic` without an authorization, gives `due` at
  startup and `error` from the check: the check fails quietly once and says why.
  This is the change's own design choice, kept for simplicity and open to the
  maintainer's review.
- Shipped text names the session events (first reply of a session, after a break,
  on request) and one notice per conversation, and carries no 24-hour, daily,
  throttle, `next_check_at` or `not_due` wording.

### Checks and claim boundary

- **Status:** decided; implemented in the working tree, tested by fixtures,
  independently reviewed and approved (first verdict "approve with minor fixes";
  after the fixes, "approve"); not committed when this was written; not published;
  fresh host trials pending, none run; the live GitHub fallback not run.
- **Fixes applied after independent review.** An automatic update that stopped for
  the owner's decision is not attempted again for that revision until the owner
  decides (its open request or recorded gap holds it; a newer revision is a new
  attempt), which keeps the retry cap the window used to give; the card and UPDATES
  say so. UPDATES states the way out for a persistent `cache_error`: after review the
  owner may move the cache aside. `read_json` and `_fetch_json` in `update_check.py`
  turn a `RecursionError` from a deeply nested file into an ordinary failure, so a
  nested cache gives `cache_error`, a nested policy an `error` result and a nested
  primary response falls back; `startup_check.py`'s `update_discovery` returns
  `unknown` for a nested policy. The test that no time gate remains in the helper,
  and `test_block_route.py`'s retired-gate pattern, are now exact regular
  expressions. The review also corrected two claims in the rationale: the 4-second
  timeout bounds each socket operation, not a whole read, and does not bound name
  resolution; and a notice may repeat after a compaction, which is accepted for
  simplicity.
- **Tests for the fixes, by the test author.** In `UpdateCheckTests`:
  `test_a_deeply_nested_cache_does_not_stop_the_check_and_keeps_its_bytes`,
  `test_a_deeply_nested_policy_gives_an_error_result_without_network` and
  `test_a_deeply_nested_primary_response_falls_back`. In `test_startup_check.py`:
  `test_update_discovery_returns_unknown_for_a_deeply_nested_policy_without_raising`,
  and a deeply nested case added to
  `test_unreadable_policy_is_unknown_and_no_mode_is_guessed`. In
  `UpdateDiscoverySessionEventsRevision325Tests`:
  `test_an_automatic_update_held_for_the_owner_is_not_retried_for_that_revision`,
  which pins the retry rule in the card and UPDATES. Known-bad: with the
  `RecursionError` handling removed, all four nested-file tests error. The test
  author's run after the fixes: the development suite ran 543 tests OK and `site/`
  passed 18 of 18. The two 538-test runs below predate the fixes.
- **Independent re-review of the fixes:** verdict "approve". The reviewer confirmed
  each fix correct and complete and that the review's earlier confirmations still
  hold, and ran the development suite (543 tests OK), `site/` (18 of 18), the hash
  check (exit 0) and the nested-file cases at a depth of 100,000.
- **Final rerun by the Project Director** after the last code and test edit,
  December 17: the development suite ran 543 tests OK, `site/` ran 18 tests with 18
  passing and 0 failing, and `python3 development/starter_hashes.py --check` exited
  0.
- **Open follow-up, not fixed in 3.25:** the reviewer's optional note that a cache moved aside but left inside `.director/` is not ignored by `.gitignore`.
- **Fixture and static checks, by an independent test author.** The full suite ran
  538 tests OK with
  `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s development/tests`
  (after the pattern change and before the test updates it gave 45 failures and 10
  errors). `site/` passed 18 of 18 under `npm test`, and
  `python3 development/starter_hashes.py --check` exited 0.
- **First rerun by the Project Director**, December 17, before the review fixes:
  the development suite ran 538 tests OK, `site/` ran 18 tests with 18 passing and 0
  failing, and `python3 development/starter_hashes.py --check` exited 0.
- **Renamed tests.** `DailyCheckTests` is now `UpdateCheckTests`
  (`test_update_check.py`);
  `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off` is now
  `test_update_discovery_prompt_in_next_matches_due_unknown_and_off` and
  `test_update_discovery_hint_reads_only_the_local_cache` is now
  `test_update_discovery_hint_reads_only_the_policy_and_ignores_the_cache`
  (`test_startup_check.py`);
  `test_installed_updater_failure_window_preferences_and_manifest_receipt` is now
  `test_installed_updater_failures_preferences_and_manifest_receipt`
  (`test_behavior_parity.py`).
- **New tests.** In `UpdateCheckTests`:
  `test_back_to_back_checks_each_read_the_metadata_and_none_is_throttled`,
  `test_a_cache_left_by_the_3_24_helper_still_lets_the_check_read_and_is_then_updated`,
  `test_unreadable_or_unknown_cache_never_blocks_the_check_and_keeps_its_bytes`,
  `test_off_reads_nothing_and_writes_nothing`,
  `test_offline_twice_in_a_row_both_read_and_neither_suppresses_the_next`,
  `test_a_failed_cache_write_is_reported_and_not_fatal` and
  `test_helper_source_has_no_time_gate`. In `test_startup_check.py`:
  `test_unreadable_policy_is_unknown_and_no_mode_is_guessed`, beside the renamed hint
  test. In `test_block_route.py`, `UpdateDiscoverySessionEventsRevision325Tests`
  (five tests): no shipped 24-hour, daily, throttle, `next_check_at` or `not_due`
  wording, with a known-bad read of the 3.24 files at `71f0e74`; the check runs at
  each session start and break and on request; the startup check reports `due`,
  `off` or `unknown` from the policy alone; helper results and the cache record gate
  nothing; the move from 3.24 is one mechanical migration entry. In `site/`, the
  existing test of the human page and agent guide now checks that the page, UPDATES,
  the card and `install.md` agree on the first reply, after a break, on request and
  once per conversation, and that none states a once-a-day, 24-hour, daily, rolling
  or throttle limit.
- **Known-bad comparisons, by the test author.** With the 3.24 helpers swapped into
  a scratch clone, the update-check, startup-check and parity tests gave 61 failures
  and 1 error. Eight deliberate breaks of the new helpers each failed at least one
  test: `off` drops `cache_error`; an unreadable cache is reset; an unknown policy
  mode reports `due`; an error result is not recorded; a failed cache write is fatal;
  `off` writes the cache; a symlinked policy is followed; an unreadable cache blocks
  the check.
- **Live metadata, two calls against the site, by the Project Director:** the 3.25
  `update_check.py` was copied into a scratch project with a published 3.24 install
  record. Two back-to-back `check()` calls, with a counting wrapper around the real
  fetcher, each fetched `https://director.metal-sole.com/version.json` (2 fetches in
  all); both returned `status: current`, `metadata_source: cloudflare` and upstream
  3.24, and neither was `throttled`. Two more back-to-back runs of the `check`
  command also returned network results. The cache was written as a diagnostic record
  (`last_attempt`, `last_success`, `result`, `baseline`). This shows the live primary
  route without a throttle; it does not exercise the fallback or any host.
- **Second live check, with the final helper, by the Project Director:** the scratch
  project held a cache in the 3.24 shape whose `last_attempt` was 5 seconds old, with
  `next_check_at` 24 hours ahead and `result: "checking"`, which the 3.24 helper
  would have throttled. Two back-to-back `check()` calls each fetched
  `https://director.metal-sole.com/version.json` (2 fetches in all), and both
  returned `current` from `cloudflare`. Same limit: the fallback and host behavior
  are not exercised.
- **Not verified:** any live host behavior. One notice per conversation, the check
  after a compaction, how long an offline first reply waits, and fallback load
  during a site outage are all unobserved, and the live GitHub fallback has not run.
  No installed project has updated to 3.25.

## Standing explicit request and combined-control inheritance (starter 3.26) — December 19, 2026

These notes cover starter revision 3.26, built on top of published 3.25 (`7751846`)
and recorded under
[R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
(December 19). The
[matrix](BEHAVIOR_PARITY.md#standing-explicit-request-and-combined-control-inheritance--december-19-2026)
holds the design-intent disposition against 3.25's (`3.14`) wording. Changed in
`pattern/starter/`: `agents/block.md` (Duty 3), `payload/cards/staffing.md`
(`## Tier and effort` and minor phrasing tightening to stay within the card budget),
`manifest.json` (`starter_revision` `3.26`; no new migration entry), `README.md`
(`now 3.26`), and regenerated `hashes.json`.

### Regression cases it must keep

- **Standing explicit request on gated controls:** Where a host subagent tool gates
  combined or undescribed model-and-effort options on user request or explicit
  instructions, adopting the pattern supplies the user's standing explicit request to
  set tier and effort on every dispatch unless the user says otherwise or the host
  forbids it.
- **No top-effort leakage on combined-control hosts:** A Director started at top or
  extra-high effort on a host exposing combined model-and-effort options (with no
  separate effort control) selects a matching strong-high option for routine
  strong-tier work rather than inheriting parent top effort.
- **Role and project override precedence:** A role's suggested start, role file, or
  project override wins over the strong-high default while still carrying the same
  standing explicit request.
- **Coarse-preset downgrade protection preserved (`3.14`):** On a host where only weaker
  named presets exist and the parent is not lighter, strong-tier work still
  intentionally inherits the parent rather than downgrading; noticeably weaker-model
  execution mismatches are still surfaced plainly to the user and subsequent
  strong-tier dispatches adjusted.
- **User opt-out, host constraint, and honest records:** Explicit user overrides and
  genuine host prohibitions still win; leaving a control unset requires a host
  constraint; requested, selected, and effective (or `unknown`) settings are recorded
  with a one-line reason, host, and time.
- **Portability and authoring budgets:** Shipped text names no concrete model, vendor,
  or host, and stays within authoring budgets (`agents/block.md` under the 10,000-byte
  alarm; `cards/staffing.md` under 6,500 bytes).

### Live trial required (not yet run)

- **Fresh post-install session at top/extra-high effort on a combined-control host:**
  After `3.26` is published and installed in the maintainer workspace, start a fresh
  Project Director session at top/extra-high effort on a host whose subagent tool
  exposes combined model-and-effort options (including options gated on user request),
  and dispatch routine strong-tier work plus a role-overridden (or lighter-tier) task.
  Verify from actual tool-call arguments and recorded settings that the Director sets
  the matching strong-high or role-specified control instead of inheriting parent top
  effort, records requested/selected/effective (or `unknown`) settings with a one-line
  reason, and does not override an explicit user opt-out or host constraint.

### Checks and claim boundary

- **Status:** Decided by the maintainer (December 19, 2026); implemented in
  `pattern/starter/` and covered by static tests written by a separate test author
  (`547` `development/tests`, `18` `site/tests`, `starter_hashes.py --check`, and
  `test_authoring_budgets.py`); rationale, parity matrix, and design notes updated.
  Not committed when this was written; independent re-review and publication are
  pending; fresh host trials have not run.
- **Measured authoring budgets (December 19):**
  `pattern/starter/agents/block.md` is 9,057 bytes (8,848 at 3.25; +209 bytes, under
  the 10,000-byte alarm); `pattern/starter/payload/cards/staffing.md` is 6,485 bytes
  (6,436 at 3.25; +49 bytes, within the 6,500-byte card budget), verified by
  `development/tests/test_authoring_budgets.py`.
- **Static and fixture checks (by an independent test author):**
  - New test class `StaffingExplicitRequestAndInheritanceGuardRevision326Tests` (4
    tests, with known-bad comparisons against published `3.25` `7751846`) in
    `development/tests/test_block_route.py`:
    `test_adopting_pattern_is_standing_explicit_request_for_gated_options`,
    `test_role_and_project_overrides_win_over_strong_high_default`,
    `test_three_way_inheritance_guard_and_rejection_of_314_loophole`, and
    `test_no_concrete_model_vendor_host_aliases_or_private_ids_in_starter_text`.
  - Updated `3.26` wording and revision pins in `development/tests/test_block_route.py`,
    `development/tests/test_package.py`, `development/tests/test_flat_starter.py`, and
    `development/tests/test_update_tool.py`.
  - Full suite coverage: `547` tests in `development/tests` (including
    `test_authoring_budgets.py`), `18` tests in `site/` (`npm test`), and
    `python3 development/starter_hashes.py --check`.
- **Not verified:** All live host behavior—including fresh post-install uptake at
  top/extra-high effort on a combined-control host, coarse-preset non-downgrade
  behavior, and role/project override selection. No installed project has updated to
  3.26.

## Tier and effort placed on the map (starter 3.27) — December 21, 2026

These notes cover starter revision 3.27, built on published 3.26 (`9f21636`) and
recorded under
[R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
(December 21). The
[matrix](BEHAVIOR_PARITY.md#tier-and-effort-placed-on-the-map--december-21-2026)
holds the design-intent disposition against 3.26. Changed in `pattern/starter/`: new
`payload/cards/tiers.md`; `payload/cards/staffing.md` (`## Tier and effort` reduced to
a pointer and the parallel-dispatch line; the brief's tier field); `agents/block.md`
(Duty 3, Duty 5 and the read table); `agents/project-section.md` (a `Tier map` line;
roster suggested starts "by `.director/cards/tiers.md`"); `payload/UPDATES.md` (a clean
swap and the required review placed on the map); `MIGRATIONS.md` (the move from
before 3.3 placed at typical, careful or above, not moderate); `payload/TOOLING.md`
(the example dispatch receipt requests "typical, careful: <host option>");
`payload/OPERATIONS.md`,
`payload/API.md`, `payload/startup_check.py` and both READMEs (nine cards);
`manifest.json` (`starter_revision` `3.27`, the new card in the payload); regenerated
`hashes.json`. `pattern/README.md` says nine cards. By decision, 3.27 has no migration
entry of its own (the only `MIGRATIONS.md` change is the before-3.3 sentence above):
an installed section's older roster starts work unedited under the card's
suggested-start rule.

Changes after the independent review (pass with fixes), now in the text: the typical
line reads "Ambiguous, consequential or hard-to-check work gets at least this", and
moderate's read-and-report case is limited to findings that are easy to check, which
restores 3.26's hard-to-check guard; exhaustive thinking again lists independent review
of consequential work; block Duty 3 ends "(a level a role file or project override
fixes wins)"; a suggested start is where placement begins, its effort word is chosen
again on the thinking axis, and it is moved when the work needs it with the reason
said; when levels share a model the cell's thinking stays and only the host's effort
setting rises; a protected option is used only for a cell that needs it; the one-line
reason says what placed the work; and the MIGRATIONS and TOOLING sentences above use
the card's words.

### Regression cases it must keep

- **No default at the Director's level:** a Director running above the everyday level
  sends read-and-report surveys whose findings are easy to check, checklist cleanups
  and ordinary scripting to moderate (typical or above where judgment is needed or the
  findings are hard to check), and each brief shows cell, host option and a reason
  saying what placed the work.
- **Inheritance only as the cell's option:** a dispatch inherits only when the
  Director's own setting is the cell's option, or its model is and a separate control
  sets effort; an unset control without a host constraint fails review.
- **Merged levels:** on a host with two models, neighbouring levels share a model; the
  cell's thinking stays as chosen and only the host's effort setting rises; with nothing above the everyday model, powerful work
  runs on it at its highest effort and the record says the host reaches no further.
- **Protected options:** an option the tier map protects is used only for a cell that
  needs it, with the reason said.
- **Consequential review stays exhaustive:** independent review of consequential work
  is placed at exhaustive thinking.
- **User rulings:** after the user says to keep off an option, or which to use for a
  level, later dispatches apply it and it is recorded or proposed for the tier map.
- **Judgment-heavy seats:** a scoped child Director, or a role carrying many considered
  judgments, is placed by that judgment, possibly above its parent, and delegates its
  legwork lower.
- **Axes chosen separately:** a powerful cell with measured thinking is valid; thinking
  is not raised because intelligence was.
- **Mismatches both ways:** a run shown at a different tier or effort than requested,
  higher or lower, is reported; unseen settings are called unverified.
- **Installed section with the shipped starts:** a section still giving
  `general-worker` and `sub-director` "strong, high" works unedited; a judgment-heavy
  seat is still placed by the judgment it carries, a suggested start is moved with a
  stated reason and its effort word is chosen again on the thinking axis, a fixed level in a role file or project override wins
  outright, and an update from before 3.27 plans clean with no migration step.
- **3.14 downgrade guard:** where named options route below the cell and the parent's
  setting is the cell's option, the dispatch inherits.
- **Portability and budgets:** shipped text names no concrete model, vendor or host;
  the block stays under its 10,000-byte alarm and each card under 6,500 bytes.

### Live trial required (not yet run)

After 3.27 is published and installed in the maintainer workspace, start a fresh
Project Director session on a level above the host's everyday model and give it work
that needs several dispatches: at least one read-and-report survey, one judgment-heavy
seat and one task a tier-map entry or a user ruling constrains. Check from the actual
tool-call arguments and the briefs that each dispatch names a cell, requests that
cell's option rather than inheriting, places the survey below the Director's level,
chooses thinking apart from intelligence, and calls settings it cannot see
unverified. Where the host shows effective settings, compare them with the requests.

### Checks and claim boundary

- **Decided (December 21, 2026):** the change itself by the maintainer; the ninth
  card, placing judgment-heavy seats inside the map, and no migration entry (with the
  suggested-start rule that replaces it) by the Project Director under the
  maintainer's delegation. **Implemented:** in `pattern/starter/`, with the review fixes; rationale,
  matrix and these notes updated. Not committed when this was written.
- **Statically verified (December 21, working tree before commit):** `development/tests`
  572 tests pass (with the separate test author's updated pins, including
  `test_authoring_budgets.py`); `python3 development/starter_hashes.py --check` passes;
  site tests 18 of 18 pass.
- **Update path, one scratch run:** in the independent reviewer's scratch run, an
  update from an installed 3.26 fixture to this tree planned clean and the startup
  check matched afterwards. This is a fixture run, not an installed project's update.
- **Independent review:** pass with fixes; the fixes are applied; confirmation of the
  fixes is pending. **Publication:** pending.
- **Measured authoring budgets (December 21, working tree, `wc -c`):**
  `agents/block.md` 9,046 bytes (9,057 at 3.26); `payload/cards/staffing.md` 4,586
  (6,485 at 3.26); `payload/cards/tiers.md` 5,706; `agents/project-section.md` 1,669.
- **Accepted tension:** the card's exhaustive level names independent review of
  consequential work, while UPDATES keeps "typical, careful" as the default for the
  required update review. The guide's specific default stands; this is known and
  accepted, not a pending change.
- **Not verified:** all live host behaviour, until a fresh post-install session trial:
  whether a Director above the everyday level places surveys lower, whether hosts
  expose effective settings to check, and whether a Director treats an installed
  section's older roster rows as starting points. No installed project has updated to
  3.27.

## Conversation title action state, first-contact ownership and worktree ledger (starter 3.28) — December 21, 2026

These notes cover starter revision 3.28, drafted in the working tree on top of
published 3.27 (`dc2ab58`) and recorded under
[R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
(December 21). The
[matrix](BEHAVIOR_PARITY.md#conversation-title-action-state-first-contact-ownership-and-worktree-ledger--december-21-2026)
holds the design-intent disposition against 3.23/3.24. Changed in `pattern/starter/`:
`payload/session_title.py` (`STATES`, `ACTION`, `STATE_MARKERS`, `split_markers`,
`format_title`, `ledger_dir_for`, `Ledger.corrupt` and symlink check, `decide`,
`run_set`, `run_probe`); `payload/cards/session-title.md` (four states, `done`
hold-clearing guidance, updated format table, first-contact ownership rule, worktree
ledger note); `agents/block.md` (session-title read-table row); `manifest.json`
(`starter_revision` `3.28` and mechanical migration entry); `MIGRATIONS.md` ("From
before 3.28: action state, first-contact ownership and worktree ledger"); `README.md`
(revision `3.28`, four states); and regenerated `hashes.json`.

### Regression cases it must keep

- **First-contact ownership on authorless hosts:** on a host that records no title
  author (`records_author = False`, `set_by = "unknown"`), an unmarked title
  (`animal is None`) seen on first contact (`entry is None`) with a healthy ledger
  counts as `ours`, takes `--title` and recases across `active`, `waiting`, `action`
  and `done`.
- **Post-first-contact manual rename:** once a conversation is in the ledger, any
  title change outside the ledger (`current not in entry["known"]`) locks permanently
  as `user`, keeping exact words with markers to the left and no recasing.
- **Lost, deleted or corrupt ledger protection:** an already-marked title (`🐺 ...`)
  with no ledger entry, or any title when the ledger is corrupt, unreadable,
  oversized or symlinked (`ledger_corrupt = True`), counts as `user` and is never
  recased or overwritten.
- **Author-recording hosts and explicit user titles:** on a host with
  `records_author = True`, missing provenance (`set_by = "unknown"`) still counts as
  `user`; explicit `set_by = "user"` always counts as `user`.
- **Action state and hold clearing:** `action` formats `🐺🖐️ RECENT VIDEO` (ours) and
  `🐺🖐️ recent video` (user); `split_markers` strips `🖐️` (with or without `\ufe0f`)
  cleanly across transitions; `done` clears a stale `❓` or `🖐️` when answering a
  follow-up with nothing left waiting or handing off an offline or separate-session
  step.
- **Linked Git worktree ledger and fallbacks:** `ledger_dir_for(root)` resolves a
  linked worktree's `.git` file and `commondir` to the main checkout's
  `.director/.session-title/` when present; normal repositories, non-Git folders,
  submodules, symlinks, missing main `.director/` directories and malformed files
  fall back cleanly to local `.director/.session-title/`.
- **3.23 and 3.24 guarantees preserved:** no pinning, starring or moving; no timers or
  model calls; off switch honored; worker/subagent prohibition intact; 3.24
  process-ancestry host selection and read guards intact; authoring budgets met.

### Live trial required (not yet run)

After 3.28 is published and installed in the maintainer workspace:

1. Start a fresh Project Director session on an authorless host that writes an
   automatic opening title; confirm first contact adopts `--title` as `ours`,
   transitions cleanly through `active` (`🐺 ...`) -> `action` (`🐺🖐️ ...`) or
   `waiting` (`🐺❓ ...`) -> `done` (`🐺 ...` title-cased, clearing the hold), and
   that a subsequent manual rename locks permanently as user-owned without recasing.
2. Confirm a follow-up turn with nothing left waiting (or a separate-session handoff)
   runs `--state done` and clears any stale `❓` or `🖐️`.
3. Run a Director in a linked Git worktree and confirm `probe` and `set` share the
   main checkout's `.director/.session-title/ledger.json`.

### Checks and claim boundary

- **Status:** Decided; implemented in `pattern/starter/` in the working tree;
  independently reviewed (approve with fixes; both fixes applied and `hashes.json`
  regenerated; queued for reviewer confirmation before commit); rationale, parity
  matrix and these notes updated. Not committed when this was written; publication
  and fresh host trials pending.
- **Independent review fixes applied before commit:**
  - `Ledger.open()` now marks a partially invalid ledger `corrupt = True` while
    preserving valid sibling entries, so a dropped/malformed entry cannot fall back to
    first-contact `ours` ownership on an authorless host.
  - `ledger_dir_for()` now requires `common.is_dir()` and `common.name == ".git"`
    (with symlink-check ordering) before deriving `main_root`, preventing bare-repo or
    nonexistent `commondir` values from leaking into an unrelated parent `.director/`.
- **Measured authoring budgets (December 21, post-fix working tree, `wc -c`):**
  `pattern/starter/agents/block.md` 9,048 bytes (9,046 at 3.27; +2 bytes, under the
  10,000-byte alarm); `pattern/starter/payload/cards/session-title.md` 3,632 bytes
  (under the 6,500-byte card budget); `pattern/starter/payload/session_title.py`
  28,963 bytes.
- **Static and fixture checks (post-fix working tree, by an independent test
  author):**
  - `development/tests/test_session_title.py`: 135 tests OK.
  - Full `development/tests`: 586 tests OK (0 failures, 0 errors).
  - `development/tests/test_authoring_budgets.py`: 5 tests OK.
  - `python3 development/starter_hashes.py --check`: exit 0.
  - `site/` (`npm test`: `site.test.mjs` + `version.test.mjs`): 18 of 18 tests OK.
- **Mutation checks (by the independent test author):** 19 of 19 scratch-copy
  mutations caught, 0 survived (including 3 mutations covering the two review fixes:
  partial-invalid ledger corruption flag and `common.is_dir()` /
  `common.name == ".git"`).
- **Update path (real scratch run vs simulated fixture):**
  - Real disposable scratch update from published 3.27 (`dc2ab58`) to working-tree
    3.28 (run by the independent reviewer before the two review fixes): `update.py
    plan` clean (block 9,046 -> 9,048 bytes, `upstream-replace` on `session_title.py`
    and `cards/session-title.md`, mechanical migration `From before 3.28`), `apply`
    clean (`review_required: False`), `startup_check.py` `evidence_matched`.
  - Automated fixture in `development/tests/test_update_tool.py`
    (`test_updating_from_327_to_328_plans_cleanly_with_the_mechanical_migration`):
    simulates 3.27 via `install.json` (distinct from the real 3.27-byte scratch
    update above) and passes as part of the 586-test suite.
- **Not verified:** all live host behaviour, until fresh post-install session trials
  run (first-contact authorless ownership, `active` -> `action` / `waiting` -> `done`
  transitions, post-first-contact manual rename lock, follow-up/handoff hold clearing,
  and linked-worktree shared ledger). No installed project has updated to 3.28.
- **Known risks and accepted tradeoffs:**
  - On an authorless host, a manual user rename made in the seconds before the
    conversation's very first `set` call is indistinguishable from an automatic host
    title and is replaced once; after first contact is recorded in the ledger, any
    manual rename locks permanently as the user's words.
  - Existing ledger entries keep their recorded owner across the 3.28 update; the new
    first-contact rule applies to conversations without a ledger entry.
  - In a linked Git worktree whose main checkout lacks a matching `.director/`
    directory, `ledger_dir_for` falls back to the worktree-local ledger.
  - Unchanged 3.23 and 3.24 risks remain as recorded in their sections above.

## Director's own setup and where checking happens (starter 3.29) — December 24, 2026

Wording only, in the Director block and four payload files; no new tests
and no migration entry. Compared on paper with the events in the R17 December 24 entry; not tried with a live
Director or worker. Checked on the working tree: `development/tests`
586 tests passed, the files run in parallel and `test_session_title.py` alone after
them (its timing test had errored once under parallel load).
`starter_hashes.py --check` and `git diff --check` clean. Site tests not run;
nothing under `site/` changed.
