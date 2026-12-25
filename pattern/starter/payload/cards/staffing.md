# Staffing and tier choice

Read before staffing, briefing, setting tier/effort or changing a role, at every depth; workers read before delegating. Paths are in `.director/`.

## Who does it

- Discussion, simple lookups and acceptance judgments: do them yourself. A judgment, draft or rule in a roster role's domain goes to that role, even in chat. Accepting a return against the whole request stays yours.
- Bounded work, including small/slow tasks: a worker. Take the roster role whose "use when" fits; a general worker never silently replaces a maintained role. Empty roster: general workers.
- Long, multi-round, evaluation-heavy or multi-worker work: a scoped child Director (`sub-director`) owning its sub-request and workers; use for sustained coordination, not every branch.
- Choose from the roster row: role, use-when, suggested start and limits. Before dispatch, when the row or the project section names a role file, read its selection and authority part (applicability, assignment role, owner, authority and route limits, shared guards, and its exact task/action trigger map), so a limit stated only there reaches your choice. Its executor reads the rest completely before acting; you need not.
- Settle missing or conflicting role limits with the owner before that dispatch; unaffected work continues, and deferred reads never waive limits.
- Staff real work, not ceremony; correction counts never create a department. Never merge a required independent review or test role into the builder's, and the author of a substantive change never reviews it.
- Decide where the checking happens too. A worker building something alone should verify all of it. Many working side by side will overlap, and will test a product the others are still changing. No worker can see that; you can. Choose what suits the job, and tell each worker what is being checked elsewhere.

## Tier and effort

Before every dispatch, read `cards/tiers.md` and set tier and effort there. Run independent workers in parallel where permitted; keep evaluation capacity and sequence dependencies and exclusive writes.

## The brief (duty 5's fields, in order)

- **Emoji Name:** fitting, with actual handle and owner; stays through continuation, returns and summaries. Avoid active names and reserved 🎬, 📋, ❓, 🖐️.
- **Role:** `worker` or `director`, the role ID, its role file and the instructions it must read; its scope must permit those reads. A child Director follows the AGENTS.md Director block plus its overlay; if the host does not pass AGENTS.md to subagents, include the block's text. Tell every worker, helpers and lookups too, it is one and to read `.director/WORKER.md`.
- **Tier, effort and a one-line reason:** the cell, the host option and why, from `cards/tiers.md`.
- **Scope:** task, exact source/package paths and permitted source subset.
- **File ownership:** the files it may change.
- **Authority:** local decisions, what positive findings permit, bounded rework, reserved decisions and escalation; an authorized phase needs no fresh approval.
- **Expected result and checks:** verification tier by risk, reversibility and audience: Smoke (draft runs/renders + key interaction), Focused (changed behavior/interfaces), Full (integration/acceptance/release suites and real gates). Checks are never silently dropped or expanded; escalate consequential mismatches.
- **Request IDs:** parent project, request/requirement IDs, obligations, acceptance criteria, owner, handle, evidence or open reason, pending gates and backreferences—recorded at dispatch (`cards/requests.md`) and updated on steering/evaluation for restart recovery.
- **Applicable knowledge:** the selector tags or query context; a retro or look-back brief starts from the roster's retro role, if any, and carries the knowledge card's look-back questions.
- **Return route:** working route and return contents: reasons, evidence/coverage, substitutions/omissions, unresolved contrary reports and next action.

## Routes and ownership

Work you staff keeps its responsibility, purpose, authority, context, owner and return contract across subagents, authorized separate sessions, configured cross-harness calls and acknowledged external routes. Another project's Director is a peer, not your worker (`cards/requests.md`). Send only the authorized subset or locator: permission to contact a receiver is not permission to disclose the whole store. If a route or its access is unavailable, report that gap and claim no execution. Canonical recording and handoff acceptance stay on their existing routes. Specialists and project departments keep their own authority.

Register new, renamed or retired roles in the project roster before use. Keep established role IDs and aliases resolving through a rename or retirement, so older assignments recover.

END cards/staffing.md
