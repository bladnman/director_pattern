"""Conversation-title markers (starter revision 3.23): `.director/session_title.py` and its host adapters.

The oracle is the agreed design, not the code: the six-cell format table, who owns a title (host provenance where the
host records it, otherwise the helper's local ledger, and the user's when unsure), the stable animal, idempotence, the
off switch, the result set, localhost-only host access, and each host route. Every host here is faked: environment
variables, a temporary home folder, an injected localhost HTTP function and an injected stdio session. No test calls a
real host, reads a real `~/.codex` or a real Claude record, or opens a network connection.

These are fixture and static checks. They show what the helper does with the host data a test gives it; they cannot
show that a real host exposes that data, accepts the write, or shows the title, nor that a Director runs the helper at
the right moments.
"""
import contextlib
import fcntl
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock

ROOT = Path(__file__).resolve().parents[2]
STARTER = ROOT / 'pattern/starter'
PAYLOAD = STARTER / 'payload'
CARD = PAYLOAD / 'cards/session-title.md'
HELPER_FILES = ('session_title.py', 'session_title_hosts.py', 'session_title_host_antigravity.py',
                'session_title_host_claude.py', 'session_title_host_codex.py', 'session_title_host_t3.py')

spec = importlib.util.spec_from_file_location('session_title', PAYLOAD / 'session_title.py')
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
hosts = st.session_title_hosts
HostError = st.HostError
RESULTS = {'applied', 'use_host_tool', 'skipped', 'unsupported', 'off'}


def flat(text):
    return ' '.join(text.split())


class FakeHost:
    """One conversation on a fake host. `write` applies the title (a direct write) or asks for a host tool."""
    name = 'fake'

    def __init__(self, title='', set_by='unknown', mode='applied', sid='conv-1', records_author=False):
        self.title, self.set_by, self.mode, self.sid = title, set_by, mode, sid
        self.records_author = records_author                               # the host keeps who set a title
        self.writes, self.detected = [], 0

    def detect(self, env):
        self.detected += 1
        return True

    def session_id(self, env):
        return self.sid

    def read(self, ctx, sid):
        return {'title': self.title, 'set_by': self.set_by}

    def write(self, ctx, sid, title):
        self.writes.append(title)
        if self.mode == 'applied':
            self.title = title
            return {'result': 'applied'}
        return {'result': 'use_host_tool', 'tool': {'name': 'fake_rename', 'arguments': {'title': title}, 'verified': True}}

    def probe(self, ctx, sid):
        return {}


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / 'project/.director'
        self.root.mkdir(parents=True)
        self.home = self.base / 'home'
        self.home.mkdir()

    def run_fake(self, host, state, title=None, root=None):
        with unittest.mock.patch.object(hosts, 'load', return_value=[host]):
            out = st.run_set(state, title, root or self.root, st.Context(env={}, home=self.home))
        self.assertEqual(sorted(out), ['host', 'reason', 'result', 'title', 'tool'])
        self.assertIn(out['result'], RESULTS)
        return out

    def run_env(self, env, state, title=None, http=None, stdio=None):
        ctx = st.Context(env=env, home=self.home, http=http or self.no_http, stdio=stdio or self.no_stdio)
        out = st.run_set(state, title, self.root, ctx)
        self.assertIn(out['result'], RESULTS)
        return out

    def no_http(self, *args):
        raise AssertionError('no HTTP call was expected')

    def no_stdio(self, *args):
        raise AssertionError('no host process was expected')

    def ledger(self):
        return json.loads((self.root / '.session-title/ledger.json').read_text())


A = st.animal_for('fake', 'conv-1')                                   # the fake conversation's own animal


class FormatTests(Base):
    """The six cells, title-casing for done, and the user's words kept exactly."""

    TABLE = {('active', 'ours'): '🐺 RECENT VIDEO', ('waiting', 'ours'): '🐺❓ RECENT VIDEO',
             ('done', 'ours'): '🐺 Recent Video', ('active', 'user'): '🐺 recent video',
             ('waiting', 'user'): '🐺❓ recent video', ('done', 'user'): '🐺 recent video'}

    def test_the_six_cells_of_the_format_table(self):
        for (state, owner), expected in self.TABLE.items():
            with self.subTest(state=state, owner=owner):
                self.assertEqual(st.format_title('🐺', state, 'recent video', owner), expected)

    def test_the_card_shows_the_same_table(self):
        rows = [line.split('|')[1:4] for line in CARD.read_text().splitlines() if line.startswith('| ')]
        cells = {cells[0].strip(): (cells[1].strip().strip('`'), cells[2].strip().strip('`')) for cells in rows}
        for state in ('active', 'waiting', 'done'):
            with self.subTest(state=state):
                self.assertEqual(cells[state], (self.TABLE[(state, 'ours')], self.TABLE[(state, 'user')]))

    def test_the_six_cells_end_to_end(self):
        ours = FakeHost(title='')
        user = FakeHost(title='recent video', set_by='user', sid='conv-user')
        for state in ('active', 'waiting', 'done'):
            with self.subTest(state=state):
                self.assertEqual(self.run_fake(ours, state, 'recent video')['title'],
                                 self.TABLE[(state, 'ours')].replace('🐺', A))
                self.assertEqual(self.run_fake(user, state, 'recent video')['title'],
                                 self.TABLE[(state, 'user')].replace('🐺', st.animal_for('fake', 'conv-user')))

    def test_done_title_cases_each_word(self):
        cases = {'fix API bug': 'Fix API Bug', 'recent video': 'Recent Video', 'RECENT VIDEO': 'Recent Video',
                 'FIX API BUG': 'Fix Api Bug', "don't panic": "Don't Panic", "DON'T PANIC": "Don't Panic",
                 "team's notes": "Team's Notes", 'team’s notes': 'Team’s Notes',
                 'ship iOS and macOS builds': 'Ship iOS And macOS Builds', 'v2 launch plan': 'V2 Launch Plan'}
        for base, expected in cases.items():
            with self.subTest(base=base):
                self.assertEqual(st.title_case(base), expected)
                self.assertEqual(st.format_title('🐺', 'done', base, 'ours'), '🐺 ' + expected)

    def test_our_base_keeps_its_case_between_states(self):
        # Active shows capitals, but done comes from the base as given, not from the capitals.
        host = FakeHost(title='')
        self.assertEqual(self.run_fake(host, 'active', 'fix API bug')['title'], A + ' FIX API BUG')
        self.assertEqual(self.run_fake(host, 'done')['title'], A + ' Fix API Bug')

    def test_the_users_words_are_never_recased_trimmed_or_dropped(self):
        for words in ('my Recent  VIDEO', 'what now?', 'trip 🦊 notes ❓', '❓ open question', '🐶 dog walk'):
            host = FakeHost(title=words, set_by='user')
            for state, marker in (('active', A), ('waiting', A + '❓'), ('done', A)):
                with self.subTest(words=words, state=state):
                    self.assertEqual(self.run_fake(host, state, 'recent video')['title'], marker + ' ' + words)
        self.assertNotIn('🐶', st.ANIMALS)                                 # so it counts as the user's words

    def test_only_our_own_leading_animal_and_waiting_mark_are_stripped(self):
        cases = {'🐺 RECENT VIDEO': ('🐺', 'RECENT VIDEO'), '🐺❓ RECENT VIDEO': ('🐺', 'RECENT VIDEO'),
                 '🐺❓️ RECENT VIDEO': ('🐺', 'RECENT VIDEO'), '🐶 dog walk': (None, '🐶 dog walk'),
                 '❓ open question': (None, '❓ open question'), 'trip 🐺 notes': (None, 'trip 🐺 notes'),
                 '🐺 why ❓': ('🐺', 'why ❓')}
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(st.split_markers(title), expected)

    def test_an_animal_joined_into_a_longer_emoji_is_the_users_words(self):
        polar_bear = '🐻\u200d❄\ufe0f'                                       # 🐻 + ZWJ + snowflake: one emoji
        for words in (polar_bear + ' expedition notes', '🐺\ufe0f pack plan', '🐺\ufe0e pack plan'):
            with self.subTest(words=words):
                self.assertEqual(st.split_markers(words), (None, words))
                host = FakeHost(title=words, sid='joined-' + str(len(words)))
                animal = st.animal_for('fake', host.sid)
                self.assertEqual(self.run_fake(host, 'waiting', 'recent video')['title'], animal + '❓ ' + words)
                self.assertEqual(self.run_fake(host, 'done', 'recent video')['title'], animal + ' ' + words)


class OwnershipTests(Base):
    """Host provenance first; otherwise the ledger; unsure means the user's."""

    def test_an_empty_title_takes_the_given_base_as_ours(self):
        host = FakeHost(title='')
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], out['title'], host.writes), ('applied', A + ' RECENT VIDEO', [A + ' RECENT VIDEO']))
        self.assertEqual(out['host'], 'fake')

    def test_an_empty_title_without_a_given_base_writes_nothing(self):
        host = FakeHost(title='')
        out = self.run_fake(host, 'active')
        self.assertEqual((out['result'], host.writes), ('skipped', []))

    def test_a_title_we_wrote_stays_ours(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        self.assertEqual(self.run_fake(host, 'waiting')['title'], A + '❓ RECENT VIDEO')
        self.assertEqual(self.run_fake(host, 'done')['title'], A + ' Recent Video')
        # A new --title renames a title that is ours.
        self.assertEqual(self.run_fake(host, 'active', 'edit pass')['title'], A + ' EDIT PASS')

    def test_a_title_we_asked_a_host_tool_to_write_stays_ours(self):
        host = FakeHost(title='', mode='use_host_tool')
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], out['tool']['arguments']['title']), ('use_host_tool', A + ' RECENT VIDEO'))
        self.assertEqual(host.title, '')                                   # the helper itself wrote nothing
        host.title = A + ' RECENT VIDEO'                                   # the Director called the tool
        self.assertEqual(self.run_fake(host, 'done')['title'], A + ' Recent Video')

    def test_the_title_just_before_a_pending_tool_call_stays_ours(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')                      # applied: A RECENT VIDEO
        host.mode = 'use_host_tool'
        self.assertEqual(self.run_fake(host, 'waiting')['title'], A + '❓ RECENT VIDEO')
        self.assertEqual(host.title, A + ' RECENT VIDEO')                  # the tool call did not happen
        out = self.run_fake(host, 'done')
        self.assertEqual(out['title'], A + ' Recent Video')

    def test_an_older_title_we_wrote_is_not_recognized_as_ours(self):
        # The design recognizes only the title we last wrote (or asked a tool to write) and the title just before it.
        # A title from further back that shows again was put there by someone else: unsure, so the user's words.
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')                      # A RECENT VIDEO
        self.run_fake(host, 'waiting')                                     # A❓ RECENT VIDEO
        self.run_fake(host, 'done')                                        # A Recent Video
        host.title = A + ' RECENT VIDEO'                                   # three writes back, shown again
        writes = len(host.writes)
        out = self.run_fake(host, 'done', 'recent video')
        self.assertEqual((out['result'], out['title'], len(host.writes)), ('skipped', A + ' RECENT VIDEO', writes))

    def test_a_title_the_user_renamed_is_theirs(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        host.title = 'Budget review'                                       # the user renamed it
        self.assertEqual(self.run_fake(host, 'active', 'recent video')['title'], A + ' Budget review')
        self.assertEqual(self.run_fake(host, 'waiting', 'recent video')['title'], A + '❓ Budget review')
        self.assertEqual(self.run_fake(host, 'done', 'another name')['title'], A + ' Budget review')

    def test_a_user_title_that_kept_our_animal_is_theirs(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        host.title = A + ' My Custom Name'
        writes = len(host.writes)
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], out['title'], len(host.writes)), ('skipped', A + ' My Custom Name', writes))
        self.assertEqual(self.run_fake(host, 'waiting')['title'], A + '❓ My Custom Name')
        self.assertEqual(self.run_fake(host, 'done', 'recent video')['title'], A + ' My Custom Name')

    def test_a_user_title_in_our_capitals_is_not_recased_without_a_record(self):
        # It looks like one of ours, but nothing says so: unsure, so the user's.
        host = FakeHost(title=A + ' RECENT VIDEO')
        out = self.run_fake(host, 'done', 'recent video')
        self.assertEqual((out['result'], out['title'], host.writes), ('skipped', A + ' RECENT VIDEO', []))

    def test_a_host_generated_title_is_ours(self):
        for set_by in ('host', 'agent'):
            with self.subTest(set_by=set_by):
                host = FakeHost(title='Summary the host wrote', set_by=set_by, sid='conv-' + set_by)
                animal = st.animal_for('fake', 'conv-' + set_by)
                self.assertEqual(self.run_fake(host, 'active', 'recent video')['title'], animal + ' RECENT VIDEO')
                other = FakeHost(title='Summary the host wrote', set_by=set_by, sid='other-' + set_by)
                animal = st.animal_for('fake', 'other-' + set_by)
                self.assertEqual(self.run_fake(other, 'done')['title'], animal + ' Summary The Host Wrote')

    def test_host_provenance_of_user_wins_over_the_ledger(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        host.set_by = 'user'                                               # same text, but the host says a person set it
        self.assertEqual(self.run_fake(host, 'done', 'recent video')['title'], A + ' RECENT VIDEO')

    def test_a_corrupt_ledger_means_unsure_and_no_crash(self):
        cases = (b'{not json', b'[]', b'{"entries": 5}', json.dumps({'entries': {'fake:conv-1': {'animal': 'x'}}}).encode())
        for number, garbage in enumerate(cases):
            with self.subTest(garbage=garbage[:20]):
                root = self.base / ('corrupt-%d' % number) / '.director'    # its own folder, so cases cannot share a lock
                (root / '.session-title').mkdir(parents=True)
                (root / '.session-title/ledger.json').write_bytes(garbage)
                host = FakeHost(title=A + ' RECENT VIDEO')
                out = self.run_fake(host, 'done', 'recent video', root=root)
                self.assertEqual((out['result'], out['title'], host.writes), ('skipped', A + ' RECENT VIDEO', []))
                ledger = json.loads((root / '.session-title/ledger.json').read_text())
                self.assertIsInstance(ledger['entries'], dict)              # it starts again, readable

    def test_a_missing_ledger_folder_is_created_and_self_ignored(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        ignore = (self.root / '.session-title/.gitignore').read_text().splitlines()
        self.assertIn('*', ignore)
        self.assertIn('fake:conv-1', self.ledger()['entries'])

    def test_a_ledger_that_cannot_be_created_means_unsure_and_no_crash(self):
        missing = self.base / 'no-such-project/.director'
        host = FakeHost(title=A + ' RECENT VIDEO')
        out = self.run_fake(host, 'done', 'recent video', root=missing)
        self.assertEqual((out['result'], out['title'], host.writes), ('skipped', A + ' RECENT VIDEO', []))
        # A host that records no author: without the ledger a later run would take our title for the user's, so
        # nothing is written or offered.
        for mode in ('applied', 'use_host_tool'):
            with self.subTest(records_author=False, mode=mode):
                fresh = FakeHost(title='', sid='conv-2', mode=mode)
                out = self.run_fake(fresh, 'active', 'recent video', root=missing)
                self.assertEqual((out['result'], out['title'], out['tool'], fresh.writes), ('skipped', None, None, []))
        # A host that records who set a title can tell ours from the user's without the ledger: it proceeds.
        with self.subTest(records_author=True):
            fresh = FakeHost(title='', sid='conv-3', records_author=True)
            out = self.run_fake(fresh, 'active', 'recent video', root=missing)
            self.assertEqual((out['result'], out['title']), ('applied', st.animal_for('fake', 'conv-3') + ' RECENT VIDEO'))
        self.assertFalse(missing.exists())
        self.assertEqual([adapter.records_author for adapter in hosts.load()
                          if adapter.name in ('claude-desktop', 'claude-cli')], [True, True])
        self.assertFalse(any(getattr(adapter, 'records_author', False) for adapter in hosts.load()
                             if adapter.name not in ('claude-desktop', 'claude-cli')))

    def hold_ledger_lock(self, root):
        folder = root / '.session-title'
        folder.mkdir(parents=True, exist_ok=True)
        handle = open(folder / '.lock', 'a')
        self.addCleanup(handle.close)
        fcntl.flock(handle, fcntl.LOCK_EX)                               # another run holds it
        return handle

    def test_a_ledger_lock_held_too_long_counts_as_unwritable(self):
        self.hold_ledger_lock(self.root)
        with unittest.mock.patch.object(st, 'LOCK_WAIT', 0.3):
            started = time.monotonic()
            host = FakeHost(title='')
            out = self.run_fake(host, 'active', 'recent video')
            self.assertLess(time.monotonic() - started, 2)                  # it gives up instead of waiting forever
            self.assertEqual((out['result'], out['title'], host.writes), ('skipped', None, []))
            authored = FakeHost(title='', sid='conv-4', records_author=True)
            self.assertEqual(self.run_fake(authored, 'active', 'recent video')['result'], 'applied')
        self.assertFalse((self.root / '.session-title/ledger.json').exists())

    def test_a_ledger_lock_released_within_the_wait_is_taken(self):
        handle = self.hold_ledger_lock(self.root)
        timer = threading.Timer(0.3, lambda: fcntl.flock(handle, fcntl.LOCK_UN))
        timer.start()
        self.addCleanup(timer.cancel)
        host = FakeHost(title='')
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], host.writes), ('applied', [A + ' RECENT VIDEO']))
        self.assertIn('fake:conv-1', self.ledger()['entries'])

    def test_the_ledger_folder_stays_out_of_git(self):
        project = self.root.parent
        git = ['git', '-c', 'core.excludesFile=/dev/null', '-C', str(project)]
        if subprocess.run(git + ['init', '-q'], capture_output=True).returncode:
            self.skipTest('git is unavailable')
        self.run_fake(FakeHost(title=''), 'active', 'recent video')
        status = subprocess.run(git + ['status', '--porcelain', '--untracked-files=all'], capture_output=True, text=True).stdout
        self.assertNotIn('.session-title', status)
        self.assertTrue((self.root / '.session-title/ledger.json').is_file())


class AnimalAndIdempotenceTests(Base):
    def test_the_animal_stays_the_same_for_the_conversation(self):
        host = FakeHost(title='')
        titles = [self.run_fake(host, state, 'recent video')['title'] for state in ('active', 'waiting', 'done', 'active')]
        self.assertEqual({st.split_markers(title)[0] for title in titles}, {A})
        host.title = 'Renamed without an animal'                           # the ledger keeps the animal
        self.assertTrue(self.run_fake(host, 'active')['title'].startswith(A + ' '))

    def test_an_existing_leading_animal_from_our_list_is_kept(self):
        other = next(animal for animal in st.ANIMALS if animal != A)
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        host.title = other + ' trip notes'
        self.assertEqual(self.run_fake(host, 'waiting')['title'], other + '❓ trip notes')
        # From then on the ledger holds that animal, ahead of the hash.
        host.title = 'Trip notes, renamed'
        self.assertEqual(self.run_fake(host, 'done')['title'], other + ' Trip notes, renamed')

    def test_the_fallback_animal_is_a_stable_hash_of_host_and_conversation(self):
        self.assertTrue(all(len(animal) == 1 for animal in st.ANIMALS))     # one code point, so markers parse exactly
        self.assertEqual(len(set(st.ANIMALS)), len(st.ANIMALS))
        self.assertEqual(st.animal_for('fake', 'conv-1'), st.animal_for('fake', 'conv-1'))
        spread = {st.animal_for('fake', 'conv-%d' % n) for n in range(300)}
        self.assertTrue(spread <= set(st.ANIMALS))
        self.assertGreater(len(spread), len(st.ANIMALS) // 2)
        self.assertGreater(len({st.animal_for(name, 'conv-1') for name in ('a', 'b', 'c', 'd', 'e', 'f', 'g', 'h')}), 1)
        # Stable across processes: not Python's salted hash().
        code = ('import importlib.util,sys;s=importlib.util.spec_from_file_location("s",sys.argv[1]);'
                'm=importlib.util.module_from_spec(s);s.loader.exec_module(m);print(m.animal_for("fake","conv-1"))')
        for seed in ('1', '2'):
            result = subprocess.run([sys.executable, '-B', '-c', code, str(PAYLOAD / 'session_title.py')], capture_output=True,
                                    text=True, env={'PATH': os.environ.get('PATH', ''), 'PYTHONHASHSEED': seed})
            self.assertEqual(result.stdout.strip(), A, result.stderr)

    def test_a_fresh_conversation_gets_its_hash_animal(self):
        host = FakeHost(title='', sid='thread-77')
        self.assertTrue(self.run_fake(host, 'active', 'x')['title'].startswith(st.animal_for('fake', 'thread-77') + ' '))

    def test_no_write_when_the_title_already_shows_the_state(self):
        host = FakeHost(title='')
        self.run_fake(host, 'active', 'recent video')
        writes = list(host.writes)
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], out['title'], host.writes), ('skipped', A + ' RECENT VIDEO', writes))
        tool_host = FakeHost(title=A + '❓ RECENT VIDEO', set_by='agent', mode='use_host_tool')
        out = self.run_fake(tool_host, 'waiting', 'recent video')
        self.assertEqual((out['result'], out['tool'], tool_host.writes), ('skipped', None, []))


class SwitchAndCliTests(Base):
    def scrubbed(self, **extra):
        return {'PATH': '/usr/bin:/bin', 'HOME': str(self.home), 'PYTHONDONTWRITEBYTECODE': '1', **extra}

    def cli(self, *args, env=None, code=0):
        result = subprocess.run([sys.executable, '-B', str(PAYLOAD / 'session_title.py'), '--root', str(self.root), *args],
                                capture_output=True, text=True, env=env or self.scrubbed(), timeout=60)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        if code:
            return result
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1, result.stdout)                      # one JSON object
        return json.loads(lines[0])

    def test_the_off_switch_writes_nothing(self):
        (self.root / 'config.json').write_text(json.dumps({'schema': 1, 'session_title': {'enabled': False}}))
        host = FakeHost(title='')
        out = self.run_fake(host, 'active', 'recent video')
        self.assertEqual((out['result'], out['title'], host.writes, host.detected), ('off', None, [], 0))
        self.assertFalse((self.root / '.session-title').exists())
        self.assertEqual(self.cli('set', '--state', 'done', '--title', 'x')['result'], 'off')
        self.assertFalse((self.root / '.session-title').exists())

    def test_it_is_on_without_the_key_or_when_enabled(self):
        for config in ({'schema': 1}, {'schema': 1, 'session_title': {'enabled': True}}, None):
            with self.subTest(config=config):
                path = self.root / 'config.json'
                if config is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_text(json.dumps(config))
                host = FakeHost(title='', sid='c' + str(len(json.dumps(config))))
                self.assertEqual(self.run_fake(host, 'active', 'x')['result'], 'applied')

    def test_an_unknown_host_is_unsupported_and_exits_zero(self):
        shipped = sorted(p.relative_to(PAYLOAD).as_posix() for p in PAYLOAD.rglob('*'))
        out = self.cli('set', '--state', 'active', '--title', 'recent video')
        self.assertEqual((out['result'], out['host']), ('unsupported', None))
        probe = self.cli('probe')
        self.assertIsNone(probe['host'])
        self.assertEqual(sorted(p.relative_to(PAYLOAD).as_posix() for p in PAYLOAD.rglob('*')), shipped)

    def test_only_argument_errors_exit_nonzero(self):
        self.assertNotEqual(self.cli('set', '--state', 'sleeping', code=2).returncode, 0)
        self.cli('set', code=2)
        (self.root / 'config.json').write_text('{broken')
        self.assertIn(self.cli('set', '--state', 'active', '--title', 'x')['result'], RESULTS)

    def test_output_is_one_utf8_json_object_whatever_the_console_encoding(self):
        for extra in ({'PYTHONIOENCODING': 'ascii'}, {'LC_ALL': 'C', 'LANG': 'C'}, {'PYTHONIOENCODING': 'latin-1'}):
            with self.subTest(env=extra):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                result = subprocess.run([sys.executable, '-B', str(PAYLOAD / 'session_title.py'), '--root', str(self.root),
                                         'set', '--state', 'waiting', '--title', 'recent video'], capture_output=True,
                                        env=self.scrubbed(T3CODE_THREAD_ID='thr-1', **extra), timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                lines = result.stdout.splitlines()
                self.assertEqual(len(lines), 1, result.stdout)
                self.assertIn('❓ RECENT VIDEO'.encode('utf-8'), lines[0])     # UTF-8 bytes, not escapes
                out = json.loads(lines[0].decode('utf-8'))
                self.assertEqual(out['title'], st.animal_for('t3', 'thr-1') + '❓ RECENT VIDEO')
                self.assertNotIn(b'Traceback', result.stderr)

    def test_without_a_byte_stream_the_output_falls_back_to_ascii_escapes(self):
        result = {'result': 'applied', 'title': '🐺❓ RECENT VIDEO', 'host': 't3', 'tool': None, 'reason': None}
        text = io.StringIO()                                                # a text stream with no .buffer
        with unittest.mock.patch.object(st.sys, 'stdout', text):
            st.emit(result)
        lines = text.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].isascii())
        self.assertEqual(json.loads(lines[0]), result)

    def test_probe_never_prints_a_secret(self):
        secrets = {'ANTIGRAVITY_CSRF_TOKEN': 'csrf-FAKE-7f3a9c', 'SLACK_BOT_TOKEN': 'xoxb-FAKE-messaging-4242',
                   'TELEGRAM_BOT_TOKEN': 'tg-FAKE-messaging-9911', 'CLAUDE_CODE_OAUTH_TOKEN': 'oauth-FAKE-55e1'}
        envs = {'antigravity': {'ANTIGRAVITY_AGENT': '1', 'ANTIGRAVITY_LS_ADDRESS': '127.0.0.1:9',
                                'ANTIGRAVITY_CONVERSATION_ID': 'conv-1'},
                'claude-desktop': {'CLAUDE_CODE_HOST_SESSION_ID': 'local_abc', 'CLAUDE_CODE_ACCOUNT_UUID': 'acc',
                                   'CLAUDE_CODE_ORGANIZATION_UUID': 'org'},
                'claude-cli': {'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 'sess-1',
                               'CLAUDE_CONFIG_DIR': str(self.home / '.claude')},
                'codex': {'CODEX_THREAD_ID': 'thread-1'},
                't3': {'T3CODE_THREAD_ID': 'thr-1'}}
        for name, env in envs.items():
            with self.subTest(host=name):
                result = subprocess.run([sys.executable, '-B', str(PAYLOAD / 'session_title.py'), '--root', str(self.root), 'probe'],
                                        capture_output=True, text=True, env=self.scrubbed(**env, **secrets), timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['host'], name)
                for value in secrets.values():
                    self.assertNotIn(value, result.stdout + result.stderr)
                if name == 'antigravity':
                    self.assertEqual(json.loads(result.stdout)['facts']['csrf_token'], 'present')


class FakeHttp:
    """The Antigravity local conversation service."""

    def __init__(self, title='', fail=None):
        self.title, self.fail, self.calls = title, fail, []

    def __call__(self, url, headers, body, timeout):
        self.calls.append((url, dict(headers), json.loads(json.dumps(body))))
        if self.fail:
            raise HostError(self.fail)
        if url.endswith('/GetConversation'):
            return {'annotations': {'title': self.title}}
        if url.endswith('/UpdateConversation'):
            self.title = body['annotations']['title']
            return {}
        raise AssertionError(url)


class FakeAppServer:
    """A Codex app-server session on stdio."""

    def __init__(self, thread):
        self.thread, self.opened, self.calls, self.closed = thread, [], [], False

    def __call__(self, argv, env, timeout):
        self.opened.append(list(argv))
        return self

    def request(self, method, params=None):
        self.calls.append((method, params))
        if method == 'thread/read':
            return {'thread': self.thread}
        return {}

    def notify(self, method, params=None):
        self.calls.append((method, params))

    def close(self):
        self.closed = True


class AdapterTests(Base):
    TOKEN = 'csrf-FAKE-31337'
    ANTIGRAVITY = {'ANTIGRAVITY_AGENT': '1', 'ANTIGRAVITY_LS_ADDRESS': '127.0.0.1:5555', 'ANTIGRAVITY_CSRF_TOKEN': TOKEN,
                   'ANTIGRAVITY_CONVERSATION_ID': 'conv-ag'}
    DESKTOP = {'CLAUDE_CODE_HOST_SESSION_ID': 'local_abc', 'CLAUDE_CODE_ACCOUNT_UUID': 'acc-1',
               'CLAUDE_CODE_ORGANIZATION_UUID': 'org-1'}

    def first(self, env):
        return next((adapter.name for adapter in hosts.load() if adapter.detect(env)), None)

    def codex_env(self, **extra):
        bin_dir = self.base / 'bin'
        bin_dir.mkdir(exist_ok=True)
        fake = bin_dir / 'codex'
        fake.write_text('#!/bin/sh\nexit 1\n')                             # found on PATH, never run: stdio is injected
        fake.chmod(0o755)
        return {'CODEX_THREAD_ID': 'thread-cx', 'PATH': str(bin_dir), **extra}

    def desktop_record(self, title, source):
        path = (self.home / 'Library/Application Support/Claude/claude-code-sessions/acc-1/org-1/local_abc.json')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'sessionId': 'local_abc', 'title': title, 'titleSource': source}))
        return path

    # --- detection order ------------------------------------------------------------------

    def test_every_adapter_loads_and_the_nested_hosts_come_first(self):
        names = [adapter.name for adapter in hosts.load()]
        self.assertEqual(sorted(names), sorted(['t3', 'codex', 'antigravity', 'claude-desktop', 'claude-cli']))
        self.assertLess(names.index('t3'), names.index('codex'))
        self.assertLess(names.index('claude-desktop'), names.index('claude-cli'))

    def test_detection_picks_the_more_specific_host(self):
        cases = {'t3 inside codex': ({'T3CODE_THREAD_ID': 'thr-1', 'CODEX_THREAD_ID': 'th-2'}, 't3'),
                 'codex': ({'CODEX_THREAD_ID': 'th-2'}, 'codex'),
                 'desktop and cli markers': ({**self.DESKTOP, 'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 's'}, 'claude-desktop'),
                 'desktop by entrypoint': ({'CLAUDE_CODE_ENTRYPOINT': 'claude-desktop', 'CLAUDECODE': '1'}, 'claude-desktop'),
                 'cli': ({'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 's'}, 'claude-cli'),
                 'antigravity': (self.ANTIGRAVITY, 'antigravity'),
                 'unknown': ({'TERM': 'xterm', 'HOME': '/nowhere'}, None)}
        for case, (env, expected) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(self.first(env), expected)

    def test_an_unknown_host_is_unsupported(self):
        out = self.run_env({'TERM': 'xterm'}, 'active', 'recent video')
        self.assertEqual((out['result'], out['host'], out['title']), ('unsupported', None, None))

    # --- Antigravity ---------------------------------------------------------------------

    def test_antigravity_reads_and_writes_the_title_alone_over_localhost(self):
        http = FakeHttp(title='')
        out = self.run_env(self.ANTIGRAVITY, 'active', 'recent video', http=http)
        animal = st.animal_for('antigravity', 'conv-ag')
        self.assertEqual((out['result'], out['host'], out['title']), ('applied', 'antigravity', animal + ' RECENT VIDEO'))
        (get_url, get_headers, get_body), (set_url, set_headers, set_body) = http.calls
        self.assertEqual(get_url, 'http://127.0.0.1:5555/product.v1.ConversationService/GetConversation')
        self.assertEqual(set_url, 'http://127.0.0.1:5555/product.v1.ConversationService/UpdateConversation')
        self.assertEqual(get_body, {'conversationId': 'conv-ag'})
        self.assertEqual(set_body, {'conversationId': 'conv-ag', 'annotations': {'title': animal + ' RECENT VIDEO'}})
        for headers in (get_headers, set_headers):
            self.assertEqual(headers.get('x-antigravity-csrf-token'), self.TOKEN)
        self.assertNotIn(self.TOKEN, json.dumps(out))

    def test_antigravity_subagent_id_failure_is_quiet(self):
        http = FakeHttp(fail='HTTP 404')
        out = self.run_env(self.ANTIGRAVITY, 'active', 'recent video', http=http)
        self.assertEqual((out['result'], out['title']), ('skipped', None))
        self.assertEqual([call[0].rsplit('/', 1)[1] for call in http.calls], ['GetConversation'])
        self.assertNotIn(self.TOKEN, json.dumps(out))

    def test_antigravity_read_failures_have_distinct_reasons_and_leave_the_title_alone(self):
        reasons = {}
        for case, failure in (('not found', 'HTTP 404'), ('refused', 'HTTP 500'), ('unreachable', 'URLError')):
            with self.subTest(case=case):
                http = FakeHttp(fail=failure)
                out = self.run_env(self.ANTIGRAVITY, 'active', 'recent video', http=http)
                self.assertEqual((out['result'], out['title'], out['tool']), ('skipped', None, None))
                self.assertEqual([call[0].rsplit('/', 1)[1] for call in http.calls], ['GetConversation'])
                self.assertNotIn(self.TOKEN, json.dumps(out))
                reasons[case] = out['reason'].replace(failure, '<error>')
        self.assertEqual(len(set(reasons.values())), 3, reasons)           # distinct wording, not just distinct codes
        self.assertIn('<error>', reasons['refused'])
        self.assertIn('<error>', reasons['unreachable'])

    def test_antigravity_never_calls_an_address_off_this_machine(self):
        for address in ('example.com:5555', 'http://10.0.0.7:5555', 'https://127.0.0.1:5555', 'http://localhost.example.com'):
            with self.subTest(address=address):
                http = FakeHttp(title='')
                out = self.run_env({**self.ANTIGRAVITY, 'ANTIGRAVITY_LS_ADDRESS': address}, 'active', 'x', http=http)
                self.assertEqual(http.calls, [])
                self.assertNotEqual(out['result'], 'applied')

    def test_the_http_route_refuses_anything_but_localhost(self):
        with unittest.mock.patch.object(st.urllib.request, 'build_opener', side_effect=AssertionError('network')):
            for url in ('http://example.com/x', 'https://127.0.0.1:9/x', 'http://localhost.example.com/x',
                        'http://10.0.0.1/x', 'ftp://localhost/x', 'http://127.0.0.1@example.com/x'):
                with self.subTest(url=url), self.assertRaises(HostError):
                    st.http_post(url, {}, {}, 1)

    def test_the_http_route_skips_every_proxy_for_localhost(self):
        seen = []

        class Reply(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        class Opener:
            def open(self, request, timeout):
                seen.append(request.full_url)
                return Reply(b'{"ok": true}')

        def build_opener(*handlers):
            seen.extend(handlers)
            return Opener()

        with unittest.mock.patch.object(st.urllib.request, 'build_opener', side_effect=build_opener):
            for url in ('http://127.0.0.1:9/x', 'http://localhost:9/x', 'http://[::1]:9/x'):
                with self.subTest(url=url):
                    seen.clear()
                    self.assertEqual(st.http_post(url, {}, {'a': 1}, 1), {'ok': True})
                    proxies = [h for h in seen if isinstance(h, st.urllib.request.ProxyHandler)]
                    self.assertEqual([h.proxies for h in proxies], [{}])
                    self.assertIn(url, seen)
        self.assertIs(st.Context(env={}).http_post, st.http_post)          # adapters reach hosts only through it

    # --- Claude Desktop ------------------------------------------------------------------

    def test_claude_desktop_reads_its_record_read_only_and_asks_for_its_tool(self):
        animal = st.animal_for('claude-desktop', 'local_abc')
        cases = {'user': ('recent video', animal + ' recent video'),
                 'auto': ('A summary the app wrote', animal + ' RECENT VIDEO'),
                 'tool': ('An agent title', animal + ' RECENT VIDEO')}
        for source, (title, expected) in cases.items():
            with self.subTest(titleSource=source):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                path = self.desktop_record(title, source)
                before = (path.read_bytes(), path.stat().st_mtime_ns)
                out = self.run_env(self.DESKTOP, 'active', 'recent video')
                self.assertEqual((out['result'], out['host'], out['title']), ('use_host_tool', 'claude-desktop', expected))
                self.assertEqual(out['tool']['name'], 'mcp__ccd_session_mgmt__set_session_title')
                self.assertEqual(out['tool']['arguments'], {'session_id': 'self', 'title': expected})
                self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), before)

    def test_claude_desktop_without_a_record_writes_from_the_given_name(self):
        out = self.run_env(self.DESKTOP, 'waiting', 'recent video')
        self.assertEqual((out['result'], out['title']),
                         ('use_host_tool', st.animal_for('claude-desktop', 'local_abc') + '❓ RECENT VIDEO'))

    # --- Claude CLI ----------------------------------------------------------------------

    def test_claude_cli_reads_who_set_the_title_and_cannot_write(self):
        config = self.home / '.claude'
        env = {'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 'sess-1', 'CLAUDE_CONFIG_DIR': str(config), 'PWD': '/work/proj'}
        sidecar = config / 'projects/-work-proj/sess-1/custom-title.json'
        sidecar.parent.mkdir(parents=True)
        animal = st.animal_for('claude-cli', 'sess-1')
        for by, title, expected in (('user', 'my own name', animal + ' my own name'),
                                    ('auto', 'Generated name', animal + ' RECENT VIDEO')):
            with self.subTest(by=by):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                sidecar.write_text(json.dumps({'customTitle': title, 'by': by}))
                before = sidecar.read_bytes()
                out = self.run_env(env, 'active', 'recent video')
                self.assertEqual((out['result'], out['host'], out['title'], out['tool']),
                                 ('unsupported', 'claude-cli', expected, None))
                self.assertEqual(sidecar.read_bytes(), before)

    # --- Codex ---------------------------------------------------------------------------

    def test_codex_cli_sets_the_thread_name_through_the_app_server(self):
        server = FakeAppServer({'id': 'thread-cx', 'originator': 'codex_cli_rs', 'name': ''})
        out = self.run_env(self.codex_env(), 'active', 'recent video', stdio=server)
        title = st.animal_for('codex', 'thread-cx') + ' RECENT VIDEO'
        self.assertEqual((out['result'], out['host'], out['title']), ('applied', 'codex', title))
        # Plugins off for this short-lived process (`--disable <FEATURE>` in `codex app-server --help`).
        self.assertEqual(server.opened[0][1:], ['app-server', '--disable', 'plugins', '--listen', 'stdio://'])
        self.assertIn(('thread/read', {'threadId': 'thread-cx'}), server.calls)
        self.assertIn(('thread/name/set', {'threadId': 'thread-cx', 'name': title}), server.calls)
        self.assertTrue(server.closed)

    def test_codex_desktop_asks_for_its_set_thread_title_tool(self):
        server = FakeAppServer({'id': 'thread-cx', 'originator': 'Codex Desktop', 'name': 'Old name'})
        out = self.run_env(self.codex_env(), 'done', 'recent video', stdio=server)
        self.assertEqual(out['result'], 'use_host_tool')
        self.assertTrue(out['tool']['name'].endswith('set_thread_title'), out['tool'])
        self.assertEqual(out['tool']['arguments']['title'], out['title'])
        self.assertNotIn('thread/name/set', [method for method, _ in server.calls])
        self.assertTrue(server.closed)

    def test_codex_skips_automation_subagent_and_non_interactive_threads(self):
        cases = {'threadSource automation': {'threadSource': 'automation'},
                 'threadSource subagent': {'threadSource': 'subagent'},
                 'source exec': {'source': 'exec'},
                 'source subagent (object)': {'source': {'subAgent': {'parentThreadId': 'p'}}},
                 'originator codex_exec': {'originator': 'codex_exec'}}
        self.assert_codex_skips(cases)
        # An ordinary interactive thread is not skipped.
        server = FakeAppServer({'id': 'thread-cx', 'originator': 'codex_cli_rs', 'name': '', 'source': 'cli',
                                'threadSource': 'user'})
        self.assertEqual(self.run_env(self.codex_env(), 'active', 'recent video', stdio=server)['result'], 'applied')

    def test_codex_skips_a_thread_whose_source_is_the_text_subagent(self):
        # Design: skip a thread whose "source" is exec or subagent. The object form is tested above; this is the
        # plain-text form of the same value.
        self.assert_codex_skips({'source subagent (text)': {'source': 'subagent'}})

    def assert_codex_skips(self, cases):
        for case, fields in cases.items():
            with self.subTest(case=case):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                server = FakeAppServer({'id': 'thread-cx', 'originator': 'codex_cli_rs', 'name': 'Some work', **fields})
                out = self.run_env(self.codex_env(), 'active', 'recent video', stdio=server)
                self.assertEqual((out['result'], out['title'], out['tool']), ('skipped', None, None))
                self.assertNotIn('thread/name/set', [method for method, _ in server.calls])
                self.assertTrue(server.closed)

    def test_a_codex_subagent_thread_is_skipped(self):
        server = FakeAppServer({'id': 'thread-cx', 'originator': 'codex_cli_rs', 'name': 'Parent work',
                                'parentThreadId': 'thread-parent'})
        out = self.run_env(self.codex_env(), 'active', 'recent video', stdio=server)
        self.assertEqual((out['result'], out['title']), ('skipped', None))
        self.assertNotIn('thread/name/set', [method for method, _ in server.calls])
        self.assertFalse((self.root / '.session-title/ledger.json').exists())

    # --- T3 ------------------------------------------------------------------------------

    def test_t3_comes_before_codex_and_asks_for_its_tool(self):
        env = self.codex_env(T3CODE_THREAD_ID='thr-1')
        out = self.run_env(env, 'active', 'recent video')                  # no_stdio: Codex is never consulted
        title = st.animal_for('t3', 'thr-1') + ' RECENT VIDEO'
        self.assertEqual((out['result'], out['host'], out['title']), ('use_host_tool', 't3', title))
        self.assertEqual(out['tool']['arguments']['title'], title)
        # The pending tool title stays ours: done needs no --title and recases it.
        self.assertEqual(self.run_env(env, 'done')['title'], st.animal_for('t3', 'thr-1') + ' Recent Video')

    def test_t3_without_a_name_or_record_writes_nothing(self):
        out = self.run_env({'T3CODE_THREAD_ID': 'thr-9'}, 'active')
        self.assertEqual((out['result'], out['tool']), ('skipped', None))

    # --- malformed host data ---------------------------------------------------------------

    def test_a_read_that_is_not_a_reading_or_not_text_counts_as_unreadable(self):
        class Odd(FakeHost):
            def __init__(self, reading, sid):
                super().__init__(sid=sid)
                self.reading = reading

            def read(self, ctx, sid):
                return self.reading

        odd = [['a', 'list'], 'a string', 42, None, {'title': 7, 'set_by': 'user'}, {'title': ['x'], 'set_by': 'host'},
               {'title': {'t': 1}}, {'title': b'bytes'}, {'title': 'shown words', 'set_by': ['user']}]
        for number, reading in enumerate(odd):
            with self.subTest(reading=reading):
                sid = 'odd-%d' % number
                animal = st.animal_for('fake', sid)
                host = Odd(reading, sid)
                given = self.run_fake(host, 'active', 'recent video')
                if isinstance(reading, dict) and isinstance(reading.get('title'), str):
                    # Readable text, unreadable provenance: unsure, so the user's words.
                    self.assertEqual((given['result'], given['title']), ('applied', animal + ' shown words'))
                    continue
                self.assertEqual((given['result'], given['title']), ('applied', animal + ' RECENT VIDEO'))
                fresh = Odd(reading, sid + '-bare')
                self.assertEqual((self.run_fake(fresh, 'active')['result'], fresh.writes), ('skipped', []))

    def test_claude_records_with_odd_provenance_types_are_unsure(self):
        animal = st.animal_for('claude-desktop', 'local_abc')
        for source in (['user'], {'k': 'auto'}, 7, None, True):
            with self.subTest(titleSource=source):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                path = self.desktop_record('RECENT VIDEO', 'user')
                path.write_text(json.dumps({'title': 'RECENT VIDEO', 'titleSource': source}))
                out = self.run_env(self.DESKTOP, 'done', 'recent video')
                self.assertEqual((out['result'], out['title']), ('use_host_tool', animal + ' RECENT VIDEO'))
        # A title that is not text is unreadable: the given name is used.
        shutil.rmtree(self.root / '.session-title', ignore_errors=True)
        self.desktop_record(['not', 'text'], 'auto')
        self.assertEqual(self.run_env(self.DESKTOP, 'active', 'recent video')['title'], animal + ' RECENT VIDEO')

        config = self.home / '.claude'
        env = {'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': 'sess-1', 'CLAUDE_CONFIG_DIR': str(config), 'PWD': '/work/proj'}
        sidecar = config / 'projects/-work-proj/sess-1/custom-title.json'
        sidecar.parent.mkdir(parents=True)
        animal = st.animal_for('claude-cli', 'sess-1')
        for by in (['auto'], {'by': 'model'}, 3, None):
            with self.subTest(by=by):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                sidecar.write_text(json.dumps({'customTitle': 'RECENT VIDEO', 'by': by}))
                out = self.run_env(env, 'done', 'recent video')
                self.assertEqual((out['result'], out['title']), ('unsupported', animal + ' RECENT VIDEO'))

    # --- a host process that never answers ------------------------------------------------

    def silent_codex(self):
        """A local stand-in for the host command: it records its pid and a child's pid, reads stdin and never answers."""
        bin_dir = self.base / 'silent-bin'
        bin_dir.mkdir()
        script = bin_dir / 'codex'
        script.write_text('#!/bin/sh\necho $$ > "%s"\nsleep 60 &\necho $! > "%s"\ncat > /dev/null\nwait\n'
                          % (self.base / 'host.pid', self.base / 'child.pid'))
        script.chmod(0o755)
        return {'CODEX_THREAD_ID': 'thread-cx', 'PATH': '%s:/usr/bin:/bin' % bin_dir}

    def assert_gone(self, name):
        pid = int((self.base / name).read_text())
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        self.fail(name + ' still running')

    def opened_sessions(self):
        sessions = []

        def opener(argv, env, timeout):
            session = st.StdioSession(argv, env, timeout)
            sessions.append(session)
            return session
        return sessions, opener

    def test_a_host_process_that_never_answers_times_out_and_is_stopped(self):
        sessions, opener = self.opened_sessions()
        codex = importlib.import_module('session_title_host_codex')
        with unittest.mock.patch.object(codex, 'TIMEOUT', 0.5):
            started = time.monotonic()
            out = self.run_env(self.silent_codex(), 'active', 'recent video', stdio=opener)
        self.assertLess(time.monotonic() - started, 4)
        self.assertIn(out['result'], ('unsupported', 'skipped'))
        self.assertIn('timed out', out['reason'])
        self.assertEqual(len(sessions), 1)
        self.assertTrue(sessions[0].closed)
        self.assertIsNotNone(sessions[0].process.poll())
        self.assert_gone('host.pid')
        self.assert_gone('child.pid')                                      # the whole process group

    def test_the_host_process_lifetime_caps_every_request(self):
        sessions, opener = self.opened_sessions()
        with unittest.mock.patch.object(st, 'STDIO_LIFETIME', 0.6):        # each request alone would wait 5 s
            started = time.monotonic()
            out = self.run_env(self.silent_codex(), 'active', 'recent video', stdio=opener)
        self.assertLess(time.monotonic() - started, 3)
        self.assertIn('timed out', out['reason'])
        self.assertTrue(sessions[0].closed)
        self.assert_gone('child.pid')

    def test_through_the_cli_a_silent_host_still_gives_one_answer_and_exit_zero(self):
        env = {**self.silent_codex(), 'HOME': str(self.home), 'PYTHONDONTWRITEBYTECODE': '1'}
        started = time.monotonic()
        result = subprocess.run([sys.executable, '-B', str(PAYLOAD / 'session_title.py'), '--root', str(self.root),
                                 'set', '--state', 'active', '--title', 'recent video'],
                                capture_output=True, text=True, env=env, timeout=60)
        self.assertLess(time.monotonic() - started, 15)                    # within the 10 s process lifetime, plus start-up
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1, result.stdout)
        out = json.loads(lines[0])
        self.assertEqual(out['host'], 'codex')
        self.assertIn(out['result'], ('unsupported', 'skipped'))
        self.assertIn('timed out', out['reason'])
        self.assert_gone('host.pid')
        self.assert_gone('child.pid')

    def test_an_unexpected_adapter_exception_still_gives_one_json_object_and_exit_zero(self):
        # Run in a child process, so main's own signal handling stays out of this one.
        code = '''
import importlib.util, sys
spec = importlib.util.spec_from_file_location("session_title", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Bad:
    def detect(self, env): return True
    def session_id(self, env): return "s1"
    def read(self, ctx, sid): raise RuntimeError("read")
    def write(self, ctx, sid, title): raise RuntimeError("write")
    @property
    def name(self): raise %s("name")
m.session_title_hosts.load = lambda: [Bad()]
raise SystemExit(m.main(["--root", sys.argv[2], sys.argv[3], *sys.argv[4:]]))
'''
        for error in ('RuntimeError', 'KeyError', 'RecursionError', 'KeyboardInterrupt'):
            for args in (('set', '--state', 'active', '--title', 'x'), ('probe',)):
                with self.subTest(error=error, command=args[0]):
                    result = subprocess.run([sys.executable, '-B', '-c', code % error, str(PAYLOAD / 'session_title.py'),
                                             str(self.root), *args], capture_output=True, text=True, timeout=60,
                                            env={'PATH': '/usr/bin:/bin', 'HOME': str(self.home)})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    lines = result.stdout.splitlines()
                    self.assertEqual(len(lines), 1, result.stdout + result.stderr)
                    self.assertIsInstance(json.loads(lines[0]), dict)
                    self.assertNotIn('Traceback', result.stderr)


class BrokenInstallTests(unittest.TestCase):
    """A copy of the helper whose adapter list or an adapter is missing or broken still answers in JSON."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / '.director'
        self.root.mkdir()
        for name in HELPER_FILES:
            shutil.copy2(PAYLOAD / name, self.root / name)

    def run_helper(self, *args, env=None):
        result = subprocess.run([sys.executable, '-B', str(self.root / 'session_title.py'), '--root', str(self.root), *args],
                                capture_output=True, text=True, timeout=60,
                                env={'PATH': '/usr/bin:/bin', 'HOME': str(self.base), **(env or {})})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1, result.stdout + result.stderr)
        return json.loads(lines[0])

    BREAKS = {'adapter list missing': ('session_title_hosts.py', None),
              'adapter list broken': ('session_title_hosts.py', 'def broken(:\n'),
              'adapter missing': ('session_title_host_codex.py', None),
              'adapter broken': ('session_title_host_antigravity.py', 'raise RuntimeError("broken")\n')}

    @contextlib.contextmanager
    def broken(self, name, text):
        if text is None:
            (self.root / name).unlink()
        else:
            (self.root / name).write_text(text)
        try:
            yield
        finally:
            shutil.copy2(PAYLOAD / name, self.root / name)

    def test_set_answers_unsupported(self):
        # With a host's markers present, so a broken adapter cannot let another one claim the conversation.
        for env in ({}, {'CODEX_THREAD_ID': 'thread-1'}, {'ANTIGRAVITY_AGENT': '1', 'ANTIGRAVITY_CONVERSATION_ID': 'c'}):
            for case, (name, text) in self.BREAKS.items():
                with self.subTest(case=case, env=env), self.broken(name, text):
                    out = self.run_helper('set', '--state', 'active', '--title', 'recent video', env=env)
                    self.assertEqual((out['result'], out['title'], out['tool']), ('unsupported', None, None))
        self.assertFalse((self.root / '.session-title/ledger.json').exists())

    def test_probe_answers_in_json(self):
        for case, (name, text) in self.BREAKS.items():
            with self.subTest(case=case), self.broken(name, text):
                out = self.run_helper('probe', env={'CODEX_THREAD_ID': 'thread-1'})    # a report, not a set result
                self.assertEqual((out['host'], out['adapters']), (None, []))
                self.assertRegex(str(out['facts']), 'missing or broken|could not be loaded')


class StaticTests(unittest.TestCase):
    PRODUCTS = re.compile(r'\b(?:claude|codex|antigravity|agy|t3|openai|anthropic|gemini|chatgpt|cursor|copilot|windsurf)\b', re.I)

    def test_the_helper_files_ship_and_never_mention_pinning(self):
        manifest = json.loads((STARTER / 'manifest.json').read_text())
        for name in HELPER_FILES + ('cards/session-title.md',):
            self.assertIn(name, manifest['payload'])
        self.assertEqual(sorted(p.name for p in PAYLOAD.glob('session_title*.py')), sorted(HELPER_FILES))
        for name in HELPER_FILES:
            with self.subTest(file=name):
                self.assertNotIn('pinned', (PAYLOAD / name).read_text().lower())

    def test_the_card_skips_a_missing_tool_and_does_not_ask_again_after_a_refusal(self):
        card = flat(CARD.read_text())
        self.assertIn('If no tool by that name is available to you, skip it.', card)
        self.assertIn('leave the title alone, and do not ask again in this conversation unless the user asks.', card)

    def test_the_card_fits_its_budget_and_ends_with_its_end_line(self):
        raw = CARD.read_text()
        self.assertLess(len(raw.encode()), 6500)
        self.assertEqual(raw.rstrip('\n').splitlines()[-1], 'END cards/session-title.md')

    def test_the_card_and_block_name_no_host_and_the_block_stays_in_budget(self):
        block = (STARTER / 'agents/block.md').read_text()
        self.assertLess(len(block.encode()), 10000)
        for name, text in (('card', CARD.read_text()), ('block', block)):
            with self.subTest(text=name):
                self.assertIsNone(self.PRODUCTS.search(text), self.PRODUCTS.search(text))
        self.assertIn('cards/session-title.md', block)

    def test_no_shipped_text_calls_the_title_a_badge(self):
        block_row = [line for line in (STARTER / 'agents/block.md').read_text().splitlines() if 'cards/session-title.md' in line]
        self.assertEqual(len(block_row), 1)
        migrations = (STARTER / 'MIGRATIONS.md').read_text()
        entry = migrations[migrations.index('## From before 3.23'):].split('\n## ', 1)[0]
        texts = {'card': CARD.read_text(), 'block row': block_row[0], 'migration entry': entry}
        for name in HELPER_FILES:
            texts[name] = (PAYLOAD / name).read_text()
        # README sentences about the title; the starter README's list of what the cards own names the badge card
        # beside the title card, which is the 🎬 check's card, not this feature.
        for readme in (STARTER / 'README.md', ROOT / 'pattern/README.md'):
            sentences = re.split(r'(?<=[.;])\s+', flat(readme.read_text()))
            about = [s.replace('the badge and conversation titles', 'conversation titles') for s in sentences
                     if re.search(r'title', s, re.I)]
            texts[readme.relative_to(ROOT).as_posix()] = ' '.join(about)
        self.assertIn('session_title.py', texts['pattern/starter/README.md'])
        for name, text in texts.items():
            with self.subTest(text=name):
                self.assertNotIn('badge', text.lower())


if __name__ == '__main__':
    unittest.main()
