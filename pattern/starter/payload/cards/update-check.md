# Update check and updates

For the Project Director (update discovery), and for any Director before discussing or planning a Director Pattern update. No worker, scoped child Director or global skill starts these checks. Paths are in `.director/`.

## Who may update what

Before planning any Director Pattern update, in this or another project, read the swap
page that opens [UPDATES](../UPDATES.md) completely, and each section it sends you to.
Another installation is updated by its own project's Director (or, without a working one,
an agent the user directs there) in its own conversation, apart from the outside swap
UPDATES allows at the user's request. Never patch another installation's files from
outside otherwise. To get another project updated, start a session there only when the user asked for that update, or give the user the 🖐️ action to do so, then follow its reports. Begin that session's first message with its role and the user's request, for example: "You are this project's Project Director. The user asks: update director pattern." Unnamed, that session is still the project's Director; naming the role makes that plain.

## Update discovery

During active sessions run the update check when it is due and
honor notify/automatic/off preferences under [UPDATES.md](../UPDATES.md); do not add a
checking actor, daemon or claim an unexecuted check/update.

- When: the startup check's `update_check` value is `due` or `unknown` (at your first reply of a session and after a break: a compaction or resume), and whenever the user asks to check for updates. Run it once before replying—**including on a greeting or discussion**—so that reply can include any update notice. `off` needs no action.
- Run it yourself or through a supported background route: the command on the project section's `Update check` line. When the section has none, run the default below (it reads `.director/install.json` by default; if `Check command` names another `--receipt`, pass that `--receipt`); never guess a receipt by filename or date:

```sh
python3 .director/update_check.py check
```

- It does one fast bounded metadata read (`https://director.metal-sole.com/version.json` with automatic GitHub non-API fallback, ~4s timeout, zero code execution) each time it runs: `current`, `off` and `busy` need no action.
- `available` with `action: "notify"`: tell the user using the helper's `message`: **Director Pattern <new> is available (you have <current>). Say "update director pattern" to update.** Tell them once per conversation for a given new revision; do not repeat it on later turns.
- `available` with `action: "request_safe_update"`: the user chose automatic. That is a pending safe update, not an applied one: read the swap page of UPDATES.md, then run it at the pinned `upstream_sha`. If it stops for the owner's decision, do not attempt that revision again until the owner decides; its open request or recorded gap holds it, and a newer revision is a new attempt.
- `error`: note it once; do not retry each turn or delay the user's work. The next session or break checks again. If the runtime or network is unavailable, say so; never claim a check that did not run.
- Preferences, saved with the same helper's `set-policy` and the user's source reference: “always update director pattern” saves **automatic** (standing authorization, no extra confirmation); “notify me instead” saves **notify**; “stop checking for updates” saves **off**. A later explicit update request still works with checks off.

For anything else here (the cache, the install record, provenance gaps), read UPDATES.md.

END cards/update-check.md
