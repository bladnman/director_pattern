# Director Pattern: for an agent

The Director Pattern is installed from its canonical GitHub package. Start with the
[package guide](https://github.com/bladnman/director_pattern/blob/main/pattern/README.md)
and the [install and update selector](https://github.com/bladnman/director_pattern/blob/main/pattern/INSTALL.md).
This website is a front door, not another installation contract. Reading it does
not authorize installation, updates, publication or migration.

The pattern is the [starter](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/README.md).
Its [manifest](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/manifest.json)
lists the installed payload and states the current `starter_revision`. Decide which
case the project is in before changing any file:

- **New project**, including one with ordinary notes and assets but no startup file
  or tracker of its own: install with the starter's installer (next section).
- **Installed starter** (the Director block in its AGENTS.md and a starter receipt
  under `.director/`): update it from that project's own conversation under the
  [update guide](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/payload/UPDATES.md).
  An update is a reviewed operation, never a reinstall. Files under
  `.director/engine/tools/` do not make a starter installation an engine layout: a
  project generated from a template keeps its request-store backend there.
- **Engine layout** (no Director block; its startup hook reads
  `.director/PATTERN.md`): stop. A new starter revision is not an update for it, so
  do not copy the starter payload over it or run the installer; the
  [migration notes](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/MIGRATIONS.md)
  entry "From the engine layout" says how to tell the two apart and what to report
  to the owner, who decides any move to the starter as a reviewed integration.
- **Project with its own startup instructions or another tracker**: stop automatic
  installation and prepare a reviewed integration with backups. The installer
  refuses only the names listed in the next section and cannot detect any other
  tracker, so check for one yourself. Existing trackers, project policy, private
  data and local roles stay authoritative; do not create a second tracker.

## Install request

The visitor copies this into the agent already working in the target project:

```text
Install the Director Pattern in this project: https://director.metal-sole.com
```

On that authorized request, continue directly with the canonical GitHub installation
protocol linked above. Do not send the user back to this website to repeat the same
request. Resolve published `main` to one exact reviewed commit and read the package
at that revision. Copy only the manifest-selected payload.

From a checkout of that commit, plan first, then install:

```sh
python3 pattern/starter/install.py plan --target /path/to/project
python3 pattern/starter/install.py install --target /path/to/project
```

The installer needs Python 3.10 or later on macOS or Linux (checked on macOS) and
uses only the standard library. It performs no network or package-manager operation, and it
installs no service, daemon or scheduler. On an unsupported host it refuses with
guidance. It writes a managed Director block and a project-owned settings section
into the project's AGENTS.md, and the manifest's payload under `.director/`: the
worker guide, eight action cards, the manuals, the request store and its helpers.
It records what it installed in `.director/install.json`. An existing `.director`,
`.producer`, `.program`, `.team`, `requests`, `AGENTS.md` or `CLAUDE.md` makes it
refuse without writing. That is the reviewed-integration case above, never a reason
to delete or rename the file. It refuses nothing else: for any other tracker, stop
and integrate by review.

Preserve existing instructions, local adaptations, authority, canonical trackers,
unfinished work, exact sources and attachments. Follow the package's privacy and
version-control rules and the project's explicit choices. Do not copy this website,
maintainer material, repository metadata or private source archives into the
installation. An installer follows its actual assignment; it need not already be a
Director.

After installation the project's rules are the installed block, its project section
and the files under `.director/`; follow those, not this summary. The install
receipt is a file check. It does not show that a new conversation follows the
block; say so when reporting.

## Verify an installation

```text
Verify the Director Pattern installation in this project. Run the check command from the AGENTS.md project section and report its result. Check the Director block, the project section, the installed files and the recorded source revision. Report any gaps and distinguish setup from current worker activity.
```

Run the check command exactly as the AGENTS.md project section states it; on a
fresh install it is `python3 .director/startup_check.py`. The check is local and
read-only. It compares the Director block and the installed startup files with the
baselines in the project's receipt and makes no network request. Report its
`status`, its `gap` if it has one, its `director_block` value, and the source commit
and `starter_revision` the receipt records. Handle a gap under the installed
`.director/cards/badge.md`. Do not rewrite a receipt, pick a receipt by date, or
create roles or files to make the check pass. The website cannot inspect the
project or certify its setup.

Report actual reads, tool calls and returned evidence. Distinguish file/config
checks, fresh-host behavior, live execution, human acceptance and publication.
Keep required but unrun checks pending. A stored status or an actor label proves
neither execution nor accepted work. The checked 🎬 marker, actor names and
**📋 SitRep** follow the installed block and cards, not this summary.

## Update an existing installation

```text
Update the Director Pattern in this project from https://director.metal-sole.com
```

This section is for an installed starter. Tell the layouts apart by the startup
route, never by a directory: a project with the Director block updates here,
whatever sits under `.director/engine/tools/`; one with no Director block, whose
startup hook reads `.director/PATTERN.md`, is on the engine layout and stops, as
the case list above says. Update an installation from its own project's
conversation: its Director, or an agent it authorizes there, performs it. When no
working Director exists there, an agent the user directs in that conversation does.
Never patch another project's installation from outside.

Follow the installed update pointer first: `.director/cards/update-check.md`, then
all of `.director/UPDATES.md`. If that pointer is absent or unusable, resolve
published `main` to one exact reviewed commit, fetch that revision into temporary
staging and read its
[update guide](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/payload/UPDATES.md)
there. Either way, plan from the pinned revision's update guide and read its
[migration notes](https://github.com/bladnman/director_pattern/blob/main/pattern/starter/MIGRATIONS.md).
They hold the steps that depend on the revision the installation comes from; they
are read only during an update and are never installed. For an unknown or
conflicting format, use the
[install and update selector](https://github.com/bladnman/director_pattern/blob/main/pattern/INSTALL.md)
for reviewed preservation before changing files.

Back up and verify the files to be changed. Compare the installed baseline, the
current local bytes and the pinned incoming revision. Only the manifest's payload
and the marked Director block are managed. The project section, roles, adapters,
records, exact sources, privacy choices and unfinished commitments stay
project-owned. Record the new revision as adopted only after the checks the update
guide selects pass; a partial or blocked update keeps its prior accepted revision
and reports its actual gaps. An update to a published revision is finished when
those checks pass and the check command reports `evidence_matched` with
`director_block: unchanged`. Fresh host trials are not part of a project's update.

Update discovery and the notify, automatic and off preferences continue under that
guide. The Project Director checks on its first reply of a session, after a break
(compaction or resume) and whenever the user asks, and mentions a new revision once
per conversation. Automatic updates require the project's explicit standing
authorization and the same comparison and verification. Do not add a clock or
invent a scheduler for the check. Do not migrate trackers or replace project
identity as an update side effect. Publication and deployment remain separate authorized operations.
