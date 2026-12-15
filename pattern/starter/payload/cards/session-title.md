# Conversation title

For a Project Director, and a child Director that has its own conversation. Workers
and subagents never change a title: a subagent shares its parent's conversation, so
its change would land on the parent's title.

The title shows this Director's state, so the user can scan many conversations at
a glance. Change it only when the state changes:

- **active**: real work starts, or resumes after the user answers.
- **waiting**: a turn ends on a ❓ or 🖐️ that holds the work.
- **done**: this conversation's requests are reconciled.

Run `python3 .director/session_title.py set --state active|waiting|done --title "short task name"`.
Give `--title` a few words that name the work, on the first call and whenever that
name changes; the helper uses it only when the title is ours to write. It prints one
JSON object. Act on its `result`:

- `applied` or `off`: nothing more.
- `skipped`: nothing more, unless its `reason` says this is a subagent's or child's
  run while you are a Director in your own conversation; then tell the user in one
  plain line, quoting the reason.
- `use_host_tool`: call the tool in `tool.name` (your host may show it with a prefix)
  with exactly `tool.arguments`. If no tool by that name is available to you, skip it.
  If the host refuses, for instance because the user named the conversation, leave
  the title alone, and do not ask again in this conversation unless the user asks.
- `unsupported`: if your harness lets you rename this conversation, set the helper's
  `title` (or, without one, a title in the formats below); otherwise leave it.

The helper calls no model and reaches nothing beyond the host's own local service.
It remembers the titles it wrote in `.director/.session-title/`, a machine-local
folder Git ignores, so it can tell its own titles from the user's.

| state | a title we wrote | a title the user wrote |
|---|---|---|
| active | `🐺 RECENT VIDEO` | `🐺 recent video` |
| waiting | `🐺❓ RECENT VIDEO` | `🐺❓ recent video` |
| done | `🐺 Recent Video` | `🐺 recent video` |

The animal stays the same for the whole conversation. The user's words are theirs:
never recase, trim or drop them; the markers go to their left. Recase only a title
we wrote, and when you cannot tell who wrote one, treat it as the user's. The same
rules hold when you rename by hand.

Never pin, star or move the conversation for this, and never change the title on a
timer or schedule. Apart from that `skipped` case, when nothing works, skip
quietly; the title is a convenience and needs no mention unless the user asks.

A project turns this off with `"session_title": {"enabled": false}` in
`.director/config.json`; the helper then answers `off`. Without that key it is on.

END cards/session-title.md
