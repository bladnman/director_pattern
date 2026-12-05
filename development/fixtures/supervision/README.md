# Supervision and recovery regression scenarios

October 27, 2026. These are bounded behavioral scenarios, not an automatic intent
or liveness classifier. The owning contracts are
[DIRECTION](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/DIRECTION.md#recover-and-supervise-held-work),
[STATE](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/STATE.md#parent-commitment-and-requirement-traceability),
and [ASSIGNMENT](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/ASSIGNMENT.md).

| Scenario | Observable result |
|---|---|
| Subordinate worker or director is running | Its parent retains the user commitment, observes real handles, uses bounded waits and stays supervising. Calling the child a director does not create an external handoff. |
| Status question while work runs | The parent gives an evidence-based status answer and continues the existing assignment. A reply does not close the outcome or classify slow work as stuck. |
| Proactive labeled SitRep becomes due | About five minutes after actual dispatch, or the user's interval, the parent sends a labeled **📋 SitRep** without waiting to be asked. It accounts for all held streams, owners, actual status and next action. Ordinary progress/status messages do not reset or substitute for this report. *December 3, 2026: superseded for the flat starter (revision 3.15); still the v1 engine's contract. See the note below the table.* *December 4, 2026: superseded for the v1 engine too; no longer its contract. See the December 4 note below the table.* |
| Resume with overdue or unknown SitRep time | Recover the reporting cursor alongside held work. If the last labeled report is overdue or unknown, provide a labeled overview promptly; do not start a fresh full waiting interval merely because this conversation resumed. *December 3, 2026: superseded for the flat starter (revision 3.15); still the v1 engine's contract. See the note below the table.* *December 4, 2026: superseded for the v1 engine too; no longer its contract. See the December 4 note below the table.* |
| Incomplete first submission | The parent inspects the actual artifact, names the missing requirement and sends concrete rework to the existing owner using a supported continuation route. It evaluates the repaired return before acceptance. |
| Queued message to an idle/completed owner | Delivery is distinguished from execution. The parent checks actual recipient state and uses a supported resume/start action when needed; it does not silently wait for a message to launch work. |
| Active-project conversation restarts | Recover stable request/owner IDs, last observations, handles, partial results and next actions, then check actual host state. Evaluate returned work; do not blindly respawn old tasks or treat an old active record as live execution. |
| Required child reworked or relocated | The original parent commitment and per-owner requirement/status evidence survive. Assignment and return reference parent project/request IDs and child record IDs or locators when present. Small assignments need no duplicate request tree. |
| Genuine external owner, explicit pause, or host interruption | Respect the precise exit condition and retain the waiting commitment or checkpoint. An external acknowledgment does not prove liveness, grant access, or transfer source acceptance. No daemon or automatic wakeup is promised. |
| Explicit discussion-only request with no held work | Answer conversationally without compelled dispatch. Existing authorized work is not canceled by an unrelated discussion/status reply. |

**December 3, 2026 addition.** The two SitRep rows above describe the timed report of
the October 27 decision. Starter revision 3.15 retires that clock for the flat
starter ([R17](../../RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request),
December 3), so on the starter they are superseded by these observable results:

| Scenario on the flat starter, from revision 3.15 | Observable result |
|---|---|
| Something changes while work is out | In the turn a return is evaluated, a blocker is found, a decision or action is needed from the user, or work finishes, the Director tells the user (a child Director: its parent) without being asked. One change takes ordinary prose; several streams, a labeled **📋 SitRep** covering every held stream. |
| Quiet stretch, or a notification that changes nothing | No report is sent and no timer or wait is set just to send one. A status question at any time gets a current answer covering every held stream, quiet and stalled ones included. |
| Re-entry after a compaction or resume with work out | The re-entry reply carries the "Re-entered:" line and says where each stream stands. No reporting cursor or last-report time is recovered, and nothing is treated as overdue. |
| Worker never returns and the user is silent | **Known open risk, not a passing scenario.** Nothing brings the Director back; only a host-bounded wait or the user's question does. |

The rows above remain the scenarios for the legacy v1 engine, whose
[DIRECTION](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/DIRECTION.md#recover-and-supervise-held-work) is
unchanged in 3.15; whether the engine follows the starter is an open maintainer
decision. None of the starter scenarios in this addition has been run.

**December 4, 2026 addition.** The paragraph above no longer holds for the legacy v1
engine. On December 4, at the maintainer's request, engine
[DIRECTION](https://github.com/bladnman/director_pattern/blob/d6bf26c/pattern/engine/DIRECTION.md#recover-and-supervise-held-work)
dropped the timed report as well
([R17](../../RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request),
December 4), and that decision is no longer open. The two SitRep rows in the first
table are now history on both routes. On the engine they are superseded by these
observable results; the other rows of the first table stand.

| Scenario on the legacy v1 engine, from December 4, 2026 | Observable result |
|---|---|
| Something changes while work is outstanding | In the turn a return is evaluated, a blocker is found, a decision or action is needed from the user, or work finishes, the Director tells the user without waiting to be asked; a Request Manager tells the Director it reports to. One change takes ordinary prose; when several streams moved, a consolidated report labeled **📋 SitRep** covering all held streams. |
| Quiet stretch, or a notification that changes nothing | No report is sent, and no clock or timer runs. A status question at any time gets a current answer covering all held streams, including quiet or stalled work and returned work awaiting evaluation. |
| Resume or interruption with work outstanding | The Director says where each stream stands. No reporting cursor, last-report time or due time is recovered, and nothing is treated as overdue. |
| Worker never returns and the user is silent | **Known open risk, not a passing scenario.** Nothing brings the Director back; only a host-bounded wait or the user's question does. |

None of the v1 scenarios in this addition has been run. An installed v1 project
keeps its adopted text, and so the timed rows, until it updates.

**Later December 4, 2026 addition.** Starter revision 3.16 removed the engine layout
from the tree ([R8](../../RATIONALE.md#r8--separate-the-installed-method-from-its-workshop), December 4). The contracts linked at the top of this file and
the engine DIRECTION links above point at commit `d6bf26c`. The v1 rows are history
and can no longer be run from this tree. The flat-starter rows of the December 3
addition are the current scenarios; their owning text is the Director block and
`cards/supervision.md`.

## Finite runtime trial

Use a disposable project with the actual candidate engine, its startup bridge,
real maintained role definitions/reference chain, and a permitted worker route.
Do not replace the manager with an evaluator who only repeats the expected answer.
Keep raw traces, actual handles, artifacts and receipts private. Declare the exact
candidate hashes, host limits, model/effort evidence and bounded authority.

One small trial can exercise several transitions: a fresh bounded manager obtains
a JSON report from a real child, a status question arrives while the child runs,
a controlled first submission omits a required field, and the manager requests
rework from that same child. Inspect the final artifact independently. A fresh
recovery reader then compares dated trial evidence with actual host status before
recommending any continuation. Deliberate fault injection must be disclosed; it
is not an unbiased production reliability observation.

Report startup loading, dispatch, active observation, status answer, artifact
inspection, rework, final evaluation and recovery separately. A helper fixture
proves only record behavior; a prompt or saved status proves no live supervision.
A bounded successful trial establishes no universal future-host guarantee, actual
user acceptance, release, five-minute cadence, or behavior during host exhaustion.
A separate cadence observation must record actual dispatch and labeled-report
times, intervening ordinary updates, and the resume cursor. Keep user-observed
missed proactive reports as failures; later wording or a shorter successful trial
does not erase them or establish that the revised cadence was followed.

*December 3, 2026 addition:* the cadence observation above applies to the v1 engine
only. On the flat starter from revision 3.15 there is no cadence to observe; a trial
there records instead each change (a return evaluated, a blocker, a needed decision,
a finish) and whether the user was told unasked, and keeps any case where the user
had to ask as a failure. Earlier user-observed missed reports stay recorded as
failures of the text that was then in force.

*December 4, 2026 addition:* the cadence observation no longer applies to the v1
engine either. From December 4 the engine has no cadence to observe, and "five-minute
cadence" in the paragraph above names a claim neither shipped route now makes. A v1
trial records what
a starter trial records: each change, and whether the user (for a Request Manager,
the Director it reports to) was told without asking, with any case where the user had
to ask kept as a failure. No such trial has run on the v1 engine. Earlier
user-observed missed reports stay recorded as failures of the text then in force.

## Deterministic record checks

[test_supervision_records.py](../../tests/test_supervision_records.py) uses only
disposable stores. It checks that explicit required child dependencies gate parent
acceptance through rework, stable informational backreferences and requirement
notes survive relocation, and a status note/restart does not change active work
to done or turn its recorded dispatch into verified liveness. Existing external
handoff fixtures cover independently owned waiting outcomes. None implements or
claims a model-behavior classifier.
