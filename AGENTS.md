# Maintaining this repository

These instructions govern edits to this candidate's source repository. They are
not installation payload and do not automatically assign every author a director
role. An explicitly adopted local installation is separate from maintaining the
public method. Follow your actual assignment and host instructions.

For target-project installation, follow [pattern/README.md](pattern/README.md);
copy only the payload selected by its manifest. Reading maintainer rationale is
not an installation prerequisite. Never copy this AGENTS.md into the target.

Design for present and future environments whose capabilities are not known in
advance. Describe the capability and reasoning needed; resolve available tools and
controls in the receiving environment when used. Never use concrete model names or
model aliases as defaults, capability or size equivalents, comparisons, or exemplars
in enduring instructions or examples. Keep actual selections in dated execution
evidence, separate from reusable guidance.

Before changing this design, read [README.md](README.md), the overview and owning
decisions in [development/RATIONALE.md](development/RATIONALE.md), and affected
contracts/design documents. Read the rationale's maintenance section when editing
it and relevant validation sections of development/DESIGN_NOTES.md when claiming
checks. Follow dated supersessions for the affected decision; full unrelated
history is discoverable reference, not a universal read requirement. Read selected
exact sources when needed, not every archive.
Before accepting a refactor, default/onboarding-route replacement or recommended
alternative package, record the affected design-intent disposition against the
previous recommended path (even when its files remain unchanged): read
its owning rationale decision and documented purpose/failure prevented; preserve
the mechanism, demonstrate a tested replacement, or explicitly review a dated
supersession and tradeoff. Name the actual active instruction/runtime route and
concrete regression oracle, including transitively unreachable behavior/triggers,
obtain independent review, and keep unknown or omitted
obligations acceptance-blocking. Use the existing rationale and
[design-obligation matrix](development/BEHAVIOR_PARITY.md) at affected maintenance;
this adds no universal target-project startup file or assumed substitute intent.
Keep the living rationale coherent at formative decisions: preserve dated changes
and superseded reasoning, link affected contracts and a concrete regression case,
and distinguish stored, decided, implemented, and verified. Label hypotheses/open choices.
Write runtime instructions as clear, direct actions for the receiving agent's work;
keep debugging history and design explanations in the rationale. When an observed
failure is runtime behavior, fix it in runtime text, not only in the rationale or
design notes. When simplifying, preserve the underlying behavior and its regression
oracle. Bump `starter_revision` in `pattern/starter/manifest.json` with each
published starter payload change.
Before publishing a starter revision, keep the shipped `agents/block.md` as small as
it can be, near 8,000 bytes; past 10,000 is the alarm to cut it back. Keep
each card under 6,500 bytes, WORKER.md under 4,500 and the project-section template
under 3,000. These are our authoring budgets, checked here before we publish; never
ship them as limits on a project's AGENTS.md, block or section.

Installed and startup-route text states only the current rule. The prose under
`pattern/starter` (the block, the payload's cards and manuals, and the READMEs),
except MIGRATIONS.md, carries no dated supersessions, no "formerly", "no longer" or
"legacy", no negations of things that were removed, and no revision changelog.
Steps for moving an installation from an older revision go only in
`pattern/starter/MIGRATIONS.md`, which is read only during an update. A sentence
that carries a rule, gate or warning is not history: keep it, restated in the
present tense. Removing what is only history changes no behavior and needs no
design-intent disposition. Old layouts are not kept in the live tree; Git history
is the archive.

Retain exact source conversations and internal reference material privately,
separate from public documentation. Preserve originals without rewriting them;
record later steering as dated additions. Private evidence is not another live
instruction layer. Current contracts and rationale decisions/supersessions control.
Public rationale should distill decisions and regression cases without publishing
raw conversations, internal provenance, or links requiring private access.
Preserve other authors' edits and assigned ownership. Public authoring guidance,
rationale, and tests remain outside the installable `pattern/`.

The maintainer's local Director installation lives outside this repository.

## Visual development

The design workspace and Tinka installation belong in the maintainer's development
workspace, outside this shipping repository. Do not install Tinka or add its boards,
packages or local state here. Public rationale and tests remain in development/.
