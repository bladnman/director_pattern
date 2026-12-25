"""Check package isolation and declared payload links, not agent installation behavior."""
import io
import hashlib
import importlib.util
import json
import ast
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
from urllib.parse import unquote, urlsplit


PATTERN = Path(__file__).resolve().parents[2] / "pattern"
LINK = re.compile(r'!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))(?:\s+"[^"\n]*")?\s*\)')


def markdown_links(path):
    """Local inline links/images with simple paths; ignore URLs and anchor-only links."""
    text = path.read_text(encoding="utf-8")
    # Examples in fenced code blocks are not document dependencies.
    text = re.sub(r"(?ms)^```[^\n]*\n.*?^```[^\n]*$", "", text)
    for match in LINK.finditer(text):
        target = match.group(1) or match.group(2)
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or not parts.path:
            continue
        yield unquote(parts.path)


ROOT = PATTERN.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"

# This public checkout holds no Director installation (November 14, 2026): the maintainer's installation, store,
# exact sources and receipts live in a private sibling workspace. Root AGENTS.md is maintainer rules only, so no
# startup marker, project section, standing-rule text or private ID may come back into it, and the ignores stay as a
# guard against an accidental re-add.
STARTUP_MARKERS = ("director-starter", "director-project", "director-pattern:start", "director-pattern:end")
PRIVATE_ID = re.compile(r"\b(?:PROJ|REQ|UR)-")
# Every startup text an installation could paste back: the current block and section, the 3.3 block and
# section, and the 3.2 bridge. Their wording, not only their markers, must stay out of root AGENTS.md.
STARTUP_TEXTS = (PATTERN / "starter/agents/block.md", PATTERN / "starter/agents/project-section.md",
                 FIXTURES / "starter_3_3/block.md", FIXTURES / "starter_3_3/project-section.md",
                 FIXTURES / "starter_3_2/AGENTS.md")


def flat(text):
    return " ".join(text.split())


def startup_lines():
    """Distinctive lines of every published startup text, whitespace-normalized."""
    texts = [path.read_text(encoding="utf-8") for path in STARTUP_TEXTS]
    return {flat(line) for text in texts for line in text.splitlines() if len(flat(line)) >= 40}


class PackageBoundaryTests(unittest.TestCase):
    def test_shipping_checkout_excludes_visual_workshop(self):
        # Authoring assets must not silently rejoin the independently usable method.
        for relative in ("tinka", "design/boards", ".tinka", "TINKA.md"):
            with self.subTest(relative=relative):
                self.assertFalse((ROOT / relative).exists(), relative)
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        for rule in ("/tinka/", "/design/boards/", "/.tinka/", "/TINKA.md"):
            self.assertIn(rule, ignore)

    def check_links(self, root):
        count = 0
        for document in root.rglob("*.md"):
            for target in markdown_links(document):
                count += 1
                resolved = (document.parent / target).resolve()
                label = f"{document.relative_to(root)} -> {target}"
                self.assertTrue(resolved.is_relative_to(root.resolve()), label)
                self.assertTrue(resolved.exists(), label)
        self.assertGreater(count, 0, "Link checks must exercise actual package links")

    def test_pattern_subtree_is_standalone(self):
        with tempfile.TemporaryDirectory() as temporary:
            isolated = Path(temporary) / "pattern"
            shutil.copytree(PATTERN, isolated)
            self.assertEqual(list(Path(temporary).iterdir()), [isolated])
            for authoring_path in ("AGENTS.md", "development", ".reference"):
                self.assertFalse((isolated / authoring_path).exists(), authoring_path)
            self.check_links(isolated)

    def test_public_checkout_claims_no_local_installation(self):
        # Oracle O2, static half: text and filesystem wiring only. A fresh host session getting maintainer rules
        # only, with no check and no 🎬, is the live half and is not shown here.
        authoring = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("# Maintaining this repository", authoring)
        self.assertIn("## Visual development", authoring)
        self.assertIn("Do not install Tinka or add its boards", authoring)
        for marker in STARTUP_MARKERS:
            self.assertFalse(marker in authoring, f"root AGENTS.md must carry no {marker} marker")
        self.assertIsNone(PRIVATE_ID.search(authoring), "root AGENTS.md must carry no project, request or source ID")
        # Wording sentinels catch a block pasted back without its markers, or re-wrapped.
        text = flat(authoring)
        for line in sorted(startup_lines()):
            self.assertFalse(line in text, f"root AGENTS.md must not carry published startup text: {line[:80]}")
        for route in ("Default to Project Director", "- Check command:", "startup_check.py", ".director/WORKER.md",
                      "## Local Director installation", "🎬"):
            self.assertFalse(route in authoring, f"root AGENTS.md must not carry startup route text: {route}")
        # No installation in this checkout, and the guard ignores stay.
        self.assertFalse((ROOT / ".director").exists(), "the public checkout must hold no .director/")
        ignores = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("/.director/", ignores)
        self.assertIn(".reference/", ignores)

    @unittest.skipUnless(shutil.which("git"), "git is required for the tracked-file checks")
    def test_public_clone_tracks_no_installation_and_still_ignores_one(self):
        # What a clone of HEAD gets (git archive), what is staged for the next commit (the index), and that the
        # root .gitignore itself, not a machine-local exclude, ignores both folders.
        git = ["git", "-c", f"core.excludesFile={os.devnull}", "-C", str(ROOT)]
        top = subprocess.run(git + ["rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode or Path(top.stdout.strip()).resolve() != ROOT.resolve():
            self.skipTest("not run from this repository's own Git work tree")
        private = lambda name: bool({".director", ".reference"} & set(PurePosixPath(name).parts))
        archive = subprocess.run(git + ["archive", "--format=tar", "HEAD"], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as exported:
            names = exported.getnames()
        self.assertIn("AGENTS.md", names)
        self.assertEqual([n for n in names if private(n)], [], "a clone of HEAD must hold no .director or .reference")
        staged = subprocess.run(git + ["ls-files", "-z"], capture_output=True, text=True, check=True).stdout.split("\0")
        self.assertIn("AGENTS.md", staged)
        self.assertEqual([n for n in staged if private(n)], [], "the index must hold no .director or .reference")
        probes = [".director/x", ".director/requests/x.json", ".reference/x"]
        run = subprocess.run(git + ["check-ignore", "-v", "--no-index", *probes], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        matched = {}
        for row in run.stdout.splitlines():
            rule, path = row.split("\t", 1)
            source, _, pattern = rule.split(":", 2)
            matched[path] = (source, pattern)
        for path in probes:
            self.assertEqual(matched.get(path, (None,))[0], ".gitignore", path)
            self.assertFalse(matched[path][1].startswith("!"), path)

    def test_flat_payload_links_resolve_inside_an_installed_copy(self):
        # Kept from the earlier source-hook test: the starter payload copied into a .director/ reaches its real
        # foundations and cards there, without a hidden v1 engine or index. Reference wiring, not agent reads.
        manifest = json.loads((PATTERN / "starter/manifest.json").read_text())
        with tempfile.TemporaryDirectory() as temporary:
            installed = Path(temporary) / ".director"
            for name in manifest["payload"]:
                target = installed / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(PATTERN / "starter/payload" / name, target)
            for name in ("WORKER.md", *(n for n in manifest["payload"] if n.startswith("cards/"))):
                document = installed / name
                for link in markdown_links(document):
                    resolved = (document.parent / link).resolve()
                    self.assertTrue(resolved.is_relative_to(installed.resolve()), (name, link))
                    self.assertTrue(resolved.exists(), (name, link))
            for name in ("START.md", "DIRECTOR.md", "engine"):
                self.assertFalse((installed / name).exists(), name)

    def test_flat_installed_route_requests_subagents_without_repeated_user_permission(self):
        # Exercise the block actually emitted by the recommended installer, not
        # merely the retained legacy guide. This is instruction wiring, not uptake.
        text = " ".join((PATTERN / "starter/agents/block.md").read_text(encoding="utf-8").split())
        # Revision 3.9 cut the "Default to Project Director" sentence; the Otherwise bullet carries its meaning.
        self.assertNotIn("Default to Project Director", text)
        self.assertIn("- Otherwise you are the Project Director, whoever or whatever started you", text)
        # Revision 3.4 drops the "Directors," vocative inside the Directors-only duties; the sentence is unchanged otherwise.
        self.assertIn("Delegate project investigations, reviews and changes to bounded subagents before doing the detailed work", text)
        self.assertIn("Scope assignments, stay available to the user and evaluate returns", text)
        self.assertIn("Preserve project, host and user authority", text)
        self.assertNotIn("when permitted", text)
        self.assertNotIn("no mandatory", text)
        self.assertIn("Workers, delegate useful independent subsets within your assigned scope", text)
        installer = (PATTERN / "starter/install.py").read_text(encoding="utf-8")
        self.assertIn('BLOCK = (SOURCE / "agents/block.md").read_text(encoding="utf-8")', installer)
        self.assertIn('files["AGENTS.md"] = AGENTS.encode()', installer)

    def test_flat_bridge_repeats_startup_after_compaction_or_resume(self):
        # Standing-text wiring only (November 9); it cannot prove an agent re-reads after compaction.
        reentry = ("After every compaction or session resume, repeat this startup before your next reply. "
                   "Read the files again; a summary that mentions them is not a substitute.")
        raw = (PATTERN / "starter/agents/block.md").read_text(encoding="utf-8")
        block = " ".join(raw.split())
        self.assertEqual(block.count(reentry), 1)
        # Revision 3.3: the sentence opens the every-role Reading rule, and "this startup" is listed right after it.
        self.assertIn("**Reading (every role).** " + reentry + " This startup: the Project Director's first-reply reads and check; "
                      "a Director's Recovery; a worker's WORKER.md and role file; a child's overlay or role file; "
                      "the file your next action needs.", block)
        self.assertIn("repeated means each step is fresh", block)
        self.assertIn("Search hits, diffs, tails, summaries, hashes, quotes, file existence and unprinted results are not reads.", block)
        # The installer writes this block and then the project section into AGENTS.md, so an installed project's
        # loaded text carries the sentence exactly once, in the block's Reading rule. Read from the starter payload
        # only: this public checkout holds no installation (test_public_checkout_claims_no_local_installation).
        section = " ".join((PATTERN / "starter/agents/project-section.md").read_text(encoding="utf-8").split())
        self.assertNotIn(reentry, section)
        # The marker is the retained interface; wording changes keep it.
        self.assertTrue(raw.startswith("<!-- director-starter:2 -->\n"))
        self.assertTrue(raw.endswith("<!-- /director-starter:2 -->\n"))

    def test_flat_reuse_rules_do_not_survive_compaction_or_resume(self):
        # Wording only: reuse rules cannot excuse skipping the re-read or re-check.
        payload = PATTERN / "starter/payload"
        read = lambda name: " ".join((payload / name).read_text(encoding="utf-8").split())
        block = " ".join((PATTERN / "starter/agents/block.md").read_text(encoding="utf-8").split())
        operations, worker, badge = read("OPERATIONS.md"), read("WORKER.md"), read("cards/badge.md")
        # Revision 3.3: the block's own test replaces the DIRECTOR and START clauses.
        self.assertIn("A run or read is fresh if your own, still shown and after the latest break", block)
        self.assertIn("begin every reply with 🎬 until the next break", block)
        self.assertIn("Reconcile each with current evidence", block)
        self.assertIn("Reuse an unchanged result within one uninterrupted conversation.", badge)
        self.assertIn("After every compaction or session resume; when an opt-out ends; and when startup bytes change", badge)
        self.assertIn("Reuse unchanged current-conversation facts; relevant changed startup bytes require recheck, "
                      "and so do facts from before a compaction or session resume.", operations)
        self.assertIn("reuse unchanged retained instructions. A compaction summary does not retain them; "
                      "after compaction or session resume, read them again. Recover incomplete reads.", worker)

    def test_flat_roles_preserve_delegation_fallback_and_bounded_worker_default(self):
        read = lambda name: " ".join((PATTERN / "starter" / name).read_text(encoding="utf-8").split())
        block, worker = read("agents/block.md"), read("payload/WORKER.md")
        staffing, requests = read("payload/cards/staffing.md"), read("payload/cards/requests.md")
        # Standing block (duty 2): delegate first, answer discussion directly, gap-and-stop without subagents.
        self.assertIn("Delegate project investigations, reviews and changes to bounded subagents before doing the detailed work", block)
        self.assertIn("Answer discussion, simple lookups and acceptance judgments yourself", block)
        # Revision 3.4: the role-domain exception sits beside the direct-answer rule, in the block and on the card.
        domain = "a judgment, draft or rule in a roster role's domain goes to that role, even in chat."
        self.assertIn("acceptance judgments yourself; " + domain, block)
        self.assertIn("- Discussion, simple lookups and acceptance judgments: do them yourself. A " + domain[2:]
                      + " Accepting a return against the whole request stays yours.", staffing)
        self.assertIn("If subagents are unavailable or prohibited, report the gap and stop that work instead of doing it", block)
        self.assertIn("| staff or brief work, set tier and effort, or change a role | cards/staffing.md and cards/tiers.md |", block)
        # Staffing card: role choice from the roster, the executor's own reads, and a scope that permits them.
        self.assertIn('Take the roster role whose "use when" fits; a general worker never silently replaces a maintained role', staffing)
        # Recorded behaviour (staffer reads the selection/authority package): a route prohibition in a role file reaches selection.
        self.assertIn("Before dispatch, when the row or the project section names a role file, read its selection and authority part", staffing)
        self.assertIn("Its executor reads the rest completely before acting; you need not", staffing)
        self.assertIn("Before dispatch read only the selection and authority part of the role file its row names.", block)
        self.assertIn("the role ID, its role file and the instructions it must read; its scope must permit those reads", staffing)
        self.assertIn("**Applicable knowledge:** the selector tags or query context", staffing)
        self.assertIn("Settle missing or conflicting role limits with the owner before that dispatch", staffing)
        self.assertNotIn("A reply that fulfills the intended discussion needs no delegation", block)
        self.assertIn("Answer discussion directly", requests)
        self.assertIn("Narrow validated state operations are ordinary Director duties", requests)
        self.assertIn("Delegate useful independent subsets within your authorized assignment unless its explicit limits prohibit them", worker)
        self.assertNotIn("only when authorized by the assignment", worker)
        self.assertIn("If the assignment blocks required startup or knowledge reads, return that conflict to the assigner before affected task work", worker)

    def test_flat_root_check_and_final_acceptance_match_the_flat_roles(self):
        block = " ".join((PATTERN / "starter/agents/block.md").read_text(encoding="utf-8").split())
        records = " ".join((PATTERN / "starter/payload/RECORDS.md").read_text().split())
        # Defaulted or explicitly selected, the user-facing session is the Project Director and runs the check.
        self.assertIn("Otherwise you are the Project Director, whoever or whatever started you, even if it expects a report back", block)
        self.assertIn("**🎬 and the check (Project Director only).** Before your first reply, even to a greeting", block)
        self.assertIn("never the check or 🎬; report to your parent, who keeps acceptance", block)
        self.assertIn("No check, no 🎬.", block)
        self.assertIn("The Project Director evaluates the complete submission and makes the final acceptance decision", records)
        self.assertIn("A worker or scoped child Director cannot self-accept for the Project Director", records)
        self.assertIn("Required human gates and independent verification still apply", records)
        self.assertNotIn("outcome owner does not close its own outcome", records)
        self.assertNotIn("roster/cursor", records)

    def test_flat_complete_reads_keep_combined_bounds_and_recovery(self):
        read = lambda name: " ".join((PATTERN / "starter" / name).read_text(encoding="utf-8").split())
        worker, block, knowledge = read("payload/WORKER.md"), read("agents/block.md"), read("payload/cards/knowledge.md")
        # Full read rules: WORKER.md. Short form for every role: the block's Reading rule.
        self.assertIn("An explicit bounded role assignment selects `worker` or `director`", worker)
        self.assertIn("Batch independent reads only; wait for required instructions to return and read them before running dependent commands", worker)
        self.assertIn("individual and combined tool output bounded", worker)
        self.assertIn("read contiguous numbered ranges through EOF", worker)
        self.assertIn("total extent and returned range in the same read result", worker)
        self.assertIn("Recover every failed, missing or truncated portion", worker)
        self.assertIn("stop affected work if recovery fails", worker)
        self.assertIn("summaries, searches and unprinted results are not instruction reads", worker)
        self.assertIn("have a fresh complete read; wait for it before the command it governs", block)
        self.assertIn("Read a long file in bounded numbered ranges, every range", block)
        self.assertIn("keep combined output bounded", block)
        self.assertIn("If a cut-off read cannot be recovered, stop that work and say so", block)
        self.assertIn("every line to its shown total length", block)
        self.assertNotIn("Default to Project Director", block)
        self.assertIn("- Otherwise you are the Project Director, whoever or whatever started you", block)
        self.assertLess(knowledge.index("Load the project's required canonical I/O instructions before querying knowledge"),
                        knowledge.index("page `selectors` (optionally path-filtered) with the project section's `Learning command`"))

    def test_flat_action_clarifications_retain_the_fail_closed_routes(self):
        read = lambda name: " ".join((PATTERN / "starter/payload" / name).read_text().split())
        updates, learning, api, operations = map(read, ("UPDATES.md", "LEARNING.md", "API.md", "OPERATIONS.md"))
        self.assertNotIn("answer greeting-only requests without network", updates)
        self.assertNotIn("next active project-work step", updates)
        # Revision 3.25: the check runs at session events (first reply, after a break, on request), not on a clock.
        self.assertIn("The Project Director runs a tiny metadata check at its first reply of a session and after each break (a compaction or session resume), including on greetings and discussion, and whenever the user asks to check for updates.", updates)
        self.assertIn("run `update_check.py` once before replying—including on a greeting or discussion—either directly or through a supported background route, so that reply can include any update notice.", updates)
        self.assertIn("If it cannot run yet, retain the due check in context and run it at the next opportunity; do not invent execution.", updates)
        self.assertIn("Run the command on the project section's `Update check` line. When the section has none, run the default below; it defaults `--root` to its own `.director` directory and `--receipt` to `.director/install.json` (pass `--receipt` from `Check command` if that line names another record, and pass `--root` when invoking from another path).", updates)
        self.assertIn("https://director.metal-sole.com/version.json", updates)
        self.assertIn("https://github.com/bladnman/director_pattern/info/refs?service=git-upload-pack", updates)
        self.assertIn("zero `api.github.com` calls", updates)
        self.assertIn("it gates nothing, and every check reads the metadata", updates)
        self.assertNotIn("at most once per rolling 24 hours", updates)
        self.assertIn("python3 .director/update_check.py check", updates)
        self.assertIn("python3 .director/update_check.py set-policy automatic", updates)
        self.assertIn("discovery then runs at the next session or break as usual", updates)
        self.assertNotIn("daily window", updates)
        self.assertIn("Do not reinstall, reset the cache or promote acceptance", updates)
        self.assertIn("Never select it as knowledge, even when a decision accepted it; a new acceptance requires a supported kind", learning)
        self.assertIn("Do not infer a kind from wording or edit the note", learning)
        self.assertIn("never retry through an old loaded instance", api)
        self.assertIn("This also applies to init", api)
        self.assertIn("The bundled helper accepts config schema 1", api)
        self.assertIn("Existing trackers use their own verified adapter", api)
        self.assertIn("Do not use this option to bypass required configuration, initialize a backend or certify an unconfigured template", operations)

    def test_flat_tier_card_places_work_on_the_map_and_never_defaults_to_the_directors_own_level(self):
        # Instruction wording only; actual host tier/effort selection is unverified.
        # Revision 3.27 superseded the 3.26 pins here: the "strong tier at high effort" default, the occasional lighter
        # step, and "ambiguous, consequential or hard-to-check work stays on the strong tier" are replaced by the tiers
        # card's two-axis map; the staffing card now only points at it. The dispatch record and the mismatch rule stay.
        read = lambda name: " ".join((PATTERN / "starter" / name).read_text(encoding="utf-8").split())
        staffing, block, tiers = read("payload/cards/staffing.md"), read("agents/block.md"), read("payload/cards/tiers.md")
        self.assertIn("## Tier and effort Before every dispatch, read `cards/tiers.md` and set tier and effort there.", staffing)
        self.assertNotIn("Default: the strong tier at high effort", staffing + tiers + block)
        self.assertNotIn("Occasionally, as a suggestion", staffing + tiers)
        self.assertIn("No model name, vendor or price is ever a default", tiers)
        self.assertIn("Adopting this pattern is the user's standing explicit request to set tier and effort on every dispatch—including combined or undescribed options gated on user request or explicit instructions, unless the user says otherwise or the host forbids it.", tiers)
        self.assertIn("A roster's suggested start is where placement begins", tiers)
        self.assertIn("Move to another cell when the work in hand needs it, and say why.", tiers)
        self.assertIn("A level fixed by a role file or a project override wins outright.", tiers)
        self.assertIn("Your own level is never the default, nor a ceiling or floor", tiers)
        self.assertIn("This is fit, not a quota or cost target.", tiers)
        self.assertIn("Ambiguous, consequential or hard-to-check work gets at least this.", tiers)
        self.assertIn("never invent a control", tiers)
        self.assertIn("Your evaluation and any required independent review apply unchanged at every level", tiers)
        self.assertIn("Every brief and dispatch record states the cell, the host option requested, what the tool selected, the effective settings (or \"unknown\") and a one-line reason saying what placed the work (size, how easily it is checked, consequence of error), with host and time.", tiers)
        self.assertIn("Leaving a control unset needs a host constraint.", tiers)
        self.assertIn("A request or handle does not prove what ran; call settings you cannot see unverified.", tiers)
        self.assertIn("When the user or execution metadata shows a run's tier or effort differed from the request, in either direction, say so plainly and adjust later dispatches.", tiers)
        self.assertIn("On every dispatch, place the work on the tiers card's map, set that cell's host option via exposed controls (separate or combined model-and-effort options) and show both in the brief; adopting this pattern is the user's standing explicit request where a tool gates options on user request. Never default to your own level; inherit only when it is the cell's option (a level a role file or project override fixes wins).", block)
        self.assertIn("Checks are never silently dropped or expanded", staffing)
        # No host, model, or vendor-alias names in block.md or the staffing and tiers cards.
        forbidden = re.compile(
            r"\b(codex|claude|cursor|antigravity|windsurf|copilot|openai|anthropic|google|"
            r"opus|sonnet|haiku|fable|gemini|llama|mistral|deepseek|qwen|grok|"
            r"gpt[-0-9a-z.]*|o[0-9](-mini)?|flash(_lite)?|pro|mini|nano)\b",
            re.I,
        )
        for label, text in (("agents/block.md", block), ("payload/cards/staffing.md", staffing), ("payload/cards/tiers.md", tiers)):
            with self.subTest(file=label):
                self.assertIsNone(forbidden.search(text), f"Forbidden host/model/vendor alias in {label}: {forbidden.search(text)}")

    def test_flat_status_reporting_follows_changes_and_sitrep_is_a_suggested_shape(self):
        # Instruction wording only; whether a Director reports a change unasked is unverified.
        # Starter 3.15 (December 3, 2026) superseded the cadence this test pinned as
        # test_flat_sitrep_checks_due_each_turn_and_suggests_a_shape: no five-minute clock, per-turn due check,
        # noted time or timer. The coverage of every held stream, the suggested shape and the example stay.
        read = lambda name: " ".join((PATTERN / "starter/payload" / name).read_text(encoding="utf-8").split())
        director = read("cards/supervision.md")
        heading = "While delegated work is out, keep the user informed so they never have to ask what happened."
        self.assertEqual(director.count(heading), 1)
        start = director.index(heading)
        sitrep = director[start:director.index("Answer status questions briefly", start)]
        self.assertIn("Tell them when something changes: a return you have evaluated, a blocker, a decision or action needed from them, a finish.", sitrep)
        self.assertIn("Answer status whenever asked.", sitrep)
        self.assertIn("No clock runs: a quiet stretch, or a notification that changes nothing, needs no report, and no timer or wait is set just to send one.", sitrep)
        self.assertIn("A child Director reports these changes to its parent, not on a schedule.", sitrep)
        self.assertIn("One change takes ordinary prose. When several streams moved, or the user asks where things stand, a labeled **📋 SitRep** helps; reserve 📋 for that heading.", sitrep)
        self.assertIn("Cover every held stream, including quiet, stalled or returned-but-unevaluated work, with actual handles/observations, results, blockers, steering and next proof", sitrep)
        self.assertIn('A suggested shape: **Done** · **In progress** (who, what, actual status, next step) · **Waiting on you** (❓ questions, 🖐️ user-only actions, or "nothing") · **Next**', sitrep)
        self.assertNotIn("(owner, actual status)", sitrep)
        intro = "For a full SitRep, for example (a table where it renders well; the same columns as lines also work):"
        self.assertIn(intro, sitrep)
        example = sitrep[sitrep.index(intro):]
        for part in ("| Who | Doing | Status | Next step |", "**📋 SitRep**", "**Done:**", "**Waiting on you:**", "**Next:**"):
            self.assertIn(part, example)
        # Raw text: blank lines keep the copied example rendering as a table.
        raw = (PATTERN / "starter/payload/cards/supervision.md").read_text(encoding="utf-8")
        raw_example = raw[raw.index("For a full SitRep, for example"):raw.index("Answer status questions briefly")]
        self.assertIn("\n\n| Who | Doing | Status | Next step |", raw_example)
        self.assertIn("|\n\n**Waiting on you:**", raw_example)
        rows = [line.split("|")[1:-1] for line in raw_example.splitlines() if line.startswith("| ") and "Next step" not in line]
        self.assertTrue(rows)
        for cells in rows:
            self.assertNotIn(cells[-1].strip(), ("", "—", "-"), "Every example row names a next step")
        # The example heading stands alone: no time is noted, because nothing is timed from it.
        self.assertIn("```text\n**📋 SitRep**\n\n**Done:**", raw_example)
        block = " ".join((PATTERN / "starter/agents/block.md").read_text(encoding="utf-8").split())
        self.assertIn("While delegated work is out, tell the user (a child Director: your parent) when something changes, so they need not ask: a return evaluated, a blocker, a decision needed, a finish. Answer status when asked. A quiet stretch needs no report, clock or timer.", block)
        self.assertIn("With work out, say where each stream stands.", block)
        # The superseded cadence wording is gone from the card and the block.
        for retired in (
            "While delegated work is outstanding, proactively send a labeled **📋 SitRep**",
            "about every five minutes",
            "(or the agreed interval)",
            "check whether one is due",
            "note each SitRep's time",
            "When nothing changed since the last SitRep, give one line per held stream, not the full shape",
            "between due reports",
            "Ordinary progress/status answers and notification replies do not reset or replace it",
            "report once promptly and time the next from it",
            "Without any time source",
            "supported waits must leave both cadences usable",
            "arm a supported background timer",
            "a quiet stretch does not pause the cadence",
            "report promptly if overdue or timing is unknown",
            "whether one is due",
            "if a 📋 SitRep is overdue or its last time unknown",
            "the last SitRep time",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, director)
                self.assertNotIn(retired, block)

    def test_starter_manifest_records_revision_and_format_number(self):
        # Static manifest check only; the installer's receipt is checked in test_flat_starter.
        manifest = json.loads((PATTERN / "starter/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["starter_revision"], "3.29")
        self.assertEqual(manifest["starter_version"], 3)
        heading = "From before 3.28: action state, first-contact ownership and worktree ledger"
        self.assertEqual([m for m in manifest["migrations"] if m.get("before") == "3.28"],
                         [{"heading": heading, "before": "3.28", "mechanical": True}])
        migrations = (PATTERN / "starter/MIGRATIONS.md").read_text(encoding="utf-8")
        self.assertIn("## " + heading + "\n", migrations)
        entry = migrations[migrations.index("## " + heading):].split("\n## ", 1)[0]
        self.assertIn("The swap alone carries this entry.", entry)

    # Revision 3.18: pattern/starter/hashes.json lists the published bytes an update classifies by. It is generated
    # from Git history by development/starter_hashes.py, read from the pinned source during an update and never installed.

    def hashes(self):
        return json.loads((PATTERN / "starter/hashes.json").read_text(encoding="utf-8"))

    def test_published_hashes_match_history_and_the_manifest_removed_list(self):
        shallow = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--is-shallow-repository"], capture_output=True, text=True)
        if shallow.returncode or shallow.stdout.strip() != "false":
            self.skipTest("needs a full Git clone: " + (shallow.stderr or shallow.stdout).strip())
        result = subprocess.run([sys.executable, "-B", str(ROOT / "development/starter_hashes.py"), "--check"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        # Known-bad: the same check fails on a hashes file that lost an entry and on a stale removed list.
        spec = importlib.util.spec_from_file_location("starter_hashes_check", ROOT / "development/starter_hashes.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp:
            data = self.hashes()
            data["revisions"]["3.17"]["files"].pop(".director/WORKER.md")
            # The script names the file relative to the repository; this copy lives outside it.
            stale = type("OutsidePath", (type(Path()),), {"relative_to": lambda path, *other: path})(temp, "hashes.json")
            stale.write_text(module.render(data), encoding="utf-8")
            manifest = json.loads((PATTERN / "starter/manifest.json").read_text(encoding="utf-8"))
            manifest["removed"] = ["DIRECTOR.md"]
            wrong = Path(temp) / "manifest.json"
            wrong.write_text(json.dumps(manifest), encoding="utf-8")
            errors = io.StringIO()
            with mock.patch.object(module, "OUTPUT", stale), mock.patch.object(module, "MANIFEST", wrong), \
                    mock.patch.object(sys, "argv", ["starter_hashes.py", "--check"]), \
                    mock.patch.object(sys, "stderr", errors):
                self.assertEqual(module.main(), 1)
            self.assertIn("differs from history", errors.getvalue())
            self.assertIn("manifest 'removed' should be ['DIRECTOR.md', 'START.md']", errors.getvalue())

    def test_published_hashes_list_the_current_payload_and_block_bytes(self):
        data = self.hashes()
        manifest = json.loads((PATTERN / "starter/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["revisions", "schema_version"])
        self.assertEqual(data["schema_version"], 1)
        labels = list(data["revisions"])
        self.assertEqual(labels[0], "unrecorded")
        self.assertEqual(labels[1:], sorted(labels[1:], key=lambda label: tuple(map(int, label.split(".")))))
        self.assertEqual(labels[-1], manifest["starter_revision"])
        for label, entry in data["revisions"].items():
            self.assertEqual(sorted(entry), ["director_block", "files"], label)
            for values in [entry["director_block"], *entry["files"].values()]:
                self.assertEqual(values, sorted(set(values)), label)
                self.assertTrue(all(re.fullmatch("[0-9a-f]{64}", value) for value in values), label)
            for path in entry["files"]:
                self.assertTrue(path.startswith(".director/"), path)
                self.assertTrue(path[len(".director/"):] in manifest["payload"] or path[len(".director/"):] in manifest["removed"], path)
        # The current revision's entry names exactly the payload, and lists the bytes this tree ships.
        current = data["revisions"][manifest["starter_revision"]]
        self.assertEqual(sorted(current["files"]), sorted(".director/" + name for name in manifest["payload"]))
        for name in manifest["payload"]:
            digest = hashlib.sha256((PATTERN / "starter/payload" / name).read_bytes()).hexdigest()
            self.assertIn(digest, current["files"][".director/" + name], name)
        self.assertIn(hashlib.sha256((PATTERN / "starter/agents/block.md").read_bytes()).hexdigest(), current["director_block"])
        # Each removed path was installed by an earlier revision and is not part of this one.
        for name in manifest["removed"]:
            self.assertNotIn(name, manifest["payload"])
            self.assertNotIn(".director/" + name, current["files"])
            self.assertTrue(any(".director/" + name in entry["files"] for entry in data["revisions"].values()), name)
        # The hashes are upgrade data read from the pinned source, not payload.
        self.assertNotIn("hashes.json", manifest["payload"])
        self.assertFalse((PATTERN / "starter/payload/hashes.json").exists())

    def test_frozen_fixtures_are_published_bytes_under_their_revision(self):
        # Bytes frozen in the fixtures before hashes.json existed are listed under the revision they came from, so
        # the generator agrees with an independent record of what those revisions shipped.
        revisions = self.hashes()["revisions"]
        digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
        cases = [("3.3", ".director/cards/" + name + ".md", FIXTURES / "starter_3_3" / (name + ".md"))
                 for name in ("knowledge", "requests", "staffing", "supervision")]
        cases += [("3.3", ".director/" + name, FIXTURES / "starter_3_3" / name) for name in ("UPDATES.md", "startup_check.py")]
        cases += [("3.2", ".director/" + name, FIXTURES / "starter_3_2" / name)
                  for name in ("START.md", "DIRECTOR.md", "OPERATIONS.md", "WORKER.md", "startup_check.py")]
        cases += [(label, ".director/" + name, FIXTURES / "redirect_stubs" / name)
                  for name in ("START.md", "DIRECTOR.md") for label in ("3.3", "3.15")]
        for label, path, fixture in cases:
            with self.subTest(revision=label, path=path):
                self.assertIn(digest(fixture), revisions[label]["files"][path])
        self.assertIn(digest(FIXTURES / "starter_3_3/block.md"), revisions["3.3"]["director_block"])
        # Known-bad: an edited copy of a published file is listed under no revision.
        edited = hashlib.sha256((FIXTURES / "starter_3_3/knowledge.md").read_bytes() + b"Local rule.\n").hexdigest()
        self.assertFalse(any(edited in values for entry in revisions.values() for values in entry["files"].values()))

    def test_updates_run_through_each_projects_own_director(self):
        # Instruction wording / static only; actual update behavior is unverified.
        updates = " ".join((PATTERN / "starter/payload/UPDATES.md").read_text(encoding="utf-8").split())
        for phrase in (
            "This project's Director, or an agent it authorizes within this project, performs an update",
            "Update each installation from its own project, through that project's Director",
            "ask that project's Director (or the agent the user directs there) to update its Director Pattern in its own conversation",
            # Revision 3.18: one outside case, the outside swap, and nothing else from outside.
            "Never patch another installation's files from outside in any other way, even by following this guide.",
            "A clean swap is bounded, well specified and checked by the startup check.",
            # Revision 3.27 replaced the 3.26 "lighter tier at high effort, or the strong tier at medium" wording with
            # cells on the tiers card's map: a clean swap is moderate work; judgment-heavy updates are typical, careful.
            "A clean swap is bounded, well specified and checked by the startup check. It is a case of moderate work on the [tier map](cards/tiers.md): "
            "for its execution, choose moderate intelligence at careful thinking, or typical at measured, and record the choice.",
            "Use typical intelligence at careful thinking or above, with a recorded reason, for set-aside files, migrations that need judgment, unknown provenance or store and schema changes.",
            # Revision 3.18: the independent review is conditional; a clean swap finishes on its checks.
            "The independent review is required only when the update set a file aside, merged anything, applied a migration "
            "that needed judgment, or changed the store or its schema. It is typical, careful work on the tier map by default, and "
            "checks the result against the backup and the pinned source. A swap with none of these is finished when its checks pass.",
            "Start a session in another project only when the user asked for that update, and carry the user's request with it",
            "If no documented staging route exists, report the gap; do not edit the template",
            # The revision goes in the record and the report.
            '"starter_revision": "<incoming>", "previous_revision": "<starting revision or unrecorded>"',
            "Tell the user the previous and new `starter_revision`",
        ):
            self.assertEqual(updates.count(phrase), 1, phrase)
        self.assertNotIn("it need not already be a Director", updates)
        # Known-bad (3.17): every update required the independent review.
        self.assertNotIn("Keep the required independent review", updates)
        # Revision 3.19: the outside swap is live. It runs only on a clean plan from the project's installed
        # update.py (now in the payload), applies it with no --allow- flag, and otherwise the update runs in the
        # project's own conversation. The fixture runs of the tool are in test_update_tool.py.
        outside = " ".join(updates[updates.index("**The outside swap.**"):updates.index("A clean swap is bounded")].split())
        self.assertIn("At the user's request, a session outside a project may run the swap there when that project's installed "
                      "`.director/update.py plan` reports a clean plan: nothing to set aside, no migration that needs judgment, "
                      "no store or schema change and no dependency hit. It runs that project's installed tool, `plan` and then "
                      "`apply` with the plan's `plan_sha256`, and passes no `--hold`, `--no-hold`, `--previous-record` or "
                      "`--allow-` flag. It does not commit: it leaves the result for the project's Director to review and "
                      "commit, and tells the user so. Where that tool is not installed, or its plan is not clean, the update "
                      "runs in the project's own conversation as above.", outside)
        # Revision 3.21: a clean plan can switch the section's --receipt paths, and the outside session reports each
        # switched line.
        self.assertEqual(updates.count("A clean plan can include `section_changes` (the receipt switch \"The update tool\" "
                                       "describes); the outside session reports each switched line with the result it "
                                       "leaves for the project's Director."), 1)
        manifest = json.loads((PATTERN / "starter/manifest.json").read_text(encoding="utf-8"))
        self.assertIn("update.py", manifest["payload"])
        self.assertTrue((PATTERN / "starter/payload/update.py").is_file())
        card = " ".join((PATTERN / "starter/payload/cards/update-check.md").read_text(encoding="utf-8").split())
        self.assertIn("apart from the outside swap UPDATES allows at the user's request. Never patch another installation's "
                      "files from outside otherwise.", card)
        # A receipt with no recorded revision is a migration note, read only during an update.
        notes = " ".join((PATTERN / "starter/MIGRATIONS.md").read_text(encoding="utf-8").split())
        self.assertIn('When reporting the update to the user, give the previous revision as "unrecorded".', notes)

    def test_director_is_a_partner_and_sets_dispatch_settings(self):
        # Instruction wording / static only; actual partner behavior and dispatch settings are unverified.
        read = lambda path: " ".join(path.read_text(encoding="utf-8").split())
        block = read(PATTERN / "starter/agents/block.md")
        requests = read(PATTERN / "starter/payload/cards/requests.md")
        updates = read(PATTERN / "starter/payload/cards/update-check.md")
        staffing = read(PATTERN / "starter/payload/cards/staffing.md")
        tiers = read(PATTERN / "starter/payload/cards/tiers.md")
        # Standing every turn: the partner rule, the mid-flight pause and explicit settings sit in the block,
        # ahead of the check paragraph, so no file read is needed to meet them.
        for phrase in (
            "As the user's partner, not a literal executor, map each request onto the project's established mechanism and owner",
            "if the literal request would bypass it, or a better route appears mid-flight, pause the conflicting work, say so, recommend that route as a ❓ decision and hold that work until the user chooses",
            # Revision 3.27: duty 3 places the work on the tiers card's map; the 3.26 default and guard are superseded.
            "On every dispatch, place the work on the tiers card's map, set that cell's host option via exposed controls (separate or combined model-and-effort options) and show both in the brief; adopting this pattern is the user's standing explicit request where a tool gates options on user request. Never default to your own level; inherit only when it is the cell's option (a level a role file or project override fixes wins).",
            "tier cell, host option and a one-line reason",
        ):
            self.assertEqual(block.count(phrase), 1, phrase)
            self.assertLess(block.index(phrase), block.index("**🎬 and the check (Project Director only).**"), phrase)
        for phrase in (
            "You are the user's partner, not a literal executor",
            "map a request onto the project's established mechanism and owner",
            "When the literal request would bypass it, say so, propose the established route and recommend it",
            "Judge recommendations on merit, not on work already started",
            "pause conflicting work first, then recommend",
            "Mark that recommendation ❓ as a user decision",
            "Do not start or resume the bypassing or paused work until the user chooses",
        ):
            self.assertEqual(requests.count(phrase), 1, phrase)
        for phrase in (
            # Revision 3.18: planning reads the swap page that opens UPDATES and each section it sends the reader to.
            "Before planning any Director Pattern update, in this or another project, read the swap page that opens "
            "[UPDATES](../UPDATES.md) completely, and each section it sends you to.",
            "an agent the user directs there",
        ):
            self.assertEqual(updates.count(phrase), 1, phrase)
        self.assertIn("discuss or plan a Director Pattern update anywhere | cards/update-check.md; before planning, UPDATES.md to `END swap page` |", block)
        for phrase in (
            "Adopting this pattern is the user's standing explicit request to set tier and effort on every dispatch—including combined or undescribed options gated on user request or explicit instructions, unless the user says otherwise or the host forbids it.",
            "Omission falls back to the parent and is not a choice.",
            "A roster's suggested start is where placement begins",
            "A level fixed by a role file or a project override wins outright.",
            "Inherit only when your own setting is the cell's option, or your model is and a separate control sets the effort; otherwise pick the cell's option.",
            "and a one-line reason saying what placed the work",
            "Leaving a control unset needs a host constraint.",
            "an ordinary compatible update under `UPDATES.md`",
        ):
            self.assertIn(phrase, tiers)
        # The staffing card keeps the brief's tier field and sends the reader to the tiers card.
        self.assertIn("**Tier, effort and a one-line reason:** the cell, the host option and why, from `cards/tiers.md`.", staffing)
        maintainer = read(PATTERN.parent / "AGENTS.md")
        self.assertIn("fix it in runtime text, not only in the rationale or design notes", maintainer)
        self.assertIn("Bump `starter_revision` in `pattern/starter/manifest.json` with each published starter payload change", maintainer)

    def test_starter_readme_sends_a_project_with_its_own_tracker_to_reviewed_integration(self):
        # Wording pins on the starter README only.
        starter = (PATTERN / "starter/README.md").read_text()
        self.assertIn("A project that keeps its own tracker integrates by review", " ".join(starter.split()))
        self.assertIn("executable installer provisions tracked mode only", starter)

    def test_updates_keep_environment_observations_out_of_loaded_instructions(self):
        # Update duties that hold for every update, stated in the installed guide; static contract only.
        # Revision 3.18 dropped the 3.16 duty to clean environment observations out of PROJECT and the loaded
        # instructions (and record that cleanup in the receipt): an update now leaves project-owned files alone except
        # where a step or migration entry says otherwise. The sentences that remain are pinned here.
        update = " ".join((PATTERN / "starter/payload/UPDATES.md").read_text(encoding="utf-8").split())
        for phrase in ("Preservation does not make a saved model, roster or host observation current authority.",
                       "An update leaves those files alone, except where a step below or a migration entry says otherwise.",
                       "Moving an edit never weakens a permission or spending policy; do not weaken permission or spending policy to make an edit fit.",
                       "When a restriction's authority is unclear, resolve its provenance with the owner before weakening it.",
                       "A retained host-specific adapter needs stated applicability and a current capability check before use; "
                       "a saved mapping does not configure the next host.",
                       "Do not bulk-rewrite owners or fill a role index with placeholder entries because the package changed.",
                       "move each specialized instruction unchanged to a maintained file and register it in the project's one role index "
                       "or project section before removing the loaded copy.",
                       "Leave one marked block and the project section's pointer to that index, with no stale abstract, "
                       "second role table or competing role default."):
            self.assertIn(phrase, update)

    def test_updates_integrate_changed_hook_without_replacing_local_rules(self):
        # Hook is project-owned, outside the replaced payload; static contract only.
        update = " ".join((PATTERN / "starter/payload/UPDATES.md").read_text(encoding="utf-8").split())
        self.assertRegex(update, r"incoming startup hook changes.*existing host-loaded entrypoint")
        self.assertRegex(update, r"Back up and verify (the|each) startup file.*compare.*prior and incoming hook")
        self.assertRegex(update, r"Preserve all unrelated bytes and project-specific instructions.*Do not append a duplicate hook")
        self.assertRegex(update, r"ambiguous, retain the original and report the incomplete integration")

    def test_starter_updates_keep_director_text_in_agents_and_claude_only_imports_it(self):
        # Wording only (November 9); no downstream project update is exercised here.
        update = " ".join((PATTERN / "starter/payload/UPDATES.md").read_text(encoding="utf-8").split())
        self.assertIn("Keep the role default, the explicit request for bounded subagents and the marked block in "
                      "AGENTS.md, or in the hook source the project's check selects, even when other rules live in a "
                      "shared file. When the host loads CLAUDE.md and expands its imports into loaded text, make "
                      "CLAUDE.md only import AGENTS.md (for example `@AGENTS.md`) and move its other content into "
                      "AGENTS.md; never keep a second copy of the Director paragraph in CLAUDE.md. Where the host does "
                      "not expand imports, keep the role default and the bounded-subagent request in CLAUDE.md and "
                      "report that gap.", update)
        self.assertIn("Back up and verify each startup file the update changes, both AGENTS.md and CLAUDE.md, "
                      "compare the identifiable marked block", update)
        self.assertIn("Report, rather than move, content whose ownership is unclear or that applies to only one host.",
                      update)
        self.assertNotIn("(AGENTS.md or CLAUDE.md) as well", update)
        # Guarding CLAUDE.md in a check stays a supported example; it writes no Director text.
        operations = (PATTERN / "starter/payload/OPERATIONS.md").read_text(encoding="utf-8")
        self.assertIn("--guard CLAUDE.md", operations)


if __name__ == "__main__":
    unittest.main()
