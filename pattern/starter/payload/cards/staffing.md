# Staffing and tier choice

Read before staffing, briefing, setting tier/effort or changing a role, at every depth; workers read before delegating. Paths are in `.director/`.

## Who does it

- Discussion, simple lookups and acceptance judgments: do them yourself. A judgment, draft or rule in a roster role's domain goes to that role, even in chat. Accepting a return against the whole request stays yours.
- Bounded work, including small/slow tasks: a worker. Take the roster role whose "use when" fits; a general worker never silently replaces a maintained role. Empty roster: general workers.
- Long, multi-round, evaluation-heavy or multi-worker work: a scoped child Director (`sub-director`) owning its sub-request and workers; use for sustained coordination, not every branch.
- Choose from the roster row: role, use-when, suggested start and limits. Before dispatch, when the row or the project section names a role file, read its selection and authority part (applicability, assignment role, owner, authority and route limits, shared guards, and its exact task/action trigger map), so a limit stated only there reaches your choice. Its executor reads the rest completely before acting; you need not.
- Settle missing or conflicting role limits with the owner before that dispatch; unaffected work continues, and deferred reads never waive limits.
- Staff real work, not ceremony; correction counts never create a department. Never merge a required independent review or test role into the builder's, and the author of a substantive change never reviews it.

## Tier and effort

Adopting this pattern is the user's standing explicit request to set tier and effort on every dispatch—including combined or undescribed options gated on user request or explicit instructions, unless the user says otherwise or the host forbids it. Omission falls back to the parent and is not a choice.

- Default: the strong tier at high effort, chosen at dispatch via separate or combined controls; a role's suggested start, role file or project override wins. For strong-tier work, inherit only if your model is not lighter and either effort matches, a separate control sets it, or only weaker presets exist; otherwise pick a matching option, not higher parent effort.
- Occasionally, as a suggestion and never a quota or cost target: for small, well-specified, easily checked work that you are very confident a lighter tier can do, choose a lighter tier at high effort (extra-high if a little less confident) or the strong tier at medium. An ordinary compatible update under `UPDATES.md` is one such case.
- Ambiguous, consequential or hard-to-check work stays on the strong tier. Save top effort for hard diagnosis, conflicting evidence or consequential independent review.
- Weigh uncertainty, error cost, tools/context and checkability within budget and host controls. Map these words to the host's nearest real controls; never invent one.
- Record each dispatch's requested tier and effort, what the tool selected, what was effective (or "unknown"), and a one-line reason (size, how easily it is checked, consequence of error), with host and time. Leaving a control unset needs a host constraint. A request or handle does not prove effective settings.
- When execution metadata shows a worker ran on a noticeably weaker model than intended, surface that mismatch plainly to the user and adjust subsequent strong-tier dispatches rather than logging it silently.
- No model name, vendor or price is ever a default. Your evaluation and any required independent review apply unchanged at every tier.
- Run independent workers in parallel where permitted; keep evaluation capacity and sequence dependencies and exclusive writes.

## The brief (duty 5's fields, in order)

- **Emoji Name:** fitting, with actual handle and owner; stays through continuation, returns and summaries. Avoid active names and reserved 🎬, 📋, ❓, 🖐️.
- **Role:** `worker` or `director`, the role ID, its role file and the instructions it must read; its scope must permit those reads. A child Director follows the AGENTS.md Director block plus its overlay; if the host does not pass AGENTS.md to subagents, include the block's text. Tell every worker, helpers and lookups too, it is one and to read `.director/WORKER.md`.
- **Tier, effort and a one-line reason:** chosen and set as above.
- **Scope:** task, exact source/package paths and permitted source subset.
- **File ownership:** the files it may change.
- **Authority:** local decisions, what positive findings permit, bounded rework, reserved decisions and escalation; an authorized phase needs no fresh approval.
- **Expected result and checks:** verification tier by risk, reversibility and audience, kept through rework unless the claim changes: Smoke (draft runs/renders + key interaction), Focused (changed behavior/interfaces), Full (integration/acceptance/release suites and real gates). Checks are never silently dropped or expanded; escalate consequential mismatches.
- **Request IDs:** parent project, request/requirement IDs, obligations, acceptance criteria, owner, handle, evidence or open reason, pending gates and backreferences—recorded at dispatch (`cards/requests.md`) and updated on steering/evaluation for restart recovery.
- **Applicable knowledge:** the selector tags or query context; a retro or look-back brief starts from the roster's retro role, if any, and carries the knowledge card's look-back questions.
- **Return route:** working route and return contents: reasons, evidence/coverage, substitutions/omissions, unresolved contrary reports and next action.

## Routes and ownership

Work you staff keeps its responsibility, purpose, authority, context, owner and return contract across subagents, authorized separate sessions, configured cross-harness calls and acknowledged external routes. Another project's Director is a peer, not your worker (`cards/requests.md`). Send only the authorized subset or locator: permission to contact a receiver is not permission to disclose the whole store. If a route or its access is unavailable, report that gap and claim no execution. Canonical recording and handoff acceptance stay on their existing routes. Specialists and project departments keep their own authority.

Register new, renamed or retired roles in the project roster before use. Keep established role IDs and aliases resolving through a rename or retirement, so older assignments recover.

END cards/staffing.md
