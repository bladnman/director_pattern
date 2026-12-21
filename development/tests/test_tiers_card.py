"""The tiers card (starter revision 3.27): where tier and effort are chosen.

Static text, file and installer checks only. None of this shows that a Director places work on the map, maps a
cell to a host's real options, or shows cell, option and reason on a live dispatch; that needs a live trial.
Phrases are short and stable on purpose: each pins an obligation, not a paragraph.
"""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
STARTER = ROOT / 'pattern/starter'
PAYLOAD = STARTER / 'payload'
BLOCK = STARTER / 'agents/block.md'
SECTION = STARTER / 'agents/project-section.md'
SECTION_TEMPLATE_BUDGET = 3000     # AGENTS.md, "Maintaining this repository"

INTELLIGENCE = ('Simple', 'Moderate', 'Typical', 'Powerful')
THINKING = ('Quick', 'Measured', 'Careful', 'Exhaustive')
# Well-known vendor, model-family and host-product names, as test data only. The shipped texts name none of them:
# a level is described by the work it fits and a host option is resolved at use. Same names the 3.26 alias checks use.
VENDOR_AND_MODEL_NAMES = re.compile(
    r'\b(codex|claude|cursor|antigravity|windsurf|copilot|openai|anthropic|google|microsoft|meta|'
    r'opus|sonnet|haiku|fable|gemini|llama|mistral|deepseek|qwen|grok|'
    r'gpt[-0-9a-z.]*|o[0-9](-mini)?|flash(_lite)?|pro|mini|nano|chatgpt|bard|palm|t3)\b',
    re.I,
)


def update_before(migration):
    return tuple(int(part) for part in migration.get('before', '0.0').split('.'))


def flat(text):
    return ' '.join(text.split())


def text_of(path):
    return flat(path.read_text(encoding='utf-8'))


class TiersCardTests(unittest.TestCase):
    def setUp(self):
        self.raw = (PAYLOAD / 'cards/tiers.md').read_text(encoding='utf-8')
        self.tiers = flat(self.raw)
        self.block = text_of(BLOCK)
        self.staffing = text_of(PAYLOAD / 'cards/staffing.md')
        self.manifest = json.loads((STARTER / 'manifest.json').read_text())

    def section(self, start, end):
        return self.tiers[self.tiers.index(start):self.tiers.index(end)]

    # --- Shipping and reading -----------------------------------------------------------------------------------
    def test_the_card_ships_ends_with_its_end_line_and_is_read_through_the_blocks_table_row(self):
        self.assertIn('cards/tiers.md', self.manifest['payload'])
        self.assertTrue(self.raw.rstrip('\n').endswith('\nEND cards/tiers.md'))
        self.assertEqual(self.raw.splitlines().count('END cards/tiers.md'), 1)
        row = [line for line in BLOCK.read_text(encoding='utf-8').splitlines()
               if line.startswith('| staff or brief work, set tier and effort, or change a role |')]
        self.assertEqual(len(row), 1, row)
        self.assertEqual([cell.strip() for cell in row[0].strip('|').split('|')],
                         ['staff or brief work, set tier and effort, or change a role', 'cards/staffing.md and cards/tiers.md'])
        # Read before setting tier or effort on any dispatch, at every depth; workers read before delegating.
        self.assertIn('Read before setting tier or effort on any dispatch, at every depth; workers read before delegating.', self.tiers)
        # The staffing card sends the reader to the tiers card and no longer carries a copy of the map.
        self.assertIn('Before every dispatch, read `cards/tiers.md` and set tier and effort there.', self.staffing)
        self.assertNotIn('Intelligence it needs', self.staffing)
        self.assertEqual(self.staffing.count('cards/tiers.md'), 2)       # the section's pointer and the brief field

    def test_the_card_has_the_three_parts_in_order(self):
        headings = re.findall(r'^## (.+)$', self.raw, re.M)
        self.assertEqual(headings, ['1. Place the work on the map', '2. Map the cell to the host', '3. Set it and show it'])

    # --- The two axes -------------------------------------------------------------------------------------------
    def test_it_names_both_axes_and_all_eight_levels(self):
        place = self.section('## 1. Place the work on the map', '## 2. Map the cell to the host')
        self.assertIn('two axes', place)
        self.assertIn('Intelligence it needs:', place)
        self.assertIn('Thinking it needs:', place)
        levels = re.findall(r'^- \*\*([A-Z][a-z]+):\*\*', self.raw, re.M)
        self.assertEqual(levels, list(INTELLIGENCE + THINKING))
        # Intelligence levels come before the thinking levels, each axis in rising order.
        for name in INTELLIGENCE + THINKING:
            self.assertEqual(self.tiers.count('**' + name + ':**'), 1, name)
        self.assertLess(place.index('Intelligence it needs:'), place.index('**Simple:**'))
        self.assertLess(place.index('**Powerful:**'), place.index('Thinking it needs:'))
        self.assertLess(place.index('Thinking it needs:'), place.index('**Quick:**'))
        self.assertIn("These are this pattern's own words, not any host's option names.", self.tiers)

    def test_the_two_axes_are_chosen_separately(self):
        self.assertIn('Choose the two separately.', self.tiers)
        self.assertIn('Intelligence is what the model can bring to the problem; thinking is how many sub-questions it asks before answering.', self.tiers)
        self.assertIn('raise thinking only when the work needs the chewing or must be right at any cost, never because intelligence went up.', self.tiers)

    def test_a_seat_may_need_more_than_the_directors_own_level_and_gets_it(self):
        self.assertIn('Your own level is never the default, nor a ceiling or floor: a seat may need more than you run at, and gets it.', self.tiers)
        # A seat is placed by the judgment it carries, not by its name; the powerful level names the judgment-heavy seat.
        self.assertIn('Place a seat by the judgment it carries, not by what it is called.', self.tiers)
        self.assertIn('Judge by what the work asks, not by what it is called.', self.tiers)
        powerful = self.section('**Powerful:**', 'Staff judgment-heavy work')
        self.assertIn('a seat that carries many considered judgments and directs others\' work, such as a scoped child Director', powerful)
        self.assertIn('This is fit, not a quota or cost target.', self.tiers)

    # --- Own level is never the default; inheriting needs the cell's option -------------------------------------
    def test_the_directors_own_level_is_never_the_default_and_inheriting_needs_the_cells_option(self):
        self.assertIn('Your own level is never the default', self.tiers)
        sets = self.section('## 3. Set it and show it', 'END cards/tiers.md')
        self.assertIn("Inheriting chooses your own tier and effort. Inherit only when your own setting is the cell's option, "
                      "or your model is and a separate control sets the effort; otherwise pick the cell's option.", sets)
        self.assertIn('If the host cannot reach the cell, take the closest and record the gap.', sets)
        self.assertIn('Omission falls back to the parent and is not a choice.', self.tiers)
        # The block's duty 3 says the same in brief.
        duty = re.search(r'3\. (.*?)\. 4\. ', self.block).group(1)
        self.assertIn("place the work on the tiers card's map", duty)
        self.assertIn("set that cell's host option", duty)
        self.assertIn('Never default to your own level; inherit only when it is the cell\'s option', duty)
        self.assertIn('(a level a role file or project override fixes wins)', duty)

    def test_the_brief_and_the_dispatch_record_state_cell_option_and_reason(self):
        sets = self.section('## 3. Set it and show it', 'END cards/tiers.md')
        self.assertIn('Every brief and dispatch record states the cell, the host option requested, what the tool selected, '
                      'the effective settings (or "unknown") and a one-line reason saying what placed the work '
                      '(size, how easily it is checked, consequence of error), with host and time.', sets)
        self.assertIn('Leaving a control unset needs a host constraint.', sets)
        # Duty 5 and the staffing card's brief field name the same three things.
        brief = re.search(r'5\. Every brief states: (.*?)\. 6\. ', self.block).group(1)
        self.assertIn('tier cell, host option and a one-line reason', brief)
        self.assertIn('**Tier, effort and a one-line reason:** the cell, the host option and why, from `cards/tiers.md`.', self.staffing)

    def test_settings_not_seen_are_unverified_and_a_mismatch_in_either_direction_is_reported(self):
        sets = self.section('## 3. Set it and show it', 'END cards/tiers.md')
        self.assertIn('A request or handle does not prove what ran; call settings you cannot see unverified.', sets)
        self.assertIn("When the user or execution metadata shows a run's tier or effort differed from the request, "
                      'in either direction, say so plainly and adjust later dispatches.', sets)
        self.assertIn('No model name, vendor or price is ever a default.', sets)
        self.assertIn('Your evaluation and any required independent review apply unchanged at every level.', sets)

    def test_the_standing_explicit_request_is_on_the_card_and_in_the_block(self):
        sentence = ("Adopting this pattern is the user's standing explicit request to set tier and effort on every dispatch—"
                    "including combined or undescribed options gated on user request or explicit instructions, "
                    "unless the user says otherwise or the host forbids it.")
        self.assertEqual(self.tiers.count(sentence), 1)
        self.assertEqual(self.staffing.count('standing explicit request'), 0)
        self.assertEqual(self.block.count("adopting this pattern is the user's standing explicit request where a tool gates options on user request"), 1)

    # --- Mapping a cell to the host -----------------------------------------------------------------------------
    def test_a_cell_is_mapped_to_the_hosts_real_options_and_the_project_tier_map_is_read_first(self):
        mapping = self.section('## 2. Map the cell to the host', '## 3. Set it and show it')
        self.assertIn("Read the project section's tier map, and any allowance it protects, first, checking it against what the host offers now", mapping)
        self.assertIn("never invent a control", mapping)
        self.assertIn('neighbouring levels share a model', mapping)
        self.assertIn("A roster's suggested start is where placement begins", mapping)
        self.assertIn('Move to another cell when the work in hand needs it, and say why.', mapping)
        self.assertIn('A level fixed by a role file or a project override wins outright.', mapping)
        # The block's duty 3 keeps the short form.
        self.assertIn('(a level a role file or project override fixes wins)', self.block)

    def test_a_protected_option_is_used_only_for_a_cell_that_needs_it(self):
        mapping = self.section('## 2. Map the cell to the host', '## 3. Set it and show it')
        self.assertIn('use a protected option only for a cell that needs it, saying why.', mapping)

    def test_a_suggested_starts_effort_word_is_chosen_again_on_the_thinking_axis(self):
        mapping = self.section('## 2. Map the cell to the host', '## 3. Set it and show it')
        self.assertIn('"strong" means typical', mapping)
        self.assertIn('its effort word ("high" and the like) is chosen again on the thinking axis.', mapping)

    def test_the_user_ruling_on_an_option_is_applied_from_then_on_and_recorded_for_the_tier_map(self):
        mapping = self.section('## 2. Map the cell to the host', '## 3. Set it and show it')
        self.assertIn('leave out any the project or user marked not to use.', mapping)
        self.assertIn('When the user says to keep off an option, or which one to use for a level, apply it from then on, '
                      "and record or propose it in the project section's tier map, adding that line if it has none, "
                      "under the project's rules for its section.", mapping)

    def test_levels_that_share_a_model_keep_the_cells_thinking_and_only_effort_rises(self):
        mapping = self.section('## 2. Map the cell to the host', '## 3. Set it and show it')
        self.assertIn('neighbouring levels share a model; the cell\'s thinking stays as chosen, and only the host\'s effort setting '
                      'rises for the higher level, to make up the difference as far as the host allows', mapping)
        self.assertIn('with no model above the everyday one, powerful work uses that model at its highest effort', mapping)
        self.assertIn('with two models, effort covers the ground between them', mapping)
        self.assertIn('With fewer effort levels than thinking levels, neighbouring levels share one.', mapping)
        # The worked example for a host with fewer models, and the other direction for a host with a top model.
        self.assertIn('powerful and careful, the everyday model at high, recording that the host reaches no further', mapping)
        self.assertIn('On a host with a top model, powerful and measured is simply that model at middle effort.', mapping)

    # --- Restored guards on the map -----------------------------------------------------------------------------
    def test_hard_to_check_work_gets_at_least_typical_and_easy_to_check_reading_sits_under_moderate(self):
        place = self.section('## 1. Place the work on the map', '## 2. Map the cell to the host')
        typical = place[place.index('**Typical:**'):place.index('**Powerful:**')]
        self.assertIn('Ambiguous, consequential or hard-to-check work gets at least this.', typical)
        moderate = place[place.index('**Moderate:**'):place.index('**Typical:**')]
        self.assertIn('read-and-report investigations and surveys whose findings are easy to check', moderate)

    def test_exhaustive_thinking_names_independent_review_of_consequential_work(self):
        place = self.section('## 1. Place the work on the map', '## 2. Map the cell to the host')
        exhaustive = place[place.index('**Exhaustive:**'):place.index("These are this pattern's own words")]
        self.assertIn('independent review of consequential work', exhaustive)
        self.assertIn('work that must be right at any cost', exhaustive)

    def test_the_reason_says_what_placed_the_work(self):
        sets = self.section('## 3. Set it and show it', 'END cards/tiers.md')
        self.assertIn('a one-line reason saying what placed the work (size, how easily it is checked, consequence of error)', sets)

    # --- The project section's tier-map line --------------------------------------------------------------------
    def test_the_project_section_template_has_the_optional_tier_map_line_and_fits_its_budget(self):
        section = SECTION.read_text(encoding='utf-8')
        lines = [line for line in section.splitlines() if line.startswith('- Tier map:')]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn('`.director/cards/tiers.md`', lines[0])
        self.assertIn('none yet', lines[0])                              # optional: a project fills it when it has a map
        self.assertIn('which to leave out', lines[0])
        self.assertIn('any allowance to protect', lines[0])
        self.assertLessEqual(len(section.encode()), SECTION_TEMPLATE_BUDGET)
        # The line sits right after the Role files line, where the roster's suggested starts are read.
        order = [line.split(':')[0] for line in section.splitlines() if line.startswith('- ')]
        self.assertEqual(order[order.index('- Role files') + 1], '- Tier map')

    def test_the_suggested_starts_in_the_template_roster_point_at_the_tiers_card(self):
        section = SECTION.read_text(encoding='utf-8')
        rows = [line for line in section.splitlines() if line.startswith('| `')]
        self.assertEqual([row.split('|')[1].strip() for row in rows], ['`general-worker`', '`sub-director` (scoped child Director)'])
        for row in rows:
            with self.subTest(row=row.split('|')[1]):
                self.assertEqual(row.split('|')[3].strip(), 'by `.director/cards/tiers.md`')
        self.assertNotIn('strong, high', section)

    def test_the_release_ships_no_migration_entry_for_the_tiers_card(self):
        # An update from an earlier revision plans clean because of it: the swap alone carries the new card, and the
        # section's roster and tier-map line are project-owned and unchanged.
        self.assertEqual(self.manifest['starter_revision'], '3.27')
        self.assertEqual([m for m in self.manifest['migrations'] if update_before(m) >= (3, 27)], [])
        self.assertNotIn('## From before 3.27', (STARTER / 'MIGRATIONS.md').read_text(encoding='utf-8'))

    # --- No vendor, model-family or host-product names ----------------------------------------------------------
    def test_the_card_the_block_and_the_staffing_card_name_no_vendor_model_or_host_product(self):
        for label, text in (('payload/cards/tiers.md', self.tiers), ('agents/block.md', self.block),
                            ('payload/cards/staffing.md', self.staffing)):
            with self.subTest(file=label):
                self.assertIsNone(VENDOR_AND_MODEL_NAMES.search(text), VENDOR_AND_MODEL_NAMES.search(text))
        # The deny-list catches what it is meant to catch.
        for bad in ('use the latest Opus', 'a GPT-5 class model', 'the Gemini option', 'run it in Cursor'):
            with self.subTest(bad=bad):
                self.assertIsNotNone(VENDOR_AND_MODEL_NAMES.search(bad))

    def test_the_card_states_only_the_current_rule(self):
        for word in ('formerly', 'no longer', 'legacy', 'supersed', 'deprecat', 'previously'):
            self.assertNotIn(word, self.tiers.lower())
        self.assertIsNone(re.search(r'\b(?:revision|starter) \d\.\d+', self.tiers, re.I))
        self.assertIsNone(re.search(r'\b(?:PROJ|REQ|UR)-[0-9a-f]{6,}\b', self.raw, re.I))


class TiersCardRouteTests(unittest.TestCase):
    """The card is part of every installed route that lists cards."""

    def test_the_startup_check_the_operations_manual_and_the_hashes_all_list_the_card(self):
        check = (PAYLOAD / 'startup_check.py').read_text(encoding='utf-8')
        self.assertIn("'staffing', 'tiers', 'requests'", check)
        operations = text_of(PAYLOAD / 'OPERATIONS.md')
        self.assertIn('the nine cards (`cards/staffing.md`, `tiers.md`, `requests.md`', operations)
        revisions = json.loads((STARTER / 'hashes.json').read_text())['revisions']
        digest = hashlib.sha256((PAYLOAD / 'cards/tiers.md').read_bytes()).hexdigest()
        self.assertIn(digest, revisions['3.27']['files']['.director/cards/tiers.md'])
        self.assertNotIn('.director/cards/tiers.md', revisions['3.26']['files'])
        api = text_of(PAYLOAD / 'API.md')
        self.assertIn('[cards/tiers.md](cards/tiers.md) tier and effort', api)
        updates = text_of(PAYLOAD / 'UPDATES.md')
        self.assertIn('[tier map](cards/tiers.md)', updates)
        self.assertIn('[the tier card](cards/tiers.md)', updates)

    def test_the_example_dispatch_receipt_records_a_cell_and_a_host_option(self):
        tooling = text_of(PAYLOAD / 'TOOLING.md')
        self.assertIn('"requested":"typical, careful: <host option>"', tooling)
        self.assertNotIn('"requested":"Large/high"', tooling)

    def test_the_readmes_say_nine_cards(self):
        self.assertIn('nine cards in `.director/cards/`', text_of(STARTER / 'README.md'))
        self.assertIn('the nine action cards', text_of(STARTER / 'README.md'))
        self.assertIn('Detail sits on nine cards in `.director/cards/`', text_of(ROOT / 'pattern/README.md'))


if __name__ == '__main__':
    unittest.main()
