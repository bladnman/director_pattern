"""Fixture runs of the installed update tool, `.director/update.py` (starter revision 3.19).

Each test installs the working-tree starter into a temporary project, stages a source built from the working tree
with a fake next revision as a local Git checkout (no network), and runs the project's own installed `update.py` as a subprocess, the
way a Director would. They show what the tool does to fixture files; none of this shows an agent reading its plan.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
STARTER = ROOT / 'pattern/starter'
PAYLOAD = STARTER / 'payload'
STUBS = Path(__file__).resolve().parent / 'fixtures/redirect_stubs'
sys.path.insert(0, str(Path(__file__).resolve().parent))

spec = importlib.util.spec_from_file_location('update_tool_installer', STARTER / 'install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
spec = importlib.util.spec_from_file_location('update_tool_module', PAYLOAD / 'update.py')
update_tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update_tool)

NEXT = '3.29'                                                              # the fake next revision
AUTO = object()                                                            # the staged checkout's own HEAD
TEMPLATE_STORE = '- Request store: the bundled store, with the card and manuals named above.'
STORE_FILES = ('requests.py', 'request_store.py', 'API.md', 'RECORDS.md', 'TOOLING.md')
BACKUPS = '.director/backups/'


def sha(data):
    return hashlib.sha256(data).hexdigest()


class UpdateToolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.project = self.base / 'project'
        self.home = self.project / '.director'
        self.canary = self.base / 'canary.log'
        self.pins = {}
        installer.operation('install', self.project)
        self.assertEqual(json.loads((self.home / 'install.json').read_bytes())['starter_revision'],
                         json.loads((STARTER / 'manifest.json').read_text())['starter_revision'])

    # --- fixtures -------------------------------------------------------------------------

    def stage(self, change=None, name='staged'):
        """A staged source: the working-tree starter with a fake next revision. Its UPDATES.md, a card and the block
        change, and hashes.json lists the new bytes under the new revision. `change(starter)` edits it further. The
        staged folder is a clean Git checkout of one commit, with origin/main at that commit: a published pin."""
        starter = self.base / name / 'pattern/starter'
        shutil.copytree(STARTER, starter, ignore=shutil.ignore_patterns('__pycache__'))
        manifest = json.loads((starter / 'manifest.json').read_text())
        manifest['starter_revision'] = NEXT
        (starter / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        for relative in ('payload/UPDATES.md', 'payload/cards/badge.md'):
            path = starter / relative
            path.write_bytes(path.read_bytes() + b'\nRevision ' + NEXT.encode() + b' fixture line.\n')
        block = (starter / 'agents/block.md').read_text()
        closing = '<!-- /director-starter:2 -->\n'
        (starter / 'agents/block.md').write_text(block[:-len(closing)] + 'Revision ' + NEXT + ' fixture rule.\n' + closing)
        if change:
            change(starter)
        self.publish(starter)
        source = starter.parent.parent
        self.git(source, 'init', '-q', '-b', 'main')
        self.git(source, 'add', '-A', '-f')
        self.git(source, 'commit', '-q', '-m', 'Fixture ' + NEXT)
        head = self.git(source, 'rev-parse', 'HEAD')
        self.git(source, 'update-ref', 'refs/remotes/origin/main', head)
        self.git(source, 'remote', 'add', 'origin', 'https://github.com/bladnman/director_pattern')
        self.pins[str(source)] = head
        return source

    def git(self, cwd, *args):
        result = subprocess.run(['git', '-c', 'user.email=fixture@example.com', '-c', 'user.name=Fixture',
                                 '-c', 'commit.gpgsign=false', '-c', 'core.excludesFile=/dev/null', '-c', 'core.hooksPath=/dev/null',
                                 '-C', str(cwd), *args], capture_output=True, text=True)
        if result.returncode:
            self.skipTest('git is unavailable: ' + result.stderr.strip())
        return result.stdout.strip()

    def publish(self, starter):
        """List the staged payload and block bytes in the staged hashes.json under the fake revision."""
        manifest = json.loads((starter / 'manifest.json').read_text())
        hashes = json.loads((starter / 'hashes.json').read_text())
        hashes['revisions'][manifest['starter_revision']] = {
            'director_block': [sha((starter / 'agents/block.md').read_bytes())],
            'files': {'.director/' + name: [sha((starter / 'payload' / name).read_bytes())] for name in manifest['payload']}}
        (starter / 'hashes.json').write_text(json.dumps(hashes, indent=1) + '\n')

    def run_tool(self, operation, source, *extra, plan=None, env=None, pin=AUTO):
        pin = self.pins.get(str(source)) if pin is AUTO else pin
        args = [sys.executable, '-B', str(self.home / 'update.py'), operation, '--source', str(source),
                *(['--pin', pin] if pin else []), *extra]
        if plan is not None:
            args += ['--plan-sha256', plan['plan_sha256']]
        result = subprocess.run(args, cwd=self.project, capture_output=True, text=True, env=env, timeout=300)
        try:
            output = json.loads(result.stdout)
        except ValueError:
            self.fail('update.py printed no JSON: ' + result.stdout + result.stderr)
        return result.returncode, output

    def plan(self, source, *extra, code=0):
        returned, plan = self.run_tool('plan', source, *extra)
        if code is None:                                                   # a plan, clean or not, and no error
            self.assertIn(returned, (0, 1), json.dumps(plan, indent=1)[:2000])
        else:
            self.assertEqual(returned, code, json.dumps(plan.get('reasons', plan), indent=1))
        return plan

    def tree(self, skip=(BACKUPS,)):
        return {p.relative_to(self.project).as_posix(): p.read_bytes() for p in self.project.rglob('*')
                if p.is_file() and not p.relative_to(self.project).as_posix().startswith(skip)}

    def check(self, ok=True):
        command = re.search(r'- Check command: `python3 ([^`]+)`', (self.project / 'AGENTS.md').read_text()).group(1).split()
        result = subprocess.run([sys.executable, '-B', *command], cwd=self.project, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def record(self):
        return json.loads((self.home / 'install.json').read_bytes())

    def section(self):
        text = (self.project / 'AGENTS.md').read_text()
        return text[text.index('<!-- director-project -->'):text.index('<!-- /director-project -->')]

    def set_section_line(self, old, new):
        agents = self.project / 'AGENTS.md'
        text = agents.read_text()
        self.assertEqual(text.count(old), 1, old)
        agents.write_text(text.replace(old, new))

    # --- a clean update ---------------------------------------------------------------------

    def test_a_clean_plan_applies_checks_and_is_then_already_current(self):
        source = self.stage()
        before = self.record()
        plan = self.plan(source)
        self.assertTrue(plan['clean'])
        self.assertEqual((plan['starting_revision'], plan['incoming_revision']), (before['starter_revision'], NEXT))
        self.assertEqual((plan['source']['sha'], plan['source']['published']), (self.pins[str(source)], True))
        actions = {entry['path']: entry['action'] for entry in plan['files']}
        self.assertEqual(actions['.director/UPDATES.md'], 'upstream-replace')
        self.assertEqual(actions['.director/cards/badge.md'], 'upstream-replace')
        self.assertEqual(actions['.director/WORKER.md'], 'current')
        self.assertEqual(actions['.director/.gitignore'], 'seed-present')
        self.assertEqual(plan['block']['status'], 'published')
        self.assertEqual((plan['set_aside'], plan['removed'], plan['migrations'], plan['dependencies']['total']), ([], [], [], 0))
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['status'], report['review_required']), ('applied', False))
        self.assertEqual(report['check']['status'], 'evidence_matched')
        record = self.record()
        self.assertEqual((record['starter_revision'], record['previous_revision']), (NEXT, before['starter_revision']))
        self.assertEqual(record['source'], {'url': 'https://github.com/bladnman/director_pattern', 'sha': self.pins[str(source)], 'published': True})
        manifest = json.loads((source / 'pattern/starter/manifest.json').read_text())
        self.assertEqual(record['managed_files'], {'.director/' + name: sha((source / 'pattern/starter/payload' / name).read_bytes())
                                                   for name in manifest['payload'] if name not in manifest['seed']})
        self.assertEqual((record['held'], record['set_aside']), ([], []))
        self.assertNotIn('managed', record)                     # an update-written record: rollback refuses it
        carried = [key for key in ('review_policy', 'project_id', 'version_control') if key in before]
        self.assertIn('version_control', carried)
        for key in carried:
            self.assertEqual(record[key], before[key], key)
        self.assertTrue((self.project / record['backup'] / '.director/install.json').is_file())
        self.assertEqual((self.home / 'cards/badge.md').read_bytes(), (source / 'pattern/starter/payload/cards/badge.md').read_bytes())
        self.assertIn('Revision ' + NEXT + ' fixture rule.', (self.project / 'AGENTS.md').read_text())
        result = self.check()
        self.assertEqual((result['status'], result['director_block']), ('evidence_matched', 'unchanged'))
        # Idempotent: the next plan is already current, and apply changes nothing.
        again = self.plan(source)
        self.assertTrue(again['already_current'])
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, plan=again)
        self.assertEqual((code, report['status']), (0, 'already-current'))
        self.assertEqual(self.tree(skip=()), tree)

    def test_apply_refuses_a_plan_that_differs_from_the_one_read(self):
        source = self.stage()
        plan = self.plan(source)
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, plan={'plan_sha256': '0' * 64})
        self.assertEqual((code, report['status'], report['reasons'][0]['code']), (3, 'refused', 'plan-changed'))
        self.assertEqual(self.tree(skip=()), tree)
        # The project changed after the plan was read: the recomputed plan differs, and apply changes nothing.
        badge = self.home / 'cards/badge.md'
        badge.write_bytes(badge.read_bytes() + b'Edited after the plan.\n')
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, '--allow-set-aside', plan=plan)
        self.assertEqual((code, report['reasons'][0]['code']), (3, 'plan-changed'))
        self.assertEqual(self.tree(skip=()), tree)

    # --- held files (swap step 3) -------------------------------------------------------------

    def test_held_helpers_and_store_files_stay_untouched_and_out_of_managed_files(self):
        self.set_section_line(TEMPLATE_STORE, "- Request store: the project's own writer `.director/tools/requests.py`.")
        self.set_section_line('- Learning command: `python3 .director/canonical_learning.py`',
                              '- Learning command: `python3 .director/tools/learning.py`')
        self.set_section_line('- Update check: `python3 .director/update_check.py',
                              '- Update check: `python3 .director/tools/update_check.py')
        (self.home / 'tools').mkdir()
        (self.home / 'tools/requests.py').write_bytes((self.home / 'requests.py').read_bytes())
        held = STORE_FILES + ('canonical_learning.py', 'update_check.py')
        for name in held:
            path = self.home / name
            path.write_bytes(path.read_bytes() + b'\n# Project-owned edit\n')
        kept = {name: (self.home / name).read_bytes() for name in held}
        source = self.stage()
        plan = self.plan(source)
        self.assertEqual(sorted(d['path'] for d in plan['held'] if d['held']), sorted('.director/' + n for n in held))
        self.assertTrue(all(d['certain'] for d in plan['held']))
        self.assertEqual(plan['set_aside'], [])
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        for name, data in kept.items():
            self.assertEqual((self.home / name).read_bytes(), data, name)
        record = self.record()
        self.assertEqual(record['held'], sorted('.director/' + n for n in held))
        self.assertFalse(set(record['held']) & set(record['managed_files']))
        self.assertEqual(self.check()['status'], 'evidence_matched')

    def test_an_uncertain_store_reading_is_refused_until_hold_or_no_hold(self):
        # A Request store line that names no bundled store, writer or manual is read as another store, uncertainly:
        # apply refuses it under every --allow- flag, until --hold or --no-hold settles each store file.
        self.set_section_line(TEMPLATE_STORE, '- Request store: the team tracker at tracker.example.')
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual([r['code'] for r in plan['reasons']], ['held-reading-uncertain'])
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, '--allow-set-aside', '--allow-judgment', '--allow-dependency-hits',
                                     '--allow-unpublished', plan=plan)
        self.assertEqual((code, [r['code'] for r in report['reasons']]), (3, ['held-reading-uncertain']))
        self.assertEqual(self.tree(skip=()), tree)
        # --hold or --no-hold settles the reading; an override is judgment, so the plan names it (override-used) and
        # apply needs --allow-judgment, then review.
        for flag, held in (('--hold', True), ('--no-hold', False)):
            with self.subTest(flag=flag):
                flags = [word for name in STORE_FILES for word in (flag, '.director/' + name)]
                settled = self.plan(source, *flags, code=1)
                self.assertEqual([r['code'] for r in settled['reasons']], ['override-used'])
                store = {d['path']: d['held'] for d in settled['held'] if d['path'][len('.director/'):] in STORE_FILES}
                self.assertEqual(set(store.values()), {held})
        # Apply with --no-hold: the bundled store files are swapped like any other.
        flags = [word for name in STORE_FILES for word in ('--no-hold', '.director/' + name)]
        settled = self.plan(source, *flags, code=1)
        code, report = self.run_tool('apply', source, *flags, plan=settled)
        self.assertEqual((code, [r['code'] for r in report['reasons']]), (3, ['override-used']))
        code, report = self.run_tool('apply', source, *flags, '--allow-judgment', plan=settled)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['review_required'], report['review_reasons']), (True, ['override-used']))
        self.assertEqual(self.record()['held'], [])

    def test_the_tool_reads_the_store_line_as_the_fixture_rule_does(self):
        # Cross-check: update.py's step 3 reading of each Request store line shape in test_block_route's
        # STORE_LINES (cases a-k) agrees with the scripted swap's `store_files_held`, both directly and through a plan.
        from test_block_route import InstallAndUpdateTests, store_files_held
        source = self.stage()
        for case, (line, held) in InstallAndUpdateTests.STORE_LINES.items():
            if line is None:
                continue                                                   # (g) and (h): the next test
            with self.subTest(case=case):
                self.assertEqual(store_files_held(line), held)
                self.assertEqual(update_tool.store_reading({'value': line}, [], set())[0], held)
                agents = self.project / 'AGENTS.md'
                agents.write_text(re.sub(r'^- Request store: .*$', lambda m: '- Request store: ' + line, agents.read_text(), flags=re.M))
                plan = self.run_tool('plan', source)[1]
                found = {d['path']: d['held'] for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES}
                self.assertEqual(set(found.values()), {held}, plan['held'])

    def test_an_app_module_named_requests_py_is_not_another_writer(self):
        # Writer evidence comes only from inside `.director/` (outside backups) and from paths the Request store line
        # names. An app's own `src/api/requests.py` leaves the template line read as the bundled store: not held,
        # certain, and the plan is clean. A second writer inside the installation, which the line does not name,
        # leaves the reading uncertain.
        (self.project / 'src/api').mkdir(parents=True)
        (self.project / 'src/api/requests.py').write_text('def get(url):\n    return url\n')
        source = self.stage()
        plan = self.plan(source)
        self.assertTrue(plan['clean'])
        store = [d for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES]
        self.assertEqual({(d['held'], d['certain']) for d in store}, {(False, True)})
        (self.home / 'tools').mkdir()
        (self.home / 'tools/requests.py').write_bytes((self.home / 'requests.py').read_bytes())
        plan = self.plan(source, code=1)
        self.assertEqual([r['code'] for r in plan['reasons']], ['held-reading-uncertain'])
        store = [d for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES]
        self.assertEqual({d['certain'] for d in store}, {False})
        self.assertIn('.director/tools/requests.py', store[0]['reading'])
        self.assertNotIn('src/api/requests.py', store[0]['reading'])

    def test_with_no_store_line_config_and_other_writers_decide(self):
        # (g) no line, the config declares the bundled store, no other writer: not held. (h) another writer: held,
        # with the reason in the plan.
        self.set_section_line(TEMPLATE_STORE + '\n', '')
        source = self.stage()
        plan = self.plan(source)
        self.assertFalse(any(d['held'] for d in plan['held']))
        (self.home / 'tools').mkdir()
        (self.home / 'tools/requests.py').write_bytes((self.home / 'requests.py').read_bytes())
        plan = self.plan(source)
        store = [d for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES]
        self.assertTrue(all(d['held'] for d in store))
        self.assertIn('.director/tools/requests.py', store[0]['reading'])

    # --- set aside, removed files, dependencies ----------------------------------------------

    def test_an_edited_card_is_set_aside_only_with_allow_set_aside_and_needs_review(self):
        card = self.home / 'cards/supervision.md'
        card.write_bytes(card.read_bytes() + b'\nProject rule: page the on-call owner.\n')
        edited = card.read_bytes()
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual(plan['set_aside'], ['.director/cards/supervision.md'])
        self.assertEqual([r['code'] for r in plan['reasons']], ['set-aside'])
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual((code, report['reasons'][0]['code']), (3, 'set-aside'))
        self.assertEqual(self.tree(skip=()), tree)
        code, report = self.run_tool('apply', source, '--allow-set-aside', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['review_required'], report['review_reasons']), (True, ['set-aside']))
        self.assertEqual(card.read_bytes(), (source / 'pattern/starter/payload/cards/supervision.md').read_bytes())
        self.assertEqual((self.project / report['backup'] / '.director/cards/supervision.md').read_bytes(), edited)
        self.assertEqual(self.record()['set_aside'], ['.director/cards/supervision.md'])
        self.assertEqual(self.check()['status'], 'evidence_matched')

    def test_a_removed_published_file_is_deleted_and_every_reference_is_listed(self):
        (self.home / 'DIRECTOR.md').write_bytes((STUBS / 'DIRECTOR.md').read_bytes())
        references = {
            'src/app.py': 'GUIDE = ".director/DIRECTOR.md"  # product code\n',
            'tests/test_guide.py': 'import os\n\nassert os.path.exists(".director/DIRECTOR.md")\n',
            'data/paths.json': '{"guide": ".director/DIRECTOR.md"}\n',
            'web/main.js': 'const x = 1;\n// see .director/DIRECTOR.md for the rules\n',
        }
        excluded = {'node_modules/pkg/index.js': '// .director/DIRECTOR.md\n', '.git/notes': '.director/DIRECTOR.md\n',
                    '.director/backups/old/AGENTS.md': '.director/DIRECTOR.md\n'}
        for relative, text in {**references, **excluded}.items():
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual(plan['removed'], [{'path': '.director/DIRECTOR.md', 'sha256': sha((STUBS / 'DIRECTOR.md').read_bytes()),
                                            'action': 'delete'}])
        self.assertEqual([r['code'] for r in plan['reasons']], ['dependency-hits'])
        hits = {(hit['file'], hit['line']) for hit in plan['dependencies']['hits']}
        self.assertEqual(hits, {('src/app.py', 1), ('tests/test_guide.py', 3), ('data/paths.json', 1), ('web/main.js', 2)})
        for skipped in ('node_modules', '.git', '.director/backups'):
            self.assertIn(skipped, plan['dependencies']['excluded'])
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual((code, report['reasons'][0]['code']), (3, 'dependency-hits'))
        self.assertTrue((self.home / 'DIRECTOR.md').exists())
        code, report = self.run_tool('apply', source, '--allow-dependency-hits', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual(report['deleted'], ['.director/DIRECTOR.md'])
        self.assertFalse((self.home / 'DIRECTOR.md').exists())
        for relative, text in {**references, **excluded}.items():                 # apply fixes no reference itself
            self.assertEqual((self.project / relative).read_text(), text, relative)
        self.assertEqual(self.check()['status'], 'evidence_matched')

    def test_a_removed_file_with_project_bytes_is_left_in_place(self):
        start = self.home / 'START.md'
        start.write_bytes((STUBS / 'START.md').read_bytes() + b'Our extra rule.\n')
        project_bytes = start.read_bytes()
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual([r['action'] for r in plan['removed']], ['left-in-place'])
        left = [r['detail'] for r in plan['reasons'] if r['code'] == 'left-in-place']
        self.assertEqual(left, ['removed by this revision but holding project bytes, so left in place: .director/START.md. '
                                'The check may block while such a file exists (it does for START.md and DIRECTOR.md), and '
                                'apply then restores; move its content to a project-owned file the section lists and delete '
                                'it first'])
        # Applied with the flag, the file stays, and the check blocks on it, so the update is restored (exit 4).
        before = self.tree()
        code, report = self.run_tool('apply', source, '--allow-set-aside', '--allow-dependency-hits', plan=plan)
        self.assertEqual((code, report['status'], report['left_in_place']), (4, 'restored', ['.director/START.md']))
        self.assertEqual(start.read_bytes(), project_bytes)
        self.assertEqual(self.tree(), before)

    # --- a failing check ---------------------------------------------------------------------

    def broken_checker(self, also=''):
        def change(starter):
            (starter / 'payload/startup_check.py').write_text(
                'import json, sys\n' + also + 'print(json.dumps({"status": "blocked", "gap": "fixture"}))\nsys.exit(1)\n')
        return change

    def test_a_failing_check_restores_the_project_byte_for_byte(self):
        card = self.home / 'cards/supervision.md'
        card.write_bytes(card.read_bytes() + b'\nProject rule.\n')                    # also exercise a set-aside restore
        (self.home / 'LEARNING.md').unlink()                                           # and a created file's removal
        source = self.stage(self.broken_checker())
        plan = self.plan(source, code=1)
        before, checked = self.tree(), self.check(ok=False)                # the edited card already blocks the old check
        code, report = self.run_tool('apply', source, '--allow-set-aside', plan=plan)
        self.assertEqual((code, report['status'], report['restore']['left']), (4, 'restored', []))
        self.assertIn('.director/LEARNING.md', report['created'])
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.check(ok=False), checked)

    def test_a_failed_check_leaves_and_reports_a_file_someone_else_changed(self):
        # The fixture's next-revision checker changes a file the update wrote, as another session might: the restore
        # leaves that file and reports it (exit 5), and restores everything else.
        source = self.stage(self.broken_checker(
            "open('.director/cards/badge.md', 'a').write('Changed by another session.\\n')\n"))
        plan = self.plan(source)
        before = self.tree()
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual((code, report['status'], report['restore']['left']), (5, 'restore-incomplete', ['.director/cards/badge.md']))
        after = self.tree()
        self.assertTrue(after.pop('.director/cards/badge.md').endswith(b'Changed by another session.\n'))
        before.pop('.director/cards/badge.md')
        self.assertEqual(after, before)

    # --- the block ---------------------------------------------------------------------------

    def test_a_custom_marker_pair_is_kept_and_everything_outside_the_block_stays(self):
        agents = self.project / 'AGENTS.md'
        text = agents.read_text().replace('<!-- director-starter:2 -->', '<!-- director-pattern:start -->').replace(
            '<!-- /director-starter:2 -->', '<!-- director-pattern:end -->')
        agents.write_text('# Harbor\n\nOwner text before.\n\n' + text + '\nOwner text after.\n')
        outside = lambda t: (t[:t.index('<!-- director-pattern:start -->')], t[t.index('<!-- director-pattern:end -->\n') + 30:])
        before = outside(agents.read_text())
        source = self.stage()
        plan = self.plan(source)
        self.assertEqual((plan['block']['marker'], plan['block']['status']), ('director-pattern:start', 'published'))
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        after = agents.read_text()
        self.assertEqual(outside(after), before)
        incoming = (source / 'pattern/starter/agents/block.md').read_text().splitlines(keepends=True)
        block = after[after.index('<!-- director-pattern:start -->'):after.index('<!-- director-pattern:end -->\n') + 30]
        self.assertEqual(block, '<!-- director-pattern:start -->\n' + ''.join(incoming[1:-1]) + '<!-- director-pattern:end -->\n')
        self.assertEqual(self.record()['director_block_sha256'], sha(block.encode()))
        result = self.check()
        self.assertEqual((result['status'], result['director_block']), ('evidence_matched', 'unchanged'))

    # --- migrations ---------------------------------------------------------------------------

    def with_entry(self, heading, declaration):
        def change(starter):
            notes = starter / 'MIGRATIONS.md'
            notes.write_text(notes.read_text() + '\n## ' + heading + '\n\nA fixture step.\n')
            if declaration is not None:
                manifest = json.loads((starter / 'manifest.json').read_text())
                manifest['migrations'].append(dict(declaration, heading=heading))
                (starter / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        return change

    def test_an_undeclared_or_judgment_migration_keeps_the_plan_from_being_clean(self):
        heading = f'From before {NEXT}: a fixture step'
        cases = {'undeclared': (None, ['migration-undeclared'], False),
                 'judgment': ({'before': NEXT, 'mechanical': False}, ['migration-judgment'], False),
                 'unknown key': ({'before': NEXT, 'mechanical': True, 'rewrites': ['x']}, ['migration-judgment'], False),
                 'mechanical': ({'before': NEXT, 'mechanical': True}, [], True)}
        for case, (declaration, codes, mechanical) in cases.items():
            with self.subTest(case=case):
                source = self.stage(self.with_entry(heading, declaration), name='staged-' + case.replace(' ', '-'))
                returned, plan = self.run_tool('plan', source)
                self.assertEqual([r['code'] for r in plan['reasons']], codes)
                self.assertEqual(returned, 1 if codes else 0)
                if declaration is not None:
                    self.assertEqual([(m['heading'], m['mechanical']) for m in plan['migrations']], [(heading, mechanical)])
        # A declaration with no MIGRATIONS heading is not clean either.
        def declared_only(starter):
            manifest = json.loads((starter / 'manifest.json').read_text())
            manifest['migrations'].append({'heading': f'From before {NEXT}: missing', 'before': NEXT, 'mechanical': True})
            (starter / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        plan = self.run_tool('plan', self.stage(declared_only, name='staged-declared-only'))[1]
        self.assertEqual([r['code'] for r in plan['reasons']], ['migration-undeclared'])
        # A judgment entry applies only with --allow-judgment, and the update then needs review.
        source = self.base / 'staged-judgment'
        plan = self.plan(source, code=1)
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 3)
        code, report = self.run_tool('apply', source, '--allow-judgment', plan=plan)
        self.assertEqual((code, report['review_required'], report['review_reasons']), (0, True, ['migration-judgment']))

    def test_a_stale_update_check_receipt_pointer_is_switched_on_the_section_line_not_blocked(self):
        # Revision 3.21 (supersedes the 3.20 behaviour, where any such pointer was a blocking check-record): an
        # Update check line whose one --receipt names another record plans a switch to .director/install.json under
        # section_changes, and apply rewrites only that path. An ambiguous line still blocks (UpdateToolOldReceiptTests).
        source = self.stage()
        default_line = '- Update check: `python3 .director/update_check.py check`'
        # 1. Default Update check line (omits --receipt) plans clean, with nothing to switch.
        plan = self.plan(source)
        self.assertEqual((plan['clean'], plan['section_changes']), (True, []))
        # 2. Explicit --receipt .director/install.json also plans clean, with nothing to switch.
        explicit_install = '- Update check: `python3 .director/update_check.py --root .director check --receipt .director/install.json`'
        self.set_section_line(default_line, explicit_install)
        plan = self.plan(source)
        self.assertEqual((plan['clean'], plan['section_changes']), (True, []))
        # 3. A stale --receipt pointer is planned as a switch of that path alone, with no check-record.
        current_line = explicit_install
        for stale in ('.director/receipts/director-3.15.json', '.director/UPSTREAM.json'):
            with self.subTest(stale=stale):
                stale_line = f'- Update check: `python3 .director/update_check.py --root .director check --receipt {stale}`'
                self.set_section_line(current_line, stale_line)
                current_line = stale_line
                plan = self.plan(source)
                self.assertEqual([r['code'] for r in plan['reasons']], [])
                self.assertEqual(plan['section_changes'], [{'line': 'update_check', 'from': stale_line,
                                                            'to': stale_line.replace(stale, '.director/install.json')}])
                self.assertEqual(plan['previous_record'], '.director/install.json')   # the Check command's record
        # 4. Apply switches it, and every other byte of the section stays.
        section = self.section()
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual(report['section_changed'], plan['section_changes'])
        self.assertEqual(self.section(), section.replace(current_line, explicit_install))
        self.assertEqual(self.check()['status'], 'evidence_matched')

    # --- the source is data; apply runs no Git and edits no project-owned text ---------------

    def test_the_staged_source_is_read_as_data_and_never_run(self):
        # Every Python file in the staged payload, update.py and startup_check.py included, would log its own path
        # to a canary file if run. Plan runs none. Apply runs only the project's check command (swap step 9), which
        # runs the installed checker in the project, never a file in the source.
        line = 'open(%r, "a").write(__file__ + "\\n")\n' % str(self.canary)

        def canaries(starter):
            for path in sorted((starter / 'payload').glob('*.py')):
                text = path.read_text()
                first = text.index('\nimport ') + 1
                path.write_text(text[:first] + 'import os as _canary_os\n' + line + text[first:])
        source = self.stage(canaries)
        plan = self.plan(source)
        self.assertFalse(self.canary.exists())
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        ran = self.canary.read_text().splitlines() if self.canary.exists() else []
        self.assertTrue(ran)                                   # the installed checker, run by the check command
        for path in ran:
            self.assertFalse(Path(path).resolve().is_relative_to(source.resolve()), path)
            self.assertEqual(Path(path).name, 'startup_check.py', path)

    def test_apply_runs_no_git_in_the_project_and_leaves_the_section_local_rules_and_owner_text(self):
        subprocess.run(['git', 'init', '-q', str(self.project)], check=True, capture_output=True)
        (self.home / 'LOCAL.md').write_text('# Project rules\n\n## WORKER.md\n\nOur extra rule.\n')
        agents = self.project / 'AGENTS.md'
        agents.write_text('# Harbor\n\nOwner text.\n\n' + agents.read_text())
        git_log = self.base / 'git-calls.log'
        fake = self.base / 'bin'
        fake.mkdir()
        real = shutil.which('git')
        (fake / 'git').write_text('#!/bin/sh\necho "$PWD|$*" >> %s\nexec %s "$@"\n' % (git_log, real))
        (fake / 'git').chmod(stat.S_IRWXU)
        env = dict(os.environ, PATH=str(fake) + os.pathsep + os.environ['PATH'])
        dot_git = {p.relative_to(self.project).as_posix(): p.read_bytes() for p in (self.project / '.git').rglob('*') if p.is_file()}
        section, local = self.section(), (self.home / 'LOCAL.md').read_bytes()
        owner = agents.read_text()[:agents.read_text().index('<!-- director-starter:2 -->')]
        source = self.stage()
        code, plan = self.run_tool('plan', source, env=env)
        self.assertEqual(code, 0, plan)
        code, report = self.run_tool('apply', source, plan=plan, env=env)
        self.assertEqual(code, 0, report)
        # Git runs only as a read-only query of the staged checkout (publication, swap step 1); never in the project.
        calls = git_log.read_text().splitlines() if git_log.exists() else []
        for call in calls:
            cwd, args = call.split('|', 1)
            self.assertIn('-C ' + str(source), args, call)
            self.assertNotIn(str(self.project), args, call)
            self.assertRegex(args, r'\s(status|ls-tree|merge-base|rev-parse|cat-file)\s', call)
        self.assertEqual({p.relative_to(self.project).as_posix(): p.read_bytes() for p in (self.project / '.git').rglob('*')
                          if p.is_file()}, dot_git)
        self.assertEqual(self.section(), section)
        self.assertEqual((self.home / 'LOCAL.md').read_bytes(), local)
        self.assertTrue(agents.read_text().startswith(owner))


class UpdateToolReviewTests(UpdateToolTests):
    """Stage-2 review (revision 3.19): the source's publication, writer evidence, the dependency scan's bounds,
    overrides, text output, unexpected failures, the start route, an outdated tool, and the review's mutation
    survivors (M3 unchanged-recheck, M4 carry precedence, M5 record-evidence hits, M7 published needs the pin)."""

    def in_process(self, operation, source, *extra, plan=None, pin=AUTO, patch=None):
        """Run the project's installed update.py in this process, so a test can lower a bound or inject a failure.
        Returns (exit code, JSON output), or (None, the exception) when main raised."""
        pin = self.pins.get(str(source)) if pin is AUTO else pin
        spec = importlib.util.spec_from_file_location('installed_update_%s' % self.id().rsplit('.', 1)[-1], self.home / 'update.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if patch:
            patch(module)
        argv = [operation, '--source', str(source), '--project', str(self.project), *(['--pin', pin] if pin else []), *extra]
        if plan is not None:
            argv += ['--plan-sha256', plan['plan_sha256']]
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.chdir(self.project):
                code = module.main(argv)
        except Exception as error:                                          # an escape is itself the failure
            return None, error
        return code, json.loads(out.getvalue())

    def git_stage(self):
        source = self.stage(name='staged-git')
        return source, self.pins[str(source)]

    def codes(self, plan):
        return [r['code'] for r in plan['reasons']]

    # --- B1 and M7: published needs a pin on published main, from a clean staging tree -----

    def test_b1_a_clean_pinned_checkout_on_published_main_is_published(self):
        source, head = self.git_stage()
        plan = self.run_tool('plan', source, pin=head)[1]
        self.assertTrue(plan['source']['published'], plan['source'])
        self.assertNotIn('source-unpublished', self.codes(plan))

    def test_b1_a_dirty_or_untracked_staging_tree_is_not_published_even_when_pinned(self):
        for change in ('dirty', 'untracked'):
            with self.subTest(change=change):
                source, head = self.git_stage()
                if change == 'dirty':
                    path = source / 'pattern/starter/payload/cards/badge.md'
                    path.write_bytes(path.read_bytes() + b'Uncommitted.\n')
                else:                                                      # a file the tool reads, not in the pinned commit
                    self.git(source, 'rm', '-q', '--cached', 'pattern/starter/payload/cards/badge.md')
                    self.git(source, 'commit', '-q', '--amend', '-m', 'Fixture without the badge card')
                    head = self.git(source, 'rev-parse', 'HEAD')
                    self.git(source, 'update-ref', 'refs/remotes/origin/main', head)
                    self.assertIn('badge.md', self.git(source, 'status', '--porcelain', '--untracked-files=all'))
                code, plan = self.run_tool('plan', source, pin=head)
                self.assertEqual(code, 1, plan)
                self.assertIn('source-unpublished', self.codes(plan))
                self.assertFalse(plan['clean'])
                shutil.rmtree(source)

    def test_b1_an_unrelated_untracked_file_leaves_the_pin_published(self):
        source, head = self.git_stage()
        (source / 'notes.txt').write_text('A maintainer note outside the starter.\n')
        plan = self.run_tool('plan', source, pin=head)[1]
        self.assertTrue(plan['source']['published'], plan['source'])
        self.assertNotIn('source-unpublished', self.codes(plan))

    def test_b1_an_unlisted_untracked_payload_file_is_neither_installed_nor_unpublishing(self):
        # The tool reads and installs only the paths the manifest lists, so an unlisted untracked file under payload/
        # changes nothing the pin vouches for: the source stays published, and apply never installs the file. (A listed
        # file missing from the pinned commit is unpublished: the dirty-or-untracked test.)
        source, head = self.git_stage()
        (source / 'pattern/starter/payload/extra.md').write_text('Untracked under payload/.\n')
        self.assertIn('extra.md', self.git(source, 'status', '--porcelain', '--untracked-files=all'))
        plan = self.plan(source)
        self.assertTrue(plan['source']['published'], plan['source'])
        self.assertNotIn('.director/extra.md', [entry['path'] for entry in plan['files']])
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        self.assertFalse((self.home / 'extra.md').exists())
        self.assertNotIn('.director/extra.md', report['created'] + list(self.record()['managed_files']))

    def test_b1_m7_no_pin_means_not_published(self):
        source, head = self.git_stage()
        self.git(source, 'update-ref', 'refs/remotes/origin/main', head)
        code, plan = self.run_tool('plan', source, pin=None)
        self.assertFalse(plan['source']['published'])
        self.assertIn('source-unpublished', self.codes(plan))
        self.assertEqual(code, 1)
        # Without Git metadata either.
        code, plan = self.run_tool('plan', self.stage(), pin=None)
        self.assertFalse(plan['source']['published'])
        self.assertIn('source-unpublished', self.codes(plan))

    def test_b1_a_pin_that_is_not_an_ancestor_of_remote_main_is_not_published(self):
        source, head = self.git_stage()
        # Remote main moves to a commit on another line that does not contain the pinned one.
        self.git(source, 'checkout', '-q', '--orphan', 'other')
        (source / 'other.txt').write_text('other line\n')
        self.git(source, 'add', 'other.txt')
        self.git(source, 'commit', '-q', '-m', 'Other line')
        other = self.git(source, 'rev-parse', 'HEAD')
        self.git(source, 'checkout', '-q', '-f', 'main')
        self.git(source, 'clean', '-q', '-f')
        self.git(source, 'update-ref', 'refs/remotes/origin/main', other)
        code, plan = self.run_tool('plan', source, pin=head)
        self.assertIn('source-unpublished', self.codes(plan))
        self.assertFalse(plan['source']['published'])
        # Known-good: remote main a descendant of the pin.
        self.git(source, 'checkout', '-q', '-b', 'later')
        (source / 'later.txt').write_text('later\n')
        self.git(source, 'add', 'later.txt')
        self.git(source, 'commit', '-q', '-m', 'Later')
        later = self.git(source, 'rev-parse', 'HEAD')
        self.git(source, 'checkout', '-q', 'main')
        self.git(source, 'update-ref', 'refs/remotes/origin/main', later)
        plan = self.run_tool('plan', source, pin=head)[1]
        self.assertNotIn('source-unpublished', self.codes(plan))

    # --- S1: writer evidence -----------------------------------------------------------------

    def test_s1_naming_the_learning_helper_or_an_archived_writer_holds_nothing(self):
        self.set_section_line(TEMPLATE_STORE, '- Request store: the bundled store, with the card and manuals named above; '
                              'record learning with `.director/canonical_learning.py`.')
        archived = self.home / 'archive/2025-01/tools/requests.py'
        archived.parent.mkdir(parents=True)
        archived.write_bytes((self.home / 'requests.py').read_bytes())
        plan = self.plan(self.stage())
        store = [d for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES]
        self.assertEqual({(d['held'], d['certain']) for d in store}, {(False, True)}, store[0]['reading'])

    # --- S2, S3, S6: the dependency scan's bounds ------------------------------------------

    def removal(self):
        (self.home / 'DIRECTOR.md').write_bytes((STUBS / 'DIRECTOR.md').read_bytes())

    def test_s2_a_large_binary_is_excluded_and_a_large_text_file_is_searched(self):
        self.removal()
        blob = self.project / 'assets/video.bin'
        blob.parent.mkdir()
        blob.write_bytes(b'\0' * 1024 + b'.director/DIRECTOR.md' + os.urandom(2_100_000))
        source = self.stage()
        plan = self.plan(source)
        self.assertEqual(self.codes(plan), [])
        self.assertEqual(plan['dependencies']['total'], 0)
        self.assertIn('assets/video.bin', plan['dependencies']['binary_files'])
        text = self.project / 'docs/big.md'
        text.parent.mkdir()
        text.write_text(('filler line\n' * 180_000) + 'see .director/DIRECTOR.md\n')
        self.assertGreater(text.stat().st_size, 2_000_000)
        plan = self.plan(source, code=1)
        self.assertEqual(self.codes(plan), ['dependency-hits'])
        self.assertEqual([(h['file'], h['line']) for h in plan['dependencies']['hits']], [('docs/big.md', 180_001)])

    def crowd(self, count=40):
        """A folder sorting before `.director`, so a lowered scan cap is reached before the installation."""
        crowd = self.project / '.a'
        crowd.mkdir()
        for number in range(count):
            (crowd / ('f%03d.txt' % number)).write_text('x\n')

    def lower_cap(self, module):
        module.MAX_SCAN_FILES = 20

    def test_s3_with_no_removal_terms_the_project_is_not_walked_and_the_plan_stays_clean(self):
        # Keystone's R3 decision: the project scan runs only when a removed or renamed path gives search terms, so a
        # crowded tree past the walk's cap does not matter when there are none.
        self.crowd()
        code, plan = self.in_process('plan', self.stage(), patch=self.lower_cap)
        self.assertEqual(code, 0, plan)
        self.assertEqual(plan['dependencies']['terms'], [])
        self.assertEqual(self.codes(plan), [])

    def test_s3_with_removal_terms_a_truncated_walk_keeps_the_plan_from_being_clean(self):
        self.removal()
        self.crowd()
        code, plan = self.in_process('plan', self.stage(), patch=self.lower_cap)
        self.assertEqual(code, 1, plan)
        self.assertEqual(plan['dependencies']['terms'], ['DIRECTOR.md'])
        self.assertEqual(self.codes(plan), ['dependency-search-incomplete'])

    def test_s3_writer_detection_under_the_installation_survives_a_truncated_scan(self):
        self.crowd()
        (self.home / 'tools').mkdir()
        (self.home / 'tools/requests.py').write_bytes((self.home / 'requests.py').read_bytes())
        code, plan = self.in_process('plan', self.stage(), patch=self.lower_cap)
        store = [d for d in plan['held'] if d['path'][len('.director/'):] in STORE_FILES]
        self.assertEqual({d['certain'] for d in store}, {False})
        self.assertIn('.director/tools/requests.py', store[0]['reading'])

    def test_s6_a_nested_git_checkout_is_excluded_from_the_search(self):
        self.removal()
        for root, marker in (('.claude/worktrees/wt1', 'file'), ('vendor-src/lib', 'dir')):
            base = self.project / root
            (base / 'src').mkdir(parents=True)
            (base / 'src/app.py').write_text('GUIDE = ".director/DIRECTOR.md"\n')
            if marker == 'file':
                (base / '.git').write_text('gitdir: /elsewhere/.git/worktrees/wt1\n')
            else:
                (base / '.git').mkdir()
                (base / '.git/HEAD').write_text('ref: refs/heads/main\n')
        plan = self.plan(self.stage())
        self.assertEqual(plan['dependencies']['total'], 0, plan['dependencies']['hits'])
        self.assertEqual(self.codes(plan), [])
        self.assertEqual(sorted(plan['dependencies']['nested_repositories']), ['.claude/worktrees/wt1', 'vendor-src/lib'])

    # --- S4: overrides keep a plan from being clean --------------------------------------------

    def test_s4_hold_no_hold_and_previous_record_are_reported_as_overrides(self):
        receipt = self.home / 'receipts/old.json'
        receipt.parent.mkdir()
        receipt.write_text(json.dumps(self.record()) + '\n')
        source = self.stage()
        for extra in (('--hold', '.director/API.md'), ('--no-hold', '.director/API.md'),
                      ('--previous-record', '.director/receipts/old.json')):
            with self.subTest(flag=extra[0]):
                code, plan = self.run_tool('plan', source, *extra)
                self.assertIn('override-used', self.codes(plan))
                self.assertFalse(plan['clean'])
                self.assertEqual(code, 1)
                self.assertTrue(plan['overrides'])
        plan = self.plan(source, '--hold', '.director/API.md', code=1)
        others = ('--allow-set-aside', '--allow-dependency-hits', '--allow-unpublished')
        code, report = self.run_tool('apply', source, '--hold', '.director/API.md', *others, plan=plan)
        self.assertEqual((code, [r['code'] for r in report['reasons']]), (3, ['override-used']))
        code, report = self.run_tool('apply', source, '--hold', '.director/API.md', '--allow-judgment', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertIn('override-used', report['review_reasons'])

    def test_the_plan_reports_its_inputs_overrides_and_scan_evidence(self):
        plan = self.plan(self.stage())
        self.assertEqual(sorted(plan['inputs']), ['max_hits', 'pin', 'source'])
        self.assertIn('overrides', plan)
        for key in ('binary', 'binary_files', 'nested_repositories'):
            self.assertIn(key, plan['dependencies'])

    # --- S5: the text output lists every hit up to --max-hits --------------------------------

    def test_s5_text_output_lists_hits_up_to_max_hits_then_says_more(self):
        self.removal()
        (self.project / 'src').mkdir()
        for number in range(25):
            (self.project / 'src' / ('m%02d.py' % number)).write_text('GUIDE = ".director/DIRECTOR.md"\n')
        source = self.stage()
        listed = lambda text: [line for line in text.splitlines() if re.match(r'\s+src/m\d\d\.py:1:', line)]
        for max_hits, shown, more in ((30, 25, False), (10, 10, True)):
            with self.subTest(max_hits=max_hits):
                result = subprocess.run([sys.executable, '-B', str(self.home / 'update.py'), 'plan', '--source', str(source),
                                         '--pin', self.pins[str(source)], '--text', '--max-hits', str(max_hits)],
                                        cwd=self.project, capture_output=True, text=True)
                self.assertEqual(len(listed(result.stdout)), shown, result.stdout)
                self.assertEqual(any(re.search(r'\bmore\b', line, re.I) for line in result.stdout.splitlines()), more,
                                 result.stdout)

    # --- S7 and M3: failures during apply --------------------------------------------------------

    def test_s7_an_unexpected_exception_mid_replace_restores_with_its_own_exit_code(self):
        source = self.stage()
        before = self.tree()
        plan = self.in_process('plan', source)[1]
        def fail_on_third_write(module):
            original, calls = module.atomic_write, []
            def flaky(path, data, mode=None):
                calls.append(path)
                if len(calls) == 3:
                    raise RuntimeError('injected failure')
                return original(path, data, mode)
            module.atomic_write = flaky
        code, report = self.in_process('apply', source, plan=plan, patch=fail_on_third_write)
        self.assertIsNotNone(code, 'main let the exception escape: %r' % (report,))
        self.assertEqual((code, report['status'], report['restore']['left']), (6, 'stopped-restored', []), report)
        self.assertEqual(self.tree(), before)

    def test_s7_a_restore_that_itself_fails_exits_7_and_names_the_backup_manifest(self):
        source = self.stage()
        plan = self.in_process('plan', source)[1]
        def always_fail_after_two(module):
            original, calls = module.atomic_write, []
            def flaky(path, data, mode=None):
                calls.append(path)
                if len(calls) >= 3:
                    raise RuntimeError('injected failure')
                return original(path, data, mode)
            module.atomic_write = flaky
        code, report = self.in_process('apply', source, plan=plan, patch=always_fail_after_two)
        self.assertIsNotNone(code, 'main let the exception escape: %r' % (report,))
        self.assertEqual((code, report['status']), (7, 'restore-failed'), report)
        manifest = report['restore']['backup_manifest']
        self.assertTrue(manifest.endswith('UPDATE-BACKUP.json'), manifest)
        self.assertTrue((self.project / manifest).is_file() or Path(manifest).is_file(), manifest)
        self.assertIn('UPDATE-BACKUP.json', report['next'])

    def test_m3_a_file_edited_between_plan_and_replace_is_not_overwritten(self):
        source = self.stage()
        badge = self.home / 'cards/badge.md'
        plan = self.in_process('plan', source)[1]
        def edit_after_planning(module):
            original = module.build_plan
            def build(args):
                result = original(args)
                badge.write_bytes(badge.read_bytes() + b'Edited by another session mid-apply.\n')
                return result
            module.build_plan = build
        code, report = self.in_process('apply', source, plan=plan, patch=edit_after_planning)
        self.assertNotEqual(code, 0, report)
        self.assertNotEqual(report.get('status'), 'applied')
        self.assertTrue(badge.read_bytes().endswith(b'Edited by another session mid-apply.\n'))
        self.assertEqual(self.record()['starter_revision'], json.loads((STARTER / 'manifest.json').read_text())['starter_revision'])

    # --- S8, S9 ----------------------------------------------------------------------------------

    def test_s8_the_start_route_is_not_cleared_by_allow_judgment(self):
        agents = self.project / 'AGENTS.md'
        text = agents.read_text()
        start, end = text.index('<!-- director-starter:2 -->'), text.index('<!-- /director-starter:2 -->')
        agents.write_text(text[:start] + text[start:end].replace('.director/WORKER.md', '.director/START.md') + text[end:])
        (self.home / 'START.md').write_bytes((STUBS / 'START.md').read_bytes())
        source = self.stage()
        code, plan = self.run_tool('plan', source)
        self.assertIn('start-route', self.codes(plan))
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, '--allow-judgment', '--allow-set-aside', '--allow-dependency-hits',
                                     '--allow-unpublished', plan=plan)
        self.assertEqual(code, 3, report)
        self.assertIn('start-route', [r['code'] for r in report['reasons']])
        self.assertEqual(self.tree(skip=()), tree)

    def test_s9_an_unknown_manifest_key_means_the_tool_is_outdated(self):
        def future(starter):
            manifest = json.loads((starter / 'manifest.json').read_text())
            manifest['payload_transforms'] = [{'path': 'WORKER.md', 'rewrite': 'x'}]
            (starter / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        source = self.stage(future)
        code, plan = self.run_tool('plan', source)
        self.assertIn('tool-outdated', self.codes(plan))
        self.assertNotEqual(code, 0)
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, '--allow-judgment', '--allow-set-aside', '--allow-dependency-hits',
                                     '--allow-unpublished', plan=plan)
        self.assertEqual(code, 3, report)
        self.assertEqual(self.tree(skip=()), tree)

    # --- M4, M5 ----------------------------------------------------------------------------------

    def test_m4_the_record_the_check_read_wins_over_the_old_install_record(self):
        old = self.record()
        receipt = dict(old, review_policy=dict(old['review_policy'], min_incidents=9))
        (self.home / 'receipts').mkdir()
        (self.home / 'receipts/old.json').write_text(json.dumps(receipt) + '\n')
        source = self.stage()
        plan = self.run_tool('plan', source, '--previous-record', '.director/receipts/old.json')[1]
        self.assertEqual(plan['carried']['review_policy'], '.director/receipts/old.json')
        self.assertEqual(plan['carried']['version_control'], '.director/receipts/old.json')
        # M4b: apply writes the carried values from that record, not from the old install.json.
        self.assertNotEqual(old['review_policy'].get('min_incidents'), 9)
        code, report = self.run_tool('apply', source, '--previous-record', '.director/receipts/old.json', '--allow-judgment',
                                     plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual(self.record()['review_policy'], receipt['review_policy'])
        self.assertEqual(self.record()['review_policy']['min_incidents'], 9)

    def test_m5_hits_in_recorded_evidence_do_not_gate_the_plan(self):
        self.removal()
        for relative in ('.director/receipts/update-3.15.json', '.director/requests/working/REQ-1/request.md'):
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Removed .director/DIRECTOR.md in this update.\n')
        plan = self.plan(self.stage())
        self.assertEqual(self.codes(plan), [])
        self.assertEqual((plan['dependencies']['total'], plan['dependencies']['record_hits']), (0, 2))

    # --- round 12: Lens's re-verification ----------------------------------------------------

    def test_m22_a_failed_check_puts_back_a_deleted_published_stub(self):
        self.removal()
        stub = (STUBS / 'DIRECTOR.md').read_bytes()
        source = self.stage(self.broken_checker())
        plan = self.plan(source)
        self.assertEqual([r['action'] for r in plan['removed']], ['delete'])
        before = self.tree()
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual((code, report['status'], report['deleted']), (4, 'restored', ['.director/DIRECTOR.md']), report)
        self.assertEqual((self.home / 'DIRECTOR.md').read_bytes(), stub)
        self.assertEqual(self.tree(), before)

    def test_m25_a_staged_checkout_not_at_the_pin_is_an_input_error(self):
        source, head = self.git_stage()
        other = hashlib.sha1(head.encode()).hexdigest()
        tree = self.tree(skip=())
        result = subprocess.run([sys.executable, '-B', str(self.home / 'update.py'), 'plan', '--source', str(source), '--pin', other],
                                cwd=self.project, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'error')
        self.assertEqual(self.tree(skip=()), tree)

    def test_r1_a_hidden_edit_to_a_listed_file_is_not_published(self):
        # An edit Git is told not to look at (assume-unchanged or skip-worktree) still makes the staged tree differ from
        # the pinned commit.
        for flag in ('--assume-unchanged', '--skip-worktree'):
            with self.subTest(flag=flag):
                source, head = self.git_stage()
                relative = 'pattern/starter/payload/cards/badge.md'
                (source / relative).write_bytes((source / relative).read_bytes() + b'Hidden edit.\n')
                self.git(source, 'update-index', flag, relative)
                self.assertEqual(self.git(source, 'status', '--porcelain', '--untracked-files=all'), '')
                code, plan = self.run_tool('plan', source, pin=head)
                self.assertFalse(plan['source']['published'], plan['source'])
                self.assertIn('source-unpublished', self.codes(plan))
                shutil.rmtree(source)

    def test_r1_an_inherited_git_dir_does_not_redirect_the_staged_checks(self):
        # GIT_DIR and GIT_WORK_TREE inherited from the environment point at another, clean repository; the plan still
        # judges the staged checkout itself, dirty or clean.
        other = self.base / 'other'
        other.mkdir()
        self.git(other, 'init', '-q', '-b', 'main')
        (other / 'x.txt').write_text('x\n')
        self.git(other, 'add', 'x.txt')
        self.git(other, 'commit', '-q', '-m', 'Other')
        env = dict(os.environ, GIT_DIR=str(other / '.git'), GIT_WORK_TREE=str(other))
        source, head = self.git_stage()
        code, plan = self.run_tool('plan', source, pin=head, env=env)
        self.assertTrue(plan['source']['published'], plan['source'])
        relative = source / 'pattern/starter/payload/cards/badge.md'
        relative.write_bytes(relative.read_bytes() + b'Uncommitted.\n')
        code, plan = self.run_tool('plan', source, pin=head, env=env)
        self.assertFalse(plan['source']['published'], plan['source'])
        self.assertIn('source-unpublished', self.codes(plan))

    def test_r4_a_malformed_migration_declaration_is_an_input_error(self):
        for case, entry in (('removes not a list', {'before': NEXT, 'mechanical': True, 'removes': 5}),
                            ('mechanical not a bool', {'before': NEXT, 'mechanical': 'yes'})):
            with self.subTest(case=case):
                source = self.stage(self.with_entry(f'From before {NEXT}: malformed', entry),
                                    name='staged-' + case.replace(' ', '-'))
                tree = self.tree(skip=())
                for operation in ('plan', 'apply'):
                    args = [sys.executable, '-B', str(self.home / 'update.py'), operation, '--source', str(source),
                            '--pin', self.pins[str(source)]] + (['--plan-sha256', '0' * 64] if operation == 'apply' else [])
                    result = subprocess.run(args, cwd=self.project, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertNotIn('Traceback', result.stdout + result.stderr)
                    self.assertEqual(json.loads(result.stdout)['status'], 'error')
                self.assertEqual(self.tree(skip=()), tree)


OLD_RECEIPT = '.director/receipts/starter-3.17-7e0599b-20261205.technical.json'
INSTALL = '.director/install.json'
BARE_CHECK = '- Check command: `python3 .director/startup_check.py`'
BARE_UPDATE_CHECK = '- Update check: `python3 .director/update_check.py check`'
FROM_317 = 'From 3.17 or earlier: move local edits out, then replace'
FROM_323 = 'From before 3.23: conversation title markers'       # mechanical: the swap alone carries it
FROM_324 = 'From before 3.24: a host counts only if it runs this process'       # mechanical as well
FROM_325 = 'From before 3.25: update checks follow sessions, not a clock'       # mechanical as well
FROM_328 = 'From before 3.28: action state, first-contact ownership and worktree ledger'  # mechanical as well
SETUP_RECEIPT = '.director/receipts/RECEIPT_setup.json'


class UpdateToolOldReceiptTests(UpdateToolTests):
    """Revision 3.21: an installation from 3.17 or earlier whose section's Check command and Update check read an old
    receipt under `.director/receipts/`, with no `.director/install.json`. When the `--receipt` path can be rewritten
    unambiguously (one `--receipt` value, its path once in the line), the plan lists the pointer switch under
    `section_changes` instead of a blocking `check-record`, and apply rewrites only that path in the project section.
    Known-bad (3.20): each such line is a blocking, non-overridable `check-record`, and apply refuses."""

    def make_317(self, check_line, update_line, owner=True):
        """Make the fresh fixture installation look like a 3.17 one: its record moved to an old-named receipt that says
        3.17, no install.json, and the section's two lines pointed at the receipt. Returns the AGENTS.md text."""
        record = self.record()
        record['starter_revision'] = '3.17'
        receipt = self.project / OLD_RECEIPT
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(record, indent=2) + '\n')
        (self.home / 'install.json').unlink()
        self.set_section_line(BARE_CHECK, check_line)
        self.set_section_line(BARE_UPDATE_CHECK, update_line)
        agents = self.project / 'AGENTS.md'
        if owner:
            agents.write_text('# Harbor\n\nOwner text before.\n\n' + agents.read_text() + '\nOwner text after.\n')
        return agents.read_text()

    def switched(self, line, old=OLD_RECEIPT):
        self.assertEqual(line.count(old), 1, line)
        return line.replace(old, INSTALL)

    def changes(self, plan):
        return sorted(plan['section_changes'], key=lambda change: change['line'])

    def expected_agents(self, before, source, replacements):
        """AGENTS.md as apply should leave it: the block swapped for the incoming one, each planned line replaced, and
        every other byte as it was."""
        block = (STARTER / 'agents/block.md').read_text()
        self.assertEqual(before.count(block), 1)
        after = before.replace(block, (source / 'pattern/starter/agents/block.md').read_text())
        for old, new in replacements:
            self.assertEqual(after.count(old), 1, old)
            after = after.replace(old, new)
        return after

    # --- (a) and (b): the 3.17 shape plans the switch and applies it ---------------------------

    def test_a_317_section_on_an_old_receipt_plans_the_pointer_switch_instead_of_check_record(self):
        check_line = '- Check command: `python3 .director/startup_check.py --root .director --receipt %s`' % OLD_RECEIPT
        update_line = '- Update check: `python3 .director/update_check.py --root .director check --receipt %s`' % OLD_RECEIPT
        self.make_317(check_line, update_line)
        self.assertEqual(self.check()['status'], 'evidence_matched')          # a working 3.17-shaped installation
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertNotIn('check-record', [r['code'] for r in plan['reasons']])
        self.assertEqual([r['code'] for r in plan['reasons']], ['migration-judgment'])
        self.assertEqual([m['heading'] for m in plan['migrations']], [FROM_317, FROM_323, FROM_324, FROM_325, FROM_328])
        self.assertEqual(self.changes(plan), [
            {'line': 'check', 'from': check_line, 'to': self.switched(check_line)},
            {'line': 'update_check', 'from': update_line, 'to': self.switched(update_line)}])
        # The starting revision and the carried fields still come from the old receipt the check read.
        self.assertEqual((plan['previous_record'], plan['starting_revision'], plan['starting_revision_from']),
                         (OLD_RECEIPT, '3.17', OLD_RECEIPT))
        self.assertEqual(plan['install_record_sha256'], None)
        self.assertEqual(set(plan['carried'].values()), {OLD_RECEIPT})

    def test_b_apply_switches_only_the_receipt_paths_writes_install_json_and_the_check_passes(self):
        check_line = ('- Check command: `python3 .director/startup_check.py --root .director --receipt %s '
                      '--config .director/config.json`' % OLD_RECEIPT)
        update_line = '- Update check: `python3 .director/update_check.py --root .director check --receipt %s`' % OLD_RECEIPT
        before = self.make_317(check_line, update_line)
        receipt_bytes = (self.project / OLD_RECEIPT).read_bytes()
        old_receipt = json.loads(receipt_bytes)
        source = self.stage()
        plan = self.plan(source, code=1)
        # The 3.17 entry needs judgment, so apply needs --allow-judgment and changes nothing without it.
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual((code, [r['code'] for r in report['reasons']]), (3, ['migration-judgment']))
        self.assertEqual(self.tree(skip=()), tree)
        code, report = self.run_tool('apply', source, '--allow-judgment', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['status'], report['review_required'], report['review_reasons']),
                         ('applied', True, ['migration-judgment']))
        self.assertEqual((report['check']['status'], report['check']['director_block'], report['check']['receipt']),
                         ('evidence_matched', 'unchanged', INSTALL))
        self.assertEqual(sorted(report['section_changed'], key=lambda change: change['line']), self.changes(plan))
        # AGENTS.md: the block is the incoming one, the two paths are switched, and every other byte stays, the rest of
        # the section, its labels and flags, and the owner's text included.
        after = (self.project / 'AGENTS.md').read_text()
        self.assertEqual(after, self.expected_agents(before, source, [(check_line, self.switched(check_line)),
                                                                      (update_line, self.switched(update_line))]))
        self.assertIn('AGENTS.md', report['changed'])
        self.assertEqual((self.project / report['backup'] / 'AGENTS.md').read_text(), before)
        # The new install record names the previous revision and carries its fields from the old receipt; the old
        # receipt is history and stays byte for byte.
        record = self.record()
        self.assertEqual((record['starter_revision'], record['previous_revision']), (NEXT, '3.17'))
        for key in ('review_policy', 'version_control'):
            self.assertEqual(record[key], old_receipt[key], key)
        self.assertEqual((self.project / OLD_RECEIPT).read_bytes(), receipt_bytes)
        self.assertIn(INSTALL, report['created'])
        # The check exactly as the section now states it.
        result = self.check()
        self.assertEqual((result['status'], result['director_block'], result['receipt']), ('evidence_matched', 'unchanged', INSTALL))
        # The next plan reads the new record: nothing left to switch.
        again = self.plan(source)
        self.assertEqual((again['section_changes'], again['previous_record'], again['already_current']), ([], INSTALL, True))

    def test_b_a_failed_check_restores_the_section_and_removes_the_new_record(self):
        check_line = '- Check command: `python3 .director/startup_check.py --receipt %s`' % OLD_RECEIPT
        update_line = '- Update check: `python3 .director/update_check.py check --receipt %s`' % OLD_RECEIPT
        before = self.make_317(check_line, update_line)
        source = self.stage(self.broken_checker())
        plan = self.plan(source, code=1)
        self.assertEqual(len(plan['section_changes']), 2)
        tree = self.tree()
        code, report = self.run_tool('apply', source, '--allow-judgment', plan=plan)
        self.assertEqual((code, report['status'], report['restore']['left']), (4, 'restored', []), report)
        self.assertEqual((self.project / 'AGENTS.md').read_text(), before)
        self.assertFalse((self.home / 'install.json').exists())
        self.assertEqual(self.tree(), tree)

    # --- (c): a project helper, the `--receipt=PATH` form and a variant label are kept ---------

    def test_c_a_project_helper_path_flag_form_and_label_are_kept_byte_for_byte(self):
        update_receipt = '.director/receipts/update-3.17-7e0599b-20261205.technical.json'
        check_line = '- Check command: `python3 .director/startup_check.py --root .director --receipt=%s`' % OLD_RECEIPT
        update_line = ('- Update-check command: `python3 .director/tools/update_check.py --root .director check '
                       '--receipt %s`' % update_receipt)
        before = self.make_317(check_line, update_line)
        shutil.copyfile(self.project / OLD_RECEIPT, self.project / update_receipt)
        (self.home / 'tools').mkdir()
        (self.home / 'tools/update_check.py').write_bytes((self.home / 'update_check.py').read_bytes())
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual([r['code'] for r in plan['reasons']], ['migration-judgment'])
        new_check = '- Check command: `python3 .director/startup_check.py --root .director --receipt=.director/install.json`'
        new_update = ('- Update-check command: `python3 .director/tools/update_check.py --root .director check '
                      '--receipt .director/install.json`')
        self.assertEqual(self.changes(plan), [{'line': 'check', 'from': check_line, 'to': new_check},
                                              {'line': 'update_check', 'from': update_line, 'to': new_update}])
        self.assertEqual(self.switched(update_line, update_receipt), new_update)
        self.assertEqual(plan['previous_record'], OLD_RECEIPT)           # the check's record, not the update check's
        code, report = self.run_tool('apply', source, '--allow-judgment', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((self.project / 'AGENTS.md').read_text(),
                         self.expected_agents(before, source, [(check_line, new_check), (update_line, new_update)]))
        self.assertEqual(self.check()['status'], 'evidence_matched')

    # --- (d): an ambiguous line keeps the blocking check-record ---------------------------------

    def test_d_an_ambiguous_receipt_line_still_blocks_with_check_record_and_apply_refuses(self):
        other = '.director/receipts/update-3.16.json'
        good_check = '- Check command: `python3 .director/startup_check.py --receipt %s`' % OLD_RECEIPT
        good_update = '- Update check: `python3 .director/update_check.py check --receipt %s`' % OLD_RECEIPT
        cases = {
            'check: two --receipt values':
                ('- Check command: `python3 .director/startup_check.py --receipt %s --receipt %s`' % (OLD_RECEIPT, other),
                 good_update),
            'update check: two --receipt values':
                (good_check, '- Update check: `python3 .director/update_check.py check --receipt %s --receipt=%s`'
                 % (OLD_RECEIPT, other)),
            'update check: the path twice in the line':
                (good_check, '- Update check: `python3 .director/update_check.py check --receipt %s --baseline %s`'
                 % (OLD_RECEIPT, OLD_RECEIPT)),
        }
        self.make_317(good_check, good_update, owner=False)
        source = self.stage()
        current = (good_check, good_update)
        for case, lines in cases.items():
            with self.subTest(case=case):
                for old, new in zip(current, lines):
                    if old != new:
                        self.set_section_line(old, new)
                current = lines
                ambiguous = [line for line in lines if line not in (good_check, good_update)]
                plan = self.plan(source, code=1)
                self.assertIn('check-record', [r['code'] for r in plan['reasons']])
                self.assertEqual([c for c in plan['section_changes'] if c['from'] in ambiguous], [])
                tree = self.tree(skip=())
                code, report = self.run_tool('apply', source, '--allow-judgment', '--allow-set-aside',
                                             '--allow-dependency-hits', '--allow-unpublished', plan=plan)
                self.assertEqual((code, report['status']), (3, 'refused'), report)
                self.assertIn('check-record', [r['code'] for r in report['reasons']])
                self.assertEqual(self.tree(skip=()), tree)

    def test_d_two_lines_of_the_same_meaning_each_on_a_stale_receipt_still_block(self):
        # Which of two Check command (or Update check) lines is the project's is not the tool's to guess: neither is
        # switched, the plan keeps check-record, and apply refuses with the project unchanged.
        good_check = '- Check command: `python3 .director/startup_check.py --receipt %s`' % OLD_RECEIPT
        good_update = '- Update check: `python3 .director/update_check.py check --receipt %s`' % OLD_RECEIPT
        before = self.make_317(good_check, good_update, owner=False)
        second = {
            'check': (good_check, '- Check command: `python3 .director/startup_check.py --receipt '
                                  '.director/receipts/update-3.16.json`'),
            'update_check': (good_update, '- Update-check command: `python3 .director/tools/update_check.py check '
                                          '--receipt %s`' % OLD_RECEIPT),
        }
        source = self.stage()
        agents = self.project / 'AGENTS.md'
        for meaning, (first, extra) in second.items():
            with self.subTest(meaning=meaning):
                self.assertEqual(before.count(first), 1)
                agents.write_text(before.replace(first, first + '\n' + extra))
                plan = self.plan(source, code=1)
                self.assertIn('check-record', [r['code'] for r in plan['reasons']])
                self.assertEqual([c for c in plan['section_changes'] if c['line'] == meaning], [])
                tree = self.tree(skip=())
                code, report = self.run_tool('apply', source, '--allow-judgment', '--allow-set-aside',
                                             '--allow-dependency-hits', '--allow-unpublished', plan=plan)
                self.assertEqual((code, report['status']), (3, 'refused'), report)
                self.assertIn('check-record', [r['code'] for r in report['reasons']])
                self.assertEqual(self.tree(skip=()), tree)

    # --- (e): a section already on .director/install.json has nothing to switch ---------------

    def test_e_a_section_already_on_install_json_lists_no_section_changes(self):
        source = self.stage()
        cases = {
            'bare lines': (BARE_CHECK, BARE_UPDATE_CHECK),
            'explicit --receipt': ('- Check command: `python3 .director/startup_check.py --receipt .director/install.json`',
                                   '- Update check: `python3 .director/update_check.py --root .director check '
                                   '--receipt .director/install.json`'),
            'explicit --receipt=': ('- Check command: `python3 .director/startup_check.py --receipt=.director/install.json`',
                                    '- Update check: `python3 .director/update_check.py check --receipt=.director/install.json`'),
        }
        current = (BARE_CHECK, BARE_UPDATE_CHECK)
        for case, lines in cases.items():
            with self.subTest(case=case):
                for old, new in zip(current, lines):
                    if old != new:
                        self.set_section_line(old, new)
                current = lines
                section = self.section()
                plan = self.plan(source)
                self.assertTrue(plan['clean'], plan['reasons'])
                self.assertEqual(plan['section_changes'], [])
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual(self.section(), section)
        self.assertEqual(report.get('section_changed') or [], [])

    # --- Revision 3.22: a generated project's setup receipt names its revision under `source` -------------------

    def make_generated(self, revision):
        """A generated-shaped installation: no install.json, and a check that reads the setup receipt, which (as first use
        writes it) has no top-level starter_revision and carries the template provenance's `source`, here with a
        `starter_revision`."""
        record = self.record()
        setup = {'schema_version': 1, 'kind': 'generated-instance-technical-setup',
                 'source': dict(record['source'], pattern_tree_sha='2' * 40, starter_revision=revision),
                 'managed_files': record['managed_files'], 'director_block_sha256': record['director_block_sha256']}
        path = self.project / SETUP_RECEIPT
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(setup, indent=2) + '\n')
        (self.home / 'install.json').unlink()
        self.set_section_line(BARE_CHECK, '- Check command: `python3 .director/startup_check.py --root .director '
                                          '--receipt %s --config .director/config.json`' % SETUP_RECEIPT)
        self.assertNotIn('starter_revision', setup)

    def test_a_generated_setup_receipt_gives_the_starting_revision_from_its_source(self):
        # Known-bad (3.21): the tool read only a top-level starter_revision, so a generated project planned from
        # "unrecorded" and every migration entry applied to it.
        manifest = json.loads((STARTER / 'manifest.json').read_text())
        current = manifest['starter_revision']
        major, minor = current.split('.')
        previous = '%s.%d' % (major, int(minor) - 1)
        self.make_generated(previous)
        source = self.stage()
        plan = self.plan(source, code=None)
        self.assertEqual((plan['starting_revision'], plan['starting_revision_from'], plan['previous_record']),
                         (previous, SETUP_RECEIPT, SETUP_RECEIPT))
        expected = [m['heading'] for m in manifest['migrations']
                    if 'before' in m and update_tool.revision_key(m['before']) > update_tool.revision_key(previous)]
        self.assertEqual([m['heading'] for m in plan['migrations']], expected)
        self.assertNotIn('migration-judgment', [r['code'] for r in plan['reasons']])
        # An earlier generated start meets exactly the entries after it, as an install record's revision would.
        for start, headings in (('3.15', ['From before 3.16: remove START.md and DIRECTOR.md', FROM_317, FROM_323, FROM_324, FROM_325, FROM_328]),
                                ('3.17', [FROM_317, FROM_323, FROM_324, FROM_325, FROM_328])):
            with self.subTest(start=start):
                record = json.loads((self.project / SETUP_RECEIPT).read_bytes())
                record['source']['starter_revision'] = start
                (self.project / SETUP_RECEIPT).write_text(json.dumps(record, indent=2) + '\n')
                plan = self.plan(source, code=None)
                self.assertEqual((plan['starting_revision'], plan['starting_revision_from']), (start, SETUP_RECEIPT))
                self.assertEqual([m['heading'] for m in plan['migrations']], headings)
        # No revision anywhere still reads as unrecorded.
        record['source'].pop('starter_revision')
        (self.project / SETUP_RECEIPT).write_text(json.dumps(record, indent=2) + '\n')
        self.assertEqual(self.plan(source, code=None)['starting_revision'], 'unrecorded')

    def previous_revision(self):
        major, minor = json.loads((STARTER / 'manifest.json').read_text())['starter_revision'].split('.')
        return '%s.%d' % (major, int(minor) - 1)

    def test_switching_the_check_off_a_setup_receipt_is_judgment(self):
        # Revision 3.22 review fix: moving the Check command from a generated project's setup receipt to
        # .director/install.json drops the setup receipt's checks, so the plan names it (setup-receipt) and apply needs
        # --allow-judgment. With published engine bytes and no migration due, that is the plan's only reason.
        self.make_generated(self.previous_revision())
        check_line = re.search(r'^- Check command: .*$', (self.project / 'AGENTS.md').read_text(), re.M)[0]
        setup_bytes = (self.project / SETUP_RECEIPT).read_bytes()
        source = self.stage()
        plan = self.plan(source, code=1)
        self.assertEqual([r['code'] for r in plan['reasons']], ['setup-receipt'])
        self.assertIn(SETUP_RECEIPT, plan['reasons'][0]['detail'])
        self.assertEqual(plan['section_changes'], [{'line': 'check', 'from': check_line, 'to': self.switched(check_line, SETUP_RECEIPT)}])
        tree = self.tree(skip=())
        code, report = self.run_tool('apply', source, '--allow-set-aside', '--allow-dependency-hits', '--allow-unpublished',
                                     plan=plan)
        self.assertEqual((code, report['status'], [r['code'] for r in report['reasons']]), (3, 'refused', ['setup-receipt']))
        self.assertEqual(self.tree(skip=()), tree)
        code, report = self.run_tool('apply', source, '--allow-judgment', plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['status'], report['check']['status'], report['check']['receipt']),
                         ('applied', 'evidence_matched', INSTALL))
        self.assertIn(self.switched(check_line, SETUP_RECEIPT), (self.project / 'AGENTS.md').read_text())
        self.assertEqual((self.project / SETUP_RECEIPT).read_bytes(), setup_bytes)        # creation evidence stays
        self.assertEqual(self.record()['previous_revision'], self.previous_revision())
        result = self.check()
        self.assertEqual((result['status'], result['receipt']), ('evidence_matched', INSTALL))

    def test_switching_the_check_off_an_ordinary_old_receipt_is_not_setup_receipt(self):
        # The same switch from a receipt that is not a setup receipt (no `kind`, or another kind) stays clean.
        for kind in (None, 'director-flat-starter'):
            with self.subTest(kind=kind):
                self.make_generated(self.previous_revision())
                record = json.loads((self.project / SETUP_RECEIPT).read_bytes())
                record.pop('kind')
                if kind:
                    record['format'] = kind
                record['starter_revision'] = record['source'].pop('starter_revision')
                (self.project / SETUP_RECEIPT).write_text(json.dumps(record, indent=2) + '\n')
                plan = self.plan(self.stage(name='staged-' + str(kind)))
                self.assertEqual((plan['reasons'], len(plan['section_changes'])), ([], 1))
                self.assertEqual(plan['starting_revision'], self.previous_revision())
                # Reset the fixture for the next case.
                shutil.rmtree(self.project)
                self.setUp()

    def test_updating_from_327_to_328_plans_cleanly_with_the_mechanical_migration(self):
        # Stage the working tree's 3.28 starter unmodified as a clean published pin, and simulate an installation on 3.27.
        starter = self.base / 'staged-328/pattern/starter'
        shutil.copytree(STARTER, starter, ignore=shutil.ignore_patterns('__pycache__'))
        source = starter.parent.parent
        self.git(source, 'init', '-q', '-b', 'main')
        self.git(source, 'add', '-A', '-f')
        self.git(source, 'commit', '-q', '-m', 'Starter 3.28')
        head = self.git(source, 'rev-parse', 'HEAD')
        self.git(source, 'update-ref', 'refs/remotes/origin/main', head)
        self.git(source, 'remote', 'add', 'origin', 'https://github.com/bladnman/director_pattern')
        self.pins[str(source)] = head

        record = self.record()
        record['starter_revision'] = '3.27'
        (self.home / 'install.json').write_text(json.dumps(record, indent=2) + '\n')

        plan = self.plan(source)
        self.assertTrue(plan['clean'], plan['reasons'])
        self.assertFalse(plan['already_current'])
        self.assertEqual((plan['starting_revision'], plan['incoming_revision']), ('3.27', '3.28'))
        self.assertEqual([(m['heading'], m['before'], m['mechanical']) for m in plan['migrations']],
                         [(FROM_328, '3.28', True)])
        code, report = self.run_tool('apply', source, plan=plan)
        self.assertEqual(code, 0, report)
        self.assertEqual((report['status'], report['review_required']), ('applied', False))
        self.assertEqual(report['check']['status'], 'evidence_matched')
        updated = self.record()
        self.assertEqual((updated['starter_revision'], updated['previous_revision']), ('3.28', '3.27'))


# The subclasses share the fixtures; the tests of UpdateToolTests run once, in UpdateToolTests.
for _name in [name for name in vars(UpdateToolTests) if name.startswith('test')]:
    setattr(UpdateToolReviewTests, _name, None)
    setattr(UpdateToolOldReceiptTests, _name, None)


if __name__ == '__main__':
    unittest.main()
