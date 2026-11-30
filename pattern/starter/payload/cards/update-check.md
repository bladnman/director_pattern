# Update check and updates

For the Project Director (daily discovery), and for any Director before discussing or planning a Director Pattern update. No worker, scoped child Director or global skill starts these checks. Paths are in `.director/`.

## Who may update what

Before planning any Director Pattern update, in this or another project, read
[UPDATES](../UPDATES.md) completely; another installation is updated only by its own
project's Director (or, without a working one, an agent the user directs there) in its own
conversation. Never patch another installation's files from outside. To get another project updated, start a session there only when the user asked for that update, or give the user the 🖐️ action to do so, then follow its reports. Begin that session's first message with its role and the user's request, for example: "You are this project's Project Director. The user asks: update director pattern." Unnamed, that session is still the project's Director; naming the role makes that plain.

## Daily discovery

During active sessions arrange due daily metadata discovery and
honor notify/automatic/off preferences under [UPDATES.md](../UPDATES.md); do not add a
checking actor, daemon or claim an unexecuted check/update.

- When: the startup check's `update_check` value is `due` or `unknown` (and on a later turn in a long session once `next_check_at` or 24 hours passes), run the check once before replying—**including on a greeting or discussion**—so the first reply of the day can include any update notice right away. `not_due` and `off` need no action.
- Run it yourself or through a supported background route, passing the `--receipt` path from the project section's `Update check` line, or when none is listed, the `--receipt` path from its `Check command` line (for example `.director/install.json` on a fresh starter install, or `.director/receipts/update-...` after an update); never guess a receipt by filename or date:

```sh
python3 .director/update_check.py --root .director check --receipt <receipt-from-project-section>
```

- It does a fast bounded metadata read (`https://director.metal-sole.com/version.json` with automatic GitHub non-API fallback, ~4s timeout, zero code execution) and throttles itself: `throttled`, `current`, `off` and `busy` need no action. Keep its `next_check_at` in view so later turns skip it.
- `available` with `action: "notify"`: tell the user once using the helper's `message`: **Director Pattern <new> is available (you have <current>). Say "update director pattern" to update.** (When the local receipt predates `starter_revision`, `<current>` renders as `current version unrecorded`: **Director Pattern <new> is available (current version unrecorded). Say "update director pattern" to update.**) Do not repeat it on later turns within that 24h window.
- `available` with `action: "request_safe_update"`: the user chose automatic. That is a pending safe update, not an applied one: read all of UPDATES.md, then run its protocol at the pinned `upstream_sha`. The one-time move to the AGENTS.md block is never started unattended: ask the owner first.
- `error`: note it once; do not retry each turn or delay the user's work. If the runtime or network is unavailable, say so; never claim a check that did not run.
- Preferences, saved with the same helper's `set-policy` and the user's source reference: “always update director pattern” saves **automatic** (standing authorization, no extra confirmation); “notify me instead” saves **notify**; “stop checking for updates” saves **off**. A later explicit update request still works with checks off.

For anything else here (the cache, the receipt format, provenance gaps), read UPDATES.md.

END cards/update-check.md
