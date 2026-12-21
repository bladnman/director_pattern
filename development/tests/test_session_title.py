"""Conversation-title markers (starter revisions 3.23, 3.24 and 3.28): `.director/session_title.py` and its host adapters.

The oracle is the agreed design, not the code: the eight-cell format table (active, waiting, action, done), who owns a
title (host provenance where the host records it, otherwise the helper's local ledger, first-contact unmarked titles on
authorless hosts, and the user's when unsure or after first contact), the stable animal, idempotence, the off switch,
the result set, localhost-only host access, worktree-shared ledgers, and each host route. Every host here is faked:
environment variables, a temporary home folder, an injected localhost HTTP function and an injected stdio session. No
test calls a real host, reads a real `~/.codex` or a real Claude record, or opens a network connection.

Revision 3.24: host markers are inherited by child processes, so a host counts only when its own process is among the
helper's ancestors; the nearest such host wins, ADAPTERS order breaks ties, and where ancestry cannot be read the
environment order decides only when the other hosts' markers are ones the first host carries with its own (`embeds`).
Every test injects the process chain (`Context(ancestry=...)`), built from chains seen on real machines with personal
paths replaced; the tests below that predate 3.24 inject an unreadable chain, which keeps the environment-order
behavior they were written for. Only the smoke check of the real reader reads this machine's processes.

These are fixture and static checks. They show what the helper does with the host data a test gives it; they cannot
show that a real host exposes that data, accepts the write, or shows the title, nor that a Director runs the helper at
the right moments.
"""
import contextlib
import fcntl
import importlib.util
import io
import itertools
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
HELPER_FILES = ('session_title.py', 'session_title_ancestry.py', 'session_title_hosts.py',
                'session_title_host_antigravity.py', 'session_title_host_claude.py', 'session_title_host_codex.py',
                'session_title_host_t3.py')

spec = importlib.util.spec_from_file_location('session_title', PAYLOAD / 'session_title.py')
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
hosts = st.session_title_hosts
HostError = st.HostError
RESULTS = {'applied', 'use_host_tool', 'skipped', 'unsupported', 'off'}
anc = importlib.import_module('session_title_ancestry')            # beside the helper, which put its folder on sys.path
Proc = anc.Proc


def unreadable():
    """An ancestry reader that cannot read anything (as under a sandbox that refuses process information)."""
    return None, False


def chain_of(*procs, complete=True):
    """An ancestry reader returning this chain, nearest first, starting at the helper's parent."""
    chain = list(procs)
    return lambda: (list(chain), complete)


def flat(text):
    return ' '.join(text.split())


# Runs the helper's main() in a child process with an unreadable process chain, so a CLI test does not depend on which
# programs happen to run the test suite on this machine. Arguments: the helper's path, then the helper's own arguments.
UNREADABLE_MAIN = '''
import importlib.util, sys
spec = importlib.util.spec_from_file_location("session_title", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
Real = m.Context
class Unreadable(Real):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("ancestry", lambda: (None, False))
        super().__init__(*args, **kwargs)
m.Context = Unreadable
raise SystemExit(m.main(sys.argv[2:]))
'''


def unreadable_cli(*args):
    """argv for the helper's CLI with an unreadable process chain."""
    return [sys.executable, '-B', '-c', UNREADABLE_MAIN, str(PAYLOAD / 'session_title.py'), *args]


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

    def run_fake(self, host, state, title=None, root=None, ancestry=unreadable):
        with unittest.mock.patch.object(hosts, 'load', return_value=[host]):
            out = st.run_set(state, title, root or self.root, st.Context(env={}, home=self.home, ancestry=ancestry))
        self.assertEqual(sorted(out), ['host', 'passed_over', 'reason', 'result', 'title', 'tool'])
        self.assertIn(out['result'], RESULTS)
        self.assertIsInstance(out['passed_over'], list)
        return out

    def run_env(self, env, state, title=None, http=None, stdio=None, ancestry=unreadable):
        ctx = st.Context(env=env, home=self.home, http=http or self.no_http, stdio=stdio or self.no_stdio,
                         ancestry=ancestry)
        out = st.run_set(state, title, self.root, ctx)
        self.assertEqual(sorted(out), ['host', 'passed_over', 'reason', 'result', 'title', 'tool'])
        self.assertIn(out['result'], RESULTS)
        self.assertIsInstance(out['passed_over'], list)
        return out

    def no_http(self, *args):
        raise AssertionError('no HTTP call was expected')

    def no_stdio(self, *args):
        raise AssertionError('no host process was expected')

    def ledger(self):
        return json.loads((self.root / '.session-title/ledger.json').read_text())


A = st.animal_for('fake', 'conv-1')                                   # the fake conversation's own animal


class FormatTests(Base):
    """The eight cells, title-casing for done, state transitions, and the user's words kept exactly."""

    TABLE = {('active', 'ours'): '🐺 RECENT VIDEO', ('waiting', 'ours'): '🐺❓ RECENT VIDEO',
             ('action', 'ours'): '🐺🖐️ RECENT VIDEO', ('done', 'ours'): '🐺 Recent Video',
             ('active', 'user'): '🐺 recent video', ('waiting', 'user'): '🐺❓ recent video',
             ('action', 'user'): '🐺🖐️ recent video', ('done', 'user'): '🐺 recent video'}

    def test_the_eight_cells_of_the_format_table(self):
        for (state, owner), expected in self.TABLE.items():
            with self.subTest(state=state, owner=owner):
                self.assertEqual(st.format_title('🐺', state, 'recent video', owner), expected)

    def test_the_card_shows_the_same_table(self):
        rows = [line.split('|')[1:4] for line in CARD.read_text().splitlines() if line.startswith('| ')]
        cells = {cells[0].strip(): (cells[1].strip().strip('`'), cells[2].strip().strip('`')) for cells in rows}
        for state in ('active', 'waiting', 'action', 'done'):
            with self.subTest(state=state):
                self.assertEqual(cells[state], (self.TABLE[(state, 'ours')], self.TABLE[(state, 'user')]))
        self.assertEqual(set(cells) - {'state'}, {'active', 'waiting', 'action', 'done'})

    def test_the_eight_cells_end_to_end(self):
        ours = FakeHost(title='')
        user = FakeHost(title='recent video', set_by='user', sid='conv-user')
        for state in ('active', 'waiting', 'action', 'done'):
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
        # Active/waiting/action show capitals, but done comes from the base as given, not from the capitals.
        host = FakeHost(title='')
        self.assertEqual(self.run_fake(host, 'active', 'fix API bug')['title'], A + ' FIX API BUG')
        self.assertEqual(self.run_fake(host, 'action')['title'], A + '🖐️ FIX API BUG')
        self.assertEqual(self.run_fake(host, 'done')['title'], A + ' Fix API Bug')

    def test_the_users_words_are_never_recased_trimmed_or_dropped(self):
        for words in ('my Recent  VIDEO', 'what now?', 'trip 🦊 notes ❓', 'trip 🦊 notes 🖐️',
                      '❓ open question', '🖐️ deploy check', '🐶 dog walk'):
            host = FakeHost(title=words, set_by='user')
            for state, marker in (('active', A), ('waiting', A + '❓'), ('action', A + '🖐️'), ('done', A)):
                with self.subTest(words=words, state=state):
                    self.assertEqual(self.run_fake(host, state, 'recent video')['title'], marker + ' ' + words)
        self.assertNotIn('🐶', st.ANIMALS)                                 # so it counts as the user's words

    def test_only_our_own_leading_animal_and_state_marks_are_stripped(self):
        cases = {'🐺 RECENT VIDEO': ('🐺', 'RECENT VIDEO'),
                 '🐺❓ RECENT VIDEO': ('🐺', 'RECENT VIDEO'),
                 '🐺❓️ RECENT VIDEO': ('🐺', 'RECENT VIDEO'),
                 '🐺🖐️ RECENT VIDEO': ('🐺', 'RECENT VIDEO'),
                 '🐺🖐 RECENT VIDEO': ('🐺', 'RECENT VIDEO'),            # bare U+1F590 without variation selector
                 '🐺🖐️': ('🐺', ''),
                 '🐺🖐': ('🐺', ''),
                 '🐶 dog walk': (None, '🐶 dog walk'),
                 '❓ open question': (None, '❓ open question'),
                 '🖐️ open action': (None, '🖐️ open action'),
                 '🖐 open action': (None, '🖐 open action'),
                 'trip 🐺 notes': (None, 'trip 🐺 notes'),
                 '🐺 why ❓': ('🐺', 'why ❓'),
                 '🐺 need 🖐️': ('🐺', 'need 🖐️')}
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(st.split_markers(title), expected)

    def test_state_transitions_and_action_idempotence(self):
        # Full cycle active -> waiting -> action -> done -> active, plus waiting -> done and action -> done clearing marks.
        ours = FakeHost(title='', sid='cycle-ours')
        ao = st.animal_for('fake', 'cycle-ours')
        self.assertEqual(self.run_fake(ours, 'active', 'recent video')['title'], ao + ' RECENT VIDEO')
        self.assertEqual(self.run_fake(ours, 'waiting')['title'], ao + '❓ RECENT VIDEO')
        self.assertEqual(self.run_fake(ours, 'action')['title'], ao + '🖐️ RECENT VIDEO')
        # Idempotent on action: a repeat call does no write.
        writes = len(ours.writes)
        repeat = self.run_fake(ours, 'action')
        self.assertEqual((repeat['result'], repeat['title'], len(ours.writes)), ('skipped', ao + '🖐️ RECENT VIDEO', writes))
        # action -> done clears 🖐️; done -> active drops title-case back to uppercase; waiting -> done clears ❓.
        self.assertEqual(self.run_fake(ours, 'done')['title'], ao + ' Recent Video')
        self.assertEqual(self.run_fake(ours, 'active')['title'], ao + ' RECENT VIDEO')
        self.assertEqual(self.run_fake(ours, 'waiting')['title'], ao + '❓ RECENT VIDEO')
        self.assertEqual(self.run_fake(ours, 'done')['title'], ao + ' Recent Video')
        # action -> waiting swaps 🖐️ for ❓ cleanly.
        self.assertEqual(self.run_fake(ours, 'action')['title'], ao + '🖐️ RECENT VIDEO')
        self.assertEqual(self.run_fake(ours, 'waiting')['title'], ao + '❓ RECENT VIDEO')
        # Same transitions for a user-owned title without recasing, and bare 🖐 without \ufe0f strips cleanly.
        user = FakeHost(title='🐺🖐 my Notes', set_by='user', sid='cycle-user')
        self.assertEqual(self.run_fake(user, 'done')['title'], '🐺 my Notes')
        self.assertEqual(self.run_fake(user, 'action')['title'], '🐺🖐️ my Notes')
        self.assertEqual(self.run_fake(user, 'waiting')['title'], '🐺❓ my Notes')
        self.assertEqual(self.run_fake(user, 'done')['title'], '🐺 my Notes')

    def test_an_animal_joined_into_a_longer_emoji_is_the_users_words(self):
        polar_bear = '🐻\u200d❄\ufe0f'                                       # 🐻 + ZWJ + snowflake: one emoji
        samples = (polar_bear + ' expedition notes', '🐺\ufe0f pack plan', '🐺\ufe0e pack plan')
        for index, words in enumerate(samples):
            with self.subTest(words=words):
                self.assertEqual(st.split_markers(words), (None, words))
                # 1. Explicit user provenance: exact words, no recasing, never stripped.
                user_host = FakeHost(title=words, set_by='user', sid='joined-user-%d' % index)
                ua = st.animal_for('fake', user_host.sid)
                self.assertEqual(self.run_fake(user_host, 'waiting', 'recent video')['title'], ua + '❓ ' + words)
                self.assertEqual(self.run_fake(user_host, 'action', 'recent video')['title'], ua + '🖐️ ' + words)
                self.assertEqual(self.run_fake(user_host, 'done', 'recent video')['title'], ua + ' ' + words)
                # 2. Post-first-contact manual rename on an authorless host: exact words, no recasing, never stripped.
                renamed = FakeHost(title='', sid='joined-renamed-%d' % index)
                ra = st.animal_for('fake', renamed.sid)
                self.run_fake(renamed, 'active', 'initial task')
                renamed.title = words
                self.assertEqual(self.run_fake(renamed, 'waiting', 'recent video')['title'], ra + '❓ ' + words)
                self.assertEqual(self.run_fake(renamed, 'action', 'recent video')['title'], ra + '🖐️ ' + words)
                self.assertEqual(self.run_fake(renamed, 'done', 'recent video')['title'], ra + ' ' + words)
                # 3. Authorless first contact without --title: joined emoji stays intact in the words (never stripped as our animal).
                first = FakeHost(title=words, sid='joined-first-%d' % index)
                fa = st.animal_for('fake', first.sid)
                self.assertEqual(self.run_fake(first, 'active')['title'], fa + ' ' + words.upper())
                self.assertEqual(self.run_fake(first, 'done')['title'], fa + ' ' + st.title_case(words))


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

    # --- 3.28: first-contact ownership on authorless hosts --------------------------------

    def test_first_contact_unmarked_title_on_authorless_host_is_ours(self):
        # Empty ledger, records_author=False, set_by='unknown', unmarked host auto-title -> replaced by --title and recased.
        expected = {'active': ' RECENT VIDEO', 'waiting': '❓ RECENT VIDEO',
                    'action': '🖐️ RECENT VIDEO', 'done': ' Recent Video'}
        for state, suffix in expected.items():
            with self.subTest(state=state):
                sid = 'fc-given-' + state
                animal = st.animal_for('fake', sid)
                host = FakeHost(title='Greeting and Introduction', set_by='unknown', sid=sid, records_author=False)
                out = self.run_fake(host, state, 'recent video')
                self.assertEqual((out['result'], out['title']), ('applied', animal + suffix))
                self.assertEqual(self.ledger()['entries']['fake:' + sid]['owner'], 'ours')
        # Without --title: treated as ours and recased cleanly from the host's initial words.
        for state, suffix in (('active', ' GREETING AND INTRODUCTION'),
                              ('waiting', '❓ GREETING AND INTRODUCTION'),
                              ('action', '🖐️ GREETING AND INTRODUCTION'),
                              ('done', ' Greeting And Introduction')):
            with self.subTest(no_title_state=state):
                sid = 'fc-bare-' + state
                animal = st.animal_for('fake', sid)
                host = FakeHost(title='Greeting and Introduction', set_by='unknown', sid=sid, records_author=False)
                out = self.run_fake(host, state)
                self.assertEqual((out['result'], out['title']), ('applied', animal + suffix))
                self.assertEqual(self.ledger()['entries']['fake:' + sid]['owner'], 'ours')

    def test_manual_rename_after_first_contact_locks_owner_to_user(self):
        host = FakeHost(title='Greeting and Introduction', set_by='unknown', records_author=False)
        self.assertEqual(self.run_fake(host, 'active', 'recent video')['title'], A + ' RECENT VIDEO')
        self.assertEqual(self.ledger()['entries']['fake:conv-1']['owner'], 'ours')
        # User manually renames to an unmarked custom title after first contact.
        host.title = 'My Custom Title'
        self.assertEqual(self.run_fake(host, 'waiting', 'ignored name')['title'], A + '❓ My Custom Title')
        self.assertEqual(self.ledger()['entries']['fake:conv-1']['owner'], 'user')
        self.assertEqual(self.ledger()['entries']['fake:conv-1']['base'], 'My Custom Title')
        self.assertEqual(self.run_fake(host, 'action', 'ignored name')['title'], A + '🖐️ My Custom Title')
        self.assertEqual(self.run_fake(host, 'done', 'ignored name')['title'], A + ' My Custom Title')
        self.assertEqual(self.run_fake(host, 'active', 'ignored name')['title'], A + ' My Custom Title')

    def test_lost_ledger_protects_already_marked_title_on_authorless_host(self):
        # Empty ledger + title already starting with an animal -> treated as user's words verbatim, --title ignored.
        for index, current in enumerate(('🐺 recent video', '🐺❓ recent video', '🐺🖐️ recent video', '🐺🖐 recent video')):
            with self.subTest(current=current):
                host = FakeHost(title=current, set_by='unknown', sid='lost-%d' % index, records_author=False)
                self.assertEqual(self.run_fake(host, 'done', 'different task')['title'], '🐺 recent video')
                self.assertEqual(self.run_fake(host, 'action', 'different task')['title'], '🐺🖐️ recent video')
                self.assertEqual(self.ledger()['entries']['fake:' + host.sid]['owner'], 'user')

    def test_corrupt_ledger_protects_unmarked_title_on_authorless_host(self):
        # Corrupt/unreadable or partially invalid ledger.json + unmarked title -> ledger_corrupt=True -> stays user's words verbatim.
        for number, kind in enumerate(('bad-json', 'list', 'bad-entries', 'invalid-entry',
                                       'symlink', 'dangling-symlink', 'oversize')):
            with self.subTest(kind=kind):
                root = self.base / ('corrupt-unmarked-%d' % number) / '.director'
                folder = root / '.session-title'
                folder.mkdir(parents=True)
                path = folder / 'ledger.json'
                if kind == 'bad-json':
                    path.write_bytes(b'{not json')
                elif kind == 'list':
                    path.write_bytes(b'[]')
                elif kind == 'bad-entries':
                    path.write_bytes(b'{"entries": 5}')
                elif kind == 'invalid-entry':
                    path.write_text(json.dumps({'schema': 1, 'entries': {'fake:conv-1': {'animal': 'x'}}}))
                elif kind == 'symlink':
                    target = self.base / ('outside-%d.json' % number)
                    target.write_text('{"entries": {}}')
                    os.symlink(target, path)
                elif kind == 'dangling-symlink':
                    os.symlink(self.base / ('missing-%d.json' % number), path)
                elif kind == 'oversize':
                    path.write_bytes(b' ' * (st.MAX_LEDGER + 1))
                host = FakeHost(title='My Custom Title', set_by='unknown', records_author=False)
                out = self.run_fake(host, 'active', 'recent video', root=root)
                self.assertEqual((out['result'], out['title']), ('applied', A + ' My Custom Title'))
                if kind == 'invalid-entry':
                    self.assertIn('invalid entries', out['reason'])
                self.assertEqual(self.run_fake(host, 'done', 'recent video', root=root)['title'], A + ' My Custom Title')

    def test_partially_invalid_ledger_preserves_valid_siblings_while_protecting_unmarked_missing_entry(self):
        payload = {
            'schema': 1,
            'entries': {
                'fake:sib-ours': {'animal': '🦊', 'base': 'recent video', 'owner': 'ours',
                                  'known': ['🦊 RECENT VIDEO'], 'updated': 1},
                'fake:sib-user': {'animal': '🦉', 'base': 'my Notes', 'owner': 'user',
                                  'known': ['🦉 my Notes'], 'updated': 1},
                'fake:broken': {'animal': 'x'},
            },
        }
        # 1. Missing unmarked conversation stays 'user' because corrupt=True, and valid siblings remain in the ledger.
        root1 = self.base / 'partial-1/.director'
        (root1 / '.session-title').mkdir(parents=True)
        (root1 / '.session-title/ledger.json').write_text(json.dumps(payload))
        unmarked = FakeHost(title='My Custom Title', set_by='unknown', sid='unmarked-1', records_author=False)
        ua = st.animal_for('fake', 'unmarked-1')
        out = self.run_fake(unmarked, 'active', 'recent video', root=root1)
        self.assertEqual((out['result'], out['title']), ('applied', ua + ' My Custom Title'))
        self.assertIn('invalid entries', out['reason'])
        saved = json.loads((root1 / '.session-title/ledger.json').read_text())['entries']
        self.assertEqual(saved['fake:unmarked-1']['owner'], 'user')
        self.assertEqual(saved['fake:sib-ours']['owner'], 'ours')
        self.assertEqual(saved['fake:sib-user']['owner'], 'user')
        self.assertNotIn('fake:broken', saved)
        # 2. Valid 'ours' sibling keeps 'ours' ownership and recases on 'done'.
        root2 = self.base / 'partial-2/.director'
        (root2 / '.session-title').mkdir(parents=True)
        (root2 / '.session-title/ledger.json').write_text(json.dumps(payload))
        sib_ours = FakeHost(title='🦊 RECENT VIDEO', set_by='unknown', sid='sib-ours', records_author=False)
        self.assertEqual(self.run_fake(sib_ours, 'done', root=root2)['title'], '🦊 Recent Video')
        # 3. Valid 'user' sibling keeps 'user' ownership without recasing and ignores --title.
        root3 = self.base / 'partial-3/.director'
        (root3 / '.session-title').mkdir(parents=True)
        (root3 / '.session-title/ledger.json').write_text(json.dumps(payload))
        sib_user = FakeHost(title='🦉 my Notes', set_by='unknown', sid='sib-user', records_author=False)
        self.assertEqual(self.run_fake(sib_user, 'action', 'ignored', root=root3)['title'], '🦉🖐️ my Notes')

    def test_author_recording_host_keeps_user_and_unknown_titles_as_user_on_first_contact(self):
        for set_by in ('user', 'unknown'):
            with self.subTest(set_by=set_by):
                sid = 'authored-' + set_by
                animal = st.animal_for('fake', sid)
                host = FakeHost(title='Greeting and Introduction', set_by=set_by, sid=sid, records_author=True)
                self.assertEqual(self.run_fake(host, 'active', 'recent video')['title'], animal + ' Greeting and Introduction')
                self.assertEqual(self.run_fake(host, 'done', 'recent video')['title'], animal + ' Greeting and Introduction')
                self.assertEqual(self.ledger()['entries']['fake:' + sid]['owner'], 'user')


class WorktreeLedgerTests(Base):
    """Revision 3.28: a linked Git worktree shares the main checkout's `.director/.session-title/` when present."""

    def make_worktree(self, name='wt', relative_gitdir=False, relative_common=True, main_director=True):
        main = self.base / (name + '-main')
        wt = self.base / (name + '-wt')
        gitdir = main / '.git/worktrees' / name
        gitdir.mkdir(parents=True)
        if main_director:
            (main / '.director').mkdir(parents=True)
        (wt / '.director').mkdir(parents=True)
        common_value = '../..' if relative_common else str((main / '.git').resolve())
        (gitdir / 'commondir').write_text(common_value + '\n', encoding='utf-8')
        gitdir_value = os.path.relpath(gitdir, wt) if relative_gitdir else str(gitdir.resolve())
        (wt / '.git').write_text('gitdir: ' + gitdir_value + '\n', encoding='utf-8')
        return main / '.director', wt / '.director', gitdir

    def test_linked_worktree_resolves_to_main_ledger_for_absolute_and_relative_paths(self):
        for case, rel_git, rel_common in (('absolute gitdir, relative commondir', False, True),
                                          ('relative gitdir, relative commondir', True, True),
                                          ('absolute gitdir, absolute commondir', False, False),
                                          ('relative gitdir, absolute commondir', True, False)):
            with self.subTest(case=case):
                main_root, wt_root, _ = self.make_worktree(case.replace(' ', '_').replace(',', ''),
                                                           relative_gitdir=rel_git, relative_common=rel_common)
                self.assertEqual(st.ledger_dir_for(wt_root), main_root.resolve() / '.session-title')

    def test_real_git_worktree_shares_ledger_with_main_checkout(self):
        main = self.base / 'real-main'
        wt = self.base / 'real-wt'
        main.mkdir()
        git = ['git', '-c', 'user.email=fixture@example.com', '-c', 'user.name=Fixture',
               '-c', 'commit.gpgsign=false', '-c', 'core.excludesFile=/dev/null', '-c', 'core.hooksPath=/dev/null',
               '-C', str(main)]
        if subprocess.run(git + ['init', '-q', '-b', 'main'], capture_output=True).returncode:
            self.skipTest('git is unavailable')
        (main / '.director').mkdir()
        (main / '.director/marker.txt').write_text('x\n')
        subprocess.run(git + ['add', '.director/marker.txt'], check=True, capture_output=True)
        subprocess.run(git + ['commit', '-q', '-m', 'init'], check=True, capture_output=True)
        subprocess.run(git + ['worktree', 'add', '-q', '-b', 'wt-branch', str(wt)], check=True, capture_output=True)
        self.assertEqual(st.ledger_dir_for(wt / '.director'), (main / '.director').resolve() / '.session-title')
        self.assertEqual(st.ledger_dir_for(main / '.director'), (main / '.director') / '.session-title')

    def test_run_set_and_probe_share_ledger_and_ownership_between_worktree_and_main(self):
        main_root, wt_root, _ = self.make_worktree('shared', relative_gitdir=True)
        expected_ledger = str(main_root.resolve() / '.session-title/ledger.json')
        probe = st.run_probe(wt_root, st.Context(env={}, home=self.home, ancestry=unreadable))
        self.assertEqual(probe['ledger'], expected_ledger)
        # Call 1 in worktree writes to main checkout's ledger, never creating a local one in the worktree.
        host = FakeHost(title='Greeting and Introduction', set_by='unknown', sid='wt-conv', records_author=False)
        animal = st.animal_for('fake', 'wt-conv')
        self.assertEqual(self.run_fake(host, 'active', 'recent video', root=wt_root)['title'], animal + ' RECENT VIDEO')
        self.assertTrue((main_root / '.session-title/ledger.json').is_file())
        self.assertFalse((wt_root / '.session-title').exists())
        # Call 2 in main checkout sees the same ledger entry and preserves 'ours' ownership + animal.
        self.assertEqual(self.run_fake(host, 'done', root=main_root)['title'], animal + ' Recent Video')
        # Call 3: user renames manually; Call 4 in worktree sees the shared entry and locks 'user' without recasing.
        host.title = 'My Custom Title'
        self.assertEqual(self.run_fake(host, 'action', 'ignored', root=wt_root)['title'], animal + '🖐️ My Custom Title')
        self.assertEqual(self.run_fake(host, 'done', 'ignored', root=main_root)['title'], animal + ' My Custom Title')
        self.assertFalse((wt_root / '.session-title').exists())

    def test_ledger_dir_for_falls_back_to_local_on_non_worktree_and_unsafe_inputs(self):
        # 1. Non-git directory.
        self.assertEqual(st.ledger_dir_for(self.root), self.root / '.session-title')
        # 2. Normal repo (.git directory).
        normal = self.base / 'normal-repo'
        (normal / '.git').mkdir(parents=True)
        (normal / '.director').mkdir()
        self.assertEqual(st.ledger_dir_for(normal / '.director'), normal / '.director/.session-title')
        # 3. Submodule (.git file pointing to gitdir without commondir).
        sub = self.base / 'sub'
        sub_gitdir = self.base / 'parent/.git/modules/sub'
        sub_gitdir.mkdir(parents=True)
        (sub / '.director').mkdir(parents=True)
        (sub / '.git').write_text('gitdir: ' + str(sub_gitdir) + '\n')
        self.assertEqual(st.ledger_dir_for(sub / '.director'), sub / '.director/.session-title')
        # 4. Missing main .director.
        _, wt_missing, _ = self.make_worktree('no-main-dir', main_director=False)
        self.assertEqual(st.ledger_dir_for(wt_missing), wt_missing / '.session-title')
        # 5. Symlink .git.
        _, wt_sym_git, gitdir = self.make_worktree('sym-git')
        real_dotgit = self.base / 'sym-git-real'
        real_dotgit.write_text('gitdir: ' + str(gitdir) + '\n')
        (wt_sym_git.parent / '.git').unlink()
        os.symlink(real_dotgit, wt_sym_git.parent / '.git')
        self.assertEqual(st.ledger_dir_for(wt_sym_git), wt_sym_git / '.session-title')
        # 6. Symlink commondir.
        _, wt_sym_common, gitdir_c = self.make_worktree('sym-common')
        real_common = self.base / 'sym-common-real'
        real_common.write_text('../..\n')
        (gitdir_c / 'commondir').unlink()
        os.symlink(real_common, gitdir_c / 'commondir')
        self.assertEqual(st.ledger_dir_for(wt_sym_common), wt_sym_common / '.session-title')
        # 7. Symlink main .director.
        main_sym, wt_sym_dir, _ = self.make_worktree('sym-main-dir', main_director=False)
        elsewhere = self.base / 'elsewhere-director'
        elsewhere.mkdir()
        os.symlink(elsewhere, main_sym)
        self.assertEqual(st.ledger_dir_for(wt_sym_dir), wt_sym_dir / '.session-title')
        # 8. Oversize .git file.
        _, wt_big_git, gitdir_bg = self.make_worktree('big-git')
        (wt_big_git.parent / '.git').write_text('gitdir: ' + str(gitdir_bg) + '\n' + ('#' * (st.MAX_GITFILE + 1)))
        self.assertEqual(st.ledger_dir_for(wt_big_git), wt_big_git / '.session-title')
        # 9. Oversize commondir file.
        _, wt_big_common, gitdir_bc = self.make_worktree('big-common')
        (gitdir_bc / 'commondir').write_text('../..' + (' ' * (st.MAX_GITFILE + 1)))
        self.assertEqual(st.ledger_dir_for(wt_big_common), wt_big_common / '.session-title')
        # 10. Multiline, CR, or empty commondir (even when the multiline path actually exists on disk).
        for label, content in (('newline', '../..\nextra\n'), ('cr', '../..\rextra'), ('empty', '   \n')):
            with self.subTest(commondir=label):
                _, wt_bad_c, gitdir_bad = self.make_worktree('bad-common-' + label)
                (gitdir_bad / 'commondir').write_text(content)
                self.assertEqual(st.ledger_dir_for(wt_bad_c), wt_bad_c / '.session-title')
        for label, sep in (('existing-newline', '\n'), ('existing-cr', '\r')):
            with self.subTest(commondir=label):
                _, wt_real_c, gitdir_real = self.make_worktree('real-common-' + label)
                weird_main = self.base / ('weird' + sep + 'main')
                (weird_main / '.director').mkdir(parents=True)
                (weird_main / '.git').mkdir()
                (gitdir_real / 'commondir').write_text(str((weird_main / '.git').resolve()) + '\n')
                self.assertEqual(st.ledger_dir_for(wt_real_c), wt_real_c / '.session-title')
        # 11. Malformed .git (no gitdir:, empty gitdir:, invalid UTF-8).
        for label, raw in (('no-prefix', b'not-a-gitdir\n'), ('empty-gitdir', b'gitdir:   \n'), ('bad-utf8', b'\xff\xfe')):
            with self.subTest(dot_git=label):
                _, wt_bad_g, _ = self.make_worktree('bad-git-' + label)
                (wt_bad_g.parent / '.git').write_bytes(raw)
                self.assertEqual(st.ledger_dir_for(wt_bad_g), wt_bad_g / '.session-title')
        # 12. Self-pointing commondir (main_root == resolved).
        _, wt_self, gitdir_self = self.make_worktree('self-point')
        fake_git = wt_self.parent / 'self-git'
        fake_git.mkdir()
        (gitdir_self / 'commondir').write_text(str(fake_git) + '\n')
        self.assertEqual(st.ledger_dir_for(wt_self), wt_self / '.session-title')
        # 13. Bare repo `proj.git` with worktree `wt` where `proj.git`'s parent holds an unrelated `.director/`.
        bare_parent = self.base / 'bare-container'
        (bare_parent / '.director').mkdir(parents=True)
        bare_wt_gitdir = bare_parent / 'proj.git/worktrees/wt'
        bare_wt_gitdir.mkdir(parents=True)
        (bare_wt_gitdir / 'commondir').write_text('../..\n', encoding='utf-8')
        wt_bare = self.base / 'bare-wt'
        (wt_bare / '.director').mkdir(parents=True)
        (wt_bare / '.git').write_text('gitdir: ' + str(bare_wt_gitdir.resolve()) + '\n', encoding='utf-8')
        self.assertEqual(st.ledger_dir_for(wt_bare / '.director'), wt_bare / '.director/.session-title')
        # 14. Nonexistent commondir target named `.git` whose parent holds `.director/`.
        ghost_main = self.base / 'ghost-main'
        (ghost_main / '.director').mkdir(parents=True)
        _, wt_ghost, gitdir_ghost = self.make_worktree('ghost-common')
        (gitdir_ghost / 'commondir').write_text(str((ghost_main / '.git').resolve()) + '\n', encoding='utf-8')
        self.assertEqual(st.ledger_dir_for(wt_ghost), wt_ghost / '.session-title')
        # 15. Commondir target named `.git` that is a plain file rather than a directory.
        file_main = self.base / 'file-main'
        (file_main / '.director').mkdir(parents=True)
        (file_main / '.git').write_text('not a directory\n', encoding='utf-8')
        _, wt_file_common, gitdir_file_common = self.make_worktree('file-common')
        (gitdir_file_common / 'commondir').write_text(str((file_main / '.git').resolve()) + '\n', encoding='utf-8')
        self.assertEqual(st.ledger_dir_for(wt_file_common), wt_file_common / '.session-title')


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
        out = json.loads(lines[0])
        if args[0] == 'set':
            self.assertIsInstance(out['passed_over'], list)
        return out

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
        for state, marker in (('waiting', '❓'), ('action', '🖐️')):
            for extra in ({'PYTHONIOENCODING': 'ascii'}, {'LC_ALL': 'C', 'LANG': 'C'}, {'PYTHONIOENCODING': 'latin-1'}):
                with self.subTest(state=state, env=extra):
                    shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                    result = subprocess.run(unreadable_cli('--root', str(self.root),
                                                           'set', '--state', state, '--title', 'recent video'),
                                            capture_output=True, env=self.scrubbed(T3CODE_THREAD_ID='thr-1', **extra), timeout=60)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    lines = result.stdout.splitlines()
                    self.assertEqual(len(lines), 1, result.stdout)
                    self.assertIn((marker + ' RECENT VIDEO').encode('utf-8'), lines[0])     # UTF-8 bytes, not escapes
                    out = json.loads(lines[0].decode('utf-8'))
                    self.assertEqual(out['title'], st.animal_for('t3', 'thr-1') + marker + ' RECENT VIDEO')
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
                result = subprocess.run(unreadable_cli('--root', str(self.root), 'probe'),
                                        capture_output=True, text=True, env=self.scrubbed(**env, **secrets), timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['host'], name)
                for value in secrets.values():
                    self.assertNotIn(value, result.stdout + result.stderr)
                if name == 'antigravity':
                    self.assertEqual(json.loads(result.stdout)['facts']['csrf_token'], 'present')


class FakeHttp:
    """The Antigravity local conversation service."""

    def __init__(self, title='', fail=None, metadata=None):
        self.title, self.fail, self.metadata, self.calls = title, fail, metadata, []

    def __call__(self, url, headers, body, timeout):
        self.calls.append((url, dict(headers), json.loads(json.dumps(body))))
        if self.fail:
            raise HostError(self.fail)
        if url.endswith('/GetConversation'):
            reply = {'annotations': {'title': self.title}}
            if self.metadata is not None:
                reply['metadata'] = self.metadata
            return reply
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


class HostFixtures(Base):
    """Fake host environments and records shared by the adapter and ancestry tests."""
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

    def desktop_record(self, title, source, **extra):
        path = (self.home / 'Library/Application Support/Claude/claude-code-sessions/acc-1/org-1/local_abc.json')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'sessionId': 'local_abc', 'title': title, 'titleSource': source, **extra}))
        return path


class AdapterTests(HostFixtures):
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

    def test_antigravity_first_contact_auto_title_and_post_rename_protection(self):
        http = FakeHttp(title='Greeting and Introduction')
        animal = st.animal_for('antigravity', 'conv-ag')
        out = self.run_env(self.ANTIGRAVITY, 'active', 'recent video', http=http)
        self.assertEqual((out['result'], out['title']), ('applied', animal + ' RECENT VIDEO'))
        out = self.run_env(self.ANTIGRAVITY, 'action', http=http)
        self.assertEqual((out['result'], out['title']), ('applied', animal + '🖐️ RECENT VIDEO'))
        out = self.run_env(self.ANTIGRAVITY, 'done', http=http)
        self.assertEqual((out['result'], out['title']), ('applied', animal + ' Recent Video'))
        # Subsequent external rename by the user locks ownership to 'user': exact words kept, --title ignored.
        http.title = 'My Custom Title'
        out = self.run_env(self.ANTIGRAVITY, 'waiting', 'ignored title', http=http)
        self.assertEqual((out['result'], out['title']), ('applied', animal + '❓ My Custom Title'))
        out = self.run_env(self.ANTIGRAVITY, 'done', 'ignored title', http=http)
        self.assertEqual((out['result'], out['title']), ('applied', animal + ' My Custom Title'))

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
        result = subprocess.run(unreadable_cli('--root', str(self.root), 'set', '--state', 'active', '--title', 'recent video'),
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
                    out = json.loads(lines[0])
                    self.assertIsInstance(out, dict)
                    if args[0] == 'set':
                        self.assertIsInstance(out.get('passed_over'), list)
                    self.assertNotIn('Traceback', result.stderr)


# --- 3.24: a host counts only if it runs this process ----------------------------------------------------------------
# Process records for the chains below, with the user's home replaced by /home/u and app names made generic. Where a
# chain was seen running (macOS p_comm names, proc_pidpath paths, argv), it follows what was seen: Antigravity Desktop's
# agent shell, Claude Desktop's engine and Terminal panel, the Claude CLI daemon, the Codex desktop app-server and its
# parents, and an app that inherited another host's markers. The rest is not observed: the parent of a Codex Desktop
# agent shell is assumed to be the app-server (or its code-mode host); the agy chain is read from its binary; the npm
# shim kept as a parent by an older Node is read from the shim's source; T3's layout is read from its public source; and
# each child-run chain (a Director starting `codex exec` or `claude -p`) is assembled from those parts.
_PIDS = itertools.count(41000)


def proc(name, path='', *args):
    return Proc(next(_PIDS), name, path, list(args) or ([path] if path else [name]))


LAUNCHD = Proc(1, 'launchd', '/sbin/launchd', ['/sbin/launchd'])
HOME = '/home/u'


def zsh(*args):
    return proc('zsh', '/bin/zsh', '/bin/zsh', *(args or ('-c', 'python3 .director/session_title.py set --state active')))


AG_PATH = '/Applications/Antigravity.app/Contents/Resources/bin/language_server'
AG_LS = proc('language_server', AG_PATH, AG_PATH, '--standalone', '--override_ide_name', 'antigravity',
             '--subclient_type', 'hub', '--override_ide_version', '2.40.0', '--app_data_dir', 'antigravity')
AG_APP = proc('Antigravity', '/Applications/Antigravity.app/Contents/MacOS/Antigravity')
AGY = proc('agy', HOME + '/.local/bin/agy', 'agy')
CODEX_NATIVE = (HOME + '/.nvm/versions/node/v22.22.2/lib/node_modules/@openai/codex/node_modules/@openai/codex-darwin-arm64'
                '/vendor/aarch64-apple-darwin/bin/codex')
CODEX_EXEC = proc('codex', CODEX_NATIVE, 'codex', 'exec', 'run the release check')
CODEX_TUI = proc('codex', CODEX_NATIVE, 'codex')
CODEX_SHIM = proc('node', HOME + '/.nvm/versions/node/v20.11.0/bin/node', 'node',
                  HOME + '/.nvm/versions/node/v20.11.0/bin/codex')            # an older Node keeps the npm shim as a parent
DESKTOP_SERVER_PATH = '/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex'
CODEX_DESKTOP_SERVER = proc('codex', DESKTOP_SERVER_PATH, DESKTOP_SERVER_PATH, '-c', 'features.code_mode_host=true', 'app-server')
CODEX_CODE_MODE = proc('codex-code-mode-host', '/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex-code-mode-host')
CODEX_HELPER = proc('Codex (Aperitif)', '/Applications/ChatGPT.app/Contents/Frameworks/Codex (Aperitif).app/Contents/MacOS/Codex (Aperitif)')
CHATGPT = proc('ChatGPT', '/Applications/ChatGPT.app/Contents/MacOS/ChatGPT')
T3_CODEX = proc('codex', HOME + '/.local/bin/codex', 'codex', 'app-server', '-c', 'thread_unload_delay_secs=0')
T3_PATH = '/Applications/T3 Code (Beta).app/Contents/MacOS/T3 Code (Beta)'
T3_BACKEND = proc('T3 Code (Beta)', T3_PATH, T3_PATH,
                  '/Applications/T3 Code (Beta).app/Contents/Resources/app.asar/apps/desktop/dist/backend/main.js')
CLAUDE_VERSION_PATH = HOME + '/.local/share/claude/versions/2.1.346'


def claude_native(*args):
    """The native CLI: its process name is its version string."""
    return proc('2.1.346', CLAUDE_VERSION_PATH, 'claude', *args)


CLAUDE_NPM = proc('node', HOME + '/.nvm/versions/node/v22.5.1/bin/node', 'node',
                  HOME + '/.nvm/versions/node/v22.5.1/lib/node_modules/@anthropic-ai/claude-code/cli.js')
ENGINE_PATH = HOME + '/Library/Application Support/Claude/claude-code/2.1.345/claude.app/Contents/MacOS/claude'
DESKTOP_ENGINE = proc('claude', ENGINE_PATH, ENGINE_PATH, '--output-format', 'stream-json', '--input-format', 'stream-json')
DISCLAIMER = proc('disclaimer', '/Applications/Claude.app/Contents/Helpers/disclaimer',
                  '/Applications/Claude.app/Contents/Helpers/disclaimer', '--pgroup', '--', ENGINE_PATH)
CLAUDE_APP = proc('Claude', '/Applications/Claude.app/Contents/MacOS/Claude')
CLAUDE_HELPER = proc('Claude Helper', '/Applications/Claude.app/Contents/Frameworks/Claude Helper.app/Contents/MacOS/Claude Helper',
                     'Claude Helper', '--type=utility', '--utility-sub-type=node.mojom.NodeService')
TERMINAL = proc('Terminal', '/System/Applications/Utilities/Terminal.app/Contents/MacOS/Terminal')
LOGIN = proc('login', '/usr/bin/login', 'login', '-pfl', 'u', '/bin/zsh')
SOME_APP = proc('Some App', '/Applications/Some App.app/Contents/MacOS/Some App',
                '/Applications/Some App.app/Contents/MacOS/Some App', '--background')
OTHER_APP = proc('Other App', '/Applications/Other App.app/Contents/MacOS/Other App')

# Chains nearest first, from the helper's parent up to launchd.
CHAINS = {
    'antigravity desktop shell': [zsh(), AG_LS, AG_APP, LAUNCHD],
    'agy shell': [zsh(), AGY, zsh('-l'), LOGIN, TERMINAL, LAUNCHD],
    'claude daemon shell': [zsh(), claude_native('bg-pty-host'), claude_native('daemon', 'run'), LAUNCHD],
    'codex exec under antigravity': [zsh(), CODEX_EXEC, zsh(), AG_LS, AG_APP, LAUNCHD],
    'claude -p under codex cli': [zsh(), claude_native('-p', 'check the build'), zsh(), CODEX_TUI, zsh('-l'), LOGIN,
                                  TERMINAL, LAUNCHD],
    'claude -p under claude desktop': [zsh(), claude_native('-p', 'wiring check'), zsh(), DESKTOP_ENGINE, DISCLAIMER,
                                       CLAUDE_APP, LAUNCHD],
    'claude desktop own shell': [zsh(), DESKTOP_ENGINE, DISCLAIMER, CLAUDE_APP, LAUNCHD],
    't3 over codex': [zsh(), T3_CODEX, T3_BACKEND, LAUNCHD],
    't3 over claude': [zsh(), claude_native('--output-format', 'stream-json'), T3_BACKEND, LAUNCHD],
    'codex exec under t3': [zsh(), CODEX_EXEC, zsh(), T3_CODEX, T3_BACKEND, LAUNCHD],
    'app launched from a codex shell': [zsh(), SOME_APP, LAUNCHD],
    'app launched from a claude desktop shell': [zsh(), OTHER_APP, LAUNCHD],
    'claude desktop terminal panel': [zsh('-l'), CLAUDE_HELPER, CLAUDE_APP, LAUNCHD],
    'codex desktop shell': [zsh(), CODEX_CODE_MODE, CODEX_DESKTOP_SERVER, CODEX_HELPER, CHATGPT, LAUNCHD],
    'codex cli behind an npm shim': [zsh(), CODEX_TUI, CODEX_SHIM, zsh('-l'), LOGIN, TERMINAL, LAUNCHD],
    'claude npm cli shell': [zsh(), CLAUDE_NPM, zsh('-l'), LOGIN, TERMINAL, LAUNCHD],
}


def chain(name, complete=True):
    return chain_of(*CHAINS[name], complete=complete)


STALE_CODEX = {'CODEX_THREAD_ID': 'thread-stale', 'CODEX_SESSION_ID': 'thread-stale-root', 'CODEX_CI': '1',
               'CODEX_TOOL_CALL_ID': 'exec-stale'}


class NoHostProcess:
    """Records every attempt to start a host process (a Codex app server); each one fails the test's expectations."""

    def __init__(self):
        self.opened = []

    def __call__(self, argv, env, timeout):
        self.opened.append(list(argv))
        raise AssertionError('no host process was expected')


class AncestryFixtures(HostFixtures):
    CLI_HOME = 'claude-config'

    def claude_env(self, session='sess-own', **extra):
        return {'CLAUDECODE': '1', 'CLAUDE_CODE_SESSION_ID': session, 'CLAUDE_CONFIG_DIR': str(self.home / self.CLI_HOME),
                'PWD': '/work/proj', **extra}

    def desktop_env(self, session='sess-own', **extra):
        return {**self.DESKTOP, 'CLAUDE_CODE_ENTRYPOINT': 'claude-desktop', **self.claude_env(session), **extra}

    def antigravity_env(self, **extra):
        return {**self.ANTIGRAVITY, 'ANTIGRAVITY_LS_VERSION': 'hub-2.40.0', **extra}

    def assert_nothing_written(self, out, http=None, stdio=None):
        self.assertEqual((out['title'], out['tool']), (None, None))
        self.assertNotEqual(out['result'], 'applied')
        if http is not None:
            self.assertEqual(http.calls, [])
        if stdio is not None:
            self.assertEqual(stdio.opened, [])
        self.assertFalse((self.root / '.session-title/ledger.json').exists())

    def adapter(self, name):
        return next(adapter for adapter in hosts.load() if adapter.name == name)


class AncestrySelectionTests(AncestryFixtures):
    """Spec cases 1-10: which host's conversation is renamed, given the process chain and the markers."""

    # 1. The bug: Antigravity carries a dead Codex subagent thread's markers.
    def test_antigravity_with_stale_codex_markers_is_antigravity_and_codex_is_never_consulted(self):
        http, stdio = FakeHttp(title=''), NoHostProcess()
        env = self.codex_env(**self.antigravity_env(), **STALE_CODEX)
        out = self.run_env(env, 'waiting', 'release check', http=http, stdio=stdio,
                           ancestry=chain('antigravity desktop shell'))
        title = st.animal_for('antigravity', 'conv-ag') + '❓ RELEASE CHECK'
        self.assertEqual((out['result'], out['host'], out['title'], out['passed_over']),
                         ('applied', 'antigravity', title, ['codex']))
        self.assertEqual(stdio.opened, [])                                 # no app server: Codex never read its thread
        self.assertEqual([call[0].rsplit('/', 1)[1] for call in http.calls], ['GetConversation', 'UpdateConversation'])
        self.assertEqual(http.calls[1][2], {'conversationId': 'conv-ag', 'annotations': {'title': title}})

    def test_the_agy_cli_counts_as_antigravity(self):
        http, stdio = FakeHttp(title=''), NoHostProcess()
        env = self.codex_env(**self.antigravity_env(ANTIGRAVITY_LS_VERSION='cli-1.5.30'), **STALE_CODEX)
        out = self.run_env(env, 'active', 'recent video', http=http, stdio=stdio, ancestry=chain('agy shell'))
        self.assertEqual((out['result'], out['host'], out['passed_over'], stdio.opened), ('applied', 'antigravity', ['codex'], []))

    # 2. A Claude CLI daemon started from a Codex shell.
    def test_claude_cli_daemon_with_a_stale_codex_thread_is_claude_cli(self):
        stdio = NoHostProcess()
        env = self.codex_env(**self.claude_env(CLAUDE_CODE_ENTRYPOINT='cli'), CODEX_THREAD_ID='thread-top',
                             CODEX_SESSION_ID='thread-top')
        out = self.run_env(env, 'active', 'recent video', stdio=stdio, ancestry=chain('claude daemon shell'))
        self.assertEqual((out['result'], out['host'], out['passed_over'], out['tool']),
                         ('unsupported', 'claude-cli', ['codex'], None))
        self.assertEqual(stdio.opened, [])                                 # no thread/read, no thread/name/set

    # 3. An Antigravity Director runs `codex exec`.
    def test_codex_exec_started_by_an_antigravity_director_is_codex_and_skips_its_exec_thread(self):
        http = FakeHttp(title='')
        server = FakeAppServer({'id': 'thread-exec', 'originator': 'codex_exec', 'source': 'exec', 'name': ''})
        env = self.codex_env(**self.antigravity_env(), CODEX_THREAD_ID='thread-exec')
        out = self.run_env(env, 'active', 'recent video', http=http, stdio=server,
                           ancestry=chain('codex exec under antigravity'))
        self.assertEqual((out['result'], out['host'], out['passed_over'], out['title']), ('skipped', 'codex', ['antigravity'], None))
        self.assertEqual(http.calls, [])                                   # the Director's conversation is left alone
        self.assertIn(('thread/read', {'threadId': 'thread-exec'}), server.calls)
        self.assertNotIn('thread/name/set', [method for method, _ in server.calls])

    # 4. A Codex CLI Director runs `claude -p`.
    def test_claude_print_started_by_a_codex_director_is_claude_cli(self):
        stdio = NoHostProcess()
        env = self.codex_env(**self.claude_env('sess-child'), CODEX_THREAD_ID='thread-director')
        out = self.run_env(env, 'active', 'recent video', stdio=stdio, ancestry=chain('claude -p under codex cli'))
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('unsupported', 'claude-cli', ['codex']))
        self.assertEqual(stdio.opened, [])                                 # the Codex thread is never renamed

    # 5. A Claude Desktop Director runs a `claude -p` child.
    def test_claude_print_started_from_a_desktop_shell_is_claude_cli_not_desktop(self):
        self.desktop_record('Desktop work', 'auto', cliSessionId='sess-parent')
        env = self.desktop_env('sess-child')
        out = self.run_env(env, 'active', 'recent video', ancestry=chain('claude -p under claude desktop'))
        self.assertEqual((out['result'], out['host'], out['passed_over'], out['tool']),
                         ('unsupported', 'claude-cli', ['claude-desktop'], None))

    def test_desktop_guard_skips_a_child_run_whose_session_differs_from_the_record(self):
        # Ancestry unreadable: Desktop is chosen (it carries the CLI's markers), and its own read guard catches the child.
        self.desktop_record('Desktop work', 'auto', cliSessionId='sess-parent')
        out = self.run_env(self.desktop_env('sess-child'), 'active', 'recent video')
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('skipped', 'claude-desktop', ['claude-cli']))
        self.assertEqual((out['title'], out['tool']), (None, None))
        self.assertIn('child', out['reason'].lower())                      # the card tells the user about a child's run
        self.assertFalse((self.root / '.session-title/ledger.json').exists())
        # The guard is the adapter's own, whatever chose the adapter.
        shutil.rmtree(self.root / '.session-title', ignore_errors=True)
        out = self.run_env(self.desktop_env('sess-child'), 'active', 'recent video', ancestry=chain('claude desktop own shell'))
        self.assertEqual((out['result'], out['host'], out['tool']), ('skipped', 'claude-desktop', None))

    def test_desktop_guard_checks_only_when_both_session_ids_are_present(self):
        animal = st.animal_for('claude-desktop', 'local_abc')
        cases = {'record without cliSessionId': ({}, self.desktop_env('sess-child')),
                 'cliSessionId that is not text': ({'cliSessionId': 7}, self.desktop_env('sess-child')),
                 'no CLAUDE_CODE_SESSION_ID': ({'cliSessionId': 'sess-parent'},
                                               {k: v for k, v in self.desktop_env().items() if k != 'CLAUDE_CODE_SESSION_ID'})}
        for case, (extra, env) in cases.items():
            with self.subTest(case=case):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                self.desktop_record('Desktop work', 'auto', **extra)
                out = self.run_env(env, 'active', 'recent video')
                self.assertEqual((out['result'], out['host'], out['title']),
                                 ('use_host_tool', 'claude-desktop', animal + ' RECENT VIDEO'))

    # 6. Claude Desktop's own shell.
    def test_claude_desktop_own_shell_is_desktop_and_proceeds_when_the_session_matches(self):
        self.desktop_record('A summary the app wrote', 'auto', cliSessionId='sess-own')
        title = st.animal_for('claude-desktop', 'local_abc') + ' RECENT VIDEO'
        out = self.run_env(self.desktop_env('sess-own'), 'active', 'recent video', ancestry=chain('claude desktop own shell'))
        self.assertEqual((out['result'], out['host'], out['title'], out['passed_over']),
                         ('use_host_tool', 'claude-desktop', title, ['claude-cli']))
        self.assertEqual(out['tool']['name'], 'mcp__ccd_session_mgmt__set_session_title')
        self.assertEqual(out['tool']['arguments'], {'session_id': 'self', 'title': title})

    # 7. T3 runs Codex and Claude; a T3 Director's own `codex exec` is Codex's.
    def test_t3_over_codex_and_over_claude_is_t3(self):
        cases = {'codex': (self.codex_env(T3CODE_THREAD_ID='thr-1'), 't3 over codex', ['codex']),
                 'claude': (self.claude_env(T3CODE_THREAD_ID='thr-1', T3CODE_CLAUDE_CLI='1'), 't3 over claude', ['claude-cli'])}
        for engine, (env, name, passed_over) in cases.items():
            with self.subTest(engine=engine):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                stdio = NoHostProcess()
                out = self.run_env(env, 'active', 'recent video', stdio=stdio, ancestry=chain(name))
                title = st.animal_for('t3', 'thr-1') + ' RECENT VIDEO'
                self.assertEqual((out['result'], out['host'], out['title'], out['passed_over']),
                                 ('use_host_tool', 't3', title, passed_over))
                self.assertEqual(stdio.opened, [])

    def test_codex_exec_started_by_a_t3_director_is_codex_not_t3(self):
        server = FakeAppServer({'id': 'thread-exec', 'originator': 'codex_exec', 'source': 'exec', 'name': ''})
        env = self.codex_env(T3CODE_THREAD_ID='thr-1', CODEX_THREAD_ID='thread-exec')
        out = self.run_env(env, 'active', 'recent video', stdio=server, ancestry=chain('codex exec under t3'))
        self.assertEqual((out['result'], out['host'], out['passed_over'], out['tool']), ('skipped', 'codex', ['t3'], None))
        self.assertNotIn('thread/name/set', [method for method, _ in server.calls])

    # 8. Markers inherited, no host among the ancestors, the whole chain read.
    def test_inherited_markers_with_no_host_ancestor_are_unsupported_and_write_nothing(self):
        cases = {'codex and antigravity markers in an app': (
                     self.codex_env(**self.antigravity_env(), **STALE_CODEX), 'app launched from a codex shell',
                     ['codex', 'antigravity']),
                 'desktop markers in an app': (self.desktop_env(), 'app launched from a claude desktop shell',
                                               ['claude-desktop', 'claude-cli']),
                 'one host only': (self.codex_env(**STALE_CODEX), 'app launched from a codex shell', ['codex'])}
        for case, (env, name, detected) in cases.items():
            with self.subTest(case=case):
                http, stdio = FakeHttp(title=''), NoHostProcess()
                self.desktop_record('Desktop work', 'auto', cliSessionId='sess-own')
                out = self.run_env(env, 'active', 'recent video', http=http, stdio=stdio, ancestry=chain(name))
                self.assertEqual((out['result'], out['host'], out['passed_over']), ('unsupported', None, detected))
                self.assertIn('inherited', out['reason'])
                self.assert_nothing_written(out, http, stdio)

    # 9. Ancestry unreadable: environment order, only where the first host carries the others' markers.
    def test_unreadable_ancestry_uses_the_first_host_only_when_it_embeds_the_others(self):
        stdio = NoHostProcess()
        out = self.run_env(self.codex_env(T3CODE_THREAD_ID='thr-1'), 'active', 'recent video', stdio=stdio)
        self.assertEqual((out['result'], out['host'], out['passed_over'], stdio.opened), ('use_host_tool', 't3', ['codex'], []))
        out = self.run_env(self.desktop_env(), 'active', 'recent video')
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('use_host_tool', 'claude-desktop', ['claude-cli']))

    def test_unreadable_ancestry_with_markers_of_unrelated_hosts_leaves_the_title_alone(self):
        cases = {'antigravity and codex': (self.codex_env(**self.antigravity_env(), **STALE_CODEX), ['codex', 'antigravity']),
                 'codex and claude cli': (self.codex_env(**self.claude_env(), CODEX_THREAD_ID='thread-top'), ['codex', 'claude-cli']),
                 't3, codex and antigravity': (self.codex_env(**self.antigravity_env(), T3CODE_THREAD_ID='thr-1'),
                                               ['t3', 'codex', 'antigravity'])}
        for case, (env, detected) in cases.items():
            with self.subTest(case=case):
                http, stdio = FakeHttp(title=''), NoHostProcess()
                out = self.run_env(env, 'active', 'recent video', http=http, stdio=stdio)
                self.assertEqual((out['result'], out['host'], out['passed_over']), ('unsupported', None, detected))
                self.assertTrue(out['reason'])
                self.assertNotIn('inherited', out['reason'])               # it cannot know they were inherited
                self.assert_nothing_written(out, http, stdio)

    def test_unreadable_ancestry_with_one_host_works_as_before(self):
        http = FakeHttp(title='')
        out = self.run_env(self.antigravity_env(), 'active', 'recent video', http=http)
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('applied', 'antigravity', []))
        server = FakeAppServer({'id': 'thread-cx', 'originator': 'codex_cli_rs', 'name': ''})
        out = self.run_env(self.codex_env(), 'active', 'recent video', stdio=server)
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('applied', 'codex', []))

    # 10. A partial chain: a host found counts; none found falls back to the unreadable rule.
    def test_a_partial_chain_with_a_host_found_chooses_it(self):
        http, stdio = FakeHttp(title=''), NoHostProcess()
        env = self.codex_env(**self.antigravity_env(), **STALE_CODEX)
        out = self.run_env(env, 'active', 'recent video', http=http, stdio=stdio, ancestry=chain_of(zsh(), AG_LS, complete=False))
        self.assertEqual((out['result'], out['host'], out['passed_over'], stdio.opened), ('applied', 'antigravity', ['codex'], []))

    def test_a_partial_chain_with_no_host_found_follows_the_unreadable_rule(self):
        partial = chain_of(zsh(), zsh(), complete=False)
        http, stdio = FakeHttp(title=''), NoHostProcess()
        out = self.run_env(self.codex_env(**self.antigravity_env(), **STALE_CODEX), 'active', 'recent video',
                           http=http, stdio=stdio, ancestry=partial)
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('unsupported', None, ['codex', 'antigravity']))
        self.assertNotIn('inherited', out['reason'])
        self.assert_nothing_written(out, http, stdio)
        out = self.run_env(self.codex_env(T3CODE_THREAD_ID='thr-1'), 'active', 'recent video', ancestry=partial)
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('use_host_tool', 't3', ['codex']))
        http = FakeHttp(title='')
        out = self.run_env(self.antigravity_env(), 'active', 'recent video', http=http, ancestry=partial)
        self.assertEqual((out['result'], out['host'], out['passed_over']), ('applied', 'antigravity', []))


class ChooseTests(AncestryFixtures):
    """`choose(adapters, env, ctx)` with stand-in adapters: nearest wins, ties by order, the unreadable rule."""

    class Stub:
        def __init__(self, name, detected=True, at=None, embeds=()):
            self.name, self.detected, self.at, self.embeds = name, detected, at, tuple(embeds)
            self.seen = []

        def detect(self, env):
            return self.detected

        def runs(self, chain):
            self.seen.append(chain)
            return self.at

    class NoRuns:
        embeds = ()

        def __init__(self, name):
            self.name = name

        def detect(self, env):
            return True

    def choose(self, adapters, ancestry):
        chosen, passed_over, outcome = st.choose(adapters, {}, st.Context(env={}, home=self.home, ancestry=ancestry))
        return (chosen.name if chosen else None), passed_over, outcome

    FULL = staticmethod(chain_of(zsh(), zsh(), zsh(), zsh(), LAUNCHD))

    def test_the_nearest_host_wins_whatever_the_adapter_order(self):
        a, b, c = self.Stub('a', at=3), self.Stub('b', at=1), self.Stub('c', detected=False, at=0)
        self.assertEqual(self.choose([a, b, c], self.FULL), ('b', ['a'], 'chosen'))
        self.assertEqual(self.choose([b, a, c], self.FULL), ('b', ['a'], 'chosen'))
        self.assertEqual(b.seen[0], self.FULL()[0])                       # runs() is given the chain itself

    def test_a_tie_goes_to_the_earlier_adapter(self):
        first, second = self.Stub('first', at=2), self.Stub('second', at=2)
        self.assertEqual(self.choose([first, second], self.FULL), ('first', ['second'], 'chosen'))
        self.assertEqual(self.choose([second, first], self.FULL), ('second', ['first'], 'chosen'))

    def test_index_zero_is_a_real_match(self):
        near, far = self.Stub('near', at=0), self.Stub('far', at=4)
        self.assertEqual(self.choose([far, near], self.FULL), ('near', ['far'], 'chosen'))

    def test_an_adapter_without_runs_is_never_chosen_from_a_readable_chain(self):
        self.assertEqual(self.choose([self.NoRuns('plain')], self.FULL), (None, ['plain'], 'inherited'))
        self.assertEqual(self.choose([self.NoRuns('plain'), self.Stub('real', at=3)], self.FULL), ('real', ['plain'], 'chosen'))
        # Unreadable: it can be chosen by the environment order.
        self.assertEqual(self.choose([self.NoRuns('plain')], unreadable), ('plain', [], 'chosen'))

    def test_a_complete_chain_with_no_detected_host_running_is_inherited(self):
        a, b = self.Stub('a'), self.Stub('b')
        self.assertEqual(self.choose([a, b], self.FULL), (None, ['a', 'b'], 'inherited'))

    def test_unreadable_or_partial_without_a_match_uses_embeds(self):
        for ancestry in (unreadable, chain_of(zsh(), complete=False)):
            with self.subTest(partial=ancestry is not unreadable):
                outer, inner = self.Stub('outer', embeds=('inner',)), self.Stub('inner')
                self.assertEqual(self.choose([outer, inner], ancestry), ('outer', ['inner'], 'chosen'))
                # embeds is one-way: the first host must carry the others.
                self.assertEqual(self.choose([inner, outer], ancestry), (None, ['inner', 'outer'], 'ambiguous'))
                stranger = self.Stub('stranger')
                self.assertEqual(self.choose([outer, inner, stranger], ancestry),
                                 (None, ['outer', 'inner', 'stranger'], 'ambiguous'))
                self.assertEqual(self.choose([self.Stub('alone')], ancestry), ('alone', [], 'chosen'))

    def test_the_shipped_adapters_declare_what_they_embed(self):
        embeds = {adapter.name: sorted(getattr(adapter, 'embeds', ())) for adapter in hosts.load()}
        self.assertEqual(embeds, {'t3': ['claude-cli', 'claude-desktop', 'codex'], 'codex': [],
                                  'antigravity': [], 'claude-desktop': ['claude-cli'], 'claude-cli': []})
        self.assertTrue(all(callable(getattr(adapter, 'runs', None)) for adapter in hosts.load()))


class SignatureTests(AncestryFixtures):
    """Spec case 12 and the positive signatures: each adapter's runs(chain) on realistic chains."""

    def runs(self, name, procs):
        return self.adapter(name).runs(list(procs))

    def test_each_host_finds_its_own_process(self):
        cases = {('antigravity', 'antigravity desktop shell'): 1, ('antigravity', 'agy shell'): 1,
                 ('antigravity', 'codex exec under antigravity'): 3,
                 ('codex', 'codex exec under antigravity'): 1, ('codex', 'codex desktop shell'): 1,
                 ('codex', 'codex cli behind an npm shim'): 1, ('codex', 't3 over codex'): 1,
                 ('claude-cli', 'claude daemon shell'): 1, ('claude-cli', 'claude npm cli shell'): 1,
                 ('claude-cli', 'claude desktop own shell'): 1, ('claude-cli', 'claude -p under claude desktop'): 1,
                 ('claude-desktop', 'claude desktop own shell'): 1,
                 ('t3', 't3 over codex'): 1, ('t3', 't3 over claude'): 1, ('t3', 'codex exec under t3'): 3}
        for (name, chain_name), index in cases.items():
            with self.subTest(host=name, chain=chain_name):
                self.assertEqual(self.runs(name, CHAINS[chain_name]), index)

    def test_hosts_absent_from_a_chain_are_not_found(self):
        cases = {'antigravity': ('claude daemon shell', 'codex desktop shell', 'app launched from a codex shell'),
                 'codex': ('antigravity desktop shell', 'claude daemon shell', 'claude desktop own shell',
                           'app launched from a codex shell'),
                 'claude-cli': ('antigravity desktop shell', 'codex desktop shell', 'app launched from a claude desktop shell'),
                 'claude-desktop': ('claude daemon shell', 'claude -p under codex cli', 'claude npm cli shell'),
                 't3': ('codex desktop shell', 'codex cli behind an npm shim', 'claude desktop own shell')}
        for name, chain_names in cases.items():
            for chain_name in chain_names:
                with self.subTest(host=name, chain=chain_name):
                    self.assertIsNone(self.runs(name, CHAINS[chain_name]))

    def test_a_language_server_without_antigravity_is_not_antigravity(self):
        other = HOME + '/.vscode/extensions/codeium.codeium-1.12.0/dist/7a1b/language_server_macos_arm'
        for server in (proc('language_server_macos_arm', other, other, '--ide_name', 'vscode', '--manager_dir', '/tmp/m'),
                       proc('language_server', '/opt/tools/bin/language_server', '/opt/tools/bin/language_server', '--stdio')):
            with self.subTest(path=server.path):
                code = proc('Code Helper (Plugin)', '/Applications/Visual Studio Code.app/Contents/Frameworks/Code Helper (Plugin).app'
                                                    '/Contents/MacOS/Code Helper (Plugin)')
                self.assertIsNone(self.runs('antigravity', [zsh(), server, code, LAUNCHD]))
        # Antigravity in the arguments alone is enough.
        moved = proc('language_server', '/opt/ls/language_server', '/opt/ls/language_server', '--override_ide_name', 'Antigravity')
        self.assertEqual(self.runs('antigravity', [zsh(), moved, LAUNCHD]), 1)

    def test_a_claude_app_ancestor_without_an_engine_is_not_claude_desktop(self):
        self.assertIsNone(self.runs('claude-desktop', CHAINS['claude desktop terminal panel']))
        out = self.run_env(self.desktop_env(), 'active', 'recent video', ancestry=chain('claude desktop terminal panel'))
        self.assertEqual((out['result'], out['host']), ('unsupported', None))
        self.assertIn('inherited', out['reason'])

    def test_a_disclaimer_outside_claude_app_is_not_claude_desktop(self):
        stray = proc('disclaimer', HOME + '/bin/disclaimer', HOME + '/bin/disclaimer', '--pgroup', '--', ENGINE_PATH)
        procs = [zsh(), DESKTOP_ENGINE, stray, zsh('-l'), LOGIN, TERMINAL, LAUNCHD]
        self.assertIsNone(self.runs('claude-desktop', procs))
        self.assertEqual(self.runs('claude-cli', procs), 1)

    def test_desktop_looks_only_at_the_nearest_engine(self):
        # A child `claude -p` under a desktop engine: the nearest engine's parent is a shell.
        self.assertIsNone(self.runs('claude-desktop', CHAINS['claude -p under claude desktop']))

    def test_t3_needs_the_backend_as_the_engines_parent(self):
        procs = [zsh(), CODEX_TUI, zsh('-l'), T3_BACKEND, LAUNCHD]           # a terminal shell inside T3, not its engine
        self.assertIsNone(self.runs('t3', procs))
        self.assertEqual(self.runs('codex', procs), 1)
        linux_backend = proc('t3code', '/opt/t3code/t3code', '/opt/t3code/t3code', '/opt/t3code/resources/backend/main.js')
        self.assertEqual(self.runs('t3', [zsh(), T3_CODEX, linux_backend, Proc(1, 'systemd', '/usr/lib/systemd/systemd', [])]), 1)

    def test_codex_release_binaries_and_the_code_mode_host_count_as_codex(self):
        release = HOME + '/.cache/codex/codex-aarch64-apple-darwin'
        for item in (proc('codex-aarch64-ap', release, release, 'exec', 'check'), proc('', release, release),
                     proc('codex-aarch64-ap', '', 'codex'), CODEX_CODE_MODE):
            with self.subTest(name=item.name, path=item.path):
                self.assertTrue(anc.is_codex(item))
        for item in (proc('codexer', '/usr/local/bin/codexer'), proc('node', '/usr/bin/node', 'node', 'codex.js'),
                     proc('mycodex', '/opt/mycodex')):
            with self.subTest(name=item.name, path=item.path):
                self.assertFalse(anc.is_codex(item))

    def test_t3_backend_is_matched_by_path_or_its_first_two_arguments_only(self):
        self.assertTrue(anc.is_t3_backend(T3_BACKEND))
        self.assertTrue(anc.is_t3_backend(proc('t3code', '/opt/t3code/t3code')))
        self.assertTrue(anc.is_t3_backend(Proc(9, 'electron', '', ['electron', '/opt/T3Code/resources/backend.js'])))
        self.assertTrue(anc.is_t3_backend(Proc(9, 'node', '', ['/opt/t3code/node'])))
        self.assertFalse(anc.is_t3_backend(Proc(9, 'zsh', '/bin/zsh', ['/bin/zsh', '-c', 'cd ~/code/t3code && make'])))
        self.assertFalse(anc.is_t3_backend(Proc(9, 'node', '/usr/bin/node',
                                                ['node', '/srv/app/main.js', '--project', HOME + '/code/t3code-fork'])))
        # A shell started inside a t3code folder, between an engine and its real parent, is not T3.
        shell = Proc(9, 'zsh', '/bin/zsh', ['/bin/zsh', '-c', 'codex exec --cd ' + HOME + '/code/t3code check'])
        self.assertIsNone(self.adapter('t3').runs([zsh(), CODEX_EXEC, shell, zsh('-l'), LOGIN, TERMINAL, LAUNCHD]))

    def test_runs_on_an_empty_chain_finds_nothing(self):
        for adapter in hosts.load():
            with self.subTest(host=adapter.name):
                self.assertIsNone(adapter.runs([]))


class AntigravitySubagentGuardTests(AncestryFixtures):
    """Spec case 11: GetConversation's metadata marks a subagent's conversation."""

    def test_a_subagent_conversation_is_skipped_and_a_top_level_one_proceeds(self):
        cases = {'parent set': ({'parentConversationId': 'conv-parent', 'rootConversationId': 'conv-parent'}, False),
                 'parent alone': ({'parentConversationId': 'conv-parent'}, False),
                 'root is another conversation': ({'rootConversationId': 'conv-root'}, False),
                 'root is this conversation': ({'rootConversationId': 'conv-ag'}, True),
                 'empty parent and root': ({'parentConversationId': '', 'rootConversationId': ''}, True),
                 'other metadata only': ({'createTime': '2026-12-13T06:20:00Z', 'projectId': 'p-1'}, True),
                 'no metadata': (None, True)}
        for case, (metadata, proceeds) in cases.items():
            with self.subTest(case=case):
                shutil.rmtree(self.root / '.session-title', ignore_errors=True)
                http = FakeHttp(title='', metadata=metadata)
                out = self.run_env(self.antigravity_env(), 'active', 'recent video', http=http,
                                   ancestry=chain('antigravity desktop shell'))
                methods = [call[0].rsplit('/', 1)[1] for call in http.calls]
                if proceeds:
                    self.assertEqual((out['result'], methods), ('applied', ['GetConversation', 'UpdateConversation']))
                else:
                    self.assertEqual((out['result'], out['title'], methods), ('skipped', None, ['GetConversation']))
                    self.assertIn('subagent', out['reason'].lower())
                    self.assertFalse((self.root / '.session-title/ledger.json').exists())
                self.assertNotIn(self.TOKEN, json.dumps(out))

    def test_the_not_found_path_still_skips(self):
        http = FakeHttp(fail='HTTP 404')
        out = self.run_env(self.antigravity_env(), 'active', 'recent video', http=http, ancestry=chain('antigravity desktop shell'))
        self.assertEqual((out['result'], out['host']), ('skipped', 'antigravity'))


class ProbeAndOutputTests(AncestryFixtures):
    """Spec case 14: `set` always carries passed_over; probe reports ancestry, detected and passed_over."""

    def probe(self, env, ancestry):
        ctx = st.Context(env=env, home=self.home, http=self.no_http, stdio=self.no_stdio, ancestry=ancestry)
        out = st.run_probe(self.root, ctx)
        for key in ('ancestry', 'detected', 'passed_over', 'host'):
            self.assertIn(key, out)
        self.assertIsInstance(out['detected'], list)
        self.assertIsInstance(out['passed_over'], list)
        return out

    def test_probe_reports_the_chain_state_detected_hosts_and_the_choice(self):
        env = self.codex_env(**self.antigravity_env(), **STALE_CODEX)
        cases = {'read': (chain('antigravity desktop shell'), 'antigravity', ['codex']),
                 'partial': (chain_of(zsh(), AG_LS, complete=False), 'antigravity', ['codex']),
                 'unreadable': (unreadable, None, ['codex', 'antigravity'])}
        for state, (ancestry, host, passed_over) in cases.items():
            with self.subTest(ancestry=state):
                out = self.probe(env, ancestry)
                self.assertEqual((out['ancestry'], out['detected'], out['host'], out['passed_over']),
                                 (state, ['codex', 'antigravity'], host, passed_over))
        out = self.probe(self.codex_env(**STALE_CODEX), chain('app launched from a codex shell'))
        self.assertEqual((out['ancestry'], out['detected'], out['host'], out['passed_over']), ('read', ['codex'], None, ['codex']))
        out = self.probe({'TERM': 'xterm'}, chain('app launched from a codex shell'))
        self.assertEqual((out['detected'], out['host'], out['passed_over']), ([], None, []))
        self.assertFalse((self.root / '.session-title').exists())          # probe writes nothing

    def test_probe_prints_no_process_details(self):
        env = self.codex_env(**self.antigravity_env(), **STALE_CODEX)
        text = json.dumps(self.probe(env, chain('antigravity desktop shell')))
        for leak in ('/Applications/', '--override_ide_name', 'language_server', HOME):
            self.assertNotIn(leak, text)

    def test_set_carries_passed_over_on_every_path(self):
        (self.root / 'config.json').write_text(json.dumps({'schema': 1, 'session_title': {'enabled': False}}))
        self.assertEqual(self.run_env(self.codex_env(), 'active', 'x')['passed_over'], [])          # off
        (self.root / 'config.json').write_text('{broken')
        self.assertEqual(self.run_env(self.codex_env(), 'active', 'x')['passed_over'], [])          # unreadable config
        (self.root / 'config.json').unlink()
        self.assertEqual(self.run_env({'TERM': 'xterm'}, 'active', 'x')['passed_over'], [])          # no host
        with unittest.mock.patch.object(hosts, 'load', side_effect=HostError('session_title_host_codex (SyntaxError)')):
            self.assertEqual(self.run_env(self.codex_env(), 'active', 'x')['passed_over'], [])      # adapters broken


class AncestryReaderTests(unittest.TestCase):
    """Spec case 13: the reader itself."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.proc = Path(self.temp.name)

    def fake(self, pid, ppid, comm, exe=None, cmdline=None, stat_name=None):
        """One /proc/<pid> folder: stat (with the name in parentheses), comm, an exe link and cmdline."""
        folder = self.proc / str(pid)
        folder.mkdir()
        (folder / 'stat').write_text('%d (%s) S %d %d %d 0 -1 4194560 1234 0 0 0 5 3 0 0 20 0 1 0 100 1000 200\n'
                                     % (pid, stat_name if stat_name is not None else comm, ppid, pid, pid))
        if comm is not None:
            (folder / 'comm').write_text(comm + '\n')
        if exe:
            os.symlink(exe, folder / 'exe')
        if cmdline is not None:
            (folder / 'cmdline').write_bytes(b''.join(arg.encode() + b'\0' for arg in cmdline))

    def read(self, pid=500):
        return anc.read(pid=pid, proc_root=str(self.proc), platform='linux')

    def test_linux_proc_parsing(self):
        self.fake(500, 400, 'python3', '/usr/bin/python3.12', ['python3', '.director/session_title.py', 'set'])
        self.fake(400, 300, 'zsh', '/usr/bin/zsh', ['/bin/zsh', '-c', 'python3 .director/session_title.py set'])
        # A name with spaces and parentheses, and one that looks like more stat fields: the parent comes after the last ")".
        self.fake(300, 250, 'Code Helper (Pl', '/opt/code/Code Helper (Plugin)', ['/opt/code/Code Helper (Plugin)', '--type=utility'],
                  stat_name='Code Helper (Plugin)')
        self.fake(250, 1, 'evil) S 999 (x', '/opt/evil', [], stat_name='evil) S 999 (x')
        self.fake(1, 0, 'systemd', None, ['/sbin/init', 'splash'])
        chain, complete = self.read()
        self.assertTrue(complete)
        self.assertEqual([p.pid for p in chain], [400, 300, 250, 1])         # the parent first, never the helper itself
        self.assertEqual(chain[0], Proc(400, 'zsh', '/usr/bin/zsh', ['/bin/zsh', '-c', 'python3 .director/session_title.py set']))
        self.assertEqual((chain[1].name, chain[1].path, chain[1].args),
                         ('Code Helper (Pl', '/opt/code/Code Helper (Plugin)', ['/opt/code/Code Helper (Plugin)', '--type=utility']))
        self.assertEqual((chain[2].name, chain[2].args), ('evil) S 999 (x', []))
        self.assertEqual((chain[3].name, chain[3].path, chain[3].args), ('systemd', '', ['/sbin/init', 'splash']))

    def test_linux_name_falls_back_to_stat_without_comm(self):
        self.fake(500, 400, 'python3')
        self.fake(400, 0, None, '/opt/t3/backend', ['backend'], stat_name='T3 Code (Beta)')
        chain, complete = self.read()
        self.assertEqual(([p.name for p in chain], complete), (['T3 Code (Beta)'], True))

    def test_a_loop_stops_the_walk(self):
        self.fake(500, 400, 'python3')
        self.fake(400, 300, 'zsh')
        self.fake(300, 400, 'zsh')                                          # 300's parent is 400 again
        chain, complete = self.read()
        self.assertEqual(([p.pid for p in chain], complete), ([400, 300], False))
        self.fake(600, 600, 'self-parent')
        self.assertEqual(self.read(pid=600), ([], False))

    def test_the_walk_stops_at_64_hops(self):
        self.fake(500, 1000, 'python3')
        for pid in range(1000, 1100):
            self.fake(pid, pid + 1, 'sh')
        chain, complete = self.read()
        self.assertEqual((len(chain), complete), (64, False))
        self.assertEqual([p.pid for p in chain], list(range(1000, 1064)))

    def test_a_walk_that_fails_part_way_keeps_what_it_read(self):
        self.fake(500, 400, 'python3')
        self.fake(400, 300, 'zsh')                                          # 300 is gone
        self.assertEqual([(p.pid, complete) for chain, complete in [self.read()] for p in chain], [(400, False)])
        (self.proc / '400' / 'stat').write_text('garbage without a parent')
        self.assertEqual(self.read(), ([], False))

    def test_unreadable_systems_and_starts_give_none(self):
        self.assertEqual(self.read(), (None, False))                         # no /proc/500 at all
        self.assertEqual(anc.read(pid=500, proc_root=str(self.proc / 'missing'), platform='linux'), (None, False))
        self.fake(500, 400, 'python3')
        self.fake(400, 1, 'zsh')
        self.fake(1, 0, 'init')
        for platform in ('win32', 'cygwin', 'freebsd14'):
            with self.subTest(platform=platform):
                self.assertEqual(anc.read(pid=500, proc_root=str(self.proc), platform=platform), (None, False))
        self.assertEqual([p.pid for p in self.read()[0]], [400, 1])

    def test_a_process_shown_without_path_or_arguments_makes_the_chain_partial(self):
        # As under a sandbox that shows parent links but hides the rest: a host could be hiding there.
        records = {500: (400, 'python3', '/usr/bin/python3', ['python3']), 400: (300, 'zsh', '/bin/zsh', ['zsh']),
                   300: (1, 'hidden', '', []), 1: (0, 'launchd', '/sbin/launchd', ['/sbin/launchd'])}
        chain, complete = anc.walk(500, records.get)
        self.assertEqual(([p.pid for p in chain], complete), ([400, 300, 1], False))
        # PID 1 itself shown bare (its path is often refused) still completes the walk.
        records.update({300: (1, 'zsh', '/bin/zsh', []), 1: (0, 'launchd', '', [])})
        self.assertEqual(anc.walk(500, records.get)[1], True)
        # A path alone or arguments alone is enough.
        records.update({300: (1, 'node', '', ['node', 'server.js'])})
        self.assertEqual(anc.walk(500, records.get)[1], True)
        # A bare process above which PID 1 cannot be read, or whose parent is 0, still leaves the chain partial.
        bare = {500: (400, 'python3', '/usr/bin/python3', ['python3']), 400: (1, 'hidden', '', [])}
        self.assertEqual(anc.walk(500, bare.get), ([Proc(400, 'hidden', '', [])], False))
        bare[400] = (0, 'hidden', '', [])
        self.assertEqual(anc.walk(500, bare.get), ([Proc(400, 'hidden', '', [])], False))

    @staticmethod
    def procargs(argc, exe, args, env=(), padding=3):
        return (argc.to_bytes(4, sys.byteorder, signed=True) + exe.encode() + b'\0' * (1 + padding)
                + b''.join(a.encode() + b'\0' for a in args) + b''.join(e.encode() + b'\0' for e in env))

    def test_procargs_keeps_argv_and_never_the_environment(self):
        env = ('HOME=/home/u', 'SLACK_BOT_TOKEN=xoxb-FAKE-4242', 'CODEX_THREAD_ID=thread-stale', 'PATH=/usr/bin:/bin')
        raw = self.procargs(4, '/bin/zsh', ['/bin/zsh', '', '-c', 'echo hi'], env)
        self.assertEqual(anc.parse_procargs(raw), ('/bin/zsh', ['/bin/zsh', '', '-c', 'echo hi']))
        for argc in (0, 1, 2):
            with self.subTest(argc=argc):
                exe, argv = anc.parse_procargs(self.procargs(argc, '/bin/zsh', ['/bin/zsh', '', '-c', 'echo hi'][:argc], env))
                self.assertEqual(argv, ['/bin/zsh', '', '-c', 'echo hi'][:argc])
                self.assertFalse(set(argv) & set(env))
        # A count larger than the strings present (a truncated reply) still answers without an error.
        exe, argv = anc.parse_procargs(self.procargs(3, '/bin/zsh', ['/bin/zsh']))
        self.assertEqual((exe, argv[:1]), ('/bin/zsh', ['/bin/zsh']))
        self.assertFalse(set(argv) & set(env))

    def test_procargs_short_or_odd_buffers_answer_empty(self):
        for raw in (b'', b'\x01', b'\x01\x00\x00', (2).to_bytes(4, sys.byteorder), (-1).to_bytes(4, sys.byteorder, signed=True)):
            with self.subTest(raw=raw):
                self.assertEqual(anc.parse_procargs(raw), ('', []))
        exe, argv = anc.parse_procargs((-1).to_bytes(4, sys.byteorder, signed=True) + b'/bin/zsh\0\0zsh\0HOME=/x\0')
        self.assertEqual(argv, [])                                          # a negative count takes nothing

    def test_kinfo_fields_reads_parent_and_name_at_their_offsets(self):
        raw = bytearray(648)
        raw[560:564] = (4242).to_bytes(4, sys.byteorder, signed=True)
        raw[243:243 + 9] = b'language_'                                     # p_comm is 17 bytes, NUL-terminated
        raw[243 + 9:243 + 17] = b'server\0\0'
        self.assertEqual(anc.kinfo_fields(bytes(raw)), (4242, 'language_server'))
        full = bytearray(raw)
        full[243:260] = b'0123456789abcdefX'                                # no NUL inside the field: 17 bytes at most
        self.assertEqual(anc.kinfo_fields(bytes(full))[1], '0123456789abcdefX')
        for size in (0, 492, 647, 649, 1024):                               # any other size is an unknown layout
            with self.subTest(size=size):
                self.assertIsNone(anc.kinfo_fields(bytes(size)))

    @unittest.skipUnless(sys.platform == 'darwin', 'the macOS reader checks its struct layout against this process')
    def test_the_macos_reader_refuses_a_layout_that_misreads_its_own_parent(self):
        # If the struct offsets were wrong for this system, our own parent as read would not be the one the OS reports;
        # the reader must then answer unreadable rather than walk a chain of misread records.
        if anc.read()[0] is None:
            self.skipTest('the process chain cannot be read here')
        with unittest.mock.patch.object(anc, 'kinfo_fields', lambda raw: (0, 'misread') if len(raw) == 648 else None):
            self.assertEqual(anc.read(), (None, False))

    @unittest.skipUnless(sys.platform == 'darwin', 'the macOS reader reads KERN_PROCARGS2')
    def test_the_macos_reader_keeps_no_environment_string_of_a_real_parent(self):
        # A parent with a known environment value starts a child that reads its own chain: the parent's entry must hold
        # its argv only, never `NAME=value` strings from its environment.
        canary = 'QUAIL_ENV_CANARY=canary-%d-%d' % (os.getpid(), time.monotonic_ns())
        child = ('import json,sys; sys.path.insert(0, sys.argv[1]); import session_title_ancestry as a; '
                 'chain, complete = a.read(); print(json.dumps(None if chain is None else '
                 '[chain[0].pid, chain[0].args, [p.args for p in chain]]))')
        parent = 'import subprocess,sys; sys.exit(subprocess.run([sys.executable, "-B", "-c", sys.argv[1], sys.argv[2]]).returncode)'
        env = {**os.environ, canary.split('=', 1)[0]: canary.split('=', 1)[1]}
        result = subprocess.run([sys.executable, '-B', '-c', parent, child, str(PAYLOAD)], capture_output=True, text=True,
                                env=env, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        found = json.loads(result.stdout)
        if found is None or not found[1]:
            self.skipTest('the process chain or its arguments could not be read here')
        self.assertIn('-c', found[1])
        self.assertEqual(found[1][-1], str(PAYLOAD))                       # argv ends at its last argument
        environment = {'%s=%s' % item for item in env.items()}
        for args in found[2]:
            self.assertFalse(environment & set(args), args)
        self.assertNotIn(canary, json.dumps(found))

    def test_the_real_reader_answers_without_raising(self):
        chain, complete = st.Context(env={}).ancestry()
        self.assertIsInstance(complete, bool)
        if chain is None:
            self.assertFalse(complete)
            return
        self.assertIsInstance(chain, list)                                 # empty when run as PID 1 or the parent is unreadable
        self.assertLessEqual(len(chain), 64)
        if chain:
            self.assertEqual(chain[0].pid, os.getppid())                  # it starts at the caller's parent
        self.assertNotIn(os.getpid(), [p.pid for p in chain])
        for item in chain:
            self.assertIsInstance(item, Proc)
            self.assertIsInstance(item.pid, int)
            self.assertIsInstance(item.name, str)
            self.assertIsInstance(item.path, str)
            self.assertIsInstance(item.args, list)
            self.assertTrue(all(isinstance(arg, str) for arg in item.args))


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
              'adapter broken': ('session_title_host_antigravity.py', 'raise RuntimeError("broken")\n'),
              'ancestry module missing': ('session_title_ancestry.py', None),
              'ancestry module broken': ('session_title_ancestry.py', 'raise RuntimeError("broken")\n')}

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

    def test_the_card_tells_the_user_about_a_subagents_or_childs_skip_and_otherwise_skips_quietly(self):
        # Spec case 15 (3.24): a skip is quiet, unless its reason says it is a subagent's or child's run while the
        # reader is a Director in its own conversation.
        card = flat(CARD.read_text())
        self.assertIn('- `applied` or `off`: nothing more.', card)
        self.assertIn('- `skipped`: nothing more, unless its `reason` says this is a subagent\'s or child\'s run while you are '
                      'a Director in your own conversation; then tell the user in one plain line, quoting the reason.', card)
        self.assertNotIn('`applied`, `skipped` or `off`', card)
        self.assertIn('Apart from that `skipped` case, when nothing works, skip quietly;', card)
        self.assertEqual(card.count('skip quietly'), 1)

    def test_the_card_documents_all_four_states_first_contact_ownership_and_worktree_ledger(self):
        card = flat(CARD.read_text())
        self.assertIn('set --state active|waiting|action|done --title "short task name"', card)
        self.assertIn('- **active**:', card)
        self.assertIn('- **waiting**: a turn ends blocked on a ❓ question or decision', card)
        self.assertIn('- **action**: a turn ends blocked on a 🖐️ action only the user can take', card)
        self.assertIn('- **done**: this conversation\'s requests are reconciled, or this turn leaves no hold in this conversation', card)
        self.assertIn('A linked Git worktree shares the main checkout\'s `.director/.session-title/` when present.', card)
        self.assertIn('Where a host records no title author, an unmarked title on first contact counts as host-generated', card)
        self.assertIn('after first contact, any change outside the ledger counts as the user\'s', card)
        self.assertIn('already carries an animal without a ledger entry or when the ledger is unreadable', card)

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
        entry_323 = migrations[migrations.index('## From before 3.23'):].split('\n## ', 1)[0]
        entry_328 = migrations[migrations.index('## From before 3.28'):].split('\n## ', 1)[0]
        texts = {'card': CARD.read_text(), 'block row': block_row[0],
                 'migration entry 3.23': entry_323, 'migration entry 3.28': entry_328}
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
