# Preserving the design obligations in the flat foundation

## The Director changes its own setup and places the checking — December 24, 2026

Starter revision 3.29, wording only; not tried with a live Director.
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
(December 24) holds the reasons and the regression case.

| Previous obligation | 3.29 disposition |
|---|---|
| Reassess the approach after a mismatch or repeated failure (supervision card). | **Preserved and widened:** slowness or waste in the setup also calls for it, and the Director changes its own setup without asking. |
| Verification tier by risk, kept through rework unless the claim changes (staffing card). | **Superseded in part:** tiers, "never silently dropped or expanded" and escalation stay; the keep-through-rework phrase is removed, and the Director places the checking. |
| Ask before cutting an established step or a required review (requests and knowledge cards). | **Preserved unchanged;** the new text names these as the user's to change. |
| Independent review and testing stay independent. | **Preserved unchanged.** |
| Pause and ask when a better route appears mid-flight (block duty 1, requests card). | **Preserved; clarified:** the Director's own setup of the work is not such a route. |

## Conversation title action state, first-contact ownership and worktree ledger — December 21, 2026

Starter revision 3.28 refines 3.23/3.24's conversation-title rules on three points:
separating `action` (`🖐️`) from `waiting` (`❓`) and clarifying when `done` clears a
hold, treating an unmarked first-contact title on hosts that record no title author as
host-generated while preserving post-first-contact and lost/corrupt-ledger user
ownership, and sharing the main checkout's `.director/.session-title/` ledger from
linked Git worktrees. This section is the design-intent disposition against the
previous recommended path, 3.23/3.24's block read-table row, `cards/session-title.md`
and `session_title.py`.
[R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
(December 21) holds the empirical failure classes, reasoning and tradeoffs.
**Decided; implemented in `pattern/starter/` in the working tree; independently
reviewed (approve with fixes: partial-invalid ledger corruption flag and
`.git`-directory guard in `ledger_dir_for`; fixes applied, `hashes.json` regenerated,
queued for reviewer confirmation before commit). Statically verified on the post-fix
working tree by an independent test author: `development/tests/test_session_title.py`
135 OK, full `development/tests` 586 OK, `test_authoring_budgets.py` 5 OK,
`starter_hashes.py --check` exit 0, `site/` 18 of 18 OK, and 19 of 19 scratch-copy
mutations caught (0 survived); a real disposable scratch update from published 3.27
(`dc2ab58`) to pre-fix working-tree 3.28 planned and applied cleanly with
`evidence_matched`. Not committed when this was written; publication and fresh host
trials are pending, so no live host behaviour below is verified.**
[Validation](DESIGN_NOTES.md#conversation-title-action-state-first-contact-ownership-and-worktree-ledger-starter-328--december-21-2026)
holds the check boundary.

**Active route in 3.28.** The host loads `AGENTS.md`. The Director block's read table
sends a Director in its own conversation to
[cards/session-title.md](../pattern/starter/payload/cards/session-title.md) when
starting or resuming real work, ending a turn on a `❓` or `🖐️`, clearing a hold, or
finishing the work. The card defines the four states (`active`, `waiting`, `action`,
`done`), the `done` hold-clearing rule, the `session_title.py set --state
active|waiting|action|done` command, the format table (`🐺🖐️` for `action`), the
first-contact ownership rule on authorless hosts and the linked-worktree shared
ledger. [`session_title.py`](../pattern/starter/payload/session_title.py) enforces
the decision (`decide`, `format_title`, `split_markers`, `ledger_dir_for`,
`Ledger.corrupt`), keeping 3.24's process-ancestry host selection and 3.23's adapter
isolation, off switch and no-pin/star/move rule.

| Obligation on the 3.23/3.24 route, and the failure it prevented | Disposition in 3.28 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Any title whose author is unsure counts as the user's** (R9 December 14, 3.23). Prevented: overwriting or recasing a title the user wrote when the host records no author or the ledger is lost. | **Superseded in part (dated supersession, R9 December 21) with explicit tradeoff.** On an authorless host (`records_author = False`, `set_by = "unknown"`), an unmarked title (`animal is None`) seen on first contact (`entry is None`) with a healthy ledger (`not ledger_corrupt`) counts as host-generated (`ours`), fixing the empirical failure where 100% of new conversations on one host family and nearly all on another locked as user-owned and made `active` and `done` visually identical. Strict user ownership is preserved for: explicit `set_by = "user"`, any change outside the ledger after first contact (`entry` exists and `current not in entry["known"]`), any already-marked title without a ledger entry (lost/deleted ledger protection), corrupt/unreadable/partially-invalid/symlinked/oversized ledgers (`ledger_corrupt = True`, with valid sibling entries preserved), and author-recording hosts (`records_author = True`) with missing provenance. **Tradeoff:** on an authorless host, a manual rename made in the seconds before the very first `set` call is indistinguishable from an automatic title and gets replaced once, after which any manual rename locks permanently as the user's. (`session_title.py` `decide`, `Ledger`, `run_set`; `cards/session-title.md`.) | Scripted (`development/tests/test_session_title.py`, 135 tests OK; 19 of 19 scratch-copy mutations caught, including partial-invalid ledger corruption): covers first-contact authorless, post-first-contact manual rename, already-marked no-ledger, corrupt/partially-invalid/symlinked ledger, author-recording unknown and explicit `user`. Live host trial on an authorless host: pending. |
| **Three states: `waiting` (`❓`) covers both `❓` and `🖐️` holds; `done` when requests are reconciled** (R9 December 14, 3.23). Prevented: silent holds in a multi-conversation list without adding extra title symbols. | **Superseded in part (dated supersession, R9 December 21).** Split into four states: `waiting` (`🐺❓`) strictly for turns blocked on a `❓` question or decision in this conversation; `action` (`🐺🖐️`) for turns blocked on a `🖐️` action only the user can take before this conversation can finish; `done` clarified to also clear stale holds when answering a follow-up with nothing left waiting or handing off an offline or separate-session step that does not keep this conversation waiting. Prevents false-alarm `❓` markers on user-only actions and stuck holds after follow-ups or handoffs. (`agents/block.md` read table; `cards/session-title.md`; `session_title.py` `STATES`, `ACTION`, `STATE_MARKERS`, `split_markers`, `format_title`; `pattern/starter/README.md`.) | Scripted (`development/tests/test_session_title.py`, 135 tests OK; 19 of 19 mutations caught; full `development/tests` 586 OK): covers `action` formatting/parsing, `\ufe0f` handling, state transitions and card/block wording. Live host trial: pending. |
| **Machine-local ledger in `.director/.session-title/` with self-managed `.gitignore`** (R9 December 14, 3.23). Prevented: committing machine-local title history to Git or editing the seeded `.director/.gitignore`. | **Preserved and extended for linked Git worktrees (`session_title.py` `ledger_dir_for`, `Ledger`, `run_probe`; `cards/session-title.md`).** Pure-stdlib `ledger_dir_for(root)` resolves a linked worktree's `.git` file and `commondir` to the main checkout's `.director/.session-title/` when `common.is_dir()` and `common.name == ".git"` and the main `.director/` directory exists, preserving ownership history across worktrees without depending on Git and preventing bare-repo or nonexistent `commondir` leaks into unrelated parent `.director/` folders. Normal repos, non-Git folders, submodules, bare repos, symlinks, missing main `.director/` and errors fall back cleanly to local `.director/.session-title/`. The ledger folder still writes its own `*` `.gitignore`. | Scripted (`development/tests/test_session_title.py`, 135 tests OK; 19 of 19 mutations caught, including `common.is_dir()` and `common.name == ".git"`): covers linked worktree resolution and each fallback case. Live linked-worktree trial: pending. |
| **User words preserved, no pinning/starring/moving, no timers/models, off switch, worker/subagent prohibition and 3.24 process-ancestry host choice** (R9 December 14, 3.23 & 3.24). Prevented: rewriting user titles, rearranging the user's list, background churn, workers retitling a parent conversation or inherited markers renaming another host's thread. | **Preserved unchanged.** User-owned titles keep exact words with markers to the left and no recasing (including `🐺🖐️ recent video`); `config.json` off switch, no-pin/star/move, no-timer, no-model, local-only HTTP, worker prohibition and 3.24 ancestry selection and read guards are unchanged. | Scripted (`development/tests/test_session_title.py`, 135 tests OK; full `development/tests` 586 OK). Live host trials: pending. |
| **Authoring budgets and clean mechanical update path** (maintainer AGENTS; R11). Prevented: block/card bloat and unnecessary judgment prompts during updates. | **Preserved.** `agents/block.md` is 9,048 bytes (9,046 at 3.27; +2 bytes, under the 10,000-byte alarm); `cards/session-title.md` is 3,632 bytes (under the 6,500-byte budget); `MIGRATIONS.md` "From before 3.28" is marked `mechanical: true` in `manifest.json`, and existing ledger entries keep their recorded owners. | Static: `test_authoring_budgets.py` 5 OK, `starter_hashes.py --check` exit 0, `site/` 18 of 18 OK, full `development/tests` 586 OK (including `test_update_tool.py`'s simulated 3.27 fixture `test_updating_from_327_to_328_plans_cleanly_with_the_mechanical_migration`). Real disposable scratch update from published 3.27 (`dc2ab58`) to pre-fix working-tree 3.28 (by the independent reviewer): plan and apply clean (`review_required: False`), `startup_check.py` `evidence_matched`. |

**Acceptance-blocking and open for 3.28.**

1. Static suites pass on the post-fix working tree (`test_session_title.py` 135 OK,
   full `development/tests` 586 OK, `test_authoring_budgets.py` 5 OK,
   `starter_hashes.py --check` exit 0, `site/` 18 of 18 OK, 19 of 19 scratch-copy
   mutations caught); real disposable scratch update from published 3.27 (`dc2ab58`)
   passed pre-fix (`evidence_matched`). Independent review gave approve with fixes;
   both fixes are applied and queued for reviewer confirmation before commit.
2. Not committed when this was written; publication is pending.
3. Fresh post-install host trials (on an authorless host for first-contact ownership
   and `active` -> `action` / `waiting` -> `done` transitions, and in a linked Git
   worktree) have not run.
4. Installed projects keep their 3.27 (or earlier) helper, card and block until each
   updates; existing ledger entries keep their recorded owner.

## Tier and effort placed on the map — December 21, 2026

Starter revision 3.27 replaces 3.26's strong-tier default and its strong-tier
inheritance rule with placement on the pattern's own two-axis map (intelligence the
work needs by thinking it needs), on a ninth card,
[cards/tiers.md](../pattern/starter/payload/cards/tiers.md). The maintainer decided the
change itself on December 21, 2026; the Project Director, under the maintainer's
delegation, decided the ninth card, placing judgment-heavy seats inside the map and
shipping no migration entry. This section is the design-intent disposition against the
previous recommended path, 3.26's block Duty 3 and Duty 5 and `cards/staffing.md`
(`## Tier and effort`).
[R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
(December 21) holds the reasoning and the observed failure. **Decided as above
and implemented in `pattern/starter/`; not committed when this was
written. Statically verified on the working tree before commit (December 21):
`development/tests` 572 pass, `starter_hashes.py --check` passes, site tests 18 of 18
pass; in the independent reviewer's scratch run an update from an installed 3.26
fixture planned clean and the startup check matched afterwards. Independent review:
pass with fixes, fixes applied, confirmation pending. Publication pending. No live
host trial has run, so no host behaviour below is verified.**
[Validation](DESIGN_NOTES.md#tier-and-effort-placed-on-the-map-starter-327--december-21-2026)
holds the check boundary.

**Active route in 3.27.** The host loads `AGENTS.md`. Duty 3 of the Director block
says to place the work on the tiers card's map on every dispatch, set that cell's host
option via exposed separate or combined controls and show both in the brief; it keeps
the standing explicit request where a tool gates options on user request, says never
to default to the Director's own level and to inherit only when that is the cell's
option, with "(a level a role file or project override fixes wins)"; the card says a suggested start is
where placement begins and a fixed level wins outright. Duty 5's brief field is the tier
cell, the host option and a one-line reason. The block's read table sends staffing,
briefing and setting tier and effort to `cards/staffing.md` and `cards/tiers.md`; the
staffing card itself says to read `cards/tiers.md` before every dispatch, so a worker
that delegates reaches the tiers card through WORKER.md's staffing-card reference; the
tiers card also says workers read it before delegating. The startup check hashes the new card with the
other eight.

| Obligation on the 3.26 route, and the failure it prevented | Disposition in 3.27 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Adopting the pattern is the user's standing explicit request to set tier and effort on every dispatch, including options gated on user request; omission is not a choice** (R2 Nov 7, Dec 19). Prevented: silent fallback to the parent's settings. | **Preserved, moved.** The paragraph moves unchanged from `cards/staffing.md` to the head of `cards/tiers.md`; Duty 3 keeps its clause. Leaving a control unset still needs a host constraint (tiers card, "Set it and show it"). | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run. |
| **Default: the strong tier at high effort** (R2 Nov 5, Nov 7, Dec 19). Prevented: under-serving ambiguous, consequential or hard-to-check work, and inheriting the parent's top settings by omission. | **Replaced (design-intent disposition: dated supersession, R2 December 21).** No default level. Each dispatch is placed on the map; "typical" is the everyday level and what a roster's "strong" means, and "ambiguous, consequential or hard-to-check work gets at least this", which keeps 3.26's under-serving guard ("ambiguous, consequential or hard-to-check work stays on the strong tier"); moderate's read-and-report case is limited to surveys whose findings are easy to check. The default is what produced the observed failure when the Director ran above the strong tier. | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run: a Director above the everyday level sends easily checked read-and-report work to moderate, and hard-to-check work to typical or above, with cell, option and reason shown. |
| **For strong-tier work, inherit only if your model is not lighter and either effort matches, a separate control sets it, or only weaker presets exist** (R2 Dec 2 / 3.14, Dec 19 / 3.26). Prevented: downgrading through coarse presets that route below the parent, and dragging the parent's higher effort onto routine work. | **Replaced, purpose preserved.** Inheriting chooses the Director's own tier and effort, so it is allowed only when that setting is the cell's option, or the model is and a separate control sets the effort; otherwise the cell's option is picked, and an unreachable cell gets the closest option with the gap recorded. The 3.14 downgrade guard survives where the parent's setting is the cell's option; the 3.26 effort-leak guard survives because the effort must also be the cell's. The model leak above the strong tier, which 3.26 left open, is closed. | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run: on a host whose named options route below the cell, a dispatch whose cell matches the parent inherits; on a Director above the cell, it does not. |
| **Occasionally, as a suggestion, a lighter tier for small, well-specified, easily checked work; an ordinary compatible update is one such case** (R2 Nov 5, Nov 7; R11 Nov 7). Prevented: blanket strong-tier spending, and cost-driven choices. | **Replaced by ordinary placement.** Such work, and read-and-report investigations and surveys whose findings are easy to check, are moderate intelligence on the map: a normal placement, not an exception. "Fit, not a quota or cost target" stays. UPDATES places a clean swap at moderate, careful or typical, measured, and the required review at typical, careful; MIGRATIONS places the move from before 3.3 at typical, careful or above, not moderate (it was "strong-tier work at high effort … not a lighter-tier case"). | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run. |
| **Top effort reserved for hard diagnosis, conflicting evidence or consequential independent review** (R2 Nov 7). Prevented: top effort on routine work. | **Preserved as exhaustive thinking.** The card's exhaustive level names all three cases: conflicting evidence, hard diagnosis and independent review of consequential work, plus work that must be right at any cost. Accepted tension, not a change: UPDATES keeps its specific default of typical, careful for the required update review, and that named default stands. The thinking axis is chosen separately from intelligence, so a powerful cell does not bring top effort with it, and where levels share a model the cell's thinking stays as chosen and only the host's effort setting rises. | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run: a powerful, measured dispatch is accepted as valid. |
| **A role's suggested start, role file or project override wins** (R2 Dec 19; R10 roster). Prevented: flattening role or project policy. | **Superseded in part (dated supersession, R2 December 21).** A level fixed by a role file or a project override still wins outright. A roster's suggested start is now where placement begins: "strong" means typical, its effort word ("high" and the like) is chosen again on the thinking axis, and the Director moves to another cell when the work in hand needs it, saying why (tiers card, "Map the cell to the host"). The starter template's roster gives `general-worker` and `sub-director` a suggested start "by `.director/cards/tiers.md`", and its `Tier map` line holds per-host options, exclusions and any allowance to protect (a protected option is used only for a cell that needs it, with the reason said); the Director adds that line to a section that has none when it first records there. **No migration (decided December 21 by the Project Director under the maintainer's delegation):** an installed section keeps its shipped "strong, high" starts and works unedited, so updates from before 3.27 stay clean swaps with no judgment step or review. Cost: a project that relied on a suggested start as binding must state it as a fixed level in a role file or project override. | Static: the full suite passes (572); which test pins this row is not itemized here. Run once, by the independent reviewer on a scratch fixture: an update of an installed 3.26 fixture to this tree planned clean and the startup check matched afterwards. Live, not run: with the shipped rows, a judgment-heavy seat is still placed by the judgment it carries and a survey goes lower with a stated reason. |
| **Surface a run on a noticeably weaker model than intended; record requested, selected and effective or unknown settings** (R2 Oct 23, Nov 7, Dec 2). Prevented: silent weaker routing, fabricated settings receipts. | **Widened.** A mismatch the user or execution metadata shows is surfaced in either direction, and settings the Director cannot see are called unverified. The record adds the cell beside requested, selected and effective settings, host and time, and the one-line reason says what placed the work (size, how easily it is checked, consequence of error). TOOLING's example receipt requests "typical, careful: <host option>". | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run. |
| **No model name, vendor or price as a default; evaluation and required independent review unchanged at every tier** (R2 Oct 23, Nov 3, Nov 5). | **Preserved** on the tiers card's last line. The map's level names are the pattern's own words, not host option names. | Static: the full suite passes (572); which test pins this row is not itemized here. |
| **Judgment-heavy seats** (new, R2 December 21: the maintainer decided a seat gets what it needs whatever the Director's level; the Project Director, under delegation, placed such seats inside the map rather than by a title rule). Prevents: a child Director or judgment-heavy role rationed like a worker, or one worker doing both judging and legwork at one level. | **Added.** A seat is placed by the judgment it carries, possibly above the dispatching Director, and delegates its legwork to workers placed where that legwork falls. | Static: the full suite passes (572); which test pins this row is not itemized here. Live, not run. |
| **Authoring budgets** (maintainer AGENTS). | **Met by the split.** The block is 9,046 bytes (9,057 at 3.26) and both cards are under 6,500 bytes; sizes are in the validation notes. | Measured on the working tree; `test_authoring_budgets.py` is part of the 572 that pass. |

**Acceptance-blocking and open for 3.27.**

1. Static tests pass on the working tree; the independent review passed with fixes,
   and confirmation of those fixes is pending; publication is pending; the tree was not
   committed when this was written.
2. No fresh host trial has run. Verifying live uptake needs a fresh post-install
   session in which the Director runs above the everyday level and dispatches
   read-and-report work, a judgment-heavy seat and a task the project's tier map or a
   user ruling constrains.
3. Installed projects keep their 3.26 (or earlier) block and staffing card until each
   updates, and keep their own roster rows after updating; by decision those rows
   work unedited and need no migration (see the override row above).

## Standing explicit request and combined-control inheritance — December 19, 2026

Starter revision 3.26 closes a combined-control inheritance loophole left by starter
`3.14` and makes explicit that adopting the pattern is the user's standing explicit
request to set tier and reasoning effort on every dispatch—including combined or
undescribed options gated on user request—while clarifying that role and project
overrides win over the strong-high default. The maintainer decided it on December 19,
2026. This section is the design-intent disposition against the previous recommended
path, 3.25's block Duty 3 and `cards/staffing.md` (`## Tier and effort`), which
carried `3.14`'s wording.
[R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping)
(December 19) holds the reasoning. **Decided by the maintainer; implemented and
covered by static tests written by a separate test author (`547` `development/tests`,
`18` `site/tests`, `starter_hashes.py --check`, and `test_authoring_budgets.py`); not
committed when this was written; independent re-review and publication pending; no live
host trial has run, so no host behavior below is verified.**
[Validation](DESIGN_NOTES.md#standing-explicit-request-and-combined-control-inheritance-starter-326--december-19-2026)
holds the check boundary.

**Active route in 3.26.** The host loads `AGENTS.md`. Duty 3 of the Director block
carries the standing explicit request for exposed separate or combined controls, the
strong-high default with role/project override precedence, and the narrowed strong-tier
inheritance rule. Before staffing, briefing, or setting tier and effort, the actor
reads `cards/staffing.md` (`## Tier and effort`), which carries the full rule
(including combined or undescribed options gated on user request or explicit
instructions, user opt-out and host-prohibition boundaries, occasional lighter-tier
step-down, top-effort reserve, weaker-model mismatch surfacing, and honest settings
recording).

| Obligation on the 3.25 (3.14) route, and the failure it prevented | Disposition in 3.26 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Set tier and reasoning effort explicitly on every dispatch; never inherit by omission** (R2 Nov 7). Prevented: silent fallback to parent top effort on routine delegated work. | **Strengthened for user-request-gated controls (block Duty 3; `cards/staffing.md`).** Adopting the pattern is explicitly stated as the user's standing explicit request to set tier and effort on every dispatch—including combined or undescribed model-and-effort options gated on user request or explicit instructions—unless the user says otherwise or the host forbids it. Omission remains not a choice. | Scripted (`test_block_route.py`, `StaffingExplicitRequestAndInheritanceGuardRevision326Tests`): `test_adopting_pattern_is_standing_explicit_request_for_gated_options` (with known-bad comparison against published `3.25` `7751846`), plus updated `3.26` wording pins in `test_block_route.py` and `test_package.py`. Live, not run: fresh post-install session started at top/extra-high effort on a combined-control host selects matching strong-high controls rather than omitting or inheriting parent top effort. |
| **Avoid silent strong-tier downgrades on coarse-preset hosts** (R2 Dec 2 / 3.14). Prevented: choosing a coarse named preset that routes below a strong parent. | **Preserved and narrowed (block Duty 3; `cards/staffing.md`).** For strong-tier work, inherit only if the parent model is not lighter **and** either parent effort matches, a separate control sets effort, or only weaker presets exist; otherwise pick a matching option rather than dragging higher parent effort onto routine strong-tier work. | Scripted (`test_block_route.py`, `StaffingExplicitRequestAndInheritanceGuardRevision326Tests`): `test_three_way_inheritance_guard_and_rejection_of_314_loophole` (with known-bad comparison against published `3.25` `7751846`), plus updated `3.26` pins in `test_block_route.py` and `test_package.py`. Live, not run: coarse-preset host with only weaker presets still inherits from a non-lighter parent; combined-control host at top effort picks a matching strong-high option instead of inheriting top effort. |
| **Strong tier at high effort by default; occasional lighter tier; top effort reserved; role and project choices respected** (R2 Nov 5, Nov 7; R10 roster). Prevented: under-serving ambiguous work, spending top effort on routine work, or flattening role/project policy. | **Clarified explicitly beside the default (block Duty 3; `cards/staffing.md`).** A role's suggested start, role file, or project override explicitly wins over the strong-high default while carrying the same standing explicit request. The occasional lighter-tier path and top-effort reserve remain unchanged. | Scripted (`test_block_route.py`, `StaffingExplicitRequestAndInheritanceGuardRevision326Tests`): `test_role_and_project_overrides_win_over_strong_high_default` (with known-bad comparison against published `3.25` `7751846`), plus updated `3.26` pins in `test_block_route.py` and `test_package.py`. Live, not run: a role with a suggested start or project override gets its specified tier/effort rather than strong-high. |
| **Surface noticeably weaker-model execution mismatches and record honest settings** (R2 Oct 23, Nov 7, Dec 2 / 3.14). Prevented: silent weaker routing or fabricated settings receipts. | **Preserved unchanged (`cards/staffing.md`).** Still requires surfacing noticeably weaker-model execution mismatches plainly to the user and adjusting subsequent strong-tier dispatches, recording requested, selected, and effective (or `unknown`) settings with a one-line reason, host, and time, and banning concrete model names, vendors, or prices as defaults. Minor phrasing trims keep the card under its 6,500-byte authoring budget without changing obligations. | Scripted: existing `test_package.py` weaker-model mismatch pin; `test_no_concrete_model_vendor_host_aliases_or_private_ids_in_starter_text` (`StaffingExplicitRequestAndInheritanceGuardRevision326Tests`); `test_authoring_budgets.py`; `test_flat_starter.py`; `test_update_tool.py`; `starter_hashes.py --check`; and `site/tests` (`npm test`: 18 pass). Live, not run. |
| **Respect explicit user overrides and genuine host prohibitions** (R2 Oct 23, Nov 7). Prevented: overriding a user's explicit instruction or inventing an unsupported host control. | **Preserved explicitly (`cards/staffing.md`).** The standing explicit request yields when the user says otherwise or the host forbids the control; leaving a control unset still requires a host constraint. | Scripted (`test_block_route.py`, `StaffingExplicitRequestAndInheritanceGuardRevision326Tests`): `test_adopting_pattern_is_standing_explicit_request_for_gated_options` pins the user opt-out and host-prohibition boundary in `cards/staffing.md`. Live, not run. |

**Acceptance-blocking and open for 3.26.**

1. Implemented and covered by static tests (`547` `development/tests`, `18` `site/tests`,
   `starter_hashes.py --check`, `test_authoring_budgets.py`); not committed when this
   was written; independent re-review and publication are pending.
2. No fresh host trial has run: verifying live uptake requires a fresh post-install
   session started at top/extra-high effort on a host with combined model-and-effort
   controls (plus verifying coarse-preset non-downgrade and role/project overrides).
3. Installed projects keep their `3.25` (or earlier) block and staffing card until
   each updates.

## Update check on session events, no 24-hour throttle — December 17, 2026

Starter revision 3.25 drops the update check's rolling 24-hour throttle. The
maintainer decided it on December 17, 2026. This section is the design-intent
disposition against the previous recommended path, 3.24's block check paragraph and
table row, update-check card, `startup_check.py` `update_discovery` and
`update_check.py` `check`, which together reserved one attempt per rolling 24 hours
(failures included), re-checked once 24 hours passed in a long session, and reported
`not_due` from the local cache.
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)
(December 17) holds the reason: the window was sized for GitHub's unauthenticated API
limit, and since 3.13 the check makes no `api.github.com` read. **Decided;
implemented in the working tree and tested by fixtures written by a separate test
author, and independently reviewed and approved (first verdict "approve with minor
fixes"; after the fixes, "approve"). The final runs gave 543 tests OK, site 18 of 18
and the hash check passed, by the test author, the reviewer and the Project
Director. In two live runs against the site, the second with the final helper and a
3.24-shaped cache only 5 seconds old, two back-to-back calls both read
`/version.json` and none was throttled. Not committed when this was written; not published; the live GitHub
fallback not run; no fresh host
trial, so no host behavior below is verified.** [validation](DESIGN_NOTES.md#update-checks-at-session-events-no-24-hour-throttle-starter-325--december-17-2026) holds the check
boundary.

**Active route in 3.25.** The host loads AGENTS.md. The Project Director runs its
startup check before its first reply of a session and again after a break; the check
reports `update_check` from the preference file alone (`off`, `unknown` when it cannot
be read, otherwise `due`); on `due` or `unknown` the block sends the Director to the
update-check card and the check runs once. The user can ask for a check at any time.
`update_check.py check` reads the metadata on every call, unless checks are off or
another check holds the lock.

| Obligation on the 3.24 route, and the failure it prevented | Disposition in 3.25 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Stay within GitHub's unauthenticated API limit** (R11 October 23: reserve one attempt per rolling 24 hours before any network read). Prevented: HTTP 403 rate-limit failures across a machine's installations. | **Retired, December 17; nothing the check reads is subject to that limit.** Since 3.13 the primary read is the site Worker's `/version.json`, cached at the edge for 60 seconds ([site notes](../site/README.md#version-metadata-endpoint)), and the fallback reads Git smart-HTTP `info/refs` and a raw manifest pinned by commit. *Hypothesis, unmeasured:* session-event checks do not approach those endpoints' own limits; a site outage that sends every client to the fallback is the case to watch. | Existing (3.13): `test_cloudflare_primary_returns_versioned_notice_in_one_fetch_and_no_github_api` keeps the check off `api.github.com`. Not measured: fallback load during a site outage. |
| **No fetch or model work on every turn** (R11 October 23; the card's "keep `next_check_at` in view so later turns skip it"). Prevented: a network read or helper run on each turn. | **Preserved by the trigger, December 17.** The check runs at session events only: the first reply of a session, after a break when the startup check runs again, and on the user's request (block check paragraph; update-check card). Ordinary turns run nothing and carry no next-check time. The cost moves from once per machine per day to once per session start or break. | Scripted (`test_block_route.py`, `UpdateDiscoverySessionEventsRevision325Tests`): `test_the_check_runs_at_each_session_start_and_break_and_on_request`; `test_no_shipped_text_carries_a_24_hour_window_throttle_or_next_check_time`, with a known-bad read of the 3.24 files. Scripted (`test_update_check.py`, `UpdateCheckTests`): `test_back_to_back_checks_each_read_the_metadata_and_none_is_throttled`, `test_helper_source_has_no_time_gate`. Live, not run: a long conversation checks once at its first reply and not again until a break or a request. |
| **No repeated notices** (R11 October 23; the card's "do not repeat it on later turns within that 24h window"). Prevented: the same availability sentence on turn after turn. | **Preserved, scoped to the conversation, December 17.** A notice for a given new revision is given once per conversation; a later check there that finds the same revision adds none. A new conversation gives it once more. Across a break it is best effort: nothing carries "notice already given" through a compaction, so a repeat after a break is likely; accepted for simplicity. | Wording: the site test of the human page and agent guide checks that the page, UPDATES, the card and `install.md` agree on once per conversation. Live, not run: after a compaction the check finds the already-announced revision and no second notice follows. |
| **Quiet failures** (R11 October 23, November 1 and November 30: a failed attempt consumed the 24-hour window). Prevented: an offline or blocked machine retrying every turn or delaying the reply. | **Preserved in part, December 17.** `error` is noted once, never reported as a check that ran, does not hold up the user's work and is not retried on later turns; it runs again only at the next session event. **Changed:** no day-long suppression. An offline machine pays the bounded reads at each session start and break: a 4-second socket timeout per operation, not per whole read, and name resolution (DNS) is not bounded by it; offline runs in the tests made two reads. | Scripted: `test_offline_twice_in_a_row_both_read_and_neither_suppresses_the_next` (`UpdateCheckTests`); `test_installed_updater_failures_preferences_and_manifest_receipt` in an installed project (`test_behavior_parity.py`). Live, not run: an offline first reply is delayed by no more than the bounded reads. |
| **An automatic update that stops for the owner is not retried each time** (R11 October 23: the window capped such retries at once a day). Prevented: the same blocked automatic update attempted again and again. | **Preserved by a rule, December 17 (added after independent review).** An automatic update that stopped for the owner's decision is not attempted again for that revision until the owner decides; its open request or recorded gap holds it, and a newer revision is a new attempt (UPDATES, automatic mode; update-check card). | Scripted (wording in the card and UPDATES): `test_an_automatic_update_held_for_the_owner_is_not_retried_for_that_revision` (`UpdateDiscoverySessionEventsRevision325Tests`, `test_block_route.py`). Live, not run. |
| **Two chats do not race** (R11 October 23: "only one reserves the daily check"). | **Preserved for overlap; suppression retired, December 17.** The nonblocking lock still gives `busy` to a check that overlaps another. A chat that checks after another has finished reads the metadata itself. | Lock-contention cases in `UpdateCheckTests` (`test_update_check.py`; the class was `DailyCheckTests`). |
| **Never reset a corrupt cache; never fabricate success** (R11 October 23; November 30, "fail-closed checks on corrupt cache"). | **Purpose preserved, blocking retired, December 17.** The cache is a record of the last attempt and its result and gates nothing, so stopping the check on it protected nothing. One the helper cannot read is left as it is for review and the check proceeds; if the `cache_error` persists, the owner may move the cache aside after review (UPDATES; applied after independent review). A deeply nested cache or policy file is an ordinary failure, not a crash: a nested cache gives `cache_error`, a nested policy an `error` result and `unknown` at startup, and a nested primary response falls back. A cache written by 3.24, with `last_attempt`, keeps working. The startup check no longer reads the cache. A preference file that cannot be read gives `unknown`; no mode is guessed. | Scripted (`UpdateCheckTests`): `test_unreadable_or_unknown_cache_never_blocks_the_check_and_keeps_its_bytes`, `test_a_cache_left_by_the_3_24_helper_still_lets_the_check_read_and_is_then_updated` (stale fields such as `next_check_at` are kept as unknown fields and gate nothing), `test_a_failed_cache_write_is_reported_and_not_fatal` (reported as `cache_error`, as an unreadable cache is). In `test_startup_check.py`: `test_unreadable_policy_is_unknown_and_no_mode_is_guessed`; `test_update_discovery_hint_reads_only_the_policy_and_ignores_the_cache`. |
| **Re-check in a long session once 24 hours pass** (R11 November 30, third cause). Prevented: a session crossing the 24-hour mark with no break never re-checking. | **Retired with the clock, December 17; the gap reopens as an accepted cost.** A conversation that runs for days with no break sees a newer revision only when the user asks or after its next break. *Hypothesis, unmeasured:* long sessions usually pass through a compaction or resume. | Live, not run: in such a conversation, no check runs until the user asks, and asking runs one. |
| **`update_check` in the startup check's output** (R11 November 30: `due`, `not_due`, `off`, `unknown` from the cache). | **Replaced, December 17.** From the preference file only: `off`, `unknown` when it cannot be read, otherwise `due`; `not_due` is gone. The startup check stays local and read-only. | Scripted (`test_startup_check.py`): `test_update_discovery_prompt_in_next_matches_due_unknown_and_off` (renamed from `..._due_unknown_not_due_and_off`), `test_update_discovery_hint_reads_only_the_policy_and_ignores_the_cache` (renamed from `..._reads_only_the_local_cache`), `test_unreadable_policy_is_unknown_and_no_mode_is_guessed`; `test_startup_check_reports_due_off_or_unknown_from_the_policy_alone` (`test_block_route.py`). A policy with a valid mode but an unsupported schema, or `automatic` without an authorization, gives `due` at startup and `error` from the check, which fails quietly once and says why. This is the change's own design choice, kept for simplicity and open to the maintainer's review. |
| **Preference changes within the window** (R11 October 23: enabling automatic does not force another check; clock rollback). Saving a preference makes no network read. | **Window cases retired; no-network preserved, December 17.** Nothing is computed from time; a changed preference applies at the next check. Saving a preference and `off` still make no read. | Scripted: `test_installed_updater_failures_preferences_and_manifest_receipt` (`test_behavior_parity.py`; renamed from `test_installed_updater_failure_window_preferences_and_manifest_receipt`, its window assertions removed, its `off` and no-read parts kept); `test_off_reads_nothing_and_writes_nothing` (`UpdateCheckTests`). |

**Acceptance-blocking and open for 3.25.** Said plainly:

1. Implemented, fixture-tested and independently approved; not committed when this
   was written; not published. The Project Director's final rerun passed (543 tests
   OK, site 18 of 18, hash check), and two live checks against the site each read
   the metadata on back-to-back calls. The fallback has not run live.
2. Known-bad shown by the test author: with the 3.24 helpers in place the
   update-check, startup-check and parity tests give 61 failures and 1 error, and
   each of eight deliberate breaks of the new helpers fails at least one test
   ([validation](DESIGN_NOTES.md#update-checks-at-session-events-no-24-hour-throttle-starter-325--december-17-2026)).
3. Independent review done, verdict "approve with minor fixes". Fixes applied: the
   automatic-update retry rule (new row), the read-bound and repeat-notice wording,
   `RecursionError` on deeply nested cache and policy files handled as an ordinary
   failure, and the stated way out for a persistent `cache_error`. The independent
   re-review of the fixes gave "approve". Open follow-up, not fixed in 3.25: a cache moved aside but left inside `.director/` is not ignored by `.gitignore`.
4. No fresh host trial: a check at the first reply, a check after a compaction, one
   notice per conversation, and an offline first reply are all unobserved.
5. Accepted costs, not solved, kept for simplicity: a session with no break goes
   unchecked until asked; an offline machine pays the bounded reads at each session
   event (the socket timeout does not bound name resolution); a notice may repeat
   after a compaction; under a site outage every check uses the fallback.
6. Installed projects keep the window until each updates: their installed helper and
   block still carry it. The site's source copy changed with this revision; its
   deployment keeps its own authorization.

The dated rows below that describe the 24-hour window, or name a test since renamed,
carry a December 17 note and are otherwise kept as written.

## First-use binding and generated starting revision — December 9, 2026

Starter revision 3.22 makes two changes. A template's PROVENANCE binds its hook file by
the Director block and the project section (`managed_blocks`) instead of hashing the
whole file, so other tools' text elsewhere in AGENTS.md no longer fails first use
([R16](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration),
December 9). And a record's starting revision is its top-level `starter_revision`,
otherwise `source.starter_revision`, where a generated project's setup receipt records
it ([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
December 9, 3.22). **Implemented in the working tree; fixture-verified (full suite 404
tests, run by the test author); not committed or published. Independently reviewed, fixes
applied; re-review pending.**
[Validation](DESIGN_NOTES.md#first-use-binding-and-generated-starting-revision-starter-322--december-9-2026)
holds the check boundary.

| Obligation, and the failure it prevented | Disposition in 3.22 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Bind generation by the reviewed bytes; never bless current drift** (R16, later November 4). Prevented: a generated project starting on a changed or unreviewed block or route, stale bytes from a publish step, or a section naming the wrong check, receipt or guards. | **Narrowed to the block and the section.** `managed_blocks` holds `director_block_sha256` and, on the block route, `project_section_sha256`, each the hash of its marked span (`first_use.hook_bindings`); the block value is the one the check and the receipt use. A change inside either span, or in any bound `.director/` file, refuses before any write. Text elsewhere in the hook file is project text and no longer refuses. *After review:* a comment marker beginning with `director-starter` or `director-pattern` (or, on the block route, `director-project`) elsewhere in the file makes the block or section ambiguous and still refuses (FIRST_USE). When the hook file is not AGENTS.md, AGENTS.md stays bound whole in `managed_files`, as under 3.21. **Tradeoff:** prose there that contradicts the Director is not stopped at first use; the actor evaluates it, as the check always did (FIRST_USE; `first_use.py`). | Scripted (`test_first_use.py`, `FirstUseTests`): `test_hook_bindings_hash_the_block_and_section_spans_as_specified`, `test_text_outside_the_block_and_section_does_not_block_first_use`, `test_an_edit_inside_the_block_or_section_or_to_a_managed_file_refuses_before_writes`. Against the 3.21 `first_use.py` the six new first-use tests give 14 failures, subtests counted (the span cross-check passes only because it loads the payload module directly); in 3.21's own shape, an untouched generated copy is prepared and the same copy with only outside text added is refused with "managed template drift". Not run: a real template or generated project. |
| **An old or unknown binding is not trusted** (R16; FIRST_USE "Unknown routes, drift and unreviewed customization require owner integration"). Prevented: a provenance of the old shape passing without its block and section bound. | **New refusal.** A provenance that lists the hook file in `managed_files`, or lacks a well-formed `managed_blocks`, is refused with "re-derive the template". *After review:* the executing-helper check runs before these shape checks, so a finished project whose `first_use.py` an update replaced gets "executing helper differs from selected transport". **Cost:** every template carried to 3.22 is refused until its maintainer re-derives it. | Scripted: `test_an_old_provenance_shape_is_refused_with_the_re_derive_message`, `test_missing_or_malformed_managed_blocks_is_refused_with_the_re_derive_message`. After review: `test_a_hook_file_other_than_agents_md_binds_agents_md_whole`, `test_a_replaced_helper_on_a_completed_project_is_named_before_any_shape_check` (a project set up by the 3.21 helper and 3.21-shape provenance, given the current helper, gets "executing helper differs", not the re-derive message), `test_a_director_marker_outside_the_block_blocks_first_use_unless_in_a_code_block`. Not run: a real template re-derived. |
| **After setup the section and the rest of the hook file are the project's; the check compares the block** (R10 and R9, November 11). | **Preserved.** The receipt's shape and `startup_check.py` are unchanged; edits outside the block keep the check passing, and a rerun of first use reuses the receipt with no writes; an edit inside the block is still the check's gap. | Scripted: `test_after_setup_the_hook_file_outside_the_block_is_the_projects`; the existing route test now asserts a block route with no section is refused for the missing section. |
| **Never guess a starting revision** (R11; UPDATES step 1). Prevented: a generated project's first plan reporting "unrecorded" and treating every migration entry as judgment. | **Widened to `source.starter_revision`.** `update.py` `record_revision` and `update_check.py` `_extract_revision` read the top-level field, otherwise the source's; with neither, the record stays "unrecorded". This corrects the 3.21 statement that a setup receipt records no revision. **Known gap:** `update_check.py` `installed_source` still requires `source.published` true, so a setup receipt with an unpublished source still fails discovery. *After review:* a generated project with published engine bytes would otherwise get a clean plan whose only change moves its `Check command` off the setup receipt, dropping that receipt's checks (such as the generated backend staying tracked; `project_id` is still carried), which an outside swap could make. `update.py` adds `setup-receipt` (gated by `--allow-judgment`, not a review trigger) when the switch moves away from a `generated-instance-technical-setup` record, so that plan is never clean. This keeps the accepted 3.21 outcome; that choice's premise (no revision recorded) was wrong. | Scripted (`test_update_tool.py`, `UpdateToolOldReceiptTests`): `test_a_generated_setup_receipt_gives_the_starting_revision_from_its_source`, which fails on the 3.21 `update.py` ("unrecorded" where 3.21 is expected); swap step 1 wording pinned in `test_block_route.py`. After review: `test_switching_the_check_off_a_setup_receipt_is_judgment` (reasons exactly `setup-receipt`; refused without `--allow-judgment`, nothing changed; applied with it, the check passing on `.director/install.json` and the setup receipt unchanged; fails with the kind check disabled) and `test_switching_the_check_off_an_ordinary_old_receipt_is_not_setup_receipt` (no kind: clean, one switch). Scripted (`test_update_check.py`, `DailyCheckTests`): `test_a_generated_setup_receipt_gives_its_revision_from_source`: the source's revision, the top level winning, none without either, and `installed_revision` and `check` through a setup receipt; it fails on the 3.21 `update_check.py`. *(December 17: the class is now `UpdateCheckTests`.)* |

**Acceptance-blocking and open for 3.22.**

1. Not committed or published. Independently reviewed, fixes applied; re-review
   pending. The review fixes are scripted (rows above).
2. No real template has been re-derived to `managed_blocks`, and no real generated
   project has run 3.22 first use or planned an update from its setup receipt.
3. A setup receipt with an unpublished source still fails daily discovery (known gap,
   not fixed).

## The update tool switches a stale receipt pointer — December 9, 2026

Starter revision 3.21 lets `update.py` switch a stale `--receipt` path on the project
section's `Check command` and `Update check` lines to `.director/install.json` itself,
listed in the plan under `section_changes`, written with the block in `apply` and
checked by step 9. Under 3.20 the plan stopped with `check-record`, and the hand switch
before `apply` broke the startup check and lost the starting revision
([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
December 9, 3.21). **Decided by the maintainer and implemented in the working tree;
fixture-verified (full suite 391 tests); not committed or published. Independently
reviewed twice, fixes applied. Design
choices marked "awaiting the maintainer" were judged within the maintainer's direction
by the scoped Director and are not yet accepted.**
[Validation](DESIGN_NOTES.md#the-update-tool-switches-a-stale-receipt-pointer-starter-321--december-9-2026)
holds the check boundary.

| Obligation, and the failure it prevented | Disposition in 3.21 and where it lives | Oracle and claim boundary |
|---|---|---|
| **The tool never edits the project section** (3.19; UPDATES, "The update tool"). Prevented: a tool reinterpreting project-owned integration, such as a helper path, a guard list or a line it read wrongly. | **Narrowed to one listed substitution.** The tool changes only a single `--receipt` path on the `Check command` or `Update check` line, to `.director/install.json`, and only as the plan lists it under `section_changes` (full line `from` and `to`, covered by `plan_sha256`). The label, flag form, helper path, other arguments and every other byte of AGENTS.md stay. `apply` writes it with the block, in the same apply step and backup, runs the check with the switched command and restores on failure. LOCAL.md, other project-owned files, the store and Git stay untouched (UPDATES, "The update tool"; `update.py` `plan` and `apply` step 6). | Scripted (`test_update_tool.py`, `UpdateToolOldReceiptTests`): `test_b_apply_switches_only_the_receipt_paths_writes_install_json_and_the_check_passes`, `test_c_a_project_helper_path_flag_form_and_label_are_kept_byte_for_byte`, `test_b_a_failed_check_restores_the_section_and_removes_the_new_record`, `test_e_a_section_already_on_install_json_lists_no_section_changes`. Not run on a real installation. |
| **The pointer switch happens once, in swap step 7, with the starting revision read from the old record** (3.18; MIGRATIONS, "From 3.17 or earlier", "Switch the pointers once"). Prevented: a hand switch before `apply` breaking the check and forcing `--previous-record`, an override that makes the plan judgment. | **Mechanized for the tool route; ordering stated for the hand route.** The plan reads `starting_revision` and the carried fields from the old record (`previous_record`) while both lines are left as they are; MIGRATIONS says to leave them for the tool and to switch by hand only on `check-record`, or without the tool after the starting revision is read. | Scripted: `test_a_317_section_on_an_old_receipt_plans_the_pointer_switch_instead_of_check_record` (starting revision and carried fields from the old receipt). Hand route: wording only. |
| **Block a swap whose pointer reads another record** (3.19 and 3.20 `check-record`). Prevented: a swap completing while a section line still reads a stale receipt. | **Kept for an ambiguous line; replaced by the switch otherwise.** Two lines of the same meaning, more than one `--receipt`, or a path not written exactly once in the line still makes a blocking `check-record`. *Awaiting the maintainer:* a section with two lines of the same meaning stays `check-record`; the tool does not pick one. | Scripted: `test_d_an_ambiguous_receipt_line_still_blocks_with_check_record_and_apply_refuses` (two `--receipt` values on either line; the path twice); `test_d_two_lines_of_the_same_meaning_each_on_a_stale_receipt_still_block` (two `Check command` lines; an `Update check` and an `Update-check command` line; added after review). On 3.20 these error only because `section_changes` does not exist there; they guard against over-reach. |
| **An outside swap only where no judgment is needed** (3.18; 3.19 clean plan). Prevented: a judgment call made from outside the project. | **Widened by one mechanical change.** *Awaiting the maintainer:* a plan whose only section change is such a switch can be clean, so the outside swap, with no `--allow-` flag, may make it; UPDATES tells the outside session to report each switched line. A generated project whose check command names its setup receipt also gets the switch, but that receipt records no `starter_revision`, so its plan needs judgment. A start at 3.17 or earlier is never clean, since its migration entry needs judgment. | Scripted: `test_a_stale_update_check_receipt_pointer_is_switched_on_the_section_line_not_blocked` (rewritten from the 3.20 test that asserted a block). Not run: an outside session. |
| **The incoming revision is data; the installed tool runs** (3.19). | **Preserved, with a known limit.** The switch reaches an installation's own update only once its installed `update.py` is 3.21 or later. Before 3.19 there is no installed tool, and the update runs the swap by hand, where step 7's switch is part of the swap. A 3.19 or 3.20 installation runs its older tool's rule. MIGRATIONS says an installation at 3.17 or earlier has no installed `update.py`, so its swap runs by hand, and step 7 switches both lines after the starting revision is read. A copy of the pinned incoming `update.py`, run from outside the project with `--project`, is not authorized; whether to authorize it is an open decision for the maintainer. | Not scripted; a statement about which copy runs. |

**Acceptance-blocking and open for 3.21.**

1. Not committed or published. Independently reviewed twice, fixes applied;
   acceptance pending the scoped Director and the maintainer.
2. The two design choices marked "awaiting the maintainer" need the maintainer's
   ruling.
3. The ten 3.17 installations that hit the block get no switch from a tool of their
   own on this update (known limit above); whether to authorize running the pinned
   incoming tool from outside the project is open for the maintainer. No
   installation has run 3.21.

*Added later on December 9 (the list above stays as written):*

- **Item 1, closed.** Published as commit `835a200` after two independent reviews,
  with the full suite at 391 tests passing.
- **Item 2, closed.** Both design choices were accepted as published: a switch-only
  plan can be clean, and two lines of the same meaning still stop with `check-record`.
- **Item 3, the route decided.** The maintainer decided that an installation at 3.17
  or earlier may be updated by running an installed, reviewed copy of the pinned
  incoming revision's `update.py` from outside the project with `--project`: the
  installed `.director/update.py` of another installation already at that revision,
  its bytes checked against the pinned `pattern/starter/payload/update.py`. Fetched or
  staged code is never run this way, and moving local edits out stays each project's
  Director's judgment step. It goes into MIGRATIONS, "From 3.17 or earlier", as a
  later commit of 3.21 (no payload change, no revision bump); not yet committed when
  this note was written.
- **Item 3, runs so far.** Where the text above says no installation has run 3.21: the
  maintainer's own installation was updated from 3.20 to 3.21 (a clean swap with no
  section change; the startup check reported `evidence_matched`). No installation has
  yet had its section switched by `apply` outside fixtures and scratch copies;
  read-only plans on several real 3.17 installations showed the switch, the 3.17
  entry's judgment and set-aside files, and no `check-record`.

## Single-record update discovery and stale-pointer guard — December 9, 2026

Starter revision 3.20 defaults `update_check.py` to its own `.director` root and
`.director/install.json`, adds a fail-closed drift guard when an explicit `--receipt`
disagrees with an update-written 3.18+ `.director/install.json`, promotes stale
`Update check --receipt` pointers in `update.py` from a note to a blocking
`check-record` reason, simplifies `agents/project-section.md`, and removes the leftover
"accepted baseline" wording in `UPDATES.md` that invited splitting technical and
accepted receipts
([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
December 9). **Decided and implemented in the working tree; not committed or published.
Dedicated 3.20 test coverage is in progress in parallel; only the existing
`test_behavior_parity.py` smoke check has been run by the rationale author.**
[Validation](DESIGN_NOTES.md#single-record-update-discovery-and-stale-pointer-guard-starter-320--december-9-2026)
holds the check boundary.

| Obligation, and the failure it prevented | Disposition in 3.20 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Never guess a receipt by filename, timestamp, or directory order** (UPDATES; `update_check.py`). Prevented: discovery silently reading the wrong receipt file. | **Preserved, with fixed default.** `update_check.py` defaults `--root` to its own `.director/` directory and `--receipt` to `<root>/install.json`; any explicit `--receipt` is still resolved strictly inside `.director/` without scanning or guessing. | Existing smoke check (`test_behavior_parity.py`): `test_installed_updater_failure_window_preferences_and_manifest_receipt`. Dedicated 3.20 default-arg tests pending parallel test-author run. *(December 17: renamed `test_installed_updater_failures_preferences_and_manifest_receipt` in 3.25.)* |
| **One install record for startup and daily discovery, without separate acceptance receipts** (3.18 fixed record; UPDATES). Prevented: upgraded installations leaving `Update check` pinned to an older receipt while `Check command` moved on, alerting repeatedly about an already-installed version. | **Tightened.** `UPDATES.md` states directly that once `startup_check.py` reports `evidence_matched` with `director_block: unchanged`, `.director/install.json` is the one record for both startup and daily discovery. `update_check.py` fails closed (`CheckError`) before upstream discovery if an explicit `--receipt` differs in SHA from an update-written (`updated_at`) `.director/install.json`. | Dedicated drift-guard and wording tests pending parallel test-author run; not verified on a live upgraded installation. |
| **Preserve pre-3.18 installations whose `install.json` is a fresh-install record while a newer receipt lives under `receipts/`** (backwards compatibility). Prevented: false-positive failures before an installation makes the one-time 3.18+ pointer switch. | **Preserved.** `_check_stale_receipt_pointer` triggers only when `.director/install.json` carries a non-empty `updated_at` string (the 3.18+ update-written marker) and a valid differing `source.sha`. | Dedicated pre-3.18 non-trigger test pending parallel test-author run. |
| **Block a clean/tool-driven swap when a section pointer still reads another record** (3.19 `check-record`). Prevented: `update.py` completing a swap while `Update check` stays pinned to a stale receipt. | **Widened to `Update check`.** `update.py` now emits a blocking, non-overridable `check-record` reason (previously an informational note) when `Update check` names a `--receipt` other than `.director/install.json`. | Dedicated `update.py` `check-record` test pending parallel test-author run. |

**Acceptance-blocking and open for 3.20.**

1. Drafted in the working tree; not committed or published.
2. Dedicated 3.20 unit/fixture tests and full-suite verification are pending the
   parallel test author's run and Project Director acceptance.
3. Not verified on a live upgraded installation.

*Status added later on December 9 (the list above stays as written):* items 1 and 2
are closed. Revision 3.20 was published as commit `3fb76a9` with its dedicated tests
(`test_update_check.py` and the `update.py` tests). Item 3 is partly closed: the
maintainer's own installation was updated to 3.20 (`3fb76a9`) and ran it, with its
`Update check` line on the default record (`python3 .director/update_check.py check`,
no `--receipt`). Still not observed live: the stale-pointer guard firing on a real
installation.

## The installed update tool — December 5, 2026

Starter revision 3.19 adds stage 2 of the swap-out design: an installed
`.director/update.py plan|apply` that does the swap's file work and treats the
incoming revision as data. The maintainer decided stage 2 on December 5, 2026
([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
December 5, stage 2). **Drafted in the working tree on top of committed 3.18; not
committed or published. An independent review returned "accept with fixes"; the fixes
were applied and re-verified by the same reviewer, with a final rework (R1 to R5)
after. Final acceptance is pending the Project Director and the maintainer's push
gate. Design choices marked "awaiting the
maintainer" were judged within the decision's intent by the scoped Director and are
not yet accepted.** [Validation](DESIGN_NOTES.md#the-installed-update-tool-starter-319--december-5-2026)
holds the checks and the measurement.

| Obligation, and the failure it prevented | Disposition in 3.19 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Never run incoming downloaded helper code as an unattended installer** (UPDATES; R11). Prevented: fetched code acting on a project before anyone checked it. | **Preserved.** The tool never imports or runs a file from the staged source; it reads the manifest, `hashes.json`, MIGRATIONS headings, block and payload as bytes. The installed `update.py` runs, and the incoming `update.py` first runs at the next update. The rest of the incoming code runs in the same `apply`: step 9's check runs the newly installed incoming `startup_check.py`, so the rule also rests on provenance: a source is published only for a pinned, clean staged checkout whose pin is on the remote's main (rework row below), so the checker that runs is published code (UPDATES, "The update tool"). *Corrected after review:* the draft said every incoming copy first runs at the next update. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_the_staged_source_is_read_as_data_and_never_run` (each staged Python file would log a canary if run; none is). |
| **Update only from inside the project, with one inert outside exception** (R11 Nov 7, item 1, as narrowed by 3.18). Prevented: outside workers merging into projects and leaving them half updated. | **The exception is live, on a clean plan only.** At the user's request an outside session runs that project's installed `plan`, then `apply` with the plan's hash and no `--allow-` flag; anything else runs in the project's own conversation. *Awaiting the maintainer:* "clean" is stricter than the three decided conditions; it also excludes a removed file left in place, an uncertain held reading, an unpublished source, a check command reading another record, a block outside AGENTS.md or Director text in CLAUDE.md, the START.md route and a downgrade. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_a_clean_plan_applies_checks_and_is_then_already_current`, `test_an_edited_card_is_set_aside_only_with_allow_set_aside_and_needs_review`. Not scripted: the outside session itself. Not run: an outside session updating a real installation. |
| **Search the whole project for a removed or renamed path** (3.18, MIGRATIONS opening; swap step 5). Prevented: a dangling reference, such as the outside tool that recognized installations by a removed stub. | **Mechanized.** The plan counts every line that names such a path and lists each with file, line and text (200 by default, `--max-hits` for more); this listing is the maintainer's correction. A hit makes the plan not clean. *Awaiting the maintainer:* hits in recorded evidence (receipts, requests, sources, the install record) are counted apart and do not gate, since that evidence stays as written. *Re-verification (S5):* `--text` lists every listed hit, then "N more" (`test_s5_text_output_lists_hits_up_to_max_hits_then_says_more`). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_a_removed_published_file_is_deleted_and_every_reference_is_listed`; hits in recorded evidence counted apart: `test_m5_hits_in_recorded_evidence_do_not_gate_the_plan`. |
| **Act on what was reviewed** (the swap's report-then-act order). Prevented: applying a plan that changed after it was read. | **New, mechanical.** `apply` requires the reviewed plan's `plan_sha256`, recomputes the plan and refuses a changed one (exit 3, nothing changed). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_apply_refuses_a_plan_that_differs_from_the_one_read`. |
| **Migration steps travel in the incoming package; a step that needs judgment gets the review** (R11 Nov 21; 3.18 decision 3). | **Preserved and declared.** The manifest's `migrations` list names each MIGRATIONS entry by heading, with `before` or `layout` and `mechanical`; an undeclared entry or unknown key needs judgment. Every start at 3.17 or earlier meets the judgment entry "From 3.17 or earlier", so no start at 3.17 or earlier is clean; a 3.18 installation has no installed `update.py`, so the first tool-driven update is from 3.19 to the next revision (*corrected after review* from "3.18 or later"). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_an_undeclared_or_judgment_migration_keeps_the_plan_from_being_clean`. |
| **One store never gets two writers; held files** (3.18, swap step 3, third review round). | **Preserved; the reading is checked.** *Awaiting the maintainer:* the tool reads the `Request store` line by meaning and cross-checks other writer files and trackers in the project; an uncertain reading makes the plan not clean and `apply` refuses until `--hold` or `--no-hold` settles it. *After review:* that override is itself judgment, making the plan `override-used` (rework row below). This partly closes the "firmer signal" 3.18 left open: still a prose reading, but uncertainty stops instead of guessing. *Re-verification (S1, S3):* writer evidence comes from a full walk of `.director/`; the payload's helpers and the helpers the section names are not writers, and `.director/archive/**` is excluded (`test_s1_naming_the_learning_helper_or_an_archived_writer_holds_nothing`, `test_s3_writer_detection_under_the_installation_survives_a_truncated_scan`). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_an_uncertain_store_reading_is_refused_until_hold_or_no_hold`, `test_the_tool_reads_the_store_line_as_the_fixture_rule_does`, `test_with_no_store_line_config_and_other_writers_decide`, `test_held_helpers_and_store_files_stay_untouched_and_out_of_managed_files`; the second agrees with the 3.18 fixture rule on every `Request store` line shape. |
| **One pinned published SHA; never guess or promote an unpublished SHA** (R11; UPDATES, "The install record"). | **Preserved; reworked after review.** `published` is true only for `--pin`, a staged checkout at that commit with every file the tool reads unchanged, and the pin an ancestor of its remote-tracking `main` where one exists; a checkout with no remote-tracking `main` is judged on the pin and clean tree alone. *Superseded draft, awaiting the maintainer when written:* with `--pin` the record's `published` is true because the caller resolved that SHA on published main in step 1; the tool checks only that the staged checkout is at it, as the installer's transport receipt does. Without `--pin`, published only when the staged HEAD equals the canonical `origin/main`; otherwise the plan is not clean. *Final rework (R1):* every file the tool reads is compared by blob with the pin's tree, `git status` is no longer consulted, and inherited `GIT_*` variables are dropped, so an `assume-unchanged` edit cannot pass as published, and an inherited `GIT_DIR` cannot point the check at another tree (`test_r1_a_hidden_edit_to_a_listed_file_is_not_published`, `test_r1_an_inherited_git_dir_does_not_redirect_the_staged_checks`). **Known limit (R5):** after `--allow-unpublished` the record's `source.sha` names the pin although the bytes are not that commit; `published: false` is the only flag. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_a_clean_plan_applies_checks_and_is_then_already_current` records `published` with `--pin`. After review: `test_b1_a_clean_pinned_checkout_on_published_main_is_published`, `test_b1_a_dirty_or_untracked_staging_tree_is_not_published_even_when_pinned`, `test_b1_an_unrelated_untracked_file_leaves_the_pin_published`, `test_b1_an_unlisted_untracked_payload_file_is_neither_installed_nor_unpublishing`, `test_b1_m7_no_pin_means_not_published`, `test_b1_a_pin_that_is_not_an_ancestor_of_remote_main_is_not_published`. |
| **A failed update restores only its own changes and is not reported finished** (3.18, step 9). | **Preserved for a failed check and, after review, for a stopped run.** `apply` restores and exits 4, or 5 with `restore.left` when someone else changed a file; exit 6 when it stopped on an error or interruption and restored; exit 7 when the restore itself failed, to be finished by hand from the backup's `UPDATE-BACKUP.json` (saved, created and deleted paths). **Open:** no `restore` command for a run that crashes mid-apply; the backup and the restore are then the updater's by hand. *Final rework (R4):* a malformed migration entry or any unexpected error exits 2 with a JSON result (`test_r4_a_malformed_migration_declaration_is_an_input_error`). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_a_failing_check_restores_the_project_byte_for_byte`, `test_a_failed_check_leaves_and_reports_a_file_someone_else_changed`; a stopped run and a failed restore (after review): `test_s7_an_unexpected_exception_mid_replace_restores_with_its_own_exit_code`, `test_s7_a_restore_that_itself_fails_exits_7_and_names_the_backup_manifest`. Not scripted: a killed process. |
| **Changes to how the project's own hook loads the block stay a reviewed integration** (UPDATES, "Startup files"). | **Preserved.** *Awaiting the maintainer:* the tool needs the section in AGENTS.md; a block in another hook file, or Director text in CLAUDE.md, is a `startup-files` reason, and such an installation updates by hand. | Not scripted: the `startup-files` reason. Scripted: `test_a_custom_marker_pair_is_kept_and_everything_outside_the_block_stays` (a project marker pair in AGENTS.md is kept). |
| **An outside swap only where no judgment is needed** (3.18 decision; R11 Nov 7, item 1). Prevented: a judgment call made from outside the project. | **Reworked after review:** `--hold`, `--no-hold` and `--previous-record` are overrides, recorded under `overrides`, and make the plan `override-used`, never clean; `apply` takes them only with `--allow-judgment`, and the outside swap uses none. *Re-verification:* the outside swap does not commit; it leaves the result for the project's Director to review and commit (UPDATES, "Who updates, and when to review"). | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_s4_hold_no_hold_and_previous_record_are_reported_as_overrides`. |
| **An installation on the START.md route keeps its reviewed integration** (R11 Nov 11; 3.18 "From before 3.3"). | **Reworked after review:** `start-route` stops `apply` with no flag to pass; the draft let `--allow-judgment` through. The update is the reviewed move by hand. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_s8_the_start_route_is_not_cleared_by_allow_judgment`. |
| **Follow every rule a revision carries** (migration steps from the incoming package, R11 Nov 21). Prevented: an older tool applying a revision whose manifest says something it cannot read. | **New after review:** an incoming manifest key the installed tool does not know makes the plan `tool-outdated`, which stops `apply`; the update runs by hand under the swap page. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_s9_an_unknown_manifest_key_means_the_tool_is_outdated`. |
| **Search the whole project, product code, data and docs included** (3.18, MIGRATIONS opening). | **Reworked after review:** binary files (a NUL in the first 8 KB) are skipped and listed as not searched; text files are read line by line up to 512 MB, and one past that makes the search incomplete (the draft skipped text past 2 MB). Nested repositories are skipped and listed in a note. **Cost:** a reference inside a nested checkout of the project's own code is not found by the tool. *Final rework (R3):* the project scan runs only when there are removal terms, so a truncated walk gates the plan only then; this supersedes the first rework's rule that truncation gated even with no terms. | Scripted (`test_update_tool.py`, `UpdateToolTests`): `test_s2_a_large_binary_is_excluded_and_a_large_text_file_is_searched`, `test_s6_a_nested_git_checkout_is_excluded_from_the_search`, `test_s3_with_no_removal_terms_the_project_is_not_walked_and_the_plan_stays_clean`, `test_s3_with_removal_terms_a_truncated_walk_keeps_the_plan_from_being_clean`. |
| **A clean swap fits a lighter tier** (3.18, R11 Nov 7 item 2 as narrowed). | **Measured once on a fixture.** A lighter capability tier at high effort completed a clean plan-apply-check-commit in 23.5 seconds, 8 tool calls and about 93,000 tokens. | One run on a disposable fixture: no local edits, no full startup or request capture, no fetch (DESIGN_NOTES). Not comparable like-for-like with the 3.17 rollout's 3 to 11 minutes. |

**Acceptance-blocking and open for 3.19.**

1. Not committed or published. Independently reviewed ("accept with fixes"), fixes
   applied and re-verified, final rework R1 to R5 applied; final acceptance pending
   the Project Director and the maintainer's push gate.
2. The design choices marked "awaiting the maintainer" need the maintainer's ruling.
3. No installation has run the tool, and the first tool-driven update is from 3.19 to
   the next revision (a 3.18 installation has no installed `update.py`); every
   installation at 3.17 or earlier still makes the one-time move with judgment.
4. No `restore` command for a crashed run.
5. The held store reading is still a reading of prose; uncertainty stops it, but a
   confident wrong reading would not.

## Swap-out updates — December 5, 2026

Starter revision 3.18 replaces the update route: the block and every payload file
(apart from a seed and files held for a project's own store or helper) are swapped
whole for published bytes, a locally edited file is set aside and
reported instead of merged, the install record has one fixed path, and project
values move onto the project section's lines and into `.director/LOCAL.md`. The
maintainer decided it on December 5, 2026, after a nine-installation rollout of 3.17
in which each update took 3 to 11 minutes, the required review about 40% of that,
and every review finding came from a hand merge or a hand-written record
([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
December 5). This section is the design-intent disposition against the 3.17 update
route, the previous recommended path. **Decided, and implemented in the working tree
as starter revision 3.18; not committed or published. An independent review returned
"accept with fixes", and the pattern author applied the fixes (rows marked "after
review"); a re-review returned "accept with fixes" again, and its fixes (B1′, F2, F3)
were applied (rows marked "second review round"); a third review did the same (R3-1,
R3-2, rows marked "third review round"). Static, fixture and wording checks
only; no installation has taken it.**
[Validation](DESIGN_NOTES.md#swap-out-updates-starter-318--december-5-2026) holds
the checks and the scenarios not run.

**Active route in 3.18.** The block's table row "discuss or plan a Director Pattern
update" sends a Director to the update-check card and, before planning, to
"UPDATES.md to `END swap page`" (it was "all of UPDATES.md"). The page's eleven steps
read the manifest, `hashes.json` and the applicable MIGRATIONS entries from the
pinned source, and send the reader to a later section only when a step needs it; the
page ends at an `END swap page` line. The oracles below are in `development/tests`,
written for 3.18 by a separate test author and passing on December 5: `test_package.py`
(`PackageBoundaryTests`) and `test_block_route.py` (`InstallAndUpdateTests` and the
wording class `SwapUpdateRevision318Tests`, whose
`test_each_new_wording_check_fails_against_the_3_17_text` requires every new wording
check to fail against the 3.17 text). Fixture tests script file operations on
disposable installations and run no agent.

| Obligation on the 3.17 route, and the failure it prevented | Disposition in 3.18 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Compare baseline, current and incoming, plus the prior upstream; merge the upstream change into an adapted file even when current matches baseline; "never choose the newer file wholesale merely because its hash is unchanged since installation"** (UPDATES, "Compare before replacing"; R11 Oct 17, Nov 2). Prevented: an adaptation carried in an installed baseline silently lost by a whole-file replacement. | **Superseded.** A file is upstream when missing, equal to a hash `hashes.json` lists for its path under any revision, or equal to the install record's hash; anything else is backed up, set aside, replaced and named in the report and the record's `set_aside` (swap step 3; "Set aside a locally edited file"). The 3.17 migration classifies by published hashes alone, because older receipts recorded merged bytes. Adaptations live on section lines and in LOCAL.md, which an update does not open. | Scripted: `test_the_swap_sets_local_edits_aside_and_still_passes_its_check`; `test_frozen_fixtures_are_published_bytes_under_their_revision` (older revisions' bytes are upstream); `test_published_hashes_match_history_and_the_manifest_removed_list` and `test_published_hashes_list_the_current_payload_and_block_bytes`, with `development/starter_hashes.py --check`. Wording: `test_migrations_carry_the_removal_rule_and_the_3_17_entry` (a merged-baseline receipt is ignored). Not run: a real 3.17 installation. **Cost accepted:** a set-aside edit's behavior is gone until moved. |
| **Preserve project context, adapters, authority policy, state, identities and the version-control choice through the comparison** (UPDATES; R11 Oct 21, Oct 23). Prevented: a package replacement erasing project authority or state. | **Preserved, more strongly.** The update leaves every project-owned file alone except where a step or migration entry says otherwise (UPDATES opening); ignore rules change only as a migration entry says or with the owner's authorization ("Pin and inspect"). | Scripted: `test_the_swap_sets_local_edits_aside_and_still_passes_its_check` leaves a project role file that neither list names in place. Not run: a real installation with its own adapters and tracker. |
| **Keep one environment's observations out of PROJECT and loaded instructions at an update, originals in the backup and receipt** (restored December 4; R2 Oct 24). | **Dropped from the update route,** since updates no longer open project-owned files. Kept: a preserved model, roster or host observation is not current authority; a retained host adapter needs a current check; permission and spending policy are never weakened to fit an edit ("Pin and inspect"; "Set aside"). Cleaning PROJECT is the project's own upkeep. | `test_updates_keep_environment_observations_out_of_loaded_instructions` (`test_package.py`) now pins only the sentences that remain. **Open:** an installation that carries such observations keeps them until its own Director cleans them. |
| **"Select the smallest sufficient verification": a trigger table from prose change to structural startup change** (R11 later Oct 23; Nov 15). Prevented: a full audit for a prose change, and an untraced structural change. | **Dropped from the update route.** The swap's checks are fixed: managed files are published bytes, set-aside files reported, applied migrations' checks pass, the check reports `evidence_matched` and `director_block: unchanged`, review where required ("Fresh host trials"). Published structural changes are the maintainers' to trial; a project's own hook stays a reviewed integration under "Startup files". The already-current row is now step 1's stop. | Wording: `test_updates_opens_with_the_swap_before_any_reference_section`. Not run: a same-revision update reporting and stopping. |
| **"Update an installed block": replace between the markers byte for byte, a project's own marker pair in place of the first and last lines, one marker pair, project wording in an edited block moved to the section** (R11 Nov 13). | **Preserved, folded into swap step 6.** After the one-time 3.17 switch, the section is left whole (no `--receipt` edit). A block that matches no published block hash and not the record's is set aside like a file. Measuring against the host's cap moved to "Startup files". | Scripted: `test_a_3_3_installation_updates_its_block_and_keeps_the_section_and_markers` (3.3 to 3.18 through the swap, standard and custom markers, nothing set aside); `test_the_swap_sets_local_edits_aside_and_still_passes_its_check` (an edited block set aside, its bytes in the backup). |
| **Write the receipt with new baselines and point the section's `--receipt` paths at it before the check; keep update history in receipts, not PROJECT** (UPDATES; R11 Nov 11, Nov 13, Dec 3, Dec 4). Prevented: an updater that did not know where the pointer lived, history in startup files, and a project that looks adopted when it is not. | **Superseded by the fixed record.** Step 8 replaces `.director/install.json` whole (source, revisions, managed hashes, block hash, `set_aside`, backup); step 9 runs the check, which reads it by default; a failure keeps the previous record and is not reported finished. After the one-time 3.17 switch, no pointer is edited; *second review round (F2):* the switch sets the `Update check` line's `--receipt` to `.director/install.json` even where that line names the project's own helper, which keeps its path, since a helper left on the old receipt would show "update available" permanently. The ban on history in startup files stands; older receipts are left as written. Rollback refuses an update-written record. | Scripted: `test_the_check_and_update_check_read_an_update_written_install_record`, `test_a_fresh_install_records_published_block_and_payload_hashes`, `test_rollback_refuses_an_update_written_record`. Wording: `test_install_record_format_is_documented_once_and_matches_what_the_check_reads`. A failing check leaving the previous record: `test_a_failed_check_restores_only_what_the_update_wrote`, `test_a_failed_check_puts_back_the_old_checker_and_the_deleted_stub_of_a_3_3_install`. Second review round (F2): `test_the_swap_holds_update_check_when_the_update_check_line_names_another_helper` (rewritten from a pin of the opposite) and `test_the_swap_reads_section_lines_by_meaning_not_exact_label`. |
| **An update is performed only from inside the project** (R11 Nov 7, item 1). Prevented: outside workers merging into projects and leaving them half updated. | **Preserved as the default, with one exception, inert.** At the user's request an outside session may run the swap where the project's installed `.director/update.py plan` is clean (nothing to set aside, no judgment migration, no store or schema change); otherwise the update runs in the project's own conversation ("Who updates, and when to review"). No revision installs `update.py` (stage 2, decided, not implemented) *(later: 3.19)*. | Wording: `test_updates_opens_with_the_swap_before_any_reference_section` and the card pins. Not run: an outside session refusing to swap where `update.py` is absent. |
| **A required strong-tier independent review on every update; an ordinary update fits a lighter tier** (R11 Nov 7, item 2). Prevented: a wrong merge or adaptation call reaching the project. | **Narrowed.** The review is required only when a file was set aside, anything was merged, a migration needed judgment, or the store or schema changed (step 10). The lighter tier stays for a clean swap; the strong tier at high effort for the four cases. | Wording only. Not run: a clean swap finishing without review; a set-aside bringing one. |
| **Read all of UPDATES before planning any update** (block table; update-check card; R11 Nov 7). Prevented: a Director planning from part of the guide. | **Narrowed to the swap page and each section it sends the reader to.** The page ends "Stop here when every step went cleanly" and an `END swap page` line, which the block's row names ("UPDATES.md to `END swap page`"), so a complete read has a visible end; every case that needs more names its section. | Wording: `test_updates_opens_with_the_swap_before_any_reference_section`. Not run: a Director reading to the end line and stopping there. |
| **Migration steps from the incoming package, read at the pin; a stub removal searches project-owned text** (R11 Nov 21; MIGRATIONS "From before 3.16"). Prevented: a skipped revision's step lost, and a dangling reference to a removed file. | **Preserved and widened.** Step 1 reads the entries; each says where its steps fall. Every removal or rename searches the whole project, product code, tests, data, docs, comments and role files included (step 5; MIGRATIONS opening). Outside tools key on the marked block, present in every installation; `.director/install.json` is a secondary signal, since a generated project writes a setup receipt instead (`pattern/README.md`; after review, narrowing the same-day pairing of the two). The manifest's `removed` list makes deletion data; after review, a removed path with project bytes stays in place and is reported until its owner moves the content, and `state.py` left the list. | Wording: `test_migrations_carry_the_removal_rule_and_the_3_17_entry`; scripted: `test_installer_rejects_an_unsafe_or_overlapping_removed_list`, `test_a_removed_path_with_project_bytes_stays_in_place_and_is_reported`. Not mechanically testable: the search finding a reference in a script or test. **Field case:** the 3.16 removal missed an outside tool that recognized installations by `.director/START.md`. |
| **An edited pattern file carried project configuration** (no rule; the practice the 3.17 route merged around). | **New: the section's `Update check` and `Learning command` lines, LOCAL.md for project rules, and manuals that defer to the section.** "From 3.17 or earlier: move local edits out, then replace" moves each edit once; anything unclear is set aside. | Wording: `test_manuals_take_project_values_from_the_section`, `test_migrations_carry_the_removal_rule_and_the_3_17_entry`. Not run on any installation. |
| **Automatic mode authorizes a compatible update, never a move or migration that asks for the owner** (R11 Oct 23, Nov 11). | **Preserved; scope restated.** It authorizes the swap at the pinned SHA, set-aside files included; it applies the 3.17 migration unattended only when every file and the block match a published hash. | Wording: `test_migrations_carry_the_removal_rule_and_the_3_17_entry`. |
| **Carry the review policy and project identity across an update** (R18's learning-review policy; R11 Oct 21 identity). Prevented: a project's review cadence or identity reset by an update. | **Preserved, with a fallback added after a test found the gap.** `review_policy` and `project_id` come from the record the check read, otherwise from the existing `.director/install.json`, read before step 8 replaces it; with neither, the default applies. Receipts written by earlier updates lacked `review_policy`. | Scripted: `test_the_swap_carries_review_policy_from_the_old_install_record_when_the_receipt_lacks_it`. |
| **Preserve the project's version-control choices, including ignored files** (R14; R11 Nov 21). Prevented: private material becoming trackable, or a deliberate ignore choice overwritten. | **Preserved by a seed, after review.** `.director/.gitignore` is in the manifest's `seed` list: installed when missing, then the project's, never replaced or classified; a revision that needs a new rule appends it where absent through a MIGRATIONS entry. *Superseded within the day:* the draft moved a set-aside ignore rule unchanged into the root ignore file, where rules anchored to `.director/` stopped matching and `git check-ignore` showed private store paths becoming trackable. | Scripted: `test_the_seed_ignore_file_is_installed_when_missing_and_never_replaced`; wording: `test_seeds_stay_the_projects_and_the_store_keeps_one_writer`. |
| **Privacy continuity across the record move: receipts "follow the project's existing privacy/version-control choice"** (the 3.17 guide's receipts rule; R14; the recorded privacy warning and its delivery). Prevented: private evidence becoming trackable, or a project's privacy warning lost or repeated. | **Changed in the second review round (F3).** `version_control` (the privacy due-warning and its recorded delivery) is carried forward like `review_policy` and `project_id`: from the record the check read, otherwise from the old `install.json` (UPDATES, "The install record and published hashes"; MIGRATIONS "Switch the pointers once"). The receipts rule no longer holds by location, since the record left `receipts/`: the 3.17 entry reports when the project ignores `receipts/` while `.director/install.json` is Git-eligible (`git check-ignore`) and changes no rule, so tracking the record is the owner's decision (MIGRATIONS, "Ignore rules"). | Scripted, the carry: `test_version_control_survives_the_swap`. The ignore-rule report: wording, not pinned by a test. Not run: a real installation that ignores `receipts/`. |
| **One canonical store; an existing tracker keeps its workflow and never acquires the bundled backend as an update side effect** (R3, R6; UPDATES). Prevented: a second writer on a canonical store. | **Preserved, made mechanical by held files after review.** Swap step 3 first reads the section's `Request store`, `Learning command` and `Update check` lines and the config. Held, and only these: the bundled store files when `Request store` names another store, another writer for it (a helper other than `.director/requests.py`) or manuals in place of the bundled ones; naming the bundled store, its helper, config or manuals, a project rule, an extra manual or an archived old tracker holds nothing; with no `Request store` line they are not held when `.director/config.json` declares the bundled store and no other writer or tracker is found, and otherwise are held and reported (*third review round, R3-1 and R3-2*). History: *second review round, B1′,* reversed the round-4 trigger (held only when the line named another store), because most real lines name the same native store with a project writer and on a scratch copy it held nothing and gave that store two writers; B1′ held unless the line named only the bundled store. *Third review round:* that strict rule held the store files in every real installation, those running the bundled writer included, so none would get bundled-store updates, and read literally it held everything where no line exists; R3-1 reverses it while still holding for "another writer"; `canonical_learning.py` when `Learning command` names another helper; `update_check.py` when `Update check` does. A held file is never installed, replaced or set aside, is listed in the record's `held` and left out of `managed_files`. *Found by:* on a scratch copy, the draft swap put the bundled writer beside a project's own store and overwrote its store manuals. *D1, narrowed after a fixture test:* the round-4 text also held any payload path a section command named with unpublished bytes, which would have held an edited `startup_check.py` (named in every check command) and left the check without a baseline; now naming a path holds nothing, and a file the check hashes is never held. **Tradeoff:** a bounded exception to "every payload file is engine"; a held copy can go stale, visible only in `held`. Under R3-1, "anything else holds" became "only a named alternative holds": the trigger is a judgment reading of a prose line, wrong in either direction if misread, and the later update tool needs a firmer signal (open for stage 2). | Scripted: `test_the_swap_holds_the_store_files_and_learning_helper_the_section_names_elsewhere`, `test_the_swap_holds_update_check_when_the_update_check_line_names_another_helper`, `test_an_edited_check_file_is_set_aside_and_replaced_never_held`; second and third review rounds: `test_the_request_store_line_holds_the_store_files_unless_it_names_only_the_bundled_store` (real line shapes; cases (g) and (h) with no line); wording: `test_seeds_stay_the_projects_and_the_store_keeps_one_writer`. Not run: a native-tracker installation updated by an agent. |
| **Readers of the old receipt pointer** (no rule; scripts, tests and sync checks that read older receipts or a pointer file for the installed revision). | **New, in the 3.17 migration:** the whole-project search finds them and repoints each to `.director/install.json` (`source.sha`, `starter_revision`) or reports it; older receipts and pointer files stay as written. | Wording only. Not mechanically testable from here. |
| **Guard-file drift shown at the check** (R9 Nov 2 snapshots; R11 Dec 3: a changed guard is reported, not failed). | **Weakened, a reviewable consequence, not separately decided.** The install record holds no guard snapshots, so on it the check reports each `--guard` file as `not_recorded`; nothing that blocked before passes, but the "changed since the last update" signal is gone. Accepted because guards are project-owned and change legitimately. | None. The independent reviewer and the scoped Director judged it acceptable; **awaiting the maintainer's ratification.** |
| **Restore only the update's own edits; preserve intervening changes** (the 3.17 guide's "Validate and record"). | **Restored after review.** A failed check deletes files the update created that still hold its bytes, puts back the previous `install.json` (or deletes it when there was none, a second-round correction), restores changed files that still hold its bytes, and leaves and reports a file someone else changed meanwhile; step 2 notes files to be created. *D2, after a fixture test:* it also puts back each file the update deleted whose path is still absent, since a 3.3-era installation's own checker blocks without its stubs. | Scripted: `test_a_failed_check_restores_only_what_the_update_wrote`, `test_a_failed_check_puts_back_the_old_checker_and_the_deleted_stub_of_a_3_3_install`. |
| **An installation that keeps the START.md route by a reviewed decision keeps its own files** (R11 Nov 11). | **Preserved, after review:** it does not take the swap; each of its updates stays a reviewed integration under its owner (MIGRATIONS, "From before 3.3"). | Wording only. |
| **Leave the Git index alone; disposable fixtures only; identify mode, tracker and adapters first; carry known verification gaps; an unaccepted baseline or unrun required check keeps its gate** (the 3.17 guide's "Validate and record" and discovery text). | **Restored after review;** the draft had dropped them. The index and history change only under the project's own commit rules, staging the update's files by path (step 11); helpers run only in disposable fixtures (step 9); step 3 identifies the mode, tracker and adapters; the report carries open gaps with their limits; discovery keeps the gate. Step 1 also fetches the history an applicable entry needs and takes the starting revision from the record the check reads, otherwise `install.json`. | Scripted for the starting revision: `test_the_swap_starts_from_the_receipt_the_check_reads_with_or_without_an_install_record`; the rest wording only. |
| **Project text that restates a superseded pattern rule** (no rule; the meaning conflict a byte swap cannot see). | **New:** the updater reports it to the Director with file and line, and neither keeps it silently nor rewrites it (swap page). | Not mechanically testable. |

**Acceptance-blocking and open for 3.18.**

1. Not committed or published *(later: committed as `dc6fa84`, not pushed)*. The independent review returned "accept with fixes";
   the fixes, and D1 and D2 found afterwards by fixture tests, were applied in the
   working tree. The re-review returned "accept with fixes" (B1′ blocking, F2 and F3
   to fix), and a third review did too (R3-1, R3-2); those fixes were applied, and
   their acceptance rests with the scoped Director and the maintainer.
2. No installation has taken 3.18 or made the one-time move, and no fresh host trial
   has run.
3. Stage 2 (`update.py`) is decided and not implemented, so the outside swap cannot
   fire *(later: 3.19)*; stage 3 (a physical engine folder, an uninstall command) is open.
4. A set-aside edit's behavior is lost until moved, and meaning conflicts depend on
   an updater noticing them.
5. Guard drift is no longer shown on the new record (the guard row above); awaiting
   the maintainer's ratification.
6. Verified by fixture and wording checks only: on the rationale author's run after the second review round `development/tests` passed 336 tests and the site's 18; final counts after the third round are pending the scoped Director's run. No agent has run a
   3.18 update.

The dated rows below that describe the three-way comparison, the receipt pointer,
the verification table or the required review on every update carry a December 5
note where the statement is now superseded, and are otherwise kept as written.

## The look-back asks what won and what the user fixed — December 5, 2026

Starter revision 3.17 changes the knowledge card's "Look back on the work" and the
staffing card's brief bullet, after a second field report from the adopting video
project behind the [November 13 triage](#field-report-triage--november-13-2026): a
retro briefed from the card's two questions, with no retro role on the project's
roster, audited process cost and missed a competition and what won, and the user's
hand fixes. Its report was a file in the project's notes folder, but it did not open
with what it found; the user, asked to decide its proposals within minutes, had not
read it all and could not tell what it had found. The sources it skipped were named
only at the end. This repository's Project Director decided the change on December 5,
2026 ([R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop),
December 5). This section is the design-intent disposition against the November 13
look-back, the previous recommended path. **Decided, and implemented as starter
revision 3.17. Independently reviewed on December 5 ("accept with fixes"; all eight
findings applied, see the
[validation notes](DESIGN_NOTES.md#the-look-back-asks-what-won-and-what-the-user-fixed-starter-317--december-5-2026)).
Static tests only. No live retro has run, and no behavior here is verified.**

**Active route in 3.17.** Unchanged: the block's table row "close an outcome, or hold
or brief a retro" sends the Director to the knowledge card; the staffing card's brief
fields apply at dispatch. New on that route: a delegated look-back's brief starts from
the roster's retro role, if any, so the Director reads that role's file before
briefing. The block is unchanged.

| Obligation in the November 13 look-back, and the failure it prevented | Disposition in 3.17 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Two questions of this conversation's work, not of all history: work briefed more than once or rebuilt with no roster role; steps, records or rules that cost more than they return or could merge** (R18 Nov 13). Prevented: recurring work and costly steps never questioned unless something failed. | **Preserved verbatim and extended.** Both questions stand word for word as the "process cost" pair. Two questions about the work join them: what we did more than one way, what won and by whose call; what the user had to fix or redo by hand. **Scope reworded:** asked "of the work being looked back on, not of all history". "Not of all history" stays as the bound; "this conversation held" is dropped because work run in other sessions or on another host would fall outside it, against the card's rule to name unread sources. | `test_knowledge_card_looks_back_with_four_questions_from_the_retro_role` (`FieldReportDecember5Tests`, `development/tests/test_block_route.py`) pins both pairs, the scope phrase and the absence of "ask two questions". Live, not run: a retro after a three-way competition reports options, winner and whose call; a look-back over work run mostly elsewhere treats it as in scope. |
| **Each supported answer is one ❓ proposal; a proposal changes nothing until the user decides; an accepted one becomes a request for the owning maintainer; a new role is registered before use; a step from a user rule, an authority gate or required independent review stays unless the user changes it; no automatic role** (R18 Nov 13). Prevented: a Director that adds a role or cuts a step on its own. | **Preserved, and narrowed to answers that call for a change.** "Bring the user each supported answer that calls for a change as one ❓ proposal"; an answer that calls for no change is reported, not proposed, so four questions do not multiply the decisions. A third kind joins: a change to the role or step that should carry a winner forward or catch what the user fixed; it too changes nothing until the user decides. The kept-step sentence and the decide-and-register sentence are unchanged in meaning. | Same test: the three-kind ❓ sentence and the decide-and-register sentence, once each. Known-bad, not run: a Director that edits a role or step on its own; a report that puts every answer to the user as a decision. |
| **"One repeat is a candidate, not a department: say how thin the evidence is"; propose nothing when nothing recurred and every step earned its cost** (R18 Nov 13, chosen over a count threshold). Prevented: a department proposed on one occurrence. | **Narrowed to a new role; propose-nothing guard preserved.** "For a new role, one repeat is a candidate"; "a comparison's result or a hand fix is reported even if it happened once", which does not make one occurrence enough for a role; "Propose nothing when no answer calls for a change." | Same test: the three sentences, once each, and "propose nothing when nothing recurred" absent. Live, not run. |
| **A delegated look-back carries both questions in its brief; the staffing card's brief puts them in every retro or look-back brief** (R18 Nov 13). Prevented: a delegated retro briefed without the questions. | **Extended.** "A delegated look-back's brief starts from the roster's retro role, if any, and carries these questions." The staffing bullet uses the same terms: a retro or look-back brief starts from the roster's retro role, if any, and carries the knowledge card's look-back questions. | Same test: the delegation sentence opening its own paragraph, and the staffing bullet once. Live, not run: a project with a retro role gets a brief that starts from it. **Open:** a retro role held only in a project's template, not on its roster, is not reached; in the field case the role reached the roster only after the retro ran. |
| **Keep the answers where the project keeps findings the user reads back, not only in chat** (R18 Nov 13). Prevented: a process answer given once in chat and never found again. | **Preserved, with the report's opening added.** "Keep the answers in a report where the project keeps findings the user reads back; a chat summary alone does not keep them." New: "The report opens with what the four questions found, then names the sources it did not read and why." In the field case a findable report already existed; what was missing was an opening the user could read for the findings, and the unread sources came only at the end. Where the report lives stays the project's. | Same test: the report sentence and the opening sentence, once each. Live, not run: a report that opens with its findings, then its unread sources; a chat-only summary fails. |
| **Residual risk accepted November 13: the look-back is on a card read only at the table's trigger.** | **Unchanged.** A delegated look-back now also depends on the Director reading the role file it starts from, and on the host delivering it to the worker. | None static. A live retro is the oracle. |

**Acceptance-blocking and open for 3.17.** No live retro has run. Whether a Director
opens the card at the trigger, and whether a host delivers a role file to a delegated
worker, are unproven. An independent review on December 5 returned "accept with
fixes"; all eight of its findings were applied, and the
[validation notes](DESIGN_NOTES.md#the-look-back-asks-what-won-and-what-the-user-fixed-starter-317--december-5-2026)
record them and the test runs. The maintainer's acceptance and publication are
pending. No installed project has taken 3.17.

## Only the current pattern in the tree — December 4, 2026

Starter revision 3.16 removes the engine layout from the tree, removes the two
redirect stubs from the starter, and moves every step that depends on the revision
an installation comes from into `pattern/starter/MIGRATIONS.md`. The maintainer
decided both parts on December 4, 2026 ([R8](RATIONALE.md#r8--separate-the-installed-method-from-its-workshop), December 4). This section is the
design-intent disposition against what the tree carried at commit `d6bf26c`: the
engine layout as a selectable route, and the 3.15 starter. Under the maintainer
rules, removing what is only history from installed text needs no disposition, and
a sentence that carries a rule, gate or warning is not history; the rows below
cover what changed and what the independent review had restored. **Decided, and
implemented as starter revision 3.16. Static and scripted checks only. No host trial
has run, and no behavior here is verified.**
[Validation](DESIGN_NOTES.md#only-the-current-pattern-in-the-tree-starter-316--december-4-2026)
holds the checks, the independent review and the scenarios not run.

**Active route in 3.16.** Unchanged from 3.15 on the block route: the host loads
AGENTS.md, its marked block carries the standing rules, and the table sends a
Director to the cards and manuals. Planning an update still begins with all of
UPDATES.md, which says to read MIGRATIONS.md from the same pinned incoming source
before comparing or applying files. No shipped text names START.md or DIRECTOR.md.

| Obligation at `d6bf26c`, and the failure it prevented | Disposition in 3.16 and where it lives | Oracle and claim boundary |
|---|---|---|
| **The engine layout stays installable and updatable beside the starter** (R8 Nov 1; R16; R18 Oct 30 and Nov 4: an existing or deliberately chosen v1 installation keeps its selected route; "do not copy starter 3 over an existing v1 installation"). Prevented: a deliberate v1 choice sent to the starter, or an existing installation silently migrated or overwritten. | **Superseded, December 4, by the maintainer's decision; the guard against overwriting is kept as a stop.** The layout, its guides, manifest, helpers and tests are removed; commit `d6bf26c` is the archive. MIGRATIONS.md's first entry, the root README, `pattern/README.md` and `pattern/INSTALL.md` say that a starter revision is not an update for a project with `.director/engine/`: stop, do not lay the starter over it, report, the owner decides a reviewed integration, and "stop checking for updates" quiets the notice. The installer refuses a project that has `.director`. *(December 4, 2026 correction, after 3.16 was published: the directory test wrongly stopped starter installations that keep a backend under `.director/engine/tools/`; the engine layout is now identified by its startup route, a hook that reads `.director/PATTERN.md` and no Director block. Found when the maintainer installation updated to 3.16, after the independent review, which did not catch it. No revision bump.)* | `test_migration_notes_stop_an_engine_layout_project` (wording) and, for the correction, `test_a_starter_installation_with_engine_tools_is_not_on_the_engine_layout`. **Open:** there is no conversion route, written or tested. The installed engine guide names none of the files that carry the stop, so no run shows an agent reaching it. Whether such an installation exists outside the maintainer's projects is unknown. |
| **START.md and DIRECTOR.md are rule-free stubs whose recorded hashes the check requires on the block route** (R9 and R10 Nov 11; the November 11 review finding "the block and stubs are enforced by the check"). Prevented: an earlier full START.md, junk or changed text under those names beside the block, unnoticed. | **Replaced, at the same strength for a file that is present.** Neither file ships, and the receipt records no baseline for them. A file left under either name passes only if its SHA-256 equals the shipped stub's, a constant in the checker (the bytes were the same from 3.3 to 3.15); any other bytes, or a symlink, block and name an unfinished update. A missing file blocked before and is now the expected state. The block's own baseline is unchanged. | `test_the_starter_ships_no_start_or_director_file`, `test_an_earlier_startup_file_beside_the_block_blocks_and_a_leftover_stub_does_not` (the review's known-bad cases: a rule appended, the marker added to a full file, the marker mid-sentence), `test_the_checker_knows_the_two_shipped_stubs_by_their_exact_bytes`, `test_no_payload_text_routes_to_the_removed_sections`. Scripted: a 3.15 project with the 3.16 payload passes with the stubs present and with them deleted. |
| **A block that still routes to START.md after the payload is replaced blocks as an unfinished update; a project that kept the START.md route by a reviewed decision still passes** (R9 and R11 Nov 11). Prevented: a badge over a Director with no rules. | **Preserved; gap text changed.** A missing START.md blocks ("which this revision does not ship") and one carrying the stub marker blocks ("which holds no startup rules"). Both are judged before any baseline, so a receipt that records none for START.md gives the same gap. The reviewed START.md route still passes with its own full files. | `test_old_bridge_with_no_full_start_file_is_an_unfinished_update`, `test_earlier_start_route_passes_only_with_its_own_full_startup_files`. |
| **The move to the AGENTS.md block: seven ordered steps, never started by automatic mode, strong-tier work with independent review, receipt written before the check** (UPDATES, "Move to the AGENTS.md block"; R11 Nov 11 and Nov 15). | **Preserved; moved.** MIGRATIONS.md, "From before 3.3: move to the AGENTS.md block", read at the incoming pin during an update. Step 2 now deletes START.md and DIRECTOR.md. The update-check card no longer repeats the automatic-mode sentence; a Director reaches it through UPDATES and the migration notes. *(December 5, 3.18: step 6 now writes the install record `.director/install.json`, which the check reads by default; see the section at the top of this file.)* | `test_migration_notes_document_the_move`; `test_a_3_2_installation_moves_to_the_block_and_keeps_project_content` scripts the steps. Not run: a Director in automatic mode reaching that sentence before it starts the move. |
| **An installation on 3.3 to 3.15 holds two stubs** (new obligation of this revision). | **New.** MIGRATIONS.md, "From before 3.16", in order: repoint project-owned references and remove any `--guard` that names either file; after the payload is replaced, back up and delete each file that is still the exact stub, moving any other text out first; leave both out of the new receipt; run the check last. Automatic mode deletes a stub only when nothing project-owned still points at it. | `test_migration_notes_remove_the_two_redirect_stubs` (wording); the scripted 3.3 update deletes them. No installed project has done it. |
| **An update receipt is written only after every other required check succeeds; only the move and a block update write it before the check** (UPDATES; R11 Nov 7, Nov 11, Nov 13). Prevented: a project that looks adopted when it is not. | **Restated wider, December 4.** The check reads its baselines from the receipt, so any update that changes the block or a file the check hashes writes the receipt and repoints `--receipt` just before the check command, which runs last; a failure then is fixed or rolled back and not reported finished. The rule that the receipt follows every other check stands. *(December 5, 3.18: superseded by the fixed install record, replaced whole by the swap's step 8 just before the check; no `--receipt` path is repointed; see the section at the top of this file.)* | Scripted: the 3.16 payload with the 3.15 receipt blocks on a baseline mismatch and passes with the new receipt. Wording in UPDATES and the "From before 3.16" entry. |
| **Keep one environment's observations (models, rosters, slot counts, host findings) out of PROJECT and loaded instructions at an update, with originals in the backup and receipt; resolve an unclear restriction with the owner before weakening it; validate a retained host adapter before use. When startup loading is restructured, move each specialized instruction unchanged and register it before removing the loaded copy** (UPDATES; R2 Oct 24, "PROJECT is enduring project context"; R10, the oversized-startup upgrade case). | **Preserved.** A first draft removed both as history; the independent review found them and they are restored in UPDATES.md in the present tense. *(December 5, 3.18: the observations cleanup is dropped from the update route, which no longer opens project-owned files; the rules that a preserved observation is not current authority and that restructured startup instructions move unchanged stay in UPDATES; see the section at the top of this file.)* | `test_updates_keep_environment_observations_out_of_loaded_instructions` (wording). The October 24 scenarios stay pending. |
| **Preserve an existing identity roster, cursor and pool** (UPDATES; RECORDS; R16), **and treat a Producer Pattern installation as a separate predecessor package whose store is never migrated** (UPDATES). | **Removed from installed text.** The roster, cursor and pool belonged to the engine layout, and the starter creates none. Producer is a predecessor package, not that layout; its paragraph is removed as a reference to another version. In force without the sentences: the update guide's rules to preserve project-owned context, adapters, state and identities, the installer's refusal of a project with `.producer`, and the store helper's rejection of a store in another format without converting it. | `test_package.py` asserts RECORDS carries no roster or cursor sentence. Not run: an update of a project that still keeps a roster or pool under its own policy. |
| **Startup-set inventory and capability-route checks for the engine** (`development/startup_loading.py`, its review document and six tests; R10 Oct 30). | **Dropped with the engine layout.** They measured and traced engine files only. The starter's read-before-action route is the block's table and the END-line rule (November 11 section below), unchanged. | None for the engine. The October 30 figures stay in the validation notes as measured then. |

**Acceptance-blocking and open for 3.16.** Said plainly:

1. No host trial has run, and no installed project has taken 3.16.
2. A project on the engine layout has a stop instruction and no conversion route
   (first row).
3. The independent review compared the removed wording and two duties were
   restored. The marker test that now guards the author rule cannot judge whether a
   removed sentence carried a rule; that stays a reviewer's question.
4. The rework after the review was checked by the suites and the Director, not
   reviewed again independently.
5. Left for a follow-up: the engine-era helper paths the check and first-use helper
   still accept, the checker's START.md route, the "Legacy flat JSON" and "Producer
   Pattern" error strings, and the frozen 3.2 and 3.3 fixtures.

The dated rows below that name the stubs or v1 paths carry a December 4 note where
the statement is now false, and are otherwise kept as written.

## Legacy v1 engine follows: no SitRep clock — December 4, 2026

On December 4, 2026 the maintainer asked that the legacy v1 engine drop the
five-minute 📋 SitRep clock too, one day after starter revision 3.15 dropped it on
the flat starter ([section below](#sitrep-cadence-retired--december-3-2026)). This
section is the design-intent disposition against the engine's previous text, the
October 27 cadence in `pattern/engine/DIRECTION.md`, `pattern/engine/DIRECTOR.md`,
`pattern/engine/REQUEST_MANAGER.md` and `pattern/README-v1.md`. As on December 3,
each cadence obligation is **superseded by an explicit dated review with its
tradeoff**, not preserved and not silently dropped;
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
(December 4) holds the decision, and its December 3 entry the reasons. **Decided, and
implemented as text in those four files. `starter_revision` stays 3.15, because no
starter payload changed. Static pins written by a separate test author
(`LegacyV1EventDrivenReportingDecember4Tests` in
`development/tests/test_block_route.py`). Independent review: done December 4,
record corrections applied before the commit. No host trial has run on the v1 route
with this text; no behavior here is verified, and no publication is claimed.**
*Later December 4 addition:* the four files and the test class named here were
removed the same day with the rest of the engine layout (starter revision 3.16;
[dated section](#only-the-current-pattern-in-the-tree--december-4-2026), above). The section stays as the record of the last change to that layout;
commit `d6bf26c` holds its text.

**Active route in the v1 engine.** Unchanged: the bootstrap
(`pattern/engine/PATTERN.md`) selects the role definition. Engine DIRECTOR carries
the short rule as part of that definition, and REQUEST_MANAGER points to DIRECTION
for it. PATTERN's "direction" trigger loads DIRECTION before delegation and
held-work supervision; its section "Recover and supervise held work" holds the full
rule, the SitRep coverage and the example. README-v1 is the readable summary, not a
runtime read.

| Obligation in the v1 engine until December 4, and the failure it prevented | Disposition on December 4 and where it lives | Oracle and claim boundary |
|---|---|---|
| **A consolidated report labeled 📋 SitRep about every five minutes, or at the project/user's agreed interval, without waiting to be asked** (DIRECTION; DIRECTOR; README-v1; R17 Oct 27). Prevented: progress updates but no recognizable report, so the user had to ask where things stood. | **Superseded, December 4.** DIRECTION: "While delegated work is outstanding, tell the user (a Request Manager: the Director it reports to) when something changes, without waiting to be asked: a return evaluated, a blocker, a decision or action needed from them, a finish. Answer status when asked. A quiet stretch, or a notification that changes nothing, needs no report, clock or timer." DIRECTOR and README-v1 say the same in brief. Purpose kept ("without waiting to be asked"); mechanism changed from an interval to named events. Tradeoff: December 3's, with no new measurement for the engine. | Static: `test_v1_direction_states_the_event_driven_reporting_rule` and `test_v1_director_request_manager_and_readme_follow_direction`. Live, not run: a return evaluated, a blocker, a needed decision and a finish each reach the user unasked in the turn they occur. Known-bad: the user learns of any of them only by asking. |
| **The first report is due from actual dispatch; each labeled SitRep starts the next interval; ordinary progress and status answers do not reset the due time; an already labeled SitRep needs no duplicate** (DIRECTION; DIRECTOR; README-v1; R17 Oct 27). Prevented: an informative update standing in for the report indefinitely. | **Dropped with the clock, December 4.** Nothing is due, so nothing is timed, reset or duplicated. One change takes ordinary prose. | Static: the same test class asserts that no retired cadence wording remains in the four v1 files. Wording only. |
| **On resume or after interruption, reconcile the last labeled report time and give a report immediately if due or unknown; keep the due time in the compact recovery state** (DIRECTION; DIRECTOR; R17 Oct 27). Prevented: a resumed Director silent about held work, or waiting a fresh full interval. | **Replaced, December 4.** DIRECTION: "On resume or after interruption with work outstanding, say where each stream stands." DIRECTOR: "On resume say where each stream stands." Unconditional, with no timing; the recovery state carries no due time. | Static: the two tests in the first row. Live, not run: a resumed v1 Director with work outstanding names where each stream stands. |
| **A stricter host progress cadence calls for concise updates, not a full SitRep at every host interval; do not add a full block to every reply, return, or status change** (DIRECTION; R9 Oct 19). Prevented: full blocks as noise. | **First clause removed with the clock; second preserved verbatim, December 4.** With no SitRep interval there is nothing for a host's own progress timing to be confused with. | Static: `test_v1_direction_states_the_event_driven_reporting_rule` pins the kept sentence. Live, not run. |
| **Cover all held streams, including quiet or stalled work and returned work awaiting evaluation, with owners and the director's next action; what a SitRep accounts for; the example; 📋 reserved for the heading** (DIRECTION; R9 Oct 17 and 19; R17 Oct 27). Prevented: a stream vanishing from view. | **Preserved in text; trigger changed; weakened for quiet streams.** The coverage sentence, the paragraph on what a SitRep accounts for and the example stay. A SitRep is now used when several streams moved or the user asks. Nothing schedules a look at a quiet or stalled stream. The 📋 bullet says "a situation-report block", no longer "a periodic" one, and "Keep unchanged reports brief" becomes "Keep unchanged streams brief". | Static: `test_v1_direction_states_the_event_driven_reporting_rule` pins the coverage sentence and the 📋 bullet's opening sentence only. Unpinned, as before December 4: the paragraph on what a SitRep accounts for, the example and the sentence reserving 📋 for the block. Live, not run: "where are we?" gets every held stream, the stalled one included. **Known open, acceptance-relevant:** a worker that never returns, with a silent user, brings no turn. The engine never armed a timer, so this case had no answer in v1 before either; it is now stated, not solved. |
| **A Request Manager keeps proactive 📋 SitRep reporting under DIRECTION** (REQUEST_MANAGER). | **Replaced, December 4.** "Follow DIRECTION for reporting changes, the labeled **📋 SitRep** and the host's continuation limits." DIRECTION names whom it tells: the Director it reports to. | Static: `test_v1_director_request_manager_and_readme_follow_direction`. Wording only; no Request Manager has been observed on this text. |
| **Before each dispatch, name the dependency or exclusive resource behind any serial dispatch in the next SitRep** (DIRECTION; R15 Oct 23). Prevented: serial dispatch with no stated reason. | **Preserved; reworded, December 4.** "state it in your next report". No SitRep is scheduled, so the reason goes in whatever the Director reports next. | Static: the new phrase is not pinned. Live scenario pending since October 23, not run. |

**Acceptance-blocking and open.** Said plainly:

1. No host trial has run on the v1 route with this text. Nothing shows that a v1
   Director or Request Manager reports changes unasked without a clock.
2. The silent stall is an accepted, open risk on the engine as on the starter.
3. Independent review was done on December 4, 2026; it is no longer open. It read
   the whole change, ran the development suite (330 tests, OK) and the site tests (17
   of 17), confirmed that the new tests fail on the previous text, found the runtime
   text and the tests sound, and asked for corrections to this record, which were
   applied before the commit.
4. `starter_revision` is unchanged, so the daily check raises no notice for it. An
   installed v1 project keeps its adopted five-minute text until its next update;
   no v1 installation has updated to this text. Project-owned instructions that set
   their own interval are untouched.
5. The engine's five-minute cadence was never verified live: the October 27 runtime
   observations did not run long enough
   ([validation](DESIGN_NOTES.md#active-supervision-recovery-and-traceability--october-27-2026)).
   Its cadence scenarios are retired with no recorded run.

The dated rows and notes below that say the v1 engine keeps the five-minute SitRep,
or that whether it follows is open, carry a December 4 note and are otherwise kept as
written.
[Validation](DESIGN_NOTES.md#the-legacy-v1-engine-reports-on-change-too--december-4-2026)
holds the checks and the scenarios not run.

## SitRep cadence retired — December 3, 2026

Starter revision 3.15 removes the five-minute 📋 SitRep clock and its timer. The
maintainer decided it on December 1, 2026 and confirmed it on December 3. This
section is the design-intent disposition against the previous recommended path,
3.14's duty 6, Recovery step 4, Summaries rule and supervision card. Each obligation
below is **superseded by an explicit dated review with its tradeoff**, not preserved
and not silently dropped;
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
(December 3) holds the reasons, the field observations and the reversal of November
7's rejection of reporting "only at meaningful changes or on request". **Decided,
implemented as starter revision 3.15 and published on `main` with the commit that
carries this section, with static pins written by a separate test author
(`EventDrivenReportingDecember3Tests` in `development/tests/test_block_route.py`).
Independent review: done December 3, before publication, findings applied. Fresh host
trials: pending, none run; no behavior here is verified.**

**Active route in 3.15.** Unchanged from 3.3: the host loads AGENTS.md; its marked
block carries duty 6, the Recovery steps and the Summaries rule on every turn; the
table row "supervise delegated work, evaluate a return, or end a turn with work out"
sends a Director to `cards/supervision.md`. The replacement mechanism's core, duty
6, is standing text. The SitRep coverage rule, shape and example stay behind the
card.

| Obligation on the 3.14 route, and the failure it prevented | Disposition in 3.15 and where it lives | Oracle and claim boundary |
|---|---|---|
| **A labeled 📋 SitRep about every five minutes from dispatch while work is out** (duty 6; card; R17 Oct 27). Prevented: progress updates but no recognizable report, so the user had to ask where things stood. | **Superseded, December 3.** Replacement: duty 6, "While delegated work is out, tell the user (a child Director: your parent) when something changes, so they need not ask: a return evaluated, a blocker, a decision needed, a finish. Answer status when asked. A quiet stretch needs no report, clock or timer." The card repeats it and adds that no clock runs. Purpose kept ("so they need not ask"); mechanism changed from an interval to named events. Tradeoff: the measured cost of the clock against the risk in the third row. Two separate field observations, not generalized: on one host (December 1) the five-minute timer outlasted the host's prompt-cache lifetime, so all 11 of 11 timer wakes in a measured session re-read the Director's context uncached; on another host (December 3) the re-reads were cached, yet each quiet report was still a full Director turn over the whole context, with about a dozen "no change" reports among 111 Director turns and about 21M cached tokens re-read across the session. Also observed: child Directors' reports nobody read. | Static: `test_duty_6_tells_the_user_or_the_parent_when_something_changes`; the duty 6 line in `test_ten_standing_duties_keep_the_delegation_request_and_fallback` moves to the new sentence. Live, not run: a return evaluated, a blocker, a needed decision and a finish each reach the user unasked in the turn they occur. Known-bad: the user learns of any of them only by asking. |
| **Check each turn whether one is due, with host timestamps or a clock check; note each SitRep's time; ordinary progress and notification replies neither reset nor replace it; one line per stream when nothing changed; no-time-source fallback** (card; R17 Nov 7). Prevented: ~46 hours of notification turns with no labeled report. | **Dropped with the clock, December 3.** Nothing is due, so nothing is checked, noted or reset. A notification that changes nothing gets no report. November 7's rejection of reporting "only at meaningful changes or on request" is **reversed**, on the cost evidence above; the objection itself (the user may have to ask) is not shown wrong and is carried as the open risk. | Static: `test_a_quiet_stretch_needs_no_report_clock_or_timer`, the inversion of the retired `test_a_quiet_stretch_does_not_pause_the_sitrep_cadence`, asserts the new sentences and that no cadence, clock or timer wording remains in the shipped block, section template, guides or cards, with the frozen 3.3 text as known-bad input; `test_a_3_3_installation_that_updates_its_block_carries_no_sitrep_cadence` and `test_a_3_2_installation_that_moves_to_the_block_carries_no_sitrep_cadence` script it through an update and a move; in `development/tests/test_package.py`, `test_flat_sitrep_checks_due_each_turn_and_suggests_a_shape` becomes `test_flat_status_reporting_follows_changes_and_sitrep_is_a_suggested_shape`. Live, not run: over a long notification-driven session, each real change is reported unasked and unchanged notifications are not. |
| **A quiet stretch does not pause the cadence: arm a supported background timer or wait** (card; R17 Nov 13). Prevented: with no return and no user message, no turn comes, so no report and no look at a stalled stream. | **Superseded, December 3; the failure it prevented is now an accepted, open risk.** The card says "no timer or wait is set just to send one". What remains for a silent stall: supported event or message waits "bounded for host limits", and the user's question. | `test_a_quiet_stretch_needs_no_report_clock_or_timer`. **Known open, acceptance-relevant:** a worker that never returns, with a silent user, brings no turn. Not solved; no oracle passes it. |
| **After a break, one prompt SitRep only if one is overdue or its time is unknown, then time the next from it** (Recovery step 4; card; R17 Nov 7 and Nov 11). Prevented: a resumed Director silent about held work, or a report on every turn after a break. | **Replaced, December 3.** Step 4: the "Re-entered: N requests held; N others open; N workers out" line, then "With work out, say where each stream stands." Unconditional, in the re-entry reply, with no timing. | Static: `test_recovery_steps_live_in_the_block_not_on_a_card`, moved to the new clause. Live, not run on 3.15: a re-entry reply with work out names where each stream stands. The single 3.3 in-flight observation (no SitRep in the re-entry reply) was of the earlier text. |
| **A summary carries the last SitRep time across a break** (Summaries rule; new in 3.3). | **Dropped, December 3.** Nothing is timed from it. The rule still carries role, opt-out, whom you report to, open request IDs, each live worker's emoji Name, handle and task, pending ❓ and 🖐️ items and the repeat-startup next step. | Static: `test_summaries_carry_role_work_and_the_reentry_next_step`, moved to the new sentence. Whether a host's summarizer follows the rule is unobserved, as before. |
| **Cover every held stream, including quiet, stalled or returned-but-unevaluated work; suggested shape; example; 📋 reserved for the heading** (card; R9 Oct 17 and 19; R17 Nov 7). Prevented: a stream vanishing from view; full blocks as noise. | **Preserved in text; trigger changed; weakened for quiet streams.** The card keeps the coverage sentence, the Done · In progress · Waiting on you · Next shape and the example (its heading without a clock time). A SitRep is now sent when several streams moved or the user asks; one change takes ordinary prose. Nothing schedules a look at a quiet or stalled stream. | Static: `test_sitrep_stays_the_heading_for_a_fuller_status_report` and `test_flat_status_reporting_follows_changes_and_sitrep_is_a_suggested_shape`. Live, not run: "where are we?" gets every held stream, the stalled one included; a report that omits a held stream or hides a ❓ or 🖐️ item fails. |
| **A scoped child Director follows the Directors-only duties, so it kept the cadence too** (role gate; duty 6). | **Replaced, December 3.** Duty 6 and the card: a child Director reports changes to its parent, not on a schedule. | Wording only. No child Director has been observed on 3.15. |
| **Supported waits "must leave both cadences usable"; waits "bounded for host limits and required progress cadence"** (card). | **Narrowed, December 3.** The first clause is removed with the cadence; the second is bounded "for host limits" only. "Waits instead of polling" stays. The card's sentence that stricter host progress updates stay concise and separate is removed with the cadence. | Wording only. |
| **Resume or rework existing owners when possible** (card; R17 Oct 27; Recovery step 3). Prevented: duplicated running work; rework sent to a stranger. | **Preserved; narrowed by awareness, December 3.** The card adds: "Resume an existing worker to rework or continue its own result; an unrelated addition usually goes to a fresh worker with a small brief, since resuming rebuilds the old worker's whole context." Field: late resumes of a large-context worker each rebuilt hundreds of thousands of tokens. | `test_resume_reworks_a_workers_own_result_and_an_unrelated_addition_goes_to_a_fresh_worker` (wording). Not run: an unrelated addition briefed to a fresh worker; rework still returned to its owner by handle. |
| **Update the project's source pointer to the successful receipt** (UPDATES; R11). Field: the guide did not say where the pointer lives, and the maintainer's own early rollout tooling appended dated history to PROJECT.md in some installations. | **Clarified, December 3.** UPDATES names the pointer (the `--receipt` path in the project section's check and update-check commands, plus any pointer file the project keeps) and says to replace the old value and leave update history in the receipts, not in PROJECT.md or another startup-read file. No migration note; cleanup is each project's own ([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state), December 3). *(December 5, 3.18: superseded; an update replaces the fixed install record `.director/install.json` and edits no pointer; the ban on history in startup files stands; see the section at the top of this file.)* | `test_update_guide_says_where_the_source_pointer_lives_and_keeps_history_in_receipts` (wording); the scripted 3.3 update above checks that the old `--receipt` value is replaced, not kept beside the new one. No installed update on 3.15 has run. |

**Acceptance-blocking and open for 3.15.** Said plainly:

1. Independent review was done on December 3, before publication, and its findings
   were applied; it is no longer open.
2. No fresh host trial has run. Nothing shows that a Director reports changes unasked
   without a clock, which is the purpose the cadence served.
3. The silent stall (third row) is an accepted, open risk, not a solved case.
4. The coverage rule for quiet and stalled streams is reached only when a SitRep is
   sent, and it sits behind a card whose read after a compaction was skipped in one
   of three earlier sessions.
5. Closed on December 4 for the engine: the legacy v1 engine follows and no longer
   keeps the five-minute labeled SitRep
   ([dated section](#legacy-v1-engine-follows-no-sitrep-clock--december-4-2026)).
   When this list was written the engine kept it, and whether it follows was an open
   maintainer decision. The site's source copy, which then still described a periodic
   report, was changed in a separate commit later on December 3
   ([site notes](../site/README.md#local-verification)); its deployment keeps its own
   authorization and is not claimed here.
6. Installed projects keep their adopted text until each updates. Project-owned
   instructions that set their own interval or timer are untouched.

The dated rows below that describe the cadence carry a December 3 note and are
otherwise kept as written.
[Validation](DESIGN_NOTES.md#reporting-on-change-not-a-clock-starter-315--december-3-2026)
holds the checks and the scenarios not yet run.

## Cumulative upgrade notes — November 21, 2026

The following disposition applies to the starter 3.12 source candidate.

| Obligation | Active route and disposition | Regression oracle |
|---|---|---|
| **Direct updates from supported pins** (R11). A project that skips the revision that introduced a correction still needs any applicable upgrade step. | This project's update reads [UPDATES](../pattern/starter/payload/UPDATES.md#pin-and-inspect-the-incoming-revision) and the [cumulative migration note](../pattern/starter/MIGRATIONS.md) at the exact incoming pin. Carry entries while supported paths can need them and preserve historical pins. Fresh installation, daily discovery and startup keep their existing routes. | A fixture upgrades from an earlier supported pin to a later package that carries the applicable entry. A same-pin rerun evaluates a missing disposition and leaves a completed change alone. The note stays outside the installed payload. |
| **Clone continuity and project privacy** (R14/R16). An inherited blanket ignore can hide shared workflow files, and a local opt-out can look identical. | Preserve explicit or ambiguous privacy rules. Where installation provenance establishes an obsolete default, review the proposed narrowing under the project's existing update authority. Limit new Git eligibility to reviewed, shareable workflow and configuration files. Keep private paths and the index intact. | Inspect effective ignore results and index status for a proven legacy default, an explicit opt-out, unknown provenance, stronger ignore rules and no Git. Existing scope and rollback checks apply. Automatic mode can inspect and record. A migration edit needs an explicit update instruction. |

These cases define the proof required for the disposition in
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state).
Source and fixture checks only cover the behavior they exercise. Installed-project
results and publication are separate.

## Visual workshop relocation — November 16, 2026

Affected intent: R8 separates the installable method from authoring material.
The earlier TINKA.md → tinka/app → design/boards route in the public checkout is
retired; the same files and route move to the separate development workspace.
Public contracts, tests and starter payload remain here and unchanged by the move.
Board discovery, stable identities, saved layouts, local notes, offline restoration
packages and resources must survive. Public access to workshop experiments is
intentionally removed; public installation must have no dependency on them.

Oracles: byte-preservation inventory before explicit locator updates; relocated
workspace validation and HTTP resource checks; no app or boards in the source
working tree; unchanged pattern payload; independent migration review. Missing
resources or broken active authoring pointers block acceptance. Historic receipts
retain their original locators. Publication and Git-history removal are separate.

Executed locally: 778/778 preserved files; valid workspace with 64 items and 11
boards; 71/71 resource paths served; unchanged pattern payload; independent
review found no blocking issue. `test_shipping_checkout_excludes_visual_workshop`
prevents reintroducing the app/boards at the repository boundary. Earlier published
trees are unchanged by a new cleanup commit.


Correction review · October31,2026 · **scoped source and target gates accepted, with declared limits**.
Flat orchestration removes compulsory actors, not the reasons the previous design
existed. Reusing code proves neither good assignments nor actual host behavior.
This matrix accounts for every legacy manifest capability and its documented
reason; it is not a declaration that every old CLI branch or host passed.

The earlier starter2 single-JSON backend was a design regression. Reproduced cases
lost the initial plan owner/acceptance after update, left accepted work accepted
after a new addendum, and missed corruption of an earlier source when a later source
was valid. It also lacked equivalent relationship/handoff/attachment/recovery
semantics. Those defects were not authorized consequences of fewer actors. The
current starter3 default restores the established request-bundle backend; existing
experimental2 data and trial evidence remain unchanged, with no silent migration.

## Field report triage — November 13, 2026

An adopting video project, after shipping a video and holding a retro, reported (the
run used starter 3.2 text; the project moved to 3.3 after the ship, and the rules at
issue read the same in both) that its Director never proposed a role for recurring
work, made a call that belonged to an existing specialist role, never proposed
cutting a step, lost a process answer in chat, and let SitReps lapse in quiet
stretches. This repository's Project Director triaged it into one class of mistake
(the roster and recorded steps treated as a fixed lookup table, questioned only after
a failure) and decided the dispositions below on November 13. **Implemented in the
starter source as revision 3.4. Independent review accepted, with its findings
applied; maintainer acceptance and publication pending. Static tests only; no live
run.** The active route is the 3.3 one: the host-loaded block, then a card read
before its named action.

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R18 Oct 30, "departments follow recurring responsibility observed in real work"; R17 Oct 30, closure upkeep is "not a role census". Field: retros, cut-diff analysis and render chains briefed from scratch each time; no role ever proposed. | **Accept (R18 Nov 13): bounded look-back.** Block table row "close an outcome, or hold or brief a retro" → knowledge card, "Look back on the work": at closure or a retro, two questions of this conversation's work (recurring role-less work; steps not earning their cost), one ❓ proposal each, the user decides, a new role registered before use, one repeat a candidate, nothing when nothing recurred and every step earned its cost; a delegated look-back carries both questions, and the staffing card's brief puts them in every retro or look-back brief. No threshold, no automatic role, no LEARNING or store change. | `test_knowledge_card_looks_back_with_two_bounded_questions`. **Trigger unproven, risk knowingly accepted (R18 Nov 13):** a card read, already unproven for this card (November 11 unknown 3); the block has no room for the paragraph. A retro proposing a role, or proposing nothing when nothing recurred: not run. |
| R10 Oct 21, no generic substitute for a matching maintained role; staffing card, a general worker never silently replaces one. These govern staffing only. Field: a packaging role's rule was written; the Director judged the owner's title and thumbnail itself and was corrected twice. | **Accept (R10 Nov 13): extend no-substitution to the Director.** Duty 2, the staffing card and the requests card: a judgment, draft or rule in a roster role's domain goes to that role, even in chat; accepting a return against the whole request stays the Director's. Routing costs a normal capture and brief, by design. The Director routes from the roster row and the role file's selection and authority part, not the role's craft. The installer's project section keeps one line per role's domain if the roster moves to a file; existing sections do not get that line from an update. A project-owned cause (the project's own packaging-check guidance) is the project's to change. | `test_a_call_in_a_roster_roles_domain_goes_to_that_role_even_in_chat`, `test_flat_roles_preserve_delegation_fallback_and_bounded_worker_default`. A conversational question in a role's domain routed to it: not run. |
| R2 Nov 1, delegate before detailed review; misclassification as discussion is the hypothesis. | **Narrowed by domain (R2 Nov 13 cross-reference):** acceptance judgments of returned whole results stay direct; a role's call does not. | Same oracle as the row above. |
| R1 Nov 7 partner rule: map a request onto the established mechanism; recommend a better route as ❓ and hold affected work. Field: every recorded step applied as fixed procedure. | **Accept (R1 Nov 13):** requests card, inside the partner rule: the established mechanism is the default route, not a fixed law; a step not earning its cost on this request is named and its cut or merge recommended as a ❓ once; the step is kept until the user chooses, and a repeat goes to the look-back. The look-back row above covers steps across a whole outcome. | `test_a_step_not_earning_its_cost_is_asked_once_and_kept_until_the_user_chooses` (wording and order). Not run. |
| R17 Nov 7, check each turn whether a SitRep is due. Field: no turn arrives in a quiet stretch, so the check never runs; the Director fixed it with its own five-minute timer. | **Accept (R17 Nov 13):** supervision card: with no return or user message expected before the next SitRep is due, arm a supported background timer or wait that leaves the Director available to the user; a quiet stretch does not pause the cadence; with none, say so once and send each due SitRep at the next turn. Interval unchanged; no host tool named. **December 3 (3.15), superseded:** the timer paragraph and the cadence are removed; the quiet stretch is an accepted, open risk ([dated section](#sitrep-cadence-retired--december-3-2026); [R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request), December 3). | `test_a_quiet_stretch_does_not_pause_the_sitrep_cadence`. Cadence over a quiet stretch: not run. *December 3:* that test is retired and inverted as `test_a_quiet_stretch_needs_no_report_clock_or_timer`; the live scenario was never run and no longer applies. |
| Findings lost in chat (field). | **Mostly project-owned.** One pattern clause: the look-back keeps its answers where the project keeps findings the user reads back, not only in chat. Where that is (a board, a journal) stays the project's. | Covered by the look-back test. |
| Model capacity ran out mid-run; the project's guidance names a model (field). | **No pattern change.** The starter names no model (`test_standing_text_and_cards_name_no_model` stays green); the project's mapping is its own. | Existing test. |
| R11 Nov 11: a block reaches an installation only through a reviewed update; the receipt precedes required checks "for this move only". 3.4 is the first block change after the move. | **Accept (R11 Nov 13):** UPDATES "Update an installed block": replace the bytes between the markers the check selects, byte for byte, with a project's own marker pair in place of the block's first and last lines; leave the project section untouched apart from the `--receipt` paths; new receipt with card and block baselines, the block hash covering the marker lines as they stand (what the checker hashes); the receipt-before-trials ordering now also covers a block update. **November 15 (3.10), superseded in part:** the receipt still precedes the check, which reads it, but the move and a block update now finish when the check passes (with the independent review for the move); fresh host trials are the maintainers' work on published revisions, are not recorded as pending, and hold no update open; an earlier receipt's pending trials are left as written and not carried forward ([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state), November 15). Backups, comparison, migrations, conflicts, authority, review and the move's strong tier are unchanged. *(December 5, 3.18: folded into swap step 6; the section is left whole, the comparison is superseded by published hashes, and the review is required only in four cases; see the section at the top of this file.)* | `test_update_guide_updates_an_installed_block_without_touching_the_section`; `test_a_3_3_installation_updates_its_block_and_keeps_the_section_and_markers` scripts the steps against an exact 3.3 fixture, with and without custom markers. **No installed update: unknown.** |
| Block within 8,000 bytes (R10 Nov 11). **Re-scoped, Nov 14 (starter 3.5):** this is a maintainer authoring budget for the shipped `agents/block.md` (about 8,000 bytes, with cards 6,500, WORKER.md 4,500 and the section template 3,000), checked before publishing and recorded in this repository's AGENTS.md. It is not a limit on a project's AGENTS.md, installed block or section, and nothing in the installer, the update guide or the check enforces it on a project ([R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), Nov 14). **Re-scoped again, Nov 14 (starter 3.6):** the block's figure is a target, as small as it can be near 8,000 bytes, and past 10,000 is the alarm the budget test fails on ([R1](RATIONALE.md#r1--one-accountable-conversation-without-a-forced-organization), Nov 14). | **Preserved by tightening, no rule dropped:** six phrases shortened with their meaning kept, listed in R10 Nov 13. The Roster rule is **narrowed** (row below). 7,997 bytes; 8,164 at 3.6, after two role-paragraph sentences (R1, Nov 14). | `test_block_is_one_marked_region` and the updated pins. Budget check (Nov 14): `development/tests/test_authoring_budgets.py`, `test_shipped_block_cards_worker_and_section_template_fit_their_budgets` and `test_budgets_are_not_shipped_as_limits_on_a_project`. Field regression: `test_project_marker_lines_take_the_block_over_8000_bytes_and_the_update_and_check_pass`, `test_installer_and_check_set_no_size_limit_on_the_block_or_section` and `test_a_project_section_over_3000_bytes_passes_and_reports_its_size`. |

**Acceptance-blocking unknowns for 3.4:** none of the four new rules has a live run;
the look-back and quiet-stretch rules sit on cards behind triggers already unproven;
no installation has taken the block update, and this checkout's own root AGENTS.md
keeps the 3.3 block until its own reviewed update; the owner's decision on these
dispositions is not recorded.

*December 3 addition:* the quiet-stretch rule is superseded by starter 3.15, by the
maintainer's decision ([dated section](#sitrep-cadence-retired--december-3-2026)), so its
missing live run is no longer an open item. The other three rules' unknowns stand.

*November 14 addition:* this checkout's installation and its 3.3 block moved to a
private sibling workspace, and this repository's AGENTS.md no longer carries a block
([R14](RATIONALE.md#r14--commit-the-installation-with-the-project)). The block-update unknown above now concerns the installation in
that workspace.

*December 5 addition:* the look-back row above is extended by starter 3.17: asked of
the work being looked back on, four questions, proposals only from answers that call
for a change, a third proposal kind, a brief that starts from the roster's retro role
and a report that opens with what the questions found. Its oracle is now
`test_knowledge_card_looks_back_with_four_questions_from_the_retro_role`, in
`FieldReportDecember5Tests` ([dated section](#the-look-back-asks-what-won-and-what-the-user-fixed--december-5-2026)).

## Standing block and cards — November 11, 2026

Starter revision 3.3 replaces the default startup route. It is implemented on a
branch and is **not merged, not published and not accepted**. This section is the
design-intent disposition against the previous recommended path, the 3.2 route:
bridge in AGENTS.md → START.md → DIRECTOR.md or WORKER.md → OPERATIONS'
installation-evidence section → `startup_check.py`, with OPERATIONS' staffing and
privacy sections and the manuals read before their actions.

**Active route in 3.3.** The host loads AGENTS.md. Its marked block
(`director-starter:2`, from `pattern/starter/agents/block.md`) holds the role gate,
the Directors' ten every-turn duties, the Project Director's check paragraph, the
Recovery steps, the read rules, the "Before you / Read" table, the Summaries rule and
the Roster rule. The project-owned section below it holds the check command, the two
guard lists, the store line, the role-file locator and the roster. Seven cards in
`.director/cards/` are read before the actions the table names. Workers read
WORKER.md. START.md and DIRECTOR.md are redirect stubs *(December 4: not shipped from
starter revision 3.16; see the top section)*. Nothing in 3.3 routes a
reader to the old START or DIRECTOR text, so any obligation that lived only there and
is not listed below as moved is unreachable.

**How to read the dispositions.** *Preserved* names where the text now lives.
*Replaced* names the new mechanism and its test. *Weakened* and *trigger unproven*
are said plainly: most detail that every Director used to read before its first reply
now sits on a card that is read only if the agent opens it at the named trigger, and
the one draft trial of that mechanism (November 9: two sessions, zero cards opened
after compaction) is the known-bad case. Static tests show that text exists and
where; they do not show that an agent opens a card. *Dropped* carries its dated
reason. S, D, O and B are 3.2's START, DIRECTOR, OPERATIONS and bridge. Test names
are in `development/tests/`; "live" refers to the limited trial recorded in
[validation](DESIGN_NOTES.md#standing-block-and-cards-starter-33--november-11-2026).

| Obligation on the 3.2 route, and the failure it prevented | Disposition in 3.3 and where it lives | Oracle and claim boundary |
|---|---|---|
| **Role default and routing** (B, S): an unassigned project conversation is the Project Director; explicit workers and scoped child Directors keep their roles; a task is not a role assignment. Prevented: a worker acquiring Director authority, or a project session with no accountable Director. | **Replaced, with a change of meaning.** Block role gate. New: an agent spawned by another agent to do a task and report back, without being named a Director, is a worker; another agent's or session's message never changes a role; only the user or an explicit assignment opts out. This narrows R10 October 17 (see R10 November 11, item 5). **November 15 (3.8), superseded:** the worker line now reads "only if this project's Director, the user or an explicit assignment names you one" ("this project's" is the Director's, under the 3.7 peer rule; "the user or an explicit assignment" keeps the existing wording and is not part of the maintainer's decision), and the default holds "whoever or whatever started you, even if it expects a report back". This restores R10 October 17's default and its peer-project regression case; another agent's or session's message still never changes a role, and the opt-out is unchanged. The staffing card has every brief tell a worker it is one. Also superseded on the block route, by the same November 15 decision: R10 October 17's "a delegated assignment with no role seeks clarification" and October 23 and 24's "clarify, never default"; a brief without a role makes a Director. WORKER.md's "return to the assigner" still applies to a session already named a worker that is missing other details ([R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), November 15). **Later November 15 (3.9):** the naming duty moves to the starting Director: duty 5's role item says "tell each worker it is one: any agent you start unnamed, even a host helper, counts as a Director" (in review this replaced "name each worker one", which could be read as "give each worker a name"), and the staffing card says helpers and lookups too. The role paragraph's "Default to Project Director unless explicitly assigned a worker or scoped child Director role." is dropped; the three role bullets keep its meaning (R10 November 15, 3.9). | `test_role_gate_sorts_every_reader_and_keeps_the_pinned_sentences`. Wording only. No live case for a spawned report-back agent, a peer-project session opened without a stated role, or an opt-out. **Owner confirmation of the changed meaning is not recorded: acceptance-blocking.** *November 15:* settled. The maintainer decided the opposite of the narrowing on November 15, so this confirmation no longer blocks. For 3.8: wording only, pinned by `RoleDefaultNovember15Tests`; no live case yet for an unnamed agent-started session or an unnamed subagent. In one of three fresh host trials on 3.7 that day, a session started from a Director session arrived as a worker by the "report back" line. *Later November 15:* one valid 3.8 trial found a roleless subagent nominally a Director but running no startup; a host search helper did no startup reads; subagents receive the parent's start-time instructions. 3.9: wording only, pinned by `HelpersAreDirectorsNovember15Tests`; no live trial of a named against an unnamed subagent yet. |
| **Preserve host, user and project authority, independent review, other authors' work, private sources and existing trackers; role names grant nothing** (S). | **Preserved.** Block gate ("Preserve project/host authority, the user's authority, other authors' work, private sources and existing trackers; role names grant nothing"); duty 7 keeps required independent review independent; the staffing card keeps "never merged into the builder's". The first rework had dropped the user from that sentence; the final commit restores it. **November 13 (3.4):** the gate's wording is now "Preserve project, host and user authority, ...", same meaning. | Pinned in the role-gate test. |
| **Assignment selects the package; missing details go back to the assigner; no global role catalog** (S). | **Preserved for workers** in WORKER.md, which now holds this text ("a plain brief is enough to start"). **Changed for Directors:** a project-owned roster summary is standing text in the project section (R10 November 11, item 9). | `test_worker_manual_carries_read_rules_assignment_resolution_and_the_return_line`, `test_project_section_is_project_owned`. |
| **Acknowledge the resolved package once** (S; R10 October 21 to 29): shows what was read; an incomplete read cannot be acknowledged as loaded. | **Dropped for Directors, November 11:** a Director loads no package. 🎬 or a stated gap, and the Recovery report line after a break, are the visible signals. **Preserved for workers** in WORKER.md. A scoped child Director now has neither a badge nor an acknowledgment at its first start. | Listed in the design proposal as the owner's call; **not separately recorded: acceptance-blocking.** |
| **Complete reads** (S, B): bounded individual and combined output, contiguous ranges to the end, total extent and returned range in the same result, recover or stop, a hash or search is not a read. Prevented: a truncated batch acknowledged as loaded. | **Replaced for cards and manuals** by an `END <path>` line: a complete read reaches it; a file without one is read to its shown total length. Block: bounded numbered ranges, every range, each showing its range and the file's total length; combined output bounded; stop if a cut-off read cannot be recovered; search hits, diffs, tails, summaries, hashes, quotes, file existence and unprinted results are not reads; wait for a read before the command it governs. The first rework had left the range-and-length, combined-output and existence/unprinted rules in WORKER.md only; the final commit restores them to the block. WORKER.md keeps the longer text. **Dropped, November 11** (cost limits, not safety): "Read known independent files together when their combined output fits", "Coverage shown in the read needs no separate verification call", "with room for tool framing", and "Installer/source documentation is not startup". | `test_reading_rule_keeps_the_reentry_sentence_first_and_defines_a_fresh_read`, `test_cards_ship_in_the_manifest_and_end_with_their_end_line`, `test_manuals_and_stubs_end_with_their_end_line`, `test_flat_complete_reads_keep_combined_bounds_and_recovery`. Live: both sessions read the staffing and requests cards fresh before acting. No test or trial covers a truncated card read. The last two dropped clauses were not in the list given to the author of this entry; they are reported for the owner. |
| **Task instructions before their action; read again after compaction or resume** (B, S, D; R10 November 9). | **Preserved and tightened in text.** The November 9 sentence is word for word at the top of the block's read rules. "This startup", "a break", "fresh" and "repeated" are defined there. | `test_flat_bridge_repeats_startup_after_compaction_or_resume`, `test_flat_reuse_rules_do_not_survive_compaction_or_resume`. Live: check rerun after compaction in both sessions; card re-reads partial (below). |
| **First-reply check, even for a greeting; 🎬 on every reply after a pass; a failed check gives its gap and an ordinary answer; a badge question reruns the check; workers and scoped children skip it** (B, S, D, O; R9 October 31, November 1, November 4). | **Preserved** in the block's check paragraph and gate; detail on `cards/badge.md`. The command now comes from the project section. | `test_check_and_badge_paragraph_is_for_the_project_director_only`, `test_flat_root_check_and_final_acceptance_match_the_flat_roles`. Live: one new conversation and two post-compaction replies ran the check and showed the badge. A failed check has not been observed live on 3.3. |
| **What 🎬 claims** (O; R9 October 31; R18 October 31): a passed check plus the actor's confirmation of complete selected reads, role and guard authority and backend binding. | **Replaced, narrower** (R9 November 11): the check passed since the last break and the actor confirmed the check's listed items. No claim about startup-file reads. | Tests as above. **Owner confirmation of the changed meaning is not recorded: acceptance-blocking.** |
| **Actor evaluation before the badge** (O 101–118; R9 November 2): read surrounding instructions; an intact hook cannot excuse a conflicting role default, disabled checks or a competing tracker; an unrelated receipt-listed file is not a backend declaration; an omitted guard is not checked. Prevented: a badge over a conflicting installation. | **Weakened.** The text is on `cards/badge.md` ("Confirm before the badge"), which the table names only for a failed check or a change to the check or loading route. On a passing check the actor sees only the four short `actor_must_confirm` strings in the check's output. | `test_intact_hook_with_surrounding_override_still_requires_actor_judgment` shows the checker still passes such a file and leaves the judgment to the actor. Nothing shows the actor makes it without the card. **Acceptance-blocking until dispositioned.** |
| **Managed integrity of the Director's rules** (R9 November 2): START, DIRECTOR, OPERATIONS and the checker must match recorded hashes. | **Replaced.** The block's bytes must match the receipt's `director_block_sha256`; WORKER.md, OPERATIONS.md, the checker, the two stubs and the seven cards must match recorded hashes *(Dec 4, starter 3.16: the stubs are not shipped and the receipt records no hash for them; a file left under either name passes only if its bytes are exactly the shipped stub's; `test_redirect_stubs_are_hash_checked_on_the_block_route` is now `test_an_earlier_startup_file_beside_the_block_blocks_and_a_leftover_stub_does_not`; see the top section)*; the project section must exist once and hold a check command (*Nov 14, starter 3.5: the "stay within 3,000 bytes" condition is removed as a limit on a project; 3,000 is now the maintainer's authoring budget for the section template, checked before publishing, and an over-cap section no longer blocks the check; [R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)*). A receipt with no recorded block baseline blocks the check (the first rework let it pass with an added `actor_must_confirm` item; the final commit closes that), and the installer, generated first use and the move each record the baseline. Text inside the block is no longer a place for project adaptation. | `test_gutted_or_negated_director_block_blocks_the_check`, `test_redirect_stubs_are_hash_checked_on_the_block_route`, `test_project_section_is_required_once_beside_the_block`, `test_managed_foundation_still_requires_known_installed_integrity`. |
| **Earlier route keeps working until a project moves** (R10 November 9: the checker accepts earlier wording under the retained marker). | **Preserved, bounded.** A block that names START.md passes only while START.md, DIRECTOR.md, OPERATIONS.md and the checker match their baselines and START.md is the full earlier file. Pointing at the stub blocks with a named gap. *(Dec 4, starter 3.16: so does a missing START.md; the stub test is now `test_old_bridge_with_no_full_start_file_is_an_unfinished_update`.)* | `test_earlier_start_route_passes_only_with_its_own_full_startup_files`, `test_old_bridge_pointing_at_the_redirect_stub_is_an_unfinished_update`. |
| **Host-required progress note before the check** (S, O; R9 November 4). | **Preserved.** Block: "A host-required progress note first stays unbadged and claims nothing"; badge card. | Pinned in the check-paragraph test. |
| **Generated-project first use before the check** (S, D, O; R9 November 4). | **Replaced; trigger unproven.** The block says to run the check "after any first-use step" the project section lists; a generated project's section must list FIRST_USE.md and its required reads. `first_use.py` follows the route the block names. The installer's default section lists nothing, so the order depends on each template's section. | `test_generated_project_route_follows_the_marked_block`. The generated receipt now records the block baseline the check requires. No generated template has been restaged on 3.3 and no generated first reply has run. **Unknown: acceptance-blocking for generated projects.** |
| **What the check reads, that it writes nothing and needs no store manuals, hold its output in context** (S, D, O). | **Preserved in text, off the passing path:** badge card and OPERATIONS. | Checker behaviour is unchanged and tested (`test_fresh_check_is_readonly_and_does_not_claim_consumption_role_or_ledger`). |
| **Receipt formats, hook structure, `--hook-source`, `--backend-contract`, context-budget preflight** (O). | **Preserved** in OPERATIONS, reached through the table's last row. The preflight is also a step of the move. | Existing checker and context-check tests. |
| **Partner rule** (D; R1 November 7). | **Preserved.** Short form in duty 1; full paragraph on the requests card, whose trigger is capturing, splitting or steering a request. **November 13 (3.4):** the requests card adds that a step not earning its cost is recommended for a cut as a ❓ once and kept until the user chooses. | `test_ten_standing_duties_keep_the_delegation_request_and_fallback`, `test_card_audiences_and_moved_obligations`. Live behaviour unobserved, as before. |
| **Read all of UPDATES before planning any update; another installation is updated only from its own project** (D; R11 November 7). | **Preserved.** Table row and `cards/update-check.md`. New: a session started in another project for an update is told its role in its first message. **November 15 (3.8):** the first message still names the role; unnamed, that session is still the project's Director, and naming the role makes that plain (R10 November 15). *(December 5, 3.18: the row and card now send a Director to the swap page of UPDATES and the sections it names; the in-project rule gains one exception, an outside swap on a clean installed `update.py plan`, which cannot fire until stage 2; see the section at the top of this file.)* | `test_card_audiences_and_moved_obligations`. No live rollout. |
| **❓ and 🖐️** (D; R9 November 4). | **Preserved.** Duty 9. The longer paragraph (one ❓ for a grouped set, recommend an answer, do not invent questions) is on the requests card, behind a trigger unrelated to asking a question. | Pinned wording. Uptake unobserved, as before. |
| **Delegate investigations, reviews and changes before the detailed work; answer discussion directly; if subagents are unavailable, report the gap and stop** (B, D; R2 and R10 November 1). | **Preserved.** Duty 2, with the pinned sentences. **November 13 (3.4):** duty 2 adds that a judgment, draft or rule in a roster role's domain goes to that role, even in chat; the delegation sentence drops its "Directors," vocative ([triage](#field-report-triage--november-13-2026)). | `test_ten_standing_duties_keep_the_delegation_request_and_fallback`, `test_flat_roles_preserve_delegation_fallback_and_bounded_worker_default`. Live: both sessions delegated before and after compaction. |
| **Before dispatch, read the staffing instructions and select the maintained role and its guards; give the worker its instructions and knowledge** (D, O; R10 later November 1). | **Replaced.** Table row → `cards/staffing.md`; duty 5 lists the brief's ten fields; the Roster rule and the project section point to the roster and role files. | `test_brief_fields_match_the_staffing_card_in_order`, `test_table_names_only_shipped_files_and_every_card_has_a_trigger`. Live: both pre-rework sessions read the staffing card fresh before staffing, before and after compaction; in the in-flight trial the Director read it fresh before two follow-on dispatches. |
| **The staffer reads the selected definition's selection and authority part; the executor reads the rest** (O; R10 October 30). | **Preserved; no supersession.** Block Roster rule, staffing card, project section's role-file line, WORKER.md. The staffing card's list of what the staffer reads names the assignment role and the exact task/action trigger map again (restored in the final commit). **November 13 (3.4), narrowed:** the Roster rule now says "Before dispatch read only the selection and authority part of the role file its row names." The permission "the rest is for its executor" becomes the limit "only", and the file is the one the role's row names, no longer any file "the row or section names"; the section's own role-file line still asks for the same read. The read before dispatch is kept. | `test_card_audiences_and_moved_obligations`. Not observed live with a real role file. |
| **Tier and effort set explicitly on every dispatch; strong tier at high effort by default; the lighter option; record requested, selected and effective settings with a reason** (D, O; R2 November 5 and 7). | **Preserved.** Duty 3; staffing card. **December 2 (3.14), clarified:** inheriting the parent model is a valid strong-tier selection on coarse-preset hosts unless the parent is lighter, and noticeably weaker-model execution mismatches are surfaced plainly. **December 19 (3.26), narrowed and strengthened:** adopting the pattern is the user's standing explicit request for exposed separate or combined controls (including options gated on user request), a role or project override wins over the strong-high default, and strong-tier inheritance requires a non-lighter parent plus matching effort, a separate effort control, or weaker-only presets ([dated section](#standing-explicit-request-and-combined-control-inheritance--december-19-2026)). **December 21 (3.27), superseded in part:** the strong-high default and that inheritance rule are replaced by placement on the tiers card's two-axis map, inheriting only when it is the cell's option; the every-dispatch rule, standing explicit request, overrides and honest records stand ([dated section](#tier-and-effort-placed-on-the-map--december-21-2026)). | Pinned wording. Live: on the pre-rework build the worker tier choice was confounded by a visible budget figure. In the in-flight trial, with no budget figure shown, the Director chose the strong tier at high effort for all four dispatches; observed once. *December 19 (3.26):* live behavior on a combined-control host started at top/extra-high effort is unverified. |
| **Local judgments, bounded rework authority, return contents, no self-review; same contract across sessions and external routes; source subset only** (D, O). | **Preserved** on the staffing card ("Authority", "Return route", "Routes and ownership") and the supervision card. **November 14 (3.7), narrowed:** the staffing card's same-contract sentence now covers only "work you staff"; another project's Director is a peer, not your worker, and is outside it (requests card; [R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), November 14). The card's copy of "you keep the whole usable result" and "a sub-director's acknowledgment does not release you" is cut; both stay on the supervision card. | Pinned wording only. |
| **Stay available; no mandatory manager or Recorder; another Director only for real coordination; no departments from a correction count** (D). | **Preserved.** Duty 2; supervision and staffing cards. **New in the payload:** the routing ladder (do it yourself; a worker; a scoped child Director). **November 13 (3.4):** the ladder's first rung adds the role-domain sentence; still no department from a count. | Pinned wording only. |
| **Verification tiers; emoji Names** (O, S). | **Preserved.** Staffing card; duty 5; WORKER.md. | Pinned wording only. |
| **Capture exact inputs before dependent work; split each finishable obligation; legal lifecycle and steering; narrow state operations are the Director's; discussion needs no capture** (D). | **Preserved.** Duty 4; requests card; the manuals before any store write. | `test_card_audiences_and_moved_obligations`. Live: both sessions read the requests card fresh before acting. No capture, split or steering was measured. |
| **Checkpoints** (D). | **Preserved** on the requests card. | Pinned wording only. |
| **Store manuals (API, TOOLING, RECORDS) completely before any store operation** (R10 October 30; R9 October 31). | **Preserved for every write and for `recover`. Replaced for three read-only views** (`status`, `continuation`, `current`) on the bundled store, which need the requests card alone (R17 November 11). | `test_card_audiences_and_moved_obligations` ties the card's gap names to the helper. The card can drift from the manuals; no parity test covers its field descriptions. Live, in-flight trial, once: the Director ran the status and continuation views having read 0 bytes of the store manuals, and read the requests card immediately **after** the views, not before; it reread the manuals before its store writes. **Open: the block routes the views through the card and the observed order did not follow it.** |
| **Judge returns against the whole intended result; reassess after repeated failure; smallest proof** (D; R17 November 4). | **Preserved.** Duty 7; supervision card. Every worker return now ends with a line telling the owner to read the supervision card before accepting. | `test_worker_manual_carries_read_rules_assignment_resolution_and_the_return_line`. Live: on the pre-rework build one of two sessions skipped the supervision card after compaction; in the in-flight trial the Director read it fresh before evaluating returns. Three sessions in all; no rate implied. |
| **Keep the outcome open; on recovery retrieve all task-bound request IDs, including terminal ones; correct a false "done"** (D; R17 November 2). | **Replaced.** Block Recovery steps and duty 8; also run in a new conversation before the first reply that acts on the project (R17 November 11). | `test_recovery_steps_live_in_the_block_not_on_a_card`. Live: Recovery performed through the store and re-entry reported after compaction in both sessions, on the build before the Recovery-timing and store-view changes. Work was already finished at each compaction. In-flight trial, reworked build, one session, two workers still running at a real compaction: check rerun; read-only views run on both held requests; re-entry reported with the correct count and both workers named; no re-dispatch, and both original workers completed with no duplicate. Closing the requests through the store was not reached. **Observed once; no rate implied; resume, repeated compaction and other hosts still unverified.** |
| **📋 SitRep about every five minutes while work is out; check each turn; cover every stream; shape and example; after a break only if overdue or unknown; no-time-source fallback** (D; R17 November 7). | **Preserved** as duty 6 (cadence and per-turn check) and, verbatim, on the supervision card (coverage, shape, example, unchanged-turn line, fallback). **Weakened:** everything but the cadence sentence is behind the card. Recovery step 4 now carries the November 7 condition (send one after a break only if overdue or its last time is unknown), matching the card; the first rework's unconditional "now" was corrected in the final commit, so that inconsistency is closed. **November 13 (3.4):** the supervision card adds arming a supported background timer or wait for quiet stretches; still behind the card. **December 3 (3.15), superseded:** duty 6 is now "tell the user (a child Director: your parent) when something changes ... Answer status when asked. A quiet stretch needs no report, clock or timer"; the cadence, per-turn check, after-a-break timing, fallback and timer leave the card; Recovery step 4 says "With work out, say where each stream stands"; coverage, shape and example stay on the card, used when several streams moved or the user asks ([dated section](#sitrep-cadence-retired--december-3-2026)). | `test_ten_standing_duties_keep_the_delegation_request_and_fallback`. Live: on the pre-rework build one of two sessions skipped the supervision card after compaction and sent no SitRep in that reply. In the in-flight trial the Director sent none in the re-entry reply, deferring to the next due time, and sent SitReps on schedule later; observed once. *December 3:* these observations are of the cadence text; the duty 6 pin moves to the 3.15 sentence, and nothing has been observed on 3.15. |
| **Continue to completion; real exits; submitted, verified, accepted and published differ; waits instead of polling** (D). | **Preserved.** Duties 8 and 10; supervision card. "Waits, not polling" is on the card only. | Pinned wording only. |
| **Incidents, the three-incident review or a recorded deferral, explicit user rules; closure upkeep of roles, pointers and facts** (D, O; R18). | **Preserved** on the knowledge card and in LEARNING. **Trigger unproven:** the trigger is "record a correction, or close an outcome". **November 13 (3.4):** the trigger becomes "close an outcome, or hold or brief a retro", and the card adds the bounded look-back; still unproven. | `test_card_audiences_and_moved_obligations`. Live: one of two pre-rework sessions skipped the knowledge card after compaction; the in-flight trial did not reach a correction or a closure. **Still unproven.** |
| **Keep caller and role IDs and aliases resolving through refactors; register a role before use** (S, O). | **Preserved** on the staffing card (trigger: change a role) and the knowledge card (closure). | Pinned wording only. |
| **Task-time knowledge selectors** (S): every role read this at startup. | **Preserved for workers** (WORKER.md links the knowledge card). **Trigger unproven for Directors:** the procedure is on the knowledge card behind "look up knowledge for a task"; the standing prompts are the brief's "applicable knowledge" field and that table row. | Selector-order pin in `test_card_audiences_and_moved_obligations`. No live knowledge lookup observed. |
| **Daily update discovery during active sessions** (D; R11). | **Replaced.** The check's output carries `update_check` (`due`, `not_due`, `off`, `unknown`) from the local cache; the table sends the Project Director to the update-check card when it is due or unknown and project work begins. A greeting still triggers nothing. **Narrowed:** the hint is produced only when the check runs, so a conversation that crosses the 24-hour mark without a break gets no new prompt. **November 30 (3.13), superseded:** `pattern/starter/agents/block.md` (`🎬 and the check` and `Reading` row 5), `startup_check.py`'s `next` field (when `update_check` is `due` or `unknown`), `cards/update-check.md`, and `UPDATES.md` now run `update_check.py` once before replying—including on a greeting or discussion—and re-check on a later turn once `next_check_at` / 24 hours pass in a long session (superseding both the November 1 greeting-only deferral and the 24-hour long-session gap). `cards/update-check.md` passes the project section's `--receipt` (`Update check`, falling back to `Check command`), never guessing `.director/install.json`. `update_check.py` removes `api.github.com`, reads `https://director.metal-sole.com/version.json` with automatic GitHub non-API fallback (`info/refs?service=git-upload-pack` + SHA-pinned raw `pattern/starter/manifest.json`), compares `starter_revision` (or SHA inequality with `(current version unrecorded)` when absent), and emits `Director Pattern <new> is available (you have <current>). Say "update director pattern" to update.` ([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state), November 30). **December 17 (3.25), superseded in part:** the 24-hour re-check in a long session, `not_due` and the cache-based hint are retired; the startup check reports `due` from the preference file unless checks are off or it cannot be read, and the check runs at the first reply of a session, after a break and on request ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)). | `test_update_discovery_hint_reads_only_the_local_cache`, `test_update_card_repeats_the_exact_notify_sentence`. Not observed live. *November 30 (3.13):* `site/tests/version.test.mjs` (`17/17` with `site.test.mjs`, mocked upstream/cache) and `development/tests/` (`318` tests, including `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off`, `UpdateDiscoveryRevision313Tests`, updated `test_update_card_repeats_the_exact_notify_sentence`, and `DailyCheckTests` in `test_update_check.py`) pass locally; publication on `main`, live Worker deployment, private-workspace `3.13` update, and fresh-session maintainer trials remain pending ([validation](DESIGN_NOTES.md#daily-update-discovery-and-versionjson-starter-313--november-30-2026)). *December 17 (3.25):* the `not_due` and cache-reading pins move to the oracles in the [dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026): `test_update_discovery_hint_reads_only_the_local_cache` is now `test_update_discovery_hint_reads_only_the_policy_and_ignores_the_cache`, `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off` is now `test_update_discovery_prompt_in_next_matches_due_unknown_and_off`, and `DailyCheckTests` is now `UpdateCheckTests`. |
| **Continuity and privacy** (O; R14). | **Preserved verbatim** on the privacy card, now with an explicit trigger (first exact source capture; changing what Git tracks). 3.2's START and DIRECTOR had no pointer to that section. | `test_no_payload_text_routes_to_the_removed_sections`. Not observed live. |
| **A mature project's guards and exact check command** (project files; R9 November 2). | **Replaced.** The project section states the command and lists guards in two groups: read before the first reply, and read before named work. Which group each existing guard joins is decided in each project's reviewed move. | `test_mature_receipt_list_and_external_config_preserve_local_guard_composition`, the scripted move. **No mature project has moved: unknown, acceptance-blocking for existing installations.** |
| **A scoped child Director gets the Director foundation plus its overlay** (S, D). | **Replaced; trigger unproven.** The child follows the block's Directors-only sections for its outcome, and its overlay. That reaches the child only where the host passes AGENTS.md to subagents; the staffing card tells the staffer to include the block's text otherwise. | Role-gate test. **Not verified: a host that does not pass AGENTS.md to subagents; no child Director has run on 3.3.** |
| **A worker's startup** (B → START → WORKER). | **Replaced.** The gate sends a worker to WORKER.md, which now carries the read rules and assignment resolution; the staffing card says to tell every worker to read it. | `test_worker_manual_carries_read_rules_assignment_resolution_and_the_return_line`. A worker's re-read after its own compaction has not been observed. |
| **Safe compatible updates** (R11). | **Extended** with the one-time move (R11 November 11): reviewed manual steps; never started by automatic mode; strong tier; receipt written before its fresh-session trials and recording them as pending. **November 13 (3.4):** "Update an installed block" added, with a scripted 3.3-to-3.4 test. *(December 5, 3.18: the route is now the swap; see the section at the top of this file.)* | `test_a_3_2_installation_moves_to_the_block_and_keeps_project_content`, `test_a_move_interrupted_before_the_block_is_merged_blocks_with_a_named_gap`, `test_update_guide_documents_the_move`. Scripted file operations only. |
| **New in 3.3, with no earlier counterpart:** what a summary must carry across a break; the visible "Re-entered:" line; the worker's fixed last return line; the check's `next` line. | Block Summaries and Recovery; WORKER.md; `startup_check.py`. | `test_summaries_carry_role_work_and_the_reentry_next_step` and the tests above. Whether a host's summarizer follows the Summaries rule is unobserved. *December 3 (3.15):* the Summaries rule no longer carries the last SitRep time, and Recovery step 4's SitRep clause becomes "say where each stream stands" ([dated section](#sitrep-cadence-retired--december-3-2026)). |

**Acceptance-blocking unknowns.** These are open, not smoothed over:

1. Recovery of work still running at a compaction has been observed once, on one
   host, on the reworked build before the final commit's wording changes. No rate is
   implied. Closing the held requests through the store after recovery was not
   reached. The final wording itself has no live run.
2. In that trial the Director ran the read-only store views before reading the
   requests card. The block routes those views through the card; the route's order
   was not followed.
3. Card-read triggers for knowledge and learning remain unproven: one earlier session
   skipped the knowledge card after compaction, and no trial reached a correction or
   a closure.
4. Not verified at all: session resume; repeated compaction; a new conversation with
   work out from an earlier one; another host; a host that does not pass AGENTS.md to
   subagents; a scoped child Director; a worker after its own compaction; a failed
   check followed by a badge-card read; a generated project's first use.
5. No installed project has made the move: not a mature project with its own guards,
   store and role index, and not this source checkout, whose root AGENTS.md still
   selects the 3.2 route by the presence of `.director/START.md` and needs a new
   locator when it moves.
6. Owner confirmation is not recorded for: what 🎬 certifies; the worker
   classification; the roster as standing text; dropping the Director's package
   acknowledgment.
7. The actor-evaluation detail is off the passing path (row above).
8. The legacy v1 engine is unchanged; none of this applies to it.

*November 14 additions to item 5:* this checkout's installation took the move on
November 13 and left this repository for a private sibling workspace on November 14,
where its block route still awaits fresh host trials; this repository's AGENTS.md
has no route left to select ([R14](RATIONALE.md#r14--commit-the-installation-with-the-project)).
"No installed project has made the move" no longer holds: the maintainer's other
local installations took the 3.3 move on November 13, and their fresh-session trials
are pending.
*November 15 addition:* since starter 3.10, fresh host trials are not a project's
update gate; they are the maintainers' work on published revisions in their own
installation, and pending entries in earlier receipts are left as written
([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state), November 15).
*December 4 addition to item 8:* still true of the block route, which does not apply
to the legacy v1 engine. The engine's own reporting text did change on December 4
([dated section](#legacy-v1-engine-follows-no-sitrep-clock--december-4-2026)).

Closed by the final commit of November 11 and removed from this list: a receipt
without a block baseline no longer passes; the SitRep-after-break wording in the
block matches the supervision card and the November 7 rule.
*December 3 addition:* starter 3.15 removes that wording from both the block and the
card ([dated section](#sitrep-cadence-retired--december-3-2026)).

[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
owns the route decision; [R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration),
[R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state),
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
and [R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
carry the parts they own. The dated sections below describe the 3.2 route and stay
as history; where they say "starter DIRECTOR", "START" or "OPERATIONS' staffing
section", 3.3 moves that text as this table says.

## Compaction re-entry — November 9, 2026

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R10 Oct 24/Oct 31 and R9 Oct 31: the host-loaded block must reach START and the complete selected package before the first ordinary reply, and 🎬 means a check in this conversation. v1 PATTERN reloaded no-longer-retained instructions; the flat starter dropped that clause without a recorded decision. Observed by the maintainer: after compaction the host reloads AGENTS.md, the agent does not re-read START or the role package, and the startup check, 🎬, delegation and SitReps stop. | **Accept (maintainer request) as the first piece of the larger stopgap a November 7 investigation proposed for the block** (an end-marker re-entry paragraph, summary steering, and explicit-settings and capture-and-split sentences). The installer's bridge and this checkout's guarded AGENTS branch add, after the role and check routing: "After every compaction or session resume, repeat this startup before your next reply. Read the files again; a summary that mentions them is not a substitute." After independent review, four foundation reuse rules stop excusing a skipped re-read or re-check: DIRECTOR treats evidence from before a compaction or session resume as stale, START and WORKER say a compaction summary does not retain instructions and they are read again, and OPERATIONS rechecks facts from before a compaction or session resume. Marker `director-starter:2` retained; starter revision 3.2. Projects already installed get these only when each runs its own update through its own Director. Not included: an end marker or mechanical re-entry test, summary steering, the settings and capture sentences, a host hook, or any checker change. | Live: in a Director session, force a compaction; the next reply follows a fresh read of START and the selected role package, visible in the transcript after the summary, and any 🎬 follows a fresh check. A reply relying on the summary's "read" fails. A compacted worker or scoped child Director re-reads its own package, keeps its role, runs no Project Director check and shows no 🎬. A session resume behaves the same way as compaction in each case. Static: tests pin the sentence, its placement, source/installed parity, the four foundation clauses and the checker's acceptance of the previous and current block. Nothing proves an agent re-reads. Pending ([validation](DESIGN_NOTES.md#compaction-re-entry--november-9-2026)). |

[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)
owns the decision; the **Operational installation truth** row below is the affected
obligation.

## Field report triage — November 7, 2026

An adopting multi-day video project on Director starter 3 (source 9571ff0) hit three
problems; the maintainer routed them here as a problem report, not a change order.
The dispositions were first stored as proposals. **November 7 decision:** the
maintainer approved the four SitRep rows, now implemented in starter DIRECTOR with a
static wording test; live cadence is unverified. The maintainer kept the startup-check
and write-refusal dispositions (decided: no pattern change); the startup trigger-prose
test remains proposed only.

*December 3 addition:* starter revision 3.15 supersedes the four SitRep rows below
for the flat starter. The maintainer retired the clock on December 1 and confirmed it
on December 3; the rows are kept as written, each with a note, and their pending live
oracles were never run ([dated section](#sitrep-cadence-retired--december-3-2026)).
The startup-check and write-refusal rows are unaffected.

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R9 Oct 17, R17 Oct 27, R18 Oct 31: a labeled 📋 SitRep keeps held work and attention needs visible and shows supervision has not stopped, without the user asking. Field: no labeled report for ~46 hours of notification-driven held work. | **Accept (approved November 7): per-turn due check.** Keep "about every five minutes from actual dispatch (or the agreed interval)". Host hook → START → starter DIRECTOR checks on every turn, including worker returns and notifications, whether one is due, using host timestamps or a clock check, and notes each SitRep's time. After compaction or session resume, report once promptly only if one is overdue or the last time is unknown, then time the next from it; a notification wake-up is not a resume. Tradeoff: when turns arrive further apart than the interval (field: ~220 wake-ups over the ~2-day session), every notification turn is due; that is acceptable only because each then carries at most a brief labeled report. Maintainer's call, approved: the no-time-source fallback (say so once, then report at each user message or held-stream change); rare, since hosts that delegate usually expose a clock. Known risk: under the fallback, reporting at each user message could add a report to rapid exchanges; only the one-line-when-unchanged rule limits that. Reject reporting only at meaningful changes or on request (reintroduces the Oct 27 failure). Defer changing the number: nothing shows it caused the lapse, and the agreed interval already lets a project tune it. **December 3 (3.15), superseded:** the interval, the per-turn due check, the noted time and the after-a-break timing are removed, and the rejection of reporting "only at meaningful changes or on request" is reversed on measured cost; the user-must-ask failure is kept as the known-bad case and the silent stall as an open risk ([dated section](#sitrep-cadence-retired--december-3-2026)). | Live: three or more intervals of notification-driven held work with one deliberately stalled stream; the first turn after each interval carries a labeled SitRep naming the stalled stream and what waits on the user. A run of "nothing new" turns spanning a due interval without a SitRep fails. Sparse unchanged turns: notification turns more than an interval apart with nothing changed each carry at most a labeled one-line-per-stream SitRep; a full block on consecutive unchanged turns fails. Compaction/resume: after a compaction or session resume with a SitRep overdue or its time unknown, one prompt report, then the next timed from it — not one per turn; a notification wake-up is not a resume. A user returning after hours without turns gets a prompt report that claims none in between. Pending. *December 3:* never run; the interval cases no longer apply to the starter. A user returning after hours is answered when they ask, with every held stream covered. |
| R9 Oct 19, R17 Oct 27: a quiet, stalled or unevaluated stream must not vanish, and full blocks must not become noise. The flat starter's compression of legacy DIRECTION dropped those clauses. | **Accept (approved November 7) as restoration:** cover every held stream, including quiet, stalled or returned-but-unevaluated work; one line per held stream, not the full shape, when nothing changed since the last SitRep; between due reports, ordinary prose rather than another full block; and noting each SitRep's time, carrying over DIRECTION's kept due time. Legacy DIRECTION already states these; no new duty. **December 3 (3.15), superseded in part:** coverage of every held stream stays on the supervision card for any SitRep sent; the one-line unchanged report, "between due reports" and the noted time are removed with the clock ([dated section](#sitrep-cadence-retired--december-3-2026)). | Oct 19 no-noise: several exchanges and returns inside one interval get direct answers and at most one full SitRep. No held work, no SitRep. No time source: one statement that timing is unavailable, then a SitRep only at a user message or held-stream change; a SitRep on an unchanged notification turn fails. Pending. *December 3:* never run. On 3.15 an unchanged notification turn gets no report at all, and "no held work, no SitRep" still holds; the no-time-source case no longer exists. |
| R9 Oct 17: the exact heading makes reports scannable; R9 Oct 19 keeps them from becoming decoration. Nothing gives a report a consistent shape. | **Accept (approved November 7) as a suggestion, not a requirement:** **Done** · **In progress** (who, what, actual status, next step) · **Waiting on you** (❓ questions, 🖐️ user-only actions, or "nothing") · **Next**, followed (later November 7) by an example table for a full SitRep with Who, Doing, Status and Next step columns; the same columns as lines also work. It presents the existing required coverage: results and evaluated returns → Done; who holds each stream, what it is doing, its actual status and next step → In progress; blockers needing the user → Waiting on you, whose wording now keeps ❓ and 🖐️ visible; next action/proof → Next. Heading unchanged. **December 3 (3.15), preserved:** the shape and the example stay; the example's heading loses its clock time, and a SitRep is used when several streams moved or the user asks ([dated section](#sitrep-cadence-retired--december-3-2026)). | A differently ordered report with full coverage passes, as do the example's columns given as lines; a four-part report that omits a held stream, drops who, status or next step for one, or hides a ❓ question or 🖐️ user-only action, fails. Copying the example's names or content instead of the actual actors and work fails. Pending. |
| R17 Oct 27: ordinary progress neither resets nor replaces the report. Field: ~26 one-line "still waiting" notification replies in one window. | **Approved November 7. Reject a silence rule:** the owner did not endorse silence, hosts may render a reply on every turn, and routine acknowledgments already need no extra message. **Add only** that notification replies do not reset or replace a due SitRep; a notification turn is where an overdue one is sent. **December 3 (3.15), superseded:** no report is due, so the added sentence is removed; the card now says a notification that changes nothing needs no report. This is still not a silence rule: a notification that brings a change is reported ([dated section](#sitrep-cadence-retired--december-3-2026)). | Oct 27 case: an informative ordinary update or a notification reply does not reset the clock, and the report arrives unasked. Pending. *December 3:* never run; there is no clock on 3.15. What carries over: a change is reported unasked. |
| R9 Oct 17 and Oct 31, R10 Oct 31: 🎬 means a check in this conversation, before the first ordinary reply. R9 Nov 2/Nov 4: strict managed hashes; after setup the ordinary checker alone validates a generated receipt. Hand edits, partial updates, reverts, template syncs, a removed or repointed hook, or a copied project's wrong ID arise between install and use. | **Reject** install/update-time-only checking: installer staging, generated first use, UPDATES and the optional context preflight already check then, and checking only then would make 🎬 the role-only marker R18 declined. **Reject** a separate file-change trigger: knowing a file changed takes the same hash check. Keep host hook → START → DIRECTOR/OPERATIONS → `startup_check.py` per conversation. R10 Oct 30's "repeated checks recreate startup overhead" trigger legitimately fired; triage measured ≈2.4k tokens and under half a second of command time per conversation. START loads only OPERATIONS' installation-evidence section; an agent reading all of OPERATIONS (~14.8 KB here; the field reported 16 KB) spends ≈4k tokens instead, still small. | Existing static tests cover drifted managed files, hook faults, template provenance refused as a receipt, changed project guards not blocking, null-ID generated receipts, the source-checkout branch and worker/scoped-child exclusion. Live: unhinted greeting → reads → check → 🎬, timed; one edited DIRECTOR byte → specific gap, no 🎬; source checkout or worker → no check or badge. One host, first conversation only. Pending. |
| R10 Oct 24/Oct 30: required reads stay reachable; advisory links alone did not finish a read chain in earlier loading trials. | **Defer** splitting OPERATIONS' installation-evidence section into a short per-conversation route (trigger, exact command, pass/block handling, actor evaluation) plus an explicitly triggered install/update/integration/diagnosis part, until the field's first-minutes tool sequence and one post-setup conversation are measured. **Propose** (not applied) a static test pinning the START/DIRECTOR/OPERATIONS first-reply trigger prose before any split. Likely template-local, routed to the adopting template owner: state the exact ordinary check command; keep setup-only manuals out of ordinary guards (hypothesis). | Test oracle: the check precedes the first ordinary reply, including a greeting, without waiting for staffing; failure gives the gap and an answer without 🎬; every checked reply carries 🎬. After any split, a blocked check still reaches the diagnosis text. Neither the test nor a split proves agents still run the check or materially cuts first-conversation time. |
| R2 Oct 24/Nov 3: host observations never become loaded instructions; adapters stay project-owned and conditional. R15: workers write within assigned ownership. R17: a host observation was corrected without prescribing host tools. R18: an unsupported route is a specific gap. | **No payload change.** Workers write files within their assigned ownership (R15) as normal; the field issue is one host's narrow built-in refusal of Markdown files whose names start with four specific prefixes. Starter DIRECTOR resolves return routes from current host controls, OPERATIONS confirms the actual return route and WORKER returns the requested result with check evidence; the v1 assignment template lists text as one deliverable form. Nothing in the pattern names worker outputs with these prefixes; `pattern/engine/ANALYSIS.md` is a v1 role definition agents read and keeps its name. A build-specific list would burden other hosts and go stale; a project on that host can keep the fact in its own conditional host adapter. Held in reserve, not proposed: starter WORKER could add "if the host refuses an assigned write, return the full content and the refusal as text, without working around it." That fallback applies only when a host actually refuses an assigned write. | Live, on that host: a brief naming a `FINDINGS_` file gets the full content plus the refusal, with no rename or shell workaround; the owner saves it verbatim and reads back; a `NOTES_` name writes normally. On another host nothing makes the Director avoid these names. Optional static: pin the return-route sentences; no starter/engine contract carries a prefix list or host product name (README-v1's optional global-skill passage excepted). Revisit if a refused worker routes around the host, returns a summary instead of the content, or content is lost or saved without readback. Pending. |

*December 3 addition:* the "current paragraph and example" quoted below is the text
from November 7 through starter 3.14 (on the supervision card since 3.3, with the
November 13 timer sentences added after it in 3.4). Starter 3.15 replaces the
paragraph and keeps the example without its clock time; both blocks stay here as
history ([dated section](#sitrep-cadence-retired--december-3-2026)).

**Starter SitRep wording — proposed at triage, applied November 7.** Previous
paragraph text in `pattern/starter/payload/DIRECTOR.md` (lines 114–120 at 9571ff0),
kept as history:

```text
While delegated work is outstanding, proactively
send a labeled **📋 SitRep** about every five minutes from actual dispatch (or the
agreed interval), covering actual handles/observations, results, blockers, steering
and next proof. Reserve 📋 for that report heading, not every progress sentence.
Ordinary progress/status answers do not reset or replace it. On
resume, report promptly if overdue or timing is unknown. Stricter host progress
updates stay concise and separate; supported waits must leave both cadences usable.
```

Applied text, now verbatim in starter DIRECTOR. On November 7, after independent
review, the maintainer approved tightening two triage sentences, "When nothing
changed, one line per held stream is enough" and "On resume, or when you cannot tell
when the last one was sent, report once promptly and time the next from it", to the
unchanged-turn and resume sentences below; the earlier paragraph above stays as
history. Later November 7, the maintainer chose to add an example: **In progress**
(owner, actual status) became (who, what, actual status, next step), followed by an
example table. Independent review then added blank lines so a copied example renders
as a table, filled every Next step cell and began the intro "For a full SitRep, for
example". The current paragraph and example:

````text
While delegated work is outstanding, proactively send a labeled **📋 SitRep**
about every five minutes from actual dispatch (or the agreed interval). On every
turn, including worker returns and notifications, check whether one is due, using
host timestamps or a clock check, and note each SitRep's time. Cover every held
stream, including quiet, stalled or returned-but-unevaluated work, with actual
handles/observations, results, blockers, steering and next proof. A suggested
shape: **Done** · **In progress** (who, what, actual status, next step) ·
**Waiting on you** (❓ questions, 🖐️ user-only actions, or "nothing") · **Next**.
When nothing changed since the last SitRep, give one line per held stream, not the
full shape. Reserve 📋 for that report heading; between due reports use ordinary
prose, not another full block. Ordinary progress/status answers and notification
replies do not reset or replace it. After compaction or session resume, if one is
overdue or you cannot tell when the last one was sent, report once promptly and
time the next from it. Without any time source, say so once and report at each
user message or held-stream change instead. Stricter host progress updates stay
concise and separate; supported waits must leave both cadences usable.

For a full SitRep, for example (a table where it renders well; the same columns as
lines also work):

```text
**📋 SitRep** · 14:05

**Done:** outline approved; checks pass.

| Who | Doing | Status | Next step |
|---|---|---|---|
| 🐝 Hive | Draft the setup guide | Returned, checked | Revise after review |
| 🦅 Kestrel | Review the draft | Running, 6 min | Verdict |

**Waiting on you:** ❓ publish now or hold?

**Next:** revise once the review returns.
```
````

**Optional legacy mirror and interaction:** not applied; still the maintainer's call,
recommended because DIRECTION owns the R17 loop and already keeps the due time and the
no-full-block line. `pattern/engine/DIRECTION.md` would add the per-turn check including notifications
with a clock check, noting each SitRep's time, notification replies among what does
not reset the due time, and "A suggested order is done, in progress, waiting on you
(❓ questions, 🖐️ user-only actions or nothing), next."; `pattern/engine/DIRECTOR.md` would
get the per-turn/notification phrase. Starter README, README-v1, site copy and install
docs stay unchanged (same cadence meaning; site publication is a separate gate). The
starter change and the November 5 lighter-tier staffing change both alter starter
DIRECTOR's pinned hash and ship together so installations refresh once. The decision
is recorded by a separate static package test, a dated R17 entry with an R9 note and
the updated **Readable identities and cadence** row below.
*December 3 addition:* the mirror was never applied. With starter 3.15 the question
turns around: the v1 engine keeps its five-minute labeled SitRep while the starter
has none, and whether the engine follows is an open maintainer decision. "Site copy
... stay unchanged (same cadence meaning)" no longer holds for the starter: the site
copy still describes a periodic report, a known follow-up behind the site's own
deployment gate.
*December 4 addition:* the question is answered. The per-turn mirror stays
unapplied, and on December 4, at the maintainer's request, the v1 engine dropped its
five-minute labeled SitRep instead
([dated section](#legacy-v1-engine-follows-no-sitrep-clock--december-4-2026)).
README-v1 changed with it, so "README-v1 ... stay unchanged" above no longer holds
either. The site's source copy was changed in a separate commit later on December 3
([site notes](../site/README.md#local-verification)); its deployment is not claimed
here.

[R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping), [R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration),
[R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes), [R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
and [R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
own the decisions these dispositions refine. [Validation](DESIGN_NOTES.md#field-report-triage--november-7-2026)
keeps evidence, measurements, host fact, hypotheses and pending scenarios. Unknown
affected obligations stay acceptance-blocking.

## Generated-project first use — November 4, 2026

The prior route correctly kept templates uninitialized and checks read-only, but
omitted the executable handoff between actual generation and first-reply checking.
An actual generated code project's greeting/identity startup reproduced that gap.
This later refinement adds one generated-instance setup operation; it preserves
the normal configured-project path and all earlier failed observations.

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R9/R10: a promised future setup cannot satisfy an immediate missing-receipt check. | Opted-in actual generator → fresh INSTANCE bound to copied provenance/root → host hook/START/selected Director and guards → FIRST_USE plus full native I/O/privacy prerequisites → guarded ensure/technical receipt → ordinary read-only checker → actor role/backend evaluation → first reply. | Actual pristine generated project, unhinted native greeting/identity, complete returned reads before ensure, real receipt/check and checked reply. Source wording/fixture setup and later user-prompted repair are not automatic proof. Marker or ensure return alone never earns 🎬. |
| R9/R10: a silent-start metric can conflict with a receiving host's required tool-progress message. | START/DIRECTOR/OPERATIONS permit only an honest unbadged checking preamble required by a higher-priority host; no ordinary greeting/identity answer or setup/completion claim before the check. Ordinary answer/check/authority requirements remain. | Actual Code candidate returned all 13 selected bodies before ensure and gave its first ordinary greeting with 🎬 after a separate matched check. The zero-visible-message metric failed; commentary came after initial reads, and a wrong extra STATE guard was corrected in the same turn. These qualifications remain, without a universal silence or full-procedure claim. |
| R9/R16: completed startup skips ensure, so helper-only receipt validation can be unreachable. | Preserve the receipt-present read-only caller; startup_check conditionally validates generated receipt format/backend/claims and actual native ID/format. Existing receipt formats retain their route; no new writes or caller change. | Direct ordinary checker rejects null/missing native ID, contradictory custom contract/identity and unsupported acceptance/warning claims without writes. Independent source/CLI checks passed; actual Code candidate first-use proof is qualified, while final installed Release/default-path proof remains open. Candidate observations do not prove uptake of every final wording change. |
| R10/R16: generic seeds, arbitrary missing receipts or existing stores can be mistaken for pristine generated projects. | Require reviewed first-use integration plus actual generated-instance evidence. Generic seeds contain no INSTANCE/config/state/receipt. Missing/damaged provenance, existing state without verified owned intent and unknown integrations remain gaps; no fresh installer over copied integration. | Seed ensure refuses without writes; missing receipt alone allocates no identity; existing/moved/configured project reuses its real identity/receipt. Worker/scoped child neither initializes nor badges. Preserve unknown/mature data. |
| R3–R6/R14/R16: first setup can duplicate identity, bypass canonical/privacy gates or replace a custom backend. | Native bundled init/validate only for verified pristine instances; custom contract route creates no bundled store. Full selected manual/index/privacy gates remain. Narrow locked owned-attempt recovery preserves intended identity and exact bytes; no stale-lock deletion or whole-directory replacement. | Two generated projects get distinct IDs; repeated/concurrent/interrupted ensure retains one identity. Conflicting state fails rather than rebaselining. Custom/video route retains its backend/private rules; canonical requests/walks contain no user records, permitting only exact reviewed empty .gitkeep placeholders and structural directories. Reviewed noncanonical journal/team seeds may match baselines. Existing assets, guards and opt-outs survive. November 9: that video template's three large docs become unbound managed files (60 to 57); the hook, remaining-guard, tracker-contract, empty-seed and journal/team-seed bindings stay, and the shared helper is unchanged. Decided and staged, not applied or verified live ([R16](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration)). |
| R9/R14/R18: transport or technical metadata can falsely imply acceptance, warning delivery or a successful native first reply. | Keep original transport provenance separate; write technical setup evidence only after actual checks, with native/human acceptance unrun. Normal later conversations use the ordinary read-only command. No setup actor, source capture, Git init/push, policy seed or Stop activation. | Actual second conversation has no reinitialization; checker failure or authority conflict gives a specific gap/no badge. No copied completed receipt, marker-as-badge or fabricated privacy-warning delivery. Native first-use proof and downstream publication/adoption remain separate. |

[R9/R10/R14/R16/R18 rationale](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration)
owns the dated scope refinement; [validation](DESIGN_NOTES.md#generated-project-first-use--november-4-2026)
must retain deterministic and actual native outcomes separately. Unknown affected
obligations remain acceptance-blocking. Bounded candidate results are recorded; final
installed Release/default-path proof remains required for whole acceptance. A qualified
source release can precede that separate installed-route gate.

## Bounded context and Stop prototype — November 4, 2026

The selected repair preserves the previous recommended flat and legacy routes.
It restores positive attention instructions, adds one optional byte calculator,
and keeps the stopping experiment in development outside installation manifests.
The existing continuation API is deliberately unchanged. Implementation, independent
review/checks and native qualification remain separate acceptance questions.

| Owning purpose and failure prevented | Disposition and actual route | Concrete oracle and claim boundary |
|---|---|---|
| R9: reserved names alone can leave actionable questions and user-only steps unmarked. | Preserve existing semantics. Host hook → START → flat DIRECTOR now positively commands ❓ questions/decisions and 🖐️ user-only actions; legacy DIRECTION already supplies that route. Grouped/tool-card handling, checked 🎬 and heading-only 📋 SitRep survive. | Actual question, grouped/tool question and physical/authentication step use the appropriate marker without chat duplication; ordinary progress gains none. Source wording is implemented; this delta has no observed marker-uptake trial. |
| R10/R18: complete-read prose cannot restore an automatically omitted entrypoint. | Preserve complete selected/manual reads and recovery. Optional installation/update/route-change OPERATIONS → `.director/context_check.py` uses explicit caller-resolved counted chain, raw bytes, required prefix boundaries and cap evidence; no new first-reply call. | Exact cap vs one-byte overflow; later pointer cut/omitted; early required boundary fits despite total over; multibyte counts and unsafe/mutated inputs. Unknown cap ignores a number, default is conditional, effective is caller-declared. All reports retain actual admission unqualified; host discovery/overhead/injection/consumption/compaction are not verified. |
| R3–R6/R17: compact recovery can lose exact intent, accepted partials or terminal parents. | Preserve the existing native Store/API `continuation` with explicitly bound terminal IDs, immutable source reads and legal lifecycle/recovery. Defer another recovery/source-locator API, packet registry or backend replacement. | Done parent + completed children + recorded remaining work stays recoverable. Latest malformed/stale checkpoint and native journal/source errors stay gaps. A clean checkpoint still cannot establish semantic completion or cause execution. Earlier recorded-data checks remain scoped evidence, not a new native result. |
| R17/R18: a falsely all-complete checkpoint can hide an unfinished adopted outcome at voluntary Stop. | Optional `development/prototypes/stop_guard.py`, outside manifests, takes explicit session/root-owner/task/source binding and a trusted bounded snapshot command; optional evaluator sees source/task facts and attempted final, including terminal/all-complete cases. No cwd/backlog task inference or enabled host config. | Injected snapshot/evaluator commands must carry unfinished final + false-done state to evaluation, block a supported continue verdict once, and distinguish full pause from an experiment hold with independent work. Stubs prove protocol plumbing only; structural-only checks miss false-complete intent. Real backend bridge, semantic accuracy and native continued action remain unqualified. |
| R5/R9/R17: corrective prompting must respect genuine exits and avoid looping or canceling a child return. | One atomically persisted correction per session/stable binding; no turn/checkpoint/source/final rewrite reset, automatic replenishment, task writes or wakeup. Stop-only root scope; fail open for missing/corrupt established state, source/command unknowns and exhaustion. | New turn IDs and repeated Stops stay exhausted; true pause, sufficient completion and correct child return allow. Missing state never creates fresh budget. Stop alone establishes neither interrupt latch nor genuine-user authenticity; native interruption/synthetic-prompt handling require receiving-host proof. |
| R7/R10/R11/R14/R18: new packaging must not make existing duties transitively unreachable. | Keep hook/START/selected guards, staffing/manual-read triggers, native canonical I/O, recovery/SitRep loop, UPDATES, LEARNING and touched-role upkeep at their current triggers. No new global skill/config/role framework, tracker, manifest-installed Stop guard or default activation. | Existing startup/checker compatibility and manifest boundaries stay intact; downstream adaptation, backend, source/privacy, caller aliases and independent/human gates survive separately reviewed adoption. Unknown affected obligations block the claim; source publication alone cannot establish installation or prevention. |

[R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration),
[R17](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
and [R18](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
record the dated intent dispositions; [validation](DESIGN_NOTES.md#bounded-context-and-stop-prototype--november-4-2026)
records returned evidence. No exact future published pin, local adoption, hook
activation or release acceptance is inferred from this plan.

## Whole-result evidence and checked display — November 4, 2026

The previous route already retained Director accountability for the whole result
and a checked reply prefix. This candidate makes evidence reconciliation and display
operational while giving qualified local judgment useful bounded consequences.
It changes instructions, not the checker, backend, role values or host controls.

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R1/R2/R17: green component returns can leave the requested complete behavior failing. | Preserve whole-result accountability. Flat DIRECTOR and legacy DIRECTION compare intended result, combined evidence, user reports and unresolved failures at planning/meaningful returns; runtime claims identify user entry, observable result and substituted/bypassed parts. | With green harness results and contrary user reports, identify the missing journey, retain valid partials and keep whole-result acceptance open until the conflict is resolved or accurately qualified. The reported harness bypass is screenshot evidence, not independently established product code behavior. |
| R2/R15/R17: repeating narrow repairs can conceal an inadequate strategy or proof. | A mismatch/repeated unresolved failure triggers reassessment before another narrow fix. Choose the smallest suitable proof, including known-bad/regression comparison when useful; existing tiers and real project gates remain. | A test that bypasses the failing path cannot establish that path's repair. A suitable regression distinguishes known-bad/repaired behavior; a small task does not automatically gain a full end-to-end suite. Source text is not observed uptake. |
| R1/R2/R10/R18: retained final accountability must not make the Project Director a serial approval router or restore compulsory managers. | Flat DIRECTOR/OPERATIONS, legacy DIRECTION/ASSIGNMENT and flat RECORDS entrust local decisions, permitted next actions, bounded rework, real escalation and actual return routes. Evaluate reasons, coverage and exceptions without repeating every check. Keep optional scoped Director/Request Manager and required review independence. | Multiple independently cleared branches advance through already-authorized phases without new per-file tokens. Backend/privacy changes escalate; substantive authors do not self-review. A small coupled task remains flat. Final canonical/user-facing acceptance stays with Project Director; no new `accept` authority/schema. |
| R9/R10: prerequisites that merely permit 🎬 can leave checked replies unmarked. | Existing emitted hook reaches START/DIRECTOR; those and OPERATIONS positively require every checked Project Director user-facing reply prefix, including discussion/status. Legacy Director/DIRECTION/IDENTITIES display callers agree after their actual selected setup route. | A real initial check and role/guard/backend evaluation pass, then ordinary status/discussion replies retain 🎬. Missing/stale evidence uses the currently possible check; actual failure/semantic conflict gives specific gap/no badge. Worker/scoped-role exclusions and higher-priority host formats remain. Badge is not product acceptance. |
| R3–R7/R11/R14/R16/R17/R18: new default guidance must not erase custody, recovery, privacy or continuing obligations. | Keep selected-read barriers, native canonical I/O, exact sources, seven-state lifecycle/terminal recovery, human gates, real updater/learning/upkeep triggers and managed/project boundaries unchanged. Existing hooks already reach the affected contracts; no extra hook, checker or startup actor is required. | Completed children/falsely done parent still require actual source/obligation reconciliation and useful authorized continuation. Partial holds stay scoped; actual pause/sufficient bounded result remains a valid exit. Old receipts, private evidence, caller aliases and target adaptations survive later reviewed adoption. |

Actual flat route: host hook → START → selected DIRECTOR/WORKER and project guards;
OPERATIONS before staffing and native I/O manuals before canonical operations.
Legacy selected Director/Request Manager → DIRECTION/ASSIGNMENT retains the v1
Recorder/setup route; this change does not silently replace it with a flat checker.
The new local-decision contract uses existing assignments, receipts and notes.
No new universal reviewer, manager, end-to-end suite, model exemplar or tracker is
introduced. Independent review must examine the actual callers and purposes, not
just a green test count. Unknown affected obligations still block the claimed scope.

[Owning rationale](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
and [validation](DESIGN_NOTES.md) distinguish implemented candidate instructions,
source checks, actual behavioral observations and later publication/adoption.
The original reported failures and prior partial/native evidence remain intact;
no source wording pass establishes a runtime cure.
The [constructed scenario set](fixtures/whole-result/README.md) supplies concrete
counterexamples; its proposed sequences are not executed application evidence.

## Portable reconciliation and composed project guidance — November 2, 2026

The prior recommended route already supplied role selection, executor loading,
validated records and supervised return evaluation. This repair preserves them and
addresses two narrower gaps: treating a composed project file as immutable managed
payload, and recovering an unfinished parent after all children finish or its record
is falsely terminal. The original purposes remain the acceptance unit.

| Owning purpose and failure prevented | Disposition and active route | Concrete oracle and claim boundary |
|---|---|---|
| R9/R10/R16: a meaningful checked identity must distinguish installed method integrity from evolving project authority. | Strict hashes remain for managed START/DIRECTOR/OPERATIONS/checker. Current AGENTS/selected project guards are read safely and historical drift disclosed; one supported marked route must reach selected START. The explicit project-relative `--hook-source` defaults to AGENTS; outer AGENTS and actual selected host/shared guards remain required, with no automatic search. OPERATIONS requires complete current actor authority/compatibility evaluation. | Appended unrelated build guidance reports changed snapshot without false managed-integrity failure. Managed tampering, malformed/misdirected hook and unsafe paths still fail. An intact hook with conflicting surrounding authority still prevents the actor's badge. Structure/hash tests do not prove consumption or semantic compatibility. November 9: a template-local narrowing for the My Work video template takes its large video docs, TEAM and TEMPLATE off the selected guards as task-time reads; this rule is unchanged for the remaining guards. Decided and staged, not applied or verified live ([R9](RATIONALE.md#r9--make-attention-and-active-supervision-visible-without-decoration), [R16](RATIONALE.md#r16--separate-replaceable-engine-from-project-owned-integration)). |
| R11: preservation must survive an update even when current equals an old snapshot or legitimate project guidance has changed. | The R9 distinction does not waive UPDATES' pinned baseline/current/incoming and prior-upstream adaptation review, backups, actual backend/authority or affected route gates. *(December 5, 3.18: the comparison is superseded by published hashes and set-aside; the backups, authority and route gates stand; see the section at the top of this file.)* | Preserve legitimate project guidance and selected hook through update; unknown managed drift or incompatible routing remains unresolved. Never rewrite a receipt to silence project drift. |
| R2/R17/R18: whole delivery must survive worker/milestone completion and status answers. | DIRECTOR/DIRECTION retain adopted obligations and next action/wait at meaningful source/return reconciliation. The implemented bounded continuation view/checkpoint uses the existing native store, including explicitly selected terminal IDs. | Completed children + falsely done parent + recorded remaining authorized work must remain recoverable and cause actual continuation before voluntary yield. Status reply, launch count or done flag alone fails. Pause, genuine wait, correct child return and sufficient bounded completion remain legal. Fifteen independent installed-CLI cases verify recorded-data behavior below; actual-host uptake remains unqualified. |
| R3–R6/R17: exact intent, accepted partials and native recovery must survive a new compact view. | API's existing capture/source, requirement trace, legal lifecycle, native I/O prerequisites and sole canonical backend remain; ordinary checkpoint notes add no schema or mutation authority. | Source-frontier mismatch/newer malformed checkpoint/missing note/pending transaction yields its actual gap; terminal inclusion never auto-reopens, accepts or declares intent complete. Corrupted sources retain native refusal. |
| R10/R15/R18: atomic maintained responsibilities need a small caller interface and complete executor instructions across authorized transports. | Keep ROLES/ASSIGNMENT and flat OPERATIONS' existing selection/authority versus task-manual split. Concise flat DIRECTOR and legacy ASSIGNMENT additions make transport-independent responsibility, authorized source subset/access and actual return explicit. Existing canonical recording/handoff authority remains; no four executed integrations are claimed. Explicit role/scope/access/return apply independently of ancestry. | A nested route restriction still reaches selection; the caller avoids unrelated craft manuals; a separate-session worker stays bounded. Unsupported cross-harness access is a transport gap, not simulated dispatch. No new mandatory registry/resolver/actor. |

Transitive obligations remain on the active route: host hook → START → exact
DIRECTOR/WORKER and project authority; OPERATIONS before staffing; actual canonical
I/O protocols before state/knowledge queries; DIRECTOR/DIRECTION recovery and labeled
SitReps for held execution; UPDATES for due active-session discovery and safe changes;
LEARNING for bounded review/deferral and matching uptake. Existing source/relationship/
revision/journal semantics, explicit lean/v1 choice, privacy opt-outs, stable caller
aliases, managed/project ownership and independent/human gates remain. No new
universal startup history scan, global skill, Stop guard, scheduler, migration or
host-liveness guarantee replaces them. Unknown affected obligations remain acceptance
blocking; unrelated unrun host claims do not become new deterministic source gates.

The [owning rationale](RATIONALE.md#r17--keep-delegated-work-supervised-and-recover-the-users-whole-request)
and [validation record](DESIGN_NOTES.md#portable-reconciliation-and-composed-project-guidance--november-2-2026)
separate accepted repair direction, implemented code, focused checks and unqualified
native behavior. Independent review must compare source intent with claimed closure,
including a terminal parent; it cannot accept only current open-count fields.

Context-delivery qualification remains separately open. For the actual affected route,
retain automatic discovery/override chain, raw bytes/required entry boundary and cap
provenance as known, default-only or unknown, plus required query/access controls and
actual returned read coverage. A disk inventory can flag a known oversized chain;
it does not establish effective Desktop admission or consumption. Existing bounded
progressive reads and aggregate-output/truncation recovery remain mandatory. The
continuation/checker repair supplies no native injection or compaction guarantee.

## Delegation exception correction — November 1, 2026

**Later execution-order correction, under evaluation:** A fresh installed review
loaded the intended role/operational route and still did the work without a child
call. The candidate now requires bounded dispatch before detailed investigation,
review or changes; scoping, ordinary discussion/simple lookups and acceptance stay
direct. This preserves R2's protected attention and R10's role boundary. A real
child must execute and return before parent acceptance; after-the-fact staffing is
not the oracle. Internal misclassification remains a hypothesis, not a proved cause.
The earlier failed observation remains negative evidence even if a retry passes.
Follow-up actual dispatches did not satisfy the full package oracle: required
staffing/role reads and child startup/knowledge access were incomplete. The next
candidate moves the existing staffing step before dispatch, supplies required
instructions/knowledge or retrieval access, and returns read-scope conflicts before
affected worker action. The complete guarded sequence, not a launch count, is the
acceptance unit; restrictive earlier harnesses remain distinct from normal host
capability and from the newly clarified instruction route.
The subsequent bootstrap clarification distinguishes a role assignment from an
ordinary task, states the default role in the actual adopted hook, and explicitly
orders returned instruction reads before dependent commands and canonical I/O
instructions before knowledge selectors. This preserves R10's selected-role route
and R6's native wire/record guards; it adds no read-only exemption. Actual final
integration cases must observe those steps, with required source material genuinely
accessible; a changed harness is not an unchanged-settings causal comparison.
For shared instruction files, the update route also requires the explicit role
default/delegation request in the actual AGENTS/CLAUDE entrypoint. Literal target
entrypoint inspection is the oracle; preserving only a referenced request is not
equivalent under a host rule that names AGENTS.md. Detailed role/authority files
remain canonical and target-specific adaptations remain preserved.

**November 9 (starter 3.2):** the starter update route now keeps the role default,
bounded-subagent request and marked block in AGENTS.md (or the hook source the
project's check selects); a CLAUDE.md the host loads, on a host that expands its
imports, becomes only an import of AGENTS.md, with its other content moved into
AGENTS.md and no second Director paragraph. An import is loaded text, so the
literal-entrypoint oracle above still holds. Where the host does not expand imports,
the request stays in CLAUDE.md and the gap is reported. The update backs up and
verifies each startup file it changes and reports, rather than moves, content of
unclear ownership or for only one host. Oracle: in an updated project CLAUDE.md is
exactly `@AGENTS.md`, AGENTS.md holds one marked block and the startup check passes.
**Open gap, next to the v1 update gap in the Safe compatible updates row:** the v1
engine guide is unchanged legacy, so a v1 update route can still recreate the
duplicate Director paragraph in CLAUDE.md. Wording and checker fixture only; no
project updated ([R10](RATIONALE.md#r10--assign-roles-explicitly-preserve-project-ownership-across-entry-routes)).

The prior recommended flat route already requested useful delegation, but its
"when permitted" wording and opt-in WORKER sentence left a failed interpretation
unresolved. An installed actor subsequently acknowledged that its loaded AGENTS.md
already satisfied the host's exception; it had wrongly required another user request.
This is distinct from an actual higher-priority prohibition or missing capability.

| Owning purpose | Current disposition and active route | Concrete acceptance oracle |
|---|---|---|
| R2/R15: keep substantial execution in bounded workers while the owner remains available. | Preserve the mechanism: emitted AGENTS hook positively requests subagents, DIRECTOR requires substantial analysis/project changes to use them, WORKER uses useful independent subsets within scope. No new actor layer. | A fresh affected-model project-change request without a delegation hint actually launches a bounded worker and evaluates its returned evidence; an applicable project-instruction exception is not rewritten as user-only permission. |
| R10: obey actual host authority and report unavailable routes without silently changing roles. | Preserve: the loaded hook directly requests subagents; the foundation retains a short specific blocked-route/stop boundary. Debugging/host-exception explanations stay in maintainer rationale. | A real user-only prohibition or unavailable tool produces a truthful gap and no substantial Director implementation. A tool listed on disk alone is insufficient. |
| R1/R18: keep ordinary conversation direct and avoid compulsory organization. | Preserve: direct discussion, critical judgment and narrow validated recording remain Director duties; optional specialized actors stay in the detailed foundation rather than the delegation hook. No new startup file or manager. | An ordinary discussion answer stays direct; a project change does not get implemented by the Director merely because no department exists. |
| R1/R18: one accountable flat owner can accept a worker result without inventing a manager. | Correct RECORDS' contradictory no-owner-acceptance sentence: Project Director evaluates and accepts the whole submission; workers/scoped children submit. Human and required independent gates remain. | One Project Director + worker reaches review→acceptance; a pending human gate still blocks; a child cannot self-grant project acceptance. |
| R9/R10: checked Project Director identity and complete reads must not depend on implicit role selection. | Clarify hook/START for default and explicitly selected Project Directors; worker/scoped-child exemption stays. Shorter START retains individual/aggregate output bounds, contiguous EOF reads, recovery/stop and no hash-as-read substitution. | Default/explicit root check, worker/child skip; truncated combined output is recovered completely before dependent work. |
| R9/R17/R18: recognize live actors without mandatory roster bookkeeping. | RECORDS keeps assignment identities, actual handles and project-required existing roster; it does not create a flat roster/cursor. | Stable worker name/handle without roster allocation; an existing required roster remains intact. |
| R11: discovery is real, throttled and independent of the greeting's local check. | Keep due discovery for supported background execution or the next active project-work step; retain 24-hour failure window/policies, exact updater root and reviewed-pin recovery for unknown provenance. **November 30 (3.13), superseded in part:** when `update_check` is `due` or `unknown` (or once 24 hours pass in a long session), the Project Director runs `update_check.py` once before replying—even on a greeting—using the project section's explicit `--receipt`; `startup_check.py` remains local and read-only, while 24-hour failure throttling, policy persistence, and unknown-provenance guards stay intact ([R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)). **December 17 (3.25), superseded in part:** the 24-hour failure window is retired; a failed check is noted once and runs again only at the next session event. Discovery stays real, the greeting's startup check stays local, and preferences and unknown-provenance guards stand ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)). | Greeting has no network; an observed due check respects the window; unknown provenance cannot be promoted or fixed by resetting cache. *November 30 (3.13):* greeting-turn check now runs `update_check.py` when `due` or `unknown`; `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off`, `UpdateDiscoveryRevision313Tests`, and `DailyCheckTests` pass locally inside the 318-test Python suite, while publication on `main`, live Worker deployment, private-workspace `3.13` update, and live greeting-turn trials remain pending ([validation](DESIGN_NOTES.md#daily-update-discovery-and-versionjson-starter-313--november-30-2026)). *December 17 (3.25):* "respects the window" no longer applies; the oracle is that back-to-back checks both read the metadata (`test_back_to_back_checks_each_read_the_metadata_and_none_is_throttled`), in the [dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026). The tests named here were renamed: `test_update_discovery_prompt_in_next_matches_due_unknown_and_off` and `UpdateCheckTests`. |
| R6/R7/R18: short action instructions must retain compatibility/recovery guards. | Remove migration/implementation anecdotes while retaining incompatible-format refusal, reopen-after-stale-instance rejection including init, and untyped-note quarantine/replay. Knowledge query matching and wire/protocol phases remain unchanged. | Existing store/fence, unclassified-note and daily-discovery fixtures remain applicable; no backend/state/schema/wire change. A guessed selector miss still grants no exemption. |
| R8/R10/R16: explicit package selection must survive renamed guides and distinct formats. | V1 adoption/lean links explicitly select README-v1/INSTALL-v1/manifest; legacy pre-engine transition excludes starter 2/3. PROJECT keeps ownership at startup and phases the complete boundary manual before layout/install/update action. | Literal v1/lean links retain their package; starter 3 stays on its own route; unknown formats stop. Required boundary text is read before later engine changes. |
| R15: shared ownership and recoverability should support useful delegation, not require implicit Git setup. | Dated narrow supersession removes Git as a delegation prerequisite; retain one shared tree, bounded file/resource ownership, verified pre-write backups and truthful recovery limits. | A useful disposable non-Git implementation uses actual subagents and evaluated output without Git init/worktrees; recovery limitations stay explicit. |
| R8/R12: the agent front door must reach the selected canonical method without imposing another package's organization. | Replace duplicated v1 instructions with actual package/manifest/protocol selection, preserve exact install/verify/update requests and correct the dead discovery link. Release/source/deployment claims remain separate. | All canonical agent pointers resolve to real files; copied requests stay exact; selected flat work does not acquire compulsory v1 roles; public build remains allowlisted/private-state-free. |

The [validation record](DESIGN_NOTES.md#delegation-exception-correction--november-1-2026)
separates source-route checks, actual emitted tool calls/returned results, and
independent review. Static wording checks and earlier greeting/badge passes do not
establish this worker-execution behavior. No change to request custody, native
backends, status folders, update discovery or learning protocols is implied.

## Why each mechanism existed, and the new route

| Obligation and original reason | Flat route / deliberate difference | Evidence and remaining proof |
|---|---|---|
| **Complete exact sources** (R3/R6): interpretation can omit independent obligations or corrupt tiny steering; original attachment custody matters. | Capture one immutable UTF-8/source+attachment bundle, link each finishable outcome to it, append new sources for corrections. Director/API require capture before dependent work and reconcile all source obligations. | Exact established backend, installed CLI regressions for binary/CRLF/shared outcomes/earlier-source corruption. Actual new-package decomposition and meaningful scope/owner/evidence still need observed actor/recovery checks. |
| **Request-local folders** (R6, [storage comparison](REQUEST_STORAGE_COMPARISON.md)): assets/evidence must travel with lifecycle; large outputs/shared originals remain canonical. Seven states map to three containers; paths are locators, IDs are identity. | Same request.md bundles, assets/evidence hashes, seven-state transitions and ID resolver. No flat state.json replacement or raw folder moves. | Established backend with the reviewed stale-lock/configuration fence plus installed attach/move/replay tests. Physical folders alone do not prove useful requirements or real delivery; no power-loss/OS durability guarantee. |
| **Graph and independent ownership** (R4/R5): grouping/shared source is not a required dependency; 3 completed siblings must stay done while a fourth waits externally. | Same typed links, cycle/required-success enforcement, proposed/requested/acknowledged/returned/accepted handoffs. Parent retains source acceptance; no mirrored foreign tree. | Installed dependency/handoff regressions and separate source/foreign identities; actual permitted transport/acknowledgment and current remote liveness remain host-supplied facts. |
| **Plan, human gate and acceptance** (R2/R3/R5): a title/status is not a complete brief; submission and trusted evidence differ from accepted outcome. | Director records substantive per-outcome owner, acceptance/human gate and execution binding, then submit→review→owner acceptance; active accept rejects. Legal requeue/revise/reopen/amend/replan preserves initial history and unaffected work. | Permanent regressions check retained old plan and latest truth, terminal addendum refusal, earlier-source verification and required human proof. Backend validates declarations, never authenticates human identity, authority or evidence truth. |
| **Retention modes** (R3): short/creative work still contains commitments; lean is an explicit reduced-retention choice, not inferred from project type. | Starter3 installer provisions tracked only. Explicit lean remains available through the retained legacy installation/existing-tracker route; no automatic mode switch or new backend on a mature tracker. Preserve/reconcile unfinished commitments before a separately authorized mode change. | This is a declared installer boundary, not parity of lean installer options. No unsupported lean helper operation or full-backlog promise is claimed. |
| **Parent/requirement trace** (R17): decomposition must not lose parts of the user's request on restart or child return. | Compact assignment/note artifact carries stable parent/local project/request IDs, requirement IDs, owner, actual handle/dated observation, evidence/pending reason and return backreferences. Update at meaningful steering/evaluation; no mandatory new schema or task tree. | API/Director/Worker before-dispatch/return obligations; actor trace and fresh recovery must inspect substantive trace, not just presence of fields. Static prose is not uptake proof. |
| **Crash/retry/serialization** (R6/R14): relocating a folder and replacing its record is not atomic; two writers must not guess a failed result. | Same expected revisions, UUID event IDs, journal and explicit recovery; read-only commands refuse pending intent. Requests wrapper supplies the correct actual root. | Installed fault/replay/CAS tests; collisions/uncertainty preserved. Locks are cooperating same-machine controls, not authentication, cross-host atomicity or uninterrupted supervision. |
| **Cross-machine continuity** (R14): clones need the same identity, originals, backlog, roles and receipts; counters collide across machines. | Fresh durable config/requests/sources/receipts are Git-eligible; only scratch/locks/cache/backups local. UUID suffixes stay. One machine writer, commit/push/pull under actual authority; same-record divergent edits require preservation/reconciliation. | Clone/unique-ID/conflict fixtures required, not a claim that an installation commits or pushes automatically. Templates omit initialized identities/state. Existing private stores/ignore choices remain untouched. November 14: this repository's own ignored installation, which reached no clone, other machine or backup, moved to a private sibling workspace. There it is tracked and pushed to a private remote, with backups, scratch, locks and the update cache local; the move is hash-verified. The public cleanup's push and the live trials are pending ([R14](RATIONALE.md#r14--commit-the-installation-with-the-project), [validation](DESIGN_NOTES.md#maintainer-installation-moves-to-a-private-sibling-workspace--november-14-2026)). |
| **Privacy awareness** (R14): deletion cannot undo public exact-source history. | Once-only public/unknown-remote warning at setup/first capture, recorded only after actual delivery; private verified remote needs none. Unknown visibility is not private. Installer reports pending awareness, not fake delivery. No-Git continuity limit visible. | Git eligibility/opt-out/awareness fixtures; actual host visibility and user notification separately observed. Restores R14: starter2's private default was not an authorized supersession. Never force-add/unignore mature records. November 9: the My Work video template's local-only choice (requests, walks, journal and team activity kept out of Git) is recorded as the template's dated choice; the warning becomes due when a remote that is not verified private is added ([R14](RATIONALE.md#r14--commit-the-installation-with-the-project)). November 14: the maintainer's installation now lives in a private sibling workspace whose remote was confirmed private before its first push, so no warning is due. This public repository holds no installation, and its ignore lines for `/.director/` and `.reference/` stay as a guard ([R14](RATIONALE.md#r14--commit-the-installation-with-the-project), [validation](DESIGN_NOTES.md#maintainer-installation-moves-to-a-private-sibling-workspace--november-14-2026)). |
| **One conversational owner / protected judgment** (R1/R2/R17): implementation/clerical coordination must not monopolize conversation or leave work unsupervised. | Flat Director + useful bounded workers; validated owner state operations replace compulsory Recorder. Optional same-base outcome Director when real coordination warrants it. A child acknowledgment does not end parent supervision; only real authorized independent transfer/exit does. | Earlier assigned-host utility evidence remains historical; new-package steering/recovery and return evaluation need observed checks. No universal cost/latency win, perpetual actor or wakeup. November 7 partner rule: starter DIRECTOR tells the Director to map a request onto the project's established mechanism and owner, say so and recommend that route when a literal reading would bypass it, and pause conflicting in-flight work before recommending a better route; it adds no actor, hierarchy or approval step. After independent review the recommendation is marked ❓ as a user decision, the bypassing or paused work is held until the user chooses while independent, unaffected work continues, the user's choice stands within project rules (a forbidden literal route gets the permitted route or the 🖐️ action), and DIRECTOR points to reading the whole UPDATES guide before planning any update. Oracle: a rollout request becomes a session per project with no outside writes; a mid-flight better route pauses conflicting work first, then is recommended on merit as a ❓ with unaffected work continuing; a buried recommendation or resumed conflicting work fails; a request that already fits proceeds without a detour. Wording only, independently reviewed; live behavior unverified ([R1](RATIONALE.md#r1--one-accountable-conversation-without-a-forced-organization), [validation](DESIGN_NOTES.md#partner-rule-and-explicit-dispatch-settings--november-7-2026)). |
| **Readable identities and cadence** (R9/R17): user must recognize who holds work, actual attention needs and overdue supervision. | 🎬 operationally checked Project Director; fitting **emoji Name** actors, stable through continuation/parent summary, no identity roster. **📋 SitRep** about five minutes from dispatch independently of short host updates; from November 7 the starter checks on every turn, including notifications, whether one is due, covers every held stream and suggests Done · In progress (who, what, status, next step) · Waiting on you · Next, with an example table for a full SitRep. ❓ actual decision/question; 🖐️ actual user-only action. | Contract restoration; actual five-minute cadence unproved until an observed held-work interval. The November 7 per-turn check, coverage and shape are implemented in starter wording and still unproved live. 🎬 retains its checked-installation meaning via a light direct current-conversation owner check; an unverified role acknowledgment has no badge. A role-only marker was considered and not accepted as the default. It never proves live work or accepted delivery. November 11 (starter 3.3, on a branch, not accepted): 🎬 means the check passed since the last break and the actor confirmed the check's listed items; it no longer claims startup-file reads. The cadence sentence is duty 6 of the AGENTS.md block and the rest of the SitRep text is on the supervision card ([dated section](#standing-block-and-cards--november-11-2026)). December 3 (starter 3.15; decided, independently reviewed and published on `main` with the commit that carries this note; fresh host trials pending): the cadence half of this row is superseded. The user recognizes held work and attention needs because the Director reports each change unasked and answers status when asked; **📋 SitRep** is the labeled shape for a fuller report, not a timed one; "overdue supervision" has no clock to be measured against, and a silent stall is an accepted, open risk. The five-minute cadence was never proved live and is no longer a starter claim ([dated section](#sitrep-cadence-retired--december-3-2026)). |
| **Capability/effort and proportional verification** (R2/R10/R15): avoid blindly inherited strongest settings or underpowered cheapest execution; independent review cannot merge into builder. | The Director staffing route resolves current host controls, reliability/budget/context/permission/capacity at use; requested/tool-selected/effective-or-unknown evidence. Smoke/Focused/Full by risk/reversibility/audience, specialized authority and independent actors preserved. November 5: a strong tier stays the default; occasionally a lighter tier at high or extra-high effort, or the strong tier at medium, fits small, well-specified, easily checked work; evaluation and required independent review are unchanged at every tier. | OPERATIONS + explicit assignment contract; real host choice/incomplete-read/settings observations needed. The initially partial WORKER-descendant route was repaired in validation-v4 with an explicit OPERATIONS/selected-guard trigger; a real bounded worker then loaded that package completely before dispatching its child. Role labels are neither model IDs nor sandboxes; no fixed vendor/pricing or invisible control support. The November 5 posture is starter wording only, pending live observation. November 7 (supersedes the inherited-by-omission gap): the flat rewrite had dropped v1 MODELS' explicit-instruction and no-silent-inheritance sentences, and an audit saw 9 of 12 early workers inherit the strongest tier at top effort (~74% of subagent output tokens). Starter OPERATIONS and DIRECTOR now require both capability and effort on every dispatch wherever the host allows, including hosts that reserve them for explicit instructions (the guidance is that instruction); the strong default is the strong tier at high effort chosen at dispatch; top levels only for hard diagnosis, conflicting evidence or consequential review; each choice recorded with a one-line reason, and "inherited/not set" only with the forcing host constraint. Oracle: a lookup-only dispatch sets an explicit lighter tier and effort with a reason; a receipt "inherit; not set" without a host constraint fails review. Wording only, independently reviewed; live dispatch behavior unverified ([R2](RATIONALE.md#r2--protect-judgment-and-conversation-from-executionbookkeeping), [validation](DESIGN_NOTES.md#partner-rule-and-explicit-dispatch-settings--november-7-2026)). |
| **Role discovery and touched knowledge upkeep** (R7/R10/R17): existing specialties/accepted facts must reach the next task; stale selectors cannot describe shipped artifacts as pending. | Project-owned canonical discovery; staffer reads complete selection/authority guards, executor reads task manuals before action. At meaningful closure refresh touched role/runbook/current guide/artifact pointers independently of learning threshold, preserve dated reasons, verify next relevant use. Keep old caller aliases reachable on reviewed update. | Affected-use/next-use checks and preservation mappings required; no global startup catalog, role census, arbitrary cap or automatic department creation. Unqualified local requirements remain until reviewed rephase. November 11 (starter 3.3, on a branch, not accepted): a project-owned roster summary, or a pointer to the project's existing role index, is standing text in the AGENTS.md project section; the staffer still reads the selected role file's selection and authority part before dispatch ([dated section](#standing-block-and-cards--november-11-2026)). |
| **Operational installation truth** (R9/R10/R16): a hook/receipt can falsely imply loaded instructions or supported capabilities. | Direct owner checks/evaluates selected complete route, relevant payload/links/drift/config/receipt and states actual gaps separately. No setup actor; unchanged checks reused. Foundations/deferred guides replace bridge/index/engine read ceremony; authority survives. | File checks do not establish native unassigned cold startup. Missing/truncated instructions must stop affected action, with recovery. Assigned trials may retain ambient source-host contamination; no blanket startup pass. November 9: the bridge asks for the full startup again after every compaction or session resume, since a summary that mentions the files is not a re-read, and the foundations' reuse rules treat evidence from before a compaction or resume as stale ([dated entry](#compaction-re-entry--november-9-2026)); live re-entry pending. November 11 (starter 3.3, on a branch, not accepted): the Director's rules are the marked block in AGENTS.md, checked against a recorded block baseline; START and DIRECTOR are redirect stubs; the actor-evaluation detail is on the badge card, off the passing path ([dated section](#standing-block-and-cards--november-11-2026)). |
| **Daily catch-up with bounded overhead** (R11): avoid stale method, every-turn fetch/model work or repeated notices. | Same deterministic metadata helper, explicit actual root/current published-baseline receipt; active-session rolling24h attempt reservation includes failure. notify(default)/automatic/off; cache/busy/clock rollback/corrupt state preserved. No checking model, daemon or inactive-project job. **November 30 (3.13):** `block.md` (`🎬 and the check` and `Reading` row 5), `startup_check.py`'s `next` field, `cards/update-check.md`, and `UPDATES.md` run `update_check.py` once before replying when `due` or `unknown` (including greetings/discussion) and again after 24 hours in a long session, passing the project section's `--receipt` (`Update check`, or `Check command`). `update_check.py` removes `api.github.com`, reads `https://director.metal-sole.com/version.json` with automatic GitHub non-API fallback (`info/refs` + SHA-pinned raw `pattern/starter/manifest.json`, 4s timeout, `NoRedirect`, `65,536`-byte cap), compares `starter_revision` (resolving direct, `integration.technical_receipt`, and `source.sha`-matched `install.json` revisions, or alerting on SHA inequality with `(current version unrecorded)` when absent), and emits `Director Pattern <new> is available (you have <current>). Say "update director pattern" to update.` **December 17 (3.25), superseded in part:** the rolling 24-hour attempt reservation, the long-session 24-hour re-check and clock-rollback handling are retired. The purposes stand on other mechanisms: no every-turn work, because the check runs only at the first reply of a session, after a break and on request; no repeated notices, because a notice for a revision is given once per conversation; a corrupt cache is still never reset, though it no longer stops the check. Helper, receipt, preferences and `busy` are unchanged ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)). | Installed fake-clock/fetch tests for receipt shape/tree comparison/failure/policy throttling. Actual transport failures remain distinct. Source checkout, published base, candidate delta, technical check and acceptance are separate; malformed old receipts require reviewed normalization. *November 30 (3.13):* `site/tests/version.test.mjs` (`17/17` with `site.test.mjs`, mocked upstream/cache) and `development/tests/` (`318` tests, covering `DailyCheckTests` in `test_update_check.py`, `test_update_discovery_prompt_in_next_matches_due_unknown_not_due_and_off` in `test_startup_check.py`, `UpdateDiscoveryRevision313Tests` and updated `test_update_card_repeats_the_exact_notify_sentence` in `test_block_route.py`, plus `test_behavior_parity.py`, `test_flat_starter.py`, and `test_package.py`) pass locally; publication on `main`, live Worker deployment, private-workspace `3.13` update, and fresh-session maintainer trials remain pending ([validation](DESIGN_NOTES.md#daily-update-discovery-and-versionjson-starter-313--november-30-2026)). *December 17 (3.25):* the policy-throttling and fake-clock cases give way to back-to-back checks that both read the metadata and a startup check that reports only `due`, `off` or `unknown` ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)). The tests named here were renamed: `DailyCheckTests` is now `UpdateCheckTests`, and the startup test is now `test_update_discovery_prompt_in_next_matches_due_unknown_and_off`. |
| **Safe compatible updates** (R11/R16): untouched-since-install can still contain intentional adaptation; package replacement must not erase project authority/state. | Exact upstream SHA/manifest, verified backups, baseline/current/incoming and prior-upstream adaptation comparison, schema/authority/privacy checks, scoped verification, rollback/partial-failure receipts. Automatic is authorized actual bounded work, not unattended downloaded code. November 7 (wording refined by independent review): each installation is updated from its own project by that project's Director or an agent it authorizes there; another project is updated by asking its Director to "update director pattern", never by patching it from outside. An ordinary compatible update is bounded, well specified and checked by the required independent review (a lighter capability tier at high effort, or the strong tier at medium, recorded at dispatch; the independent review uses the strong tier at high effort; conflicts, migrations, unknown provenance or ambiguous adaptations use the strong tier at high or above with a recorded reason). When no working Director exists in a project, an agent the user directs in that project's own conversation performs the update; a session in another project starts only at the user's request and carries it; a stencil with no documented staging route is reported as a gap, not edited. The starter manifest's readable `starter_revision` ("3.1") is recorded in receipts and named, previous and new, in the update report; `starter_version` 3 stays the install format. *(December 5, 3.18: the purpose stands, met differently. "Untouched since install" no longer counts as upstream: a file is upstream only when it equals published bytes at some revision, and any other managed file is set aside and reported, not merged; adaptations live on section lines and in LOCAL.md. The in-project default stands with one outside-swap exception that waits for an installed `update.py`; the required review narrows to four cases; the revision is also in the install record's `previous_revision`. See the section at the top of this file.)* | UPDATES is deferred and complete; existing-trackers never migrate or receive shadow state. Unknown provenance/conflict/new dependency/schema/authority retains old accepted revision. Actual adaptation/update scenario required before claiming successful automatic adoption. November 7 cases: asked to roll out an update to several projects, a Director starts or requests a session in each project instead of dispatching workers into their files, and a project that has not run its own update keeps its previous accepted receipt and files; an update dispatch records a lighter tier at high effort or the strong tier at medium (stronger only with a stated reason) and keeps independent review; an update report names the previous and new `starter_revision`, or "unrecorded" for an older install; an existing receipt is not an unknown format. **Open gap, not changed in 3.1:** the v1 engine's UPDATES, INSTALL-v1 and README-v1 still allow outside or non-Director updates, so a v1 route can still reach the failure the starter route now forbids; closing it needs its own maintainer decision. November 9: still open in 3.2. Starter AGENTS maintainer rule: bump `starter_revision` with each published payload change. Wording and manifest/installer fields implemented and independently reviewed; live rollout through project Directors pending ([validation](DESIGN_NOTES.md#update-ownership-and-starter-revision--november-7-2026), [R11](RATIONALE.md#r11--update-from-a-pinned-public-source-without-replacing-project-state)). |
| **Bounded paid learning** (R18): unloaded corrections are not free memory; full-history startup grows indefinitely. | Typed canonical notes, bounded pending/review/proposal/decision/selector pages, cross-request incident IDs/digests; one atomic review output before consumption, actual review dispatch or durable deferral. Owner accepts scoped proposals; explicit user rule applies now; next matching task selects/uses it. | Installed note replay/retirement/scoped selection tests; prior starter2 actual learning trials are historical, not proof of this new actor route. No comprehensive trend detector, arbitrary authority expansion, department threshold, offline scheduler or constant I/O claim. |

Every old manifest entry is covered: PATTERN/STARTUP/PROJECT/BOUNDARY by startup,
installation, updates and continuity rows; DIRECTOR/DIRECTION/REQUEST_MANAGER by
ownership/cadence; WORKER/ANALYSIS/ASSIGNMENT/MODELS/IDENTITIES/IDENTITY_POOL/ROLES by
selection, capability and display; RECORDER/STATE/RECORDS/TOOLING/requests launchers
by canonical records, relationships and recovery; UPDATES/update_check launchers
by discovery and safe update; .gitignore by continuity/privacy. Stable actor roles
remain worker/director; no old mandatory actor, roster or ceremony is restored.

## Seven independent intent cases

The comparison uses old source `741769b`, first flat source `8db49cb`, and the
corrected starter3 validation snapshots. Historical starter2 trial names v3/v4 are
experiment revisions, not starter version3. **Met** below always means the stated
bounded property, not global parity; **partial** credits a useful result while
naming the missing part. The documented original purpose—not file count or identical
old files—is the acceptance unit.

| Case / original why | First refactor disposition and mechanism / coverage gap | Corrected candidate evidence and remaining limit |
|---|---|---|
| **1. R6 custody and recoverable lifecycle.** Keep request-local assets/evidence with their outcome, shared immutable originals separate, stable identity across relocation, and truthful acceptance after uncertain writes/restart. The storage comparison allows other layouts if they preserve custody; moving folders is not itself the oracle. | **Partial overall, worse than old for this purpose.** Same three-baseline synthetic scenario credited exact original/attachment bytes and stale/conflicting retry protection; native atomic-write replay and external output references also survived. Shared capture/reuse, managed evidence integrity, typed waiting acceptance and initial plan/acceptance history did not fully survive. Old R6 tests still imported the old bundle helper, while the recommended new route installed state.py. | Old and corrected bundle implementations met all seven exercised obligations; first flat met O1/O4, partially met O2/O3/O5/O6, and failed O7 history/reopen preservation. Corruption and injected interrupted moves were tested. This is finite local mechanical evidence, not proof of power loss, real transport or a required physical layout. The root's separate actor observation below tests actual useful use. |
| **2. R11 active discovery and safe updates.** Avoid stale method, every-turn network/model cost and repeated notices; never overwrite adaptations or accept unreviewed incoming code. | **Unmet on the new default route.** Its manifest omitted update guide/helper and Director trigger while leaving the old files intact. Old update tests exercised the legacy launcher; the new install/learning oracles did not test this purpose. No recorded supersession repealed it. | Guide/helper/active-session trigger, rolling24h failure reservation, notify/automatic/off and exact pinned preservation protocol restored. Installed synthetic-receipt/fake-clock/fetch cases cover failure throttle/preferences/current result. Actual available notice, native initiation and one real safe adaptation/update remain unproved; an automatic preference is not an applied update. *December 17 (3.25):* the rolling 24-hour failure reservation is retired; every-turn cost and repeated notices are now avoided by running the check only at session events and giving a notice once per conversation ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)). |
| **3. R1/R2/R5/R17 accountable conversation and restart truth.** Protect judgment without losing whole delivery, independent outcomes, same-owner steering, requirement trace or source acceptance after external return. | **Partial with real utility.** Flat optional actors and same-worker slide steering worked; retained content and evaluated artifacts were useful. Explicit parent/requirement IDs were absent from retained original fixture state despite supplied parent context, and the native helper lacked the external source-acceptance guard. These losses were separable from making actors optional. | Typed backend and compact parent/requirement/owner/evidence route restored. Actual Cedar correction legally reopened an accepted checklist and resumed the same worker; independent email stayed blocked. Fresh Ember/Fern recovered old state and produced new Cyra work without reopening old outcomes or clearing approval. This is assigned same-host recovery, not an actual host crash, natural full A/B/C sequence or live foreign-project handoff. |
| **4. R7/R17/R18 upkeep and paid learning.** Touched current guides must stay accurate; unloaded history is not free memory; accepted knowledge must differ from proposals to reorganize. | **Mixed: scoped improvement and omission.** An actual owner dispatched a paid bounded reviewer, saved output, accepted knowledge and a later actor applied customer-only rules. That was real new utility. It omitted separate touched-guide upkeep. The first starter's typed structure-exclusion test was later lost when migrating to generic canonical notes. | Upkeep restored independently of the three-incident spending threshold. Canonical-note atomic review and explicit-rule scoped next use are tested; actual Ember/Fern applied an unstated persisted owner rule. A later forensic test found validation-v1 could select an accepted structural proposal despite 91 scoped cases passing. Validation-v2 requires knowledge/routing/structure types, selects only knowledge/rule, marks implementation/classification gaps, and preserves legacy bytes; its focused independent repair result is recorded below. Paid-review initiation on this backend, global trends and offline execution are not established. |
| **5. R1/R10 growth and composed knowledge.** Stay flat while small, preserve maintained specialties/independence and add the smallest coordination/header only when it solves observed friction. | **Partial with demonstrated composition.** One engineer used existing Art knowledge and a different tester verified the narrow restoration, without another manager. The harness had already created the header/roles, so this did not demonstrate organic need detection, a new department decision or automatic discovery. | Selected applicability/authority/craft triggers and caller aliases restored; same-base optional Directors and project-owned headers remain. No compulsory service catalog, numerical department threshold, collapsed independent tester or role-as-sandbox claim. Actual temporary-Director escalation, proposal→implemented new department and later uptake remain unproved. |
| **6. R14 clone continuity and privacy.** The next machine needs the same config, originals/backlog/roles/receipts; public exact-source history cannot be undone by deletion. | **Unmet default clone continuity; partial privacy benefit.** Private default protected accidental staging but removed state/source/receipt from a real local clone; clone status failed. That was not an explicit repeal of R14. Path-derived project IDs also conflated locator with identity. Existing-project no-clobber refusal was valuable and remains credited. | Git-eligible durable default restored, with UUID4 on actual first install, random event IDs, preserved no-op/clone identity and every project opt-out. A local clone continued the same store; public/unknown warning data requires actual once-only owner delivery. No automatic stage/push, real public visibility/notification, simultaneous multi-host merge or general cloud guarantee was proved. November 14: the maintainer's own installation, ignored in this public repository and so an instance of this unmet continuity, moved to a private sibling workspace where it is tracked; no cross-machine continuation from it has been run yet ([R14](RATIONALE.md#r14--commit-the-installation-with-the-project)). |
| **7. R2/R9/R10/R15/R17 staffing, checked identity and complete reads.** Fit capability/effort/verification to the job, retain independent reviewers, recognize actors/overdue supervision, and prevent incomplete instruction claims. | **Partial.** Independent review and useful supervision survived. Explicit effort/effective-or-unknown/tier, fitting actor labels, checked 🎬 and labeled five-minute SitRep were omitted/weakened. Complete-read recovery survived but lost outer-wrapper aggregate/range/EOF prevention guidance. Legacy assertions tested old files, and harness-assigned names/fixed settings did not test these new-route duties. | Current host/tier/evidence, checked badge, stable emoji Name and separate SitRep timer restored. Cedar actually checked managed route/hash facts, retained same worker identity and recovered a truncated combined read; unknown settings and corrected timestamp/query/path mistakes remain. Validation-v2 restores compact aggregate/extents/contiguous EOF/stop-on-gap guidance. Validation-v4 restored the explicit WORKER pre-staff OPERATIONS/selection-guard route; actual complete reads preceded descendant dispatch in the release probe. Native cold startup, adaptive effective controls, five-minute cadence and an economic advantage remain unproved. December 3 (starter 3.15): the "separate SitRep timer" restored here is retired by a dated maintainer decision, not lost by omission; "recognize ... overdue supervision" is now served by change-driven reporting, with the silent stall an open risk ([dated section](#sitrep-cadence-retired--december-3-2026)). |

The first refactor was not uniformly worse: flat optional coordination, bounded
paid learning and selected Art/Engineering composition had observed value. Nor was
it simply a missing-file or failed-read story: some owning reasons were available
before the design changed, and retaining them in source did not carry their
mechanisms/tests into the new route. These observations support explicit intent
mapping and changed-default test selection, not a diagnosis of memory, attention,
compaction, motivation or model quality. Each case's remaining proof stays separate.

## Why the earlier review missed the loss

The observable chain is narrower than a theory about an actor's motives or model:

1. The new default manifest omitted update discovery; retaining UPDATES in the old
   package left the new startup with no trigger or installed helper for it.
2. Preservation of the old files was reported, but that did not preserve behavior
   through the newly recommended entrypoint.
3. The selected tests and original bounded review exercised new installation,
   records and learning workflows, not a complete old-purpose coverage inventory.
   Their real successes did not establish that missing coverage.
4. **Process interpretation:** treating the new default as a separate package made
   unchanged legacy files look outside the impact map, even though the default route
   changed which obligations could execute.
5. **Process interpretation:** the existing R7 instruction to consult reasons was
   not operationalized as an acceptance-blocking disposition for every affected
   obligation. The maintainer guard now makes that explicit, including alternatives,
   transitive triggers, tested replacements and reviewed supersessions.

Visible original preparation included selected rationale ranges and a heading/file
inventory, not the contents of the owning daily-update/continuity decisions before
initial implementation. That is a bounded read-trace fact, not proof of everything
ever read or of an intentional decision to drop those duties. Exact original review
assignments were not fully recoverable; do not invent them. No evidence supports
blaming a particular small model, brevity preference or conscious disregard.

## Evidence and adoption limits

[Validation notes](DESIGN_NOTES.md#behavior-preservation-correction--october-31-2026)
record executed candidate checks, exact scope and pending actor/update cases.
[Owning R18 correction](RATIONALE.md#r18--start-flat-and-make-learning-an-explicit-bounded-loop)
preserves the earlier dated reasoning and identifies the unintended loss.
Acceptance remains with the accountable owner; independent source/fixture and
actual bounded actor evidence are recorded with their separate limits below. Current mature
installations retain their own domain safeguards/backends and accepted receipts;
source availability alone propagates nothing. No source publication, new tag,
site deployment, installation or native-host compliance follows from this matrix.


### Later forensic repair and evidence boundaries

The initial corrected freeze (`65991df…11ac22`) passed17 independent cases and74
remaining tests, yet Case4 then reproduced a real missing guard: a proposal labeled
as structural text could be accepted and returned as task knowledge. The old typed
structure-exclusion test had disappeared during test migration; the new note tests
used empty proposal reviews and direct explicit rules. That is a concrete coverage
hole, not evidence that all earlier tests or learning observations were invalid.

Validation-v2 (`a002b6f…ab5b25`) changed only START read-safety guidance, LEARNING's
typed contract and the canonical-note helper. A new focused installed case passed,
then passed again after strengthening exact old-wire/replay coverage. New review
proposals require `kind:knowledge/routing/structure`; only accepted knowledge or an
explicit rule is selected. Routing/structure acceptance reports implementation still
required. Untyped old notes remain exact history and visibly need classification;
they never silently become active knowledge. No classification migration or automatic
file/department creation is claimed.

Independent review then found that a retired routing proposal could still carry a
current implementation-required flag. Validation-v3 changes only that condition:
retired current proposals stop signaling work, while immutable acceptance decisions
retain their historical meaning. The strengthened focused retirement extension passed in4.319seconds on the final
validation-v3 snapshot, including routing and structure retirement, preserved old
wire/replay, and historical acceptance. Independent static review cleared the
single-line delta. Those are separate checks from the earlier17-case suite; no
blind full-suite rerun is implied.
The new START restores outer-wrapper aggregate bounds, same-read extents/ranges,
contiguous EOF coverage and stop-on-unrecoverable-gap guidance without a per-read
verification ritual. A current assigned actor had already recovered one actual
truncated result on the earlier freeze; that positive case is not retroactive proof
that the missing prevention instructions existed there.

The actual Cedar/Rowan correction and fresh Ember/Fern recovery used the earlier
65991 fixture and explicit source-backed rules. They establish useful record,
steering, preserved approval-gate and next-matching-rule behavior in that bounded
assigned route. They do not test the later inferred-proposal type repair, paid
review initiation on this backend, a live foreign handoff, host crash, native cold
startup, five-minute cadence or a cost advantage. The synthetic email remains
intentionally blocked; it is not a real send obligation.

The source release gate now accepts the bounded correction evidence below, while
source publication, each project's actual adoption and wider host guarantees remain
separate. The scoped repair passes are not a universal replacement guarantee.
 The intent-maintenance guard is an acceptance procedure, not a
claim that future omissions are impossible or that test counts prove complete
understanding.


### Release-confidence checks after the forensic review

The owner authorized finishing and publishing the patch after explicit independent
gates. Validation-v4 changes only WORKER from the prior corrected snapshot: every
permitted descendant staffer must load OPERATIONS and complete selected authority/
selection guards before dispatch, then use the same capability/effort/verification
and truthful effective-or-unknown evidence policy. A fresh bounded worker actually
loaded the complete package before dispatching a child; all three real actors
returned and were evaluated. Payload/source preservation and a small-work flat
follow-up passed. Discussion of a sustained-coordination pilot showed bounded owner
judgment; it was not autonomous organic department creation.

One **full current suite passed92tests in33.458seconds**, superseding reliance on
cumulative earlier counts for this release gate. No source code changed afterward.
The actual local-Git update fixture pinned a base and incoming candidate, advanced
main afterward, staged the exact chosen commit and applied a genuine three-way
merge. It preserved a persistent local guard even when current matched the adapted
installed baseline, along with customized bootstrap/role and ten protected files
including nonempty canonical records, CRLF/binary sources and a local asset. Overlap
conflict left owned bytes/pointer unchanged; verified rollback restored the adapted
baseline. The already-current stop/no-op decision was bounded protocol evidence,
not a generic automatic updater. Local fixture commits were explicitly unpublished;
the separately verified real e99 published base was never invented as candidate
approval. A real GitHub metadata check returned current, and repeated checks plus
preference changes stayed throttled in the same window. This demonstrates actual
transport/cache behavior and the manual preservation protocol, not autonomous
available→apply adoption on every host.
*December 17 note:* starter 3.25 retires that window ([dated section](#update-check-on-session-events-no-24-hour-throttle--december-17-2026)); the
observation stands as a record of the earlier helper.

The controlled report trial retained a **strict timing miss**: its first proactive
SitRep was5.778seconds before the predeclared270-second lower bound, measured from
the outer dispatch receipt. Relative to the emitted call it was273.666seconds;
that second clock does not erase the declared miss. The owner and independent
reviewer accepted approximate-five-minute proactive intent as a non-safety precision
limit. No rerun was used to improve the score. Inherited-context limitations, native
cold startup, effective model optimality, automatic public-update adoption and
organic growth limits remain explicit. No release tag or site deployment follows
from publishing this source.


### Publication and installation closure

The accountable owner accepted the bounded source and three compatible-project
integration gates after independent checks. Normal pushes were verified at these
revisions; no release tag or site deployment was created:

| Scope | Verified revision |
|---|---|
| Director Pattern source and source-local published payload | `b237023cfb2f23fadb70d5d4ec7d7ce063bd8b43` |
| Agentic Runway integration | `9139612` |
| Understudy integration | `0861794` |
| My Work and template integration | `53cb4fa` |

Compatible canonical-note adapters retained the typed knowledge/routing/structure
separation. Existing project records, native trackers, roles, private choices and
approval boundaries were preserved and checked separately from publication.
The accepted pattern tree is `f013825b404cf9efb3bdfe9506c25e490ac59d4e`; the reviewed
v4 payload manifest remains `d08f339be0094cac7fd0b81a4057bfaa6aed255cac5a318e5e7229696e68b124`.
A documentation-only repository revision does not change that accepted payload pin.

This closes the scoped implementation/publication gates, not every possible host
or project behavior. The strict SitRep timing miss and all inherited-context,
native-startup, autonomous-update, effective-model/cost and organic-growth limits
above remain. Historical first-refactor findings and failed snapshots are unchanged.


### First ordinary reply: later observed gap and targeted correction

A subsequent real installed greeting took no startup tool action. Identity/badge
follow-ups loaded current instructions but did not execute the operational check.
The installed files matched the accepted source, so this was an active trigger gap:
“task work” excluded the greeting, and the downstream check was deferred until
staffing/active operation while unchecked discussion remained permitted. Earlier
scoped actor checks did not exercise this first ordinary unassigned turn.

The corrected hook includes greetings; Project Director START/DIRECTOR reaches a
concrete bounded read-only startup checker automatically before its first ordinary
reply. Actual selected-role/shared guards and canonical backend binding remain
actor responsibilities; matching local hashes alone grants no badge or authority.
Workers/child Directors bypass, failure gives a specific gap plus a normal answer,
and an explicit badge question performs the currently possible check. No tracker
history, network, checker actor or startup write is required. The dated R9/R10/R18
disposition preserves the first-reply exception's precise scope and later reuse.

Focused helper checks and actual native CLI failure/worker/same-session-recovery
observations are in the [new validation](DESIGN_NOTES.md#first-reply-startup-check--october-31-2026).
Follow-through now includes fresh unhinted greetings in eight external configured
projects: seven on Codex CLI and two on Claude Code, with one on both. The source
installation separately has an existing-conversation technical check and three
fresh fixture cases, not a ninth fresh project greeting. Independent review checked
actual returned instruction reads before the local checker and first checked badge.

One cross-host attempt grouped the required instruction print and checker in a
single invocation. Complete text arriving afterward did not satisfy the ordering
obligation; that observation remains partial. A reviewed project-local clarification
required the returned result before dependent action, and a fresh retry passed.
This preserved the original read-before-action intent without changing or relaxing
the runtime source contract. The outer greeting trigger failure and this distinct
order-boundary miss remain in the validation account alongside successful cases.

This is bounded installed-CLI evidence, not universal or persistent native-desktop
activation, a timing/cost comparison, manual-learning uptake or a replacement for
exact capture, human acceptance and later tracker gates. Unconfigured template
provenance remains insufficient for setup; no greeting initializes a store.
