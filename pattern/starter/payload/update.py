#!/usr/bin/env python3
"""Plan and apply a Director Pattern update: the swap in UPDATES.md, done mechanically.

The incoming revision is data. This installed copy reads the staged source's manifest,
hashes, migration notes, block and payload bytes, and never imports or runs a file from
it. It never edits LOCAL.md, other project-owned files, the request store or Git, nor
the project section except for one change listed in the plan's `section_changes`: a
`--receipt` path on the section's Check command or Update check line becomes
.director/install.json, every other byte of the line kept. Python 3.10+, standard
library, macOS/Linux.

    python3 .director/update.py plan  --source STAGED [--pin SHA] [--text]
    python3 .director/update.py apply --source STAGED [--pin SHA] --plan-sha256 HASH [--allow-...]

Exit codes: 0 clean plan, or applied and checked; 1 plan not clean; 2 input error, nothing
changed; 3 apply refused, nothing changed; 4 check failed and the update was restored;
5 failed and the restore left files someone else changed (see restore.left); 6 apply
stopped by an error or interruption and the update was restored; 7 the restore itself
failed (restore by hand from the backup's UPDATE-BACKUP.json).
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

TOOL = 'director-update'
SCHEMA = 1
CANONICAL = 'https://github.com/bladnman/director_pattern'
STANDARD = ('<!-- director-starter:2 -->', '<!-- /director-starter:2 -->')
HOOKS = {('director-starter:2', '/director-starter:2'), ('director-pattern:start', 'director-pattern:end')}
SECTION = {('director-project', '/director-project')}
STORE_FILES = ('requests.py', 'request_store.py', 'API.md', 'RECORDS.md', 'TOOLING.md')
# Only these are ever held; a file the check hashes, and this tool, never are.
HOLDABLE = STORE_FILES + ('canonical_learning.py', 'update_check.py')
BUNDLED_PY = {'.director/requests.py', '.director/request_store.py', 'requests.py', 'request_store.py'}
LABELS = {'check': r'Check commands?', 'store': r'Request stores?', 'learning': r'Learning commands?',
          'update_check': r'Update[- ]check(?: commands?)?'}
TRACKERS = ('.team', '.program', '.producer', 'requests')
SKIP_DIRS = {'.git', '.hg', '.svn', 'node_modules', 'bower_components', 'vendor', '__pycache__', '.venv', 'venv',
             '.tox', '.mypy_cache', '.pytest_cache', '.ruff_cache', '.cache', '.next', '.nuxt', '.gradle', 'Pods',
             'DerivedData', '.build'}
RECORD_AREAS = ('.director/receipts/', '.director/requests/', '.director/sources/', '.director/install.json')
RECORD = '.director/install.json'
SECTION_KEYS = {'check': 'Check command', 'update_check': 'Update check'}
SETUP_KIND = 'generated-instance-technical-setup'   # a generated project's setup receipt
MIGRATION_KEYS = {'heading', 'before', 'layout', 'mechanical', 'published_hashes_only', 'removes'}
MAX_FILE = 4_000_000
MAX_SCAN_FILE = 512_000_000   # a text file past this is not searched, and the search is incomplete
MAX_SCAN_FILES = 200_000
OK, NOT_CLEAN, ERROR, REFUSED, RESTORED, RESTORE_INCOMPLETE, STOPPED, RESTORE_FAILED = 0, 1, 2, 3, 4, 5, 6, 7
MANIFEST_KEYS = {'format', 'starter_version', 'starter_revision', 'state_schema', 'state_format', 'payload', 'seed',
                 'removed', 'migrations'}
# Each reason that keeps a plan from being clean, and the apply flag that accepts it (None: apply refuses).
GATES = {'set-aside': 'allow_set_aside', 'left-in-place': 'allow_set_aside', 'migration-judgment': 'allow_judgment', 'migration-undeclared': 'allow_judgment',
         'override-used': 'allow_judgment', 'setup-receipt': 'allow_judgment', 'start-route': None, 'tool-outdated': None, 'startup-files': 'allow_judgment', 'older-incoming': 'allow_judgment',
         'dependency-hits': 'allow_dependency_hits', 'dependency-search-incomplete': 'allow_dependency_hits',
         'source-unpublished': 'allow_unpublished',
         'store-change': None, 'held-reading-uncertain': None, 'check-record': None}


class Refusal(Exception):
    pass


def need(ok, message):
    if not ok:
        raise Refusal(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def revision_key(label):
    return tuple(int(part) for part in label.split('.'))


def is_revision(label):
    return isinstance(label, str) and re.fullmatch(r'\d+(\.\d+)*', label) is not None


def record_revision(record):
    """The starter_revision a record carries: its top-level field, otherwise its source's (a generated project's setup
    receipt and provenance record it there). None when neither is a revision."""
    if not isinstance(record, dict):
        return None
    if is_revision(record.get('starter_revision')):
        return record['starter_revision']
    source = record.get('source')
    return source['starter_revision'] if isinstance(source, dict) and is_revision(source.get('starter_revision')) else None


def read(path, limit=MAX_FILE):
    need(not path.is_symlink() and path.is_file(), 'missing or unsafe file: ' + str(path))
    data = path.read_bytes()
    need(len(data) <= limit, 'file exceeds read bound: ' + str(path))
    return data


def inside(base, relative):
    """A project-relative path with no '..' and no symlink between base and the file."""
    raw = Path(relative)
    need(not raw.is_absolute() and '..' not in raw.parts and str(raw) not in ('', '.'), 'unsafe path: ' + str(relative))
    path = base / raw
    for parent in (path, *path.parents):
        if parent == base:
            break
        need(not parent.is_symlink(), 'symlink in path: ' + str(relative))
    return path


def norm(value):
    value = value.strip().strip('`"\'')
    return value[2:] if value.startswith('./') else value


def relative_path(project, value):
    """A project-relative path; an absolute one must lie inside the project."""
    value = norm(value)
    if Path(value).is_absolute():
        resolved = Path(value).resolve()
        need(resolved.is_relative_to(project), 'path outside the project: ' + value)
        return resolved.relative_to(project).as_posix()
    return value


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


# ---- the staged source, read as data ----

def git_metadata(repo):
    """HEAD, canonical origin/main and origin URL from a staged checkout's .git files. Runs no git command."""
    dot = repo / '.git'
    try:
        if dot.is_file():
            match = re.match(r'gitdir:\s*(.+)', dot.read_text())
            gitdir = (repo / match[1].strip()).resolve() if match else None
        else:
            gitdir = dot if dot.is_dir() else None
        if gitdir is None:
            return None, None, None
        common = gitdir
        if (gitdir / 'commondir').is_file():
            common = (gitdir / (gitdir / 'commondir').read_text().strip()).resolve()

        def ref(name, depth=0):
            for base in (gitdir, common):
                loose = base / name
                if loose.is_file():
                    value = loose.read_text().strip()
                    if value.startswith('ref:') and depth < 3:
                        return ref(value[4:].strip(), depth + 1)
                    return value if re.fullmatch('[0-9a-f]{40}', value) else None
            packed = common / 'packed-refs'
            if packed.is_file():
                for line in packed.read_text().splitlines():
                    parts = line.split()
                    if len(parts) == 2 and parts[1] == name and re.fullmatch('[0-9a-f]{40}', parts[0]):
                        return parts[0]
            return None

        head = (gitdir / 'HEAD').read_text().strip()
        head_sha = head if re.fullmatch('[0-9a-f]{40}', head) else ref(head[4:].strip()) if head.startswith('ref:') else None
        url, section = None, None
        config = common / 'config'
        if config.is_file():
            for line in config.read_text().splitlines():
                stripped = line.strip()
                if stripped.startswith('['):
                    section = stripped
                elif section == '[remote "origin"]' and stripped.startswith('url'):
                    url = stripped.split('=', 1)[1].strip()
        return head_sha, ref('refs/remotes/origin/main'), url
    except (OSError, UnicodeError):
        return None, None, None


def git(repo, *args):
    """A read-only git query in the staged checkout, with its fsmonitor and hooks off, no optional locks, and no
    inherited GIT_* variable (inside a hook, GIT_DIR or GIT_INDEX_FILE would point it at another tree)."""
    env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
    return subprocess.run(['git', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', '-C', str(repo), *args],
                          capture_output=True, timeout=60, env=dict(env, GIT_OPTIONAL_LOCKS='0'))


def blob_id(data, length):
    header = b'blob %d\0' % len(data)
    return (hashlib.sha1 if length == 40 else hashlib.sha256)(header + data).hexdigest()


def publication(repo, starter, inputs, pin, head, origin_main):
    """Published only when the staged HEAD is the pin, every file the tool reads has the pin's blob, and the pin lies on
    the remote-tracking main, when one exists. The worktree is never asked whether it is clean: the bytes are compared."""
    if not pin:
        return False, 'no --pin: pass the full SHA swap step 1 resolved published main to'
    if head is None:
        return False, 'no Git metadata in the staged source, so the pin cannot be confirmed'
    try:
        prefix = starter.relative_to(repo).as_posix()
        listed = git(repo, 'ls-tree', '-r', '-z', pin, '--', prefix + '/')
        if listed.returncode:
            return False, 'git could not list the pinned tree'
        blobs = {}
        for line in listed.stdout.split(b'\0'):
            if line:
                meta, path = line.split(b'\t', 1)
                blobs[path.decode()] = meta.split()[2].decode()
        for relative, data in inputs.items():
            expected = blobs.get(prefix + '/' + relative)
            if expected is None or blob_id(data, len(expected)) != expected:
                return False, 'the staged checkout differs from the pinned commit at ' + relative
        if origin_main and git(repo, 'merge-base', '--is-ancestor', pin, origin_main).returncode:
            return False, 'the pin is not an ancestor of the staged remote-tracking main'
    except (OSError, subprocess.SubprocessError, ValueError, IndexError) as error:
        return False, 'git could not confirm the staged checkout: ' + str(error)[:200]
    return True, 'pinned; the files read match the pin' + ('' if origin_main else '; no remote-tracking main to compare')


def payload_name(name):
    """A flat file name, or cards/<name>.md: the only shapes installed under .director/."""
    parts = Path(name).parts if isinstance(name, str) else ()
    flat = len(parts) == 1 and parts[0] not in {'.', '..'} and Path(name).name == name
    card = len(parts) == 2 and parts[0] == 'cards' and parts[1].endswith('.md') and name == 'cards/' + parts[1]
    return flat or card


def load_source(value, pin):
    given = Path(value).absolute()
    if (given / 'pattern/starter/manifest.json').is_file():
        repo, starter = given, given / 'pattern/starter'
    elif (given / 'manifest.json').is_file() and (given / 'payload').is_dir():
        repo, starter = given.parent.parent, given
    else:
        raise Refusal('--source is not a staged Director Pattern checkout (no pattern/starter/manifest.json)')
    starter = starter.resolve()

    def own(relative):
        path = starter / relative
        need(not path.is_symlink() and path.resolve().is_relative_to(starter), 'unsafe source path: ' + relative)
        return read(path)

    manifest = json.loads(own('manifest.json'))
    need(manifest.get('format') == 'director-flat-starter' and manifest.get('starter_version') == 3,
         'incoming manifest is not a supported starter (format director-flat-starter, starter_version 3)')
    need(is_revision(manifest.get('starter_revision')), 'incoming manifest has no starter_revision')
    names = manifest.get('payload')
    need(isinstance(names, list) and names and len(names) == len(set(names)) and all(payload_name(n) for n in names),
         'incoming payload list is missing, duplicated or has a path shape this tool does not install')
    seeds = manifest.get('seed', [])
    need(isinstance(seeds, list) and set(seeds) <= set(names), 'incoming seed list is not part of the payload')
    removed = manifest.get('removed', [])
    need(isinstance(removed, list) and all(payload_name(n) for n in removed) and not set(removed) & set(names),
         'incoming removed list is unsafe or overlaps the payload')
    migrations = manifest.get('migrations', [])
    need(isinstance(migrations, list) and all(isinstance(m, dict) and isinstance(m.get('heading'), str) for m in migrations),
         'incoming migrations list is malformed')
    for entry in migrations:
        need(all(isinstance(entry[key], str) for key in ('before', 'layout') if key in entry) and
             all(isinstance(entry[key], bool) for key in ('mechanical', 'published_hashes_only') if key in entry) and
             ('removes' not in entry or (isinstance(entry['removes'], list) and
                                         all(isinstance(n, str) and payload_name(n) for n in entry['removes']))),
             'incoming migrations entry has a wrongly typed field: ' + entry['heading'][:120])
    hashes = json.loads(own('hashes.json'))
    need(hashes.get('schema_version') == 1 and isinstance(hashes.get('revisions'), dict), 'unsupported hashes.json')
    block = own('agents/block.md').decode('utf-8')
    need(block.startswith(STANDARD[0] + '\n') and block.endswith(STANDARD[1] + '\n'), 'malformed incoming block')
    notes = own('MIGRATIONS.md').decode('utf-8')
    payload = {name: own('payload/' + name) for name in names}
    head, origin_main, _ = git_metadata(repo)
    if pin is not None:
        need(re.fullmatch('[0-9a-f]{40}', pin) is not None, '--pin must be a full 40-character commit SHA')
        need(head is None or head == pin, 'the staged checkout is at %s, not the pinned %s' % (head, pin))
    inputs = {'manifest.json': own('manifest.json'), 'hashes.json': own('hashes.json'), 'agents/block.md': block.encode(),
              'MIGRATIONS.md': notes.encode(), **{'payload/' + name: data for name, data in payload.items()}}
    published, basis = publication(repo.resolve(), starter, inputs, pin, head, origin_main)
    resolved = pin or head
    unknown = sorted(set(manifest) - MANIFEST_KEYS)
    return {'path': str(given), 'repo': repo.resolve(), 'unknown_keys': unknown, 'manifest': manifest, 'hashes': hashes, 'block': block, 'notes': notes,
            'payload': payload, 'head': head, 'sha': resolved, 'published': published, 'basis': basis}


# ---- the project's marked text ----

def instruction_lines(text):
    """Lines with Markdown code examples blanked, as the startup check reads them."""
    lines, fence = [], None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r' {0,3}' + re.escape(fence[0]) + '{' + str(fence[1]) + r',}[ \t]*', line):
                fence = None
            lines.append('')
            continue
        opening = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if opening:
            fence = (opening[1][0], len(opening[1]))
            lines.append('')
        else:
            lines.append('' if line.startswith(('    ', '\t')) else line)
    return lines


def marker_pair(text, labels):
    prefixes = tuple(p for pair in labels for p in (pair[0].split(':')[0], '/' + pair[0].split(':')[0]))
    found = []
    for number, line in enumerate(instruction_lines(text)):
        comment = re.fullmatch(r' {0,3}<!--[ \t]*(.*?)[ \t]*-->[ \t]*', line)
        if comment and comment[1].startswith(prefixes):
            found.append((number, comment[1]))
    if len(found) != 2 or (found[0][1], found[1][1]) not in labels:
        return None
    return found[0][0], found[1][0], found[0][1]


def section_lines(section):
    """Each setting line by meaning, not exact label, with its indented continuation lines."""
    lines = section.splitlines()
    found = {}
    for key, pattern in LABELS.items():
        hits = [i for i, line in enumerate(lines) if re.match(r'\s*[-*]\s+(' + pattern + r')\s*:', line, re.I)]
        if not hits:
            continue
        i = hits[0]
        label, value = re.match(r'\s*[-*]\s+(' + pattern + r')\s*:\s*(.*)$', lines[i], re.I).groups()
        span = 1
        for following in lines[i + 1:]:
            if following.startswith(('  ', '\t')) and not re.match(r'\s*[-*|]', following):
                value += ' ' + following.strip()
                span += 1
            else:
                break
        found[key] = {'label': label, 'value': value.strip(), 'count': len(hits), 'index': i, 'span': span}
    return found


def receipt_switch(line, physical):
    """The section line's text and its command with the one --receipt path replaced by .director/install.json, every
    other byte kept; None when the switch is not unambiguous (two lines of this meaning, no single --receipt value, or
    a value whose text does not occur exactly once in the line)."""
    if line['count'] != 1:
        return None
    command = command_of(line['value'])
    values = options_of(command)[1].get('--receipt') or []
    if len(values) != 1 or not values[0] or physical.count(values[0]) != 1 or command.count(values[0]) != 1:
        return None
    return physical.replace(values[0], RECORD, 1), command.replace(values[0], RECORD, 1)


def command_of(value):
    quoted = re.search(r'`([^`]+)`', value)
    return quoted[1] if quoted else value


def script_of(command):
    """The script a `python3 [-flags] <path> ...` command runs, normalized."""
    try:
        words = shlex.split(command)
    except ValueError:
        words = command.split()
    if words and re.match(r'(.*/)?python[\d.]*$', words[0]):
        words = [w for w in words[1:] if not w.startswith('-')][:1]
    return norm(words[0]) if words else ''


def options_of(command):
    try:
        words = shlex.split(command)
    except ValueError:
        words = command.split()
    found = {}
    for i, word in enumerate(words):
        if word.startswith('--'):
            name, _, inline = word.partition('=')
            value = inline if inline else words[i + 1] if i + 1 < len(words) else ''
            found.setdefault(name, []).append(value)
    return words, found


# ---- the project scan ----

def scan(project, exclude):
    """Every regular file under the project, outside version-control, vendor and cache folders, nested repositories,
    backups and the source. Returns the files, the nested repositories skipped, and whether the walk was cut short."""
    files, nested = [], []
    for directory, dirnames, filenames in os.walk(project):
        base = Path(directory)
        keep = []
        for name in sorted(dirnames):
            path = base / name
            relative = path.relative_to(project).as_posix()
            if name in SKIP_DIRS or path.is_symlink() or relative in exclude:
                continue
            if (path / '.git').exists():
                nested.append(relative)
                continue
            keep.append(name)
        dirnames[:] = keep
        for name in sorted(filenames):
            path = base / name
            if path.is_symlink() or not path.is_file():
                continue
            files.append(path.relative_to(project).as_posix())
            if len(files) >= MAX_SCAN_FILES:
                return sorted(files), sorted(nested), True
    return sorted(files), sorted(nested), False


def installation_files(home):
    """Every regular file under .director/, apart from backups, walked fully: the evidence for other writers."""
    found = []
    for directory, dirnames, filenames in os.walk(home):
        base = Path(directory)
        dirnames[:] = sorted(d for d in dirnames if not (base / d).is_symlink()
                             and (base / d).relative_to(home).as_posix() != 'backups')
        found += [(base / n).relative_to(home.parent).as_posix() for n in sorted(filenames)
                  if not (base / n).is_symlink() and (base / n).is_file()]
    return found


def search(project, files, terms, skip, block_lines, max_hits):
    """Every line naming a removed or renamed path, by file name. Recorded evidence is counted apart. Binary files
    (a NUL byte in their first 8 KB) are listed as excluded; large text files are read line by line."""
    result = {'terms': terms, 'total': 0, 'files': 0, 'hits': [], 'by_file': {}, 'listed': 0,
              'record_hits': 0, 'record_files': 0, 'binary': 0, 'binary_files': [], 'skipped_large': []}
    if not terms:
        return result
    patterns = [(term, re.compile(r'(?<![\w-])' + re.escape(term) + r'(?![\w-])')) for term in terms]
    needles = [term.encode() for term in terms]
    hits, by_file, record_files, binary = [], {}, set(), []
    for relative in files:
        if relative in skip:
            continue
        path = project / relative
        try:
            if path.stat().st_size > MAX_SCAN_FILE:
                result['skipped_large'].append(relative)
                continue
            with path.open('rb') as stream:
                if b'\0' in stream.read(8192):
                    binary.append(relative)
                    continue
                stream.seek(0)
                record = relative.startswith(RECORD_AREAS)
                for number, raw in enumerate(stream, 1):
                    if not any(needle in raw for needle in needles):
                        continue
                    if relative in block_lines and number in block_lines[relative]:
                        continue
                    line = raw.decode('utf-8', 'replace')
                    for term, pattern in patterns:
                        if pattern.search(line):
                            if record:
                                result['record_hits'] += 1
                                record_files.add(relative)
                            else:
                                by_file[relative] = by_file.get(relative, 0) + 1
                                hits.append({'file': relative, 'line': number, 'term': term, 'text': line.strip()[:200]})
                            break
        except OSError:
            continue
    total = sum(by_file.values())
    result.update(total=total, files=len(by_file), hits=hits[:max_hits], listed=min(total, max_hits),
                  by_file=dict(sorted(by_file.items())[:1000]), record_files=len(record_files),
                  binary=len(binary), binary_files=binary[:20], skipped_large=result['skipped_large'][:20])
    return result


# ---- held files (swap step 3) ----

def store_reading(line, others, helpers):
    """Swap step 3's reading of the Request store line. Returns (held, certain, reading). A payload helper, or an
    adapter the section names for learning or the update check, is not a store writer."""
    value = line['value']
    named = {norm(p) for p in re.findall(r'[\w./~-]*[\w-]\.py\b', value)}
    writers = sorted(named - BUNDLED_PY - helpers)
    manual = r'(?:API\.md|RECORDS\.md|TOOLING\.md|manuals?)'
    swap_words = r'(?:in place of|instead of|replacing|replaces|rather than)'
    replacement = re.search(swap_words + r'[^.;]*' + manual, value, re.I) or re.search(manual + r'[^.;]*' + swap_words, value, re.I)
    negated = re.search(r'\b(?:not|instead of|in place of|rather than)\s+(?:the\s+)?bundled\b', value, re.I)
    names_bundled = re.search(r'\bbundled\b|\.director/requests\.py|director-request-bundles', value, re.I)
    if writers:
        return True, True, 'names another writer: ' + ', '.join(writers)
    if replacement:
        return True, True, 'names manuals in place of the bundled API.md, RECORDS.md and TOOLING.md'
    if negated:
        return True, True, 'names another store'
    if not names_bundled:
        return True, False, 'names no bundled store, writer or manual; read as another store'
    if others:
        return False, False, 'names the bundled store, but another writer exists: ' + ', '.join(others[:5])
    return False, True, 'names the bundled store, its helper, config or manuals'


def held_files(lines, config, contract, others, trackers, overrides, helpers):
    decisions = {}
    store = lines.get('store')
    if store:
        held, certain, reading = store_reading(store, others, helpers)
        line = '%s: %s' % (store['label'], store['value'][:300])
    else:
        line = None
        declared = (config is not None and config.get('record_mode') == 'tracked' and
                    (config.get('request_store') or {}).get('format') == 'director-request-bundles' and
                    (config.get('request_store') or {}).get('schema_version') == 2)
        if declared and not others and not trackers:
            held, certain, reading = False, True, 'no Request store line; the config declares the bundled store'
        else:
            why = ('the check names a project backend contract' if contract else
                   'the config declares no bundled store' if not declared else
                   'another writer or tracker: ' + ', '.join((others + trackers)[:5]))
            held, certain, reading = True, True, 'no Request store line; ' + why
    for name in STORE_FILES:
        decisions[name] = {'held': held, 'certain': certain, 'line': line, 'reading': reading}
    for key, name, bundled in (('learning', 'canonical_learning.py', '.director/canonical_learning.py'),
                               ('update_check', 'update_check.py', '.director/update_check.py')):
        found = lines.get(key)
        if found:
            helper = script_of(command_of(found['value']))
            other = helper != bundled
            decisions[name] = {'held': other, 'certain': True, 'line': '%s: %s' % (found['label'], found['value'][:300]),
                               'reading': ('names another helper: ' + helper) if other else 'names the bundled helper'}
        else:
            decisions[name] = {'held': False, 'certain': True, 'line': None, 'reading': 'no line; the bundled helper runs'}
    for name, value in overrides.items():
        decisions[name] = dict(decisions[name], held=value, certain=True,
                               reading=decisions[name]['reading'] + ('; overruled by --hold' if value else '; overruled by --no-hold'))
    return decisions


# ---- the plan ----

def published_hashes(hashes, path):
    return {h for revision in hashes['revisions'].values() for h in revision.get('files', {}).get(path, [])}


def recorded_hash(record, path):
    for key in ('managed_files', 'managed'):
        values = record.get(key)
        if isinstance(values, dict) and isinstance(values.get(path), str):
            return values[path]
    return None


def load_json(path):
    try:
        value = json.loads(read(path, 512_000))
        return value if isinstance(value, dict) else None
    except (Refusal, ValueError, UnicodeError):
        return None


def build_plan(args):
    project = Path(args.project).absolute() if args.project else Path(__file__).absolute().parent.parent
    need(project.is_dir() and not project.is_symlink(), 'project folder not found: ' + str(project))
    project = project.resolve()
    home = project / '.director'
    need(home.is_dir() and not home.is_symlink(), 'no .director installation in ' + str(project))
    source = load_source(args.source, args.pin)
    manifest, hashes = source['manifest'], source['hashes']
    incoming = manifest['starter_revision']
    reasons, notes = [], []

    def reason(code, detail):
        reasons.append({'code': code, 'detail': detail})

    if source['unknown_keys']:
        reason('tool-outdated', 'the incoming manifest has keys this installed tool does not know (%s): update by hand '
                                'under the swap page' % ', '.join(source['unknown_keys']))
    overrides_used = {'hold': sorted(args.hold), 'no_hold': sorted(args.no_hold), 'previous_record': args.previous_record}
    if args.hold or args.no_hold or args.previous_record:
        reason('override-used', 'the plan uses an override (--hold, --no-hold or --previous-record): judgment, so never '
                                'clean')

    # The block and the section (steps 3 and 6 read them; the check command comes from the section).
    agents = inside(project, 'AGENTS.md')
    need(agents.is_file(), 'no AGENTS.md: a starter installation has its marked Director block there')
    agents_text = read(agents).decode('utf-8')
    section_pair = marker_pair(agents_text, SECTION)
    need(section_pair is not None, 'no single director-project section in AGENTS.md; update by hand under UPDATES.md')
    raw = agents_text.splitlines()
    section_text = '\n'.join(raw[section_pair[0]:section_pair[1] + 1])
    lines = section_lines(section_text)
    need('check' in lines, 'the project section has no Check command line')
    check_command = command_of(lines['check']['value'])
    options = options_of(check_command)[1]
    physical = agents_text.splitlines(keepends=True)
    section_changes, section_edits = [], []

    def switch_receipt(key):
        """The one section change this tool makes: a --receipt path on the Check command or Update check line becomes
        .director/install.json. Returns the switched command, or None when the line cannot be switched unambiguously."""
        line = lines[key]
        number = section_pair[0] + line['index']
        chunk = physical[number:number + line['span']]
        text = ''.join(chunk[:-1]) + chunk[-1].splitlines()[0]
        switched = receipt_switch(line, text)
        if switched is None:
            return None
        start = sum(len(part) for part in physical[:number])
        section_changes.append({'line': key, 'from': text, 'to': switched[0]})
        section_edits.append((start, start + len(text), switched[0]))
        return switched[1]

    if script_of(check_command) != '.director/startup_check.py':
        notes.append('the check command runs ' + script_of(check_command) + ', not the bundled checker; its arguments '
                     'were read as the bundled checker\'s')
    root_option = relative_path(project, (options.get('--root') or ['.director'])[0]).rstrip('/')
    need(root_option == '.director', 'the check command names an installation root other than .director')
    hook_source = relative_path(project, (options.get('--hook-source') or ['AGENTS.md'])[0])
    receipt = relative_path(project, (options.get('--receipt') or [RECORD])[0])
    check_after = check_command
    if receipt != RECORD:
        check_after = switch_receipt('check')
        if check_after is None:
            check_after = check_command
            reason('check-record', 'the check command reads %s, not %s, and its line cannot be switched unambiguously '
                                   '(one Check command line with one --receipt value, written once): switch it by hand '
                                   'under the migration entry that moves to the install record' % (receipt, RECORD))
        else:
            read_now = inside(project, receipt)
            if read_now.is_file() and (load_json(read_now) or {}).get('kind') == SETUP_KIND:
                reason('setup-receipt', 'the check reads the generated setup receipt %s; moving it to %s drops the setup '
                                        'receipt\'s checks: confirm, then apply with --allow-judgment' % (receipt, RECORD))
    stale_update_check = None
    if 'update_check' in lines:
        pointed = (options_of(command_of(lines['update_check']['value']))[1].get('--receipt') or [None])[0]
        if pointed is not None:
            pointed_rel = relative_path(project, pointed)
            if pointed_rel != RECORD and switch_receipt('update_check') is None:
                stale_update_check = pointed_rel
    hook = inside(project, hook_source)
    hook_text = agents_text if hook_source == 'AGENTS.md' else read(hook).decode('utf-8')
    if hook_source != 'AGENTS.md':
        reason('startup-files', 'the block lives in %s, not AGENTS.md: read "Startup files"' % hook_source)
    claude = project / 'CLAUDE.md'
    if claude.is_file() and not claude.is_symlink() and re.search(
            r'director-starter|director-pattern:|Project Director', read(claude).decode('utf-8', 'replace')):
        reason('startup-files', 'CLAUDE.md holds Director text: read "Startup files"')
    pair = marker_pair(hook_text, HOOKS)
    need(pair is not None, 'no single marked Director block in ' + hook_source)
    first, last, marker = pair
    body = '\n'.join(instruction_lines(hook_text)[first + 1:last])
    route = ('block' if '.director/WORKER.md' in body else 'start' if '.director/START.md' in body else
             'engine' if '.director/PATTERN.md' in body else 'unknown')
    need(route != 'engine', 'this project is on the engine layout: a starter revision is not an update for it '
                            '(MIGRATIONS, "From the engine layout")')
    need(route != 'unknown', 'the marked block names neither .director/WORKER.md nor .director/START.md')
    if route == 'start':
        reason('start-route', 'the block still routes to .director/START.md: the move to the block is reviewed work')

    # Step 1: the starting revision, the record the check read, and the existing install record.
    record_path = home / 'install.json'
    install_record = load_json(record_path) if record_path.is_file() else None
    previous_rel = relative_path(project, args.previous_record) if args.previous_record else receipt
    previous_path = inside(project, previous_rel)
    previous_record = load_json(previous_path) if previous_path.is_file() else None
    if previous_path.is_file() and previous_record is None:
        notes.append('the record the check reads, %s, is not readable JSON' % previous_rel)
    starting, starting_from = 'unrecorded', None
    for relative, record in ((previous_rel, previous_record), ('.director/install.json', install_record)):
        if record_revision(record):
            starting, starting_from = record_revision(record), relative
            break
    if starting != 'unrecorded' and revision_key(starting) > revision_key(incoming):
        reason('older-incoming', 'the incoming revision %s is older than the installed %s' % (incoming, starting))

    # Applicable migration entries, as the incoming manifest declares them.
    headings = re.findall(r'^## (.+?)\s*$', source['notes'], re.M)
    declared = {m['heading']: m for m in manifest.get('migrations', [])}
    applicable = []
    for heading in headings:
        entry = declared.get(heading)
        if entry is None:
            reason('migration-undeclared', 'MIGRATIONS entry not declared in the manifest: ' + heading)
            continue
        if entry.get('layout') is not None:
            continue    # A layout entry applies by route, not revision; the engine layout stopped above.
        before = entry.get('before')
        if not is_revision(before):
            reason('migration-undeclared', 'MIGRATIONS entry declares no revision: ' + heading)
            continue
        if starting != 'unrecorded' and revision_key(starting) >= revision_key(before):
            continue
        mechanical = entry.get('mechanical') is True and set(entry) <= MIGRATION_KEYS
        applicable.append({'heading': heading, 'before': before, 'mechanical': mechanical,
                           'published_hashes_only': entry.get('published_hashes_only') is True,
                           'removes': [r for r in entry.get('removes', []) if isinstance(r, str)]})
        if not mechanical:
            reason('migration-judgment', 'needs judgment: ' + heading)
    for heading in sorted(set(declared) - set(headings)):
        reason('migration-undeclared', 'declared in the manifest but not in MIGRATIONS: ' + heading)
    published_only = any(m['published_hashes_only'] for m in applicable)
    recorded = {} if published_only or install_record is None else install_record

    # Other writers and trackers (step 3); the project walk for dependencies (step 5) runs below.
    exclude = {'.director/backups'}
    staged = source['repo']
    need(staged != project and not project.is_relative_to(staged), 'the staged source must be apart from the project')
    if staged.is_relative_to(project):
        exclude.add(staged.relative_to(project).as_posix())
    # Another writer is evidence only inside the installation, walked fully; archived trackers are not writers. A path
    # the Request store line names is read from the line itself. An app's own requests.py elsewhere is not a writer.
    others = [f for f in installation_files(home) if f.rsplit('/', 1)[-1] in ('requests.py', 'request_store.py')
              and f not in ('.director/requests.py', '.director/request_store.py')
              and not f.startswith('.director/archive/')]
    helpers = {p for name in manifest['payload'] if name.endswith('.py') for p in ('.director/' + name, name)}
    helpers |= {script_of(command_of(lines[key]['value'])) for key in ('learning', 'update_check') if key in lines}
    trackers = [name for name in TRACKERS if (project / name).is_dir()]
    config_rel = relative_path(project, (options.get('--config') or ['.director/config.json'])[0])
    contract = (options.get('--backend-contract') or [None])[0]
    config_path = inside(project, config_rel)
    config = None if contract or not config_path.is_file() else load_json(config_path)

    overrides = {}
    for value, held in [(v, True) for v in args.hold] + [(v, False) for v in args.no_hold]:
        name = norm(value).removeprefix('.director/')
        need(name in HOLDABLE, '--hold/--no-hold takes a bundled store file, canonical_learning.py or update_check.py: ' + value)
        need(name not in overrides, 'path given twice to --hold/--no-hold: ' + value)
        overrides[name] = held
    decisions = held_files(lines, config, contract, others, trackers, overrides, helpers)
    for name in HOLDABLE:
        if name not in manifest['payload']:
            decisions.pop(name, None)
    held = sorted('.director/' + name for name, d in decisions.items() if d['held'])
    uncertain = {}
    for name, d in sorted(decisions.items()):
        if not d['certain']:
            uncertain.setdefault(d['reading'], []).append('.director/' + name)
    for reading, names in uncertain.items():
        reason('held-reading-uncertain', '%s: %s; confirm with --hold or --no-hold for each' % (', '.join(names), reading))
    for name, count in ((k, v['count']) for k, v in lines.items()):
        if count > 1:
            notes.append('the section has %d lines meaning %s; the first was read' % (count, name))

    # Store and schema.
    store = {'config': None if contract else config_rel, 'backend_contract': contract,
             'incoming': {'state_schema': manifest.get('state_schema'), 'state_format': manifest.get('state_format')},
             'project': None, 'store_files_held': all(decisions.get(n, {}).get('held') for n in STORE_FILES), 'change': False}
    if config is not None and config.get('record_mode') == 'tracked':
        spec = config.get('request_store') or {}
        store['project'] = {'state_schema': spec.get('schema_version'), 'state_format': spec.get('format')}
        differs = (spec.get('schema_version'), spec.get('format')) != (manifest.get('state_schema'), manifest.get('state_format'))
        if differs and not store['store_files_held']:
            store['change'] = True
            reason('store-change', 'the incoming store schema or format differs from this project\'s config: keep the old '
                                   'store files with --hold for each and get a separate migration decision')
    elif config is None and not contract and not store['store_files_held']:
        reason('store-change', 'no readable store config: the store files cannot be shown compatible')

    # Step 3: classify each payload path.
    seeds = set(manifest.get('seed', []))
    entries, set_aside = [], []
    for name in manifest['payload']:
        relative = '.director/' + name
        path = inside(project, relative)
        need(not path.exists() or path.is_file(), 'installed path is not a regular file: ' + relative)
        data = path.read_bytes() if path.is_file() else None
        incoming_bytes = source['payload'][name]
        entry = {'path': relative, 'installed_sha256': sha(data) if data is not None else None,
                 'incoming_sha256': sha(incoming_bytes)}
        if name in seeds:
            entry['action'] = 'seed-present' if data is not None else 'seed-install'
        elif relative in held:
            entry['action'] = 'held'
        elif data is None:
            entry['action'] = 'missing-install'
        elif data == incoming_bytes:
            entry['action'] = 'current'
        elif sha(data) in published_hashes(hashes, relative) or (recorded and recorded_hash(recorded, relative) == sha(data)):
            entry['action'] = 'upstream-replace'
        else:
            entry['action'] = 'local-edit-set-aside-replace'
            set_aside.append(relative)
        entries.append(entry)

    # Step 4: removed paths.
    removed = []
    for name in manifest.get('removed', []):
        relative = '.director/' + name
        path = inside(project, relative)
        if path.exists() or path.is_symlink():
            need(path.is_file() and not path.is_symlink(), 'removed path is not a regular file: ' + relative)
            digest = sha(path.read_bytes())
            removed.append({'path': relative, 'sha256': digest,
                            'action': 'delete' if digest in published_hashes(hashes, relative) else 'left-in-place'})

    # Step 6: the block.
    keep = hook_text.splitlines(keepends=True)
    start = sum(len(line) for line in keep[:first])
    end = sum(len(line) for line in keep[:last + 1])
    current_block = hook_text[start:end]
    as_stands = sha(('\n'.join(hook_text.splitlines()[first:last + 1]) + '\n').encode())
    middle = current_block.splitlines(keepends=True)[1:-1]
    standard_form = sha((STANDARD[0] + '\n' + ''.join(middle) + STANDARD[1] + '\n').encode())
    incoming_block = source['block']
    if marker != STANDARD[0][5:-4]:
        incoming_lines = incoming_block.splitlines(keepends=True)
        own = hook_text.splitlines()
        incoming_block = own[first] + '\n' + ''.join(incoming_lines[1:-1]) + own[last] + '\n'
    block_hashes = {h for revision in hashes['revisions'].values() for h in revision.get('director_block', [])}
    if current_block == incoming_block:
        block_status = 'current'
    elif standard_form in block_hashes:
        block_status = 'published'
    elif recorded and recorded.get('director_block_sha256') == as_stands:
        block_status = 'record-matched'
    else:
        block_status = 'edited-set-aside'
        set_aside.append(hook_source)
    new_hook = hook_text[:start] + incoming_block + hook_text[end:]
    # AGENTS.md as apply writes it: the block (when it lives there) and the planned section switches, nothing else.
    edits = sorted(section_edits + ([(start, end, incoming_block)] if hook_source == 'AGENTS.md' else []))
    need(all(one[1] <= two[0] for one, two in zip(edits, edits[1:])), 'a section line to switch overlaps the block')
    new_agents = agents_text
    for edit_start, edit_end, text in reversed(edits):
        new_agents = new_agents[:edit_start] + text + new_agents[edit_end:]
    if hook_source == 'AGENTS.md':
        new_hook = new_agents
    block = {'file': hook_source, 'marker': marker, 'route': route, 'status': block_status,
             'file_sha256': sha(hook_text.encode()), 'sha256_before': as_stands,
             'sha256_after': sha(('\n'.join(incoming_block.splitlines()) + '\n').encode()),
             'bytes_before': len(current_block.encode()), 'bytes_after': len(incoming_block.encode())}
    if block['bytes_after'] > block['bytes_before']:
        notes.append('the block grows by %d bytes; if the host caps instruction size, read "Startup files"'
                     % (block['bytes_after'] - block['bytes_before']))
    if set_aside:
        reason('set-aside', 'locally edited, set aside and replaced: ' + ', '.join(set_aside))
    left = [r['path'] for r in removed if r['action'] == 'left-in-place']
    if left:
        reason('left-in-place', 'removed by this revision but holding project bytes, so left in place: %s. The check '
                                'may block while such a file exists (it does for START.md and DIRECTOR.md), and apply '
                                'then restores; move its content to a project-owned file the section lists and delete '
                                'it first' % ', '.join(left))

    # Step 5: dependencies of every removed or renamed path.
    paths = sorted({r['path'] for r in removed} | {'.director/' + n for m in applicable for n in m['removes']})
    terms = sorted({p.rsplit('/', 1)[-1] for p in paths})
    # The project walk serves only this search, so it runs only when a path was removed or renamed.
    files, nested, scan_truncated = scan(project, exclude) if terms else ([], [], False)
    if scan_truncated:
        reason('dependency-search-incomplete', 'the project walk stopped at %d files' % MAX_SCAN_FILES)
    engine = {e['path'] for e in entries if e['action'] not in ('held', 'seed-present', 'seed-install')}
    skip = engine | {r['path'] for r in removed}
    block_lines = {hook_source: set(range(first + 1, last + 2))}
    dependencies = search(project, files, terms, skip, block_lines, args.max_hits)
    dependencies['paths'] = paths
    dependencies['excluded'] = sorted(SKIP_DIRS | exclude)
    dependencies['nested_repositories'] = nested[:50]
    if dependencies['total']:
        reason('dependency-hits', '%d lines in %d files name a removed or renamed path; fix or report each'
               % (dependencies['total'], dependencies['files']))
    if dependencies['skipped_large']:
        reason('dependency-search-incomplete', 'the search skipped text files past %d bytes: %s'
               % (MAX_SCAN_FILE, ', '.join(dependencies['skipped_large'])))
    if nested:
        notes.append('%d nested repositories were not searched: %s' % (len(nested), ', '.join(nested[:10])))
    if dependencies['total'] > args.max_hits:
        notes.append('%d dependency hits, %d listed: rerun with a larger --max-hits to list them all'
                     % (dependencies['total'], args.max_hits))
    if dependencies['record_hits']:
        notes.append('%d lines in recorded evidence (receipts, requests, sources, install record) name those paths; '
                     'recorded evidence stays as written' % dependencies['record_hits'])

    if not source['sha']:
        reason('source-unpublished', 'no source SHA: pass --pin with the SHA swap step 1 resolved')
    elif not source['published']:
        reason('source-unpublished', source['basis'])
    if stale_update_check:
        reason('check-record', 'the Update check line reads %s, not %s, and cannot be switched unambiguously (one '
                               'Update check line with one --receipt value, written once): switch it to %s or omit '
                               '--receipt first' % (stale_update_check, RECORD, RECORD))
    carried = {}
    for key in ('review_policy', 'project_id', 'version_control'):
        for relative, record in ((previous_rel, previous_record), ('.director/install.json', install_record)):
            if record and key in record:
                carried[key] = relative
                break
    changes = [e for e in entries if e['action'] not in ('held', 'seed-present', 'current')]
    already = (not changes and not removed and block_status == 'current' and not section_changes
               and install_record is not None and record_revision(install_record) == incoming
               and (install_record.get('source') or {}).get('sha') == source['sha'])
    tool = Path(__file__).absolute()
    plan = {
        'tool': TOOL, 'schema_version': SCHEMA, 'operation': 'plan',
        'tool_copy': {'path': str(tool), 'sha256': sha(tool.read_bytes()), 'project_copy': tool == home / 'update.py'},
        'project': str(project),
        'inputs': {'source': source['path'], 'pin': args.pin, 'max_hits': args.max_hits},
        'overrides': overrides_used,
        'source': {'sha': source['sha'], 'head': source['head'], 'published': source['published'], 'basis': source['basis']},
        'starting_revision': starting, 'starting_revision_from': starting_from, 'incoming_revision': incoming,
        'check_command': check_after, 'section_changes': section_changes, 'previous_record': previous_rel,
        'install_record_sha256': sha(read(record_path)) if record_path.is_file() else None,
        'files': entries, 'held': [dict(path='.director/' + n, **d) for n, d in sorted(decisions.items())],
        'set_aside': set_aside, 'removed': removed, 'block': block, 'migrations': applicable, 'store': store,
        'dependencies': dependencies, 'carried': carried, 'already_current': already,
        'clean': not reasons, 'reasons': reasons, 'notes': notes,
    }
    plan['plan_sha256'] = sha(canonical_json(plan).encode())
    return plan, source, {'project': project, 'home': home, 'hook': hook, 'hook_text': hook_text, 'new_hook': new_hook,
                          'agents': agents, 'agents_sha256': sha(agents_text.encode()), 'new_agents': new_agents,
                          'previous_record': previous_record, 'install_record': install_record}


def summary(plan):
    counts = {}
    for entry in plan['files']:
        counts[entry['action']] = counts.get(entry['action'], 0) + 1
    out = ['Director Pattern update plan: %s -> %s (source %s, %s)' % (
        plan['starting_revision'], plan['incoming_revision'], (plan['source']['sha'] or 'unknown')[:12],
        'published' if plan['source']['published'] else 'not shown published'),
        'Files: ' + ', '.join('%d %s' % (n, a) for a, n in sorted(counts.items()))]
    groups = {}
    for d in plan['held']:
        if d['held']:
            groups.setdefault((d['line'] or 'no line', d['reading']), []).append(d['path'])
    for (line, reading), paths in groups.items():
        out.append('Held %s: %s [%s]' % (', '.join(paths), reading, line[:120]))
    for path in plan['set_aside']:
        out.append('Set aside: ' + path)
    for r in plan['removed']:
        out.append('Removed %s: %s' % (r['path'], r['action']))
    b = plan['block']
    out.append('Block in %s (%s): %s' % (b['file'], b['marker'], b['status']))
    for change in plan['section_changes']:
        old = (options_of(command_of(change['from']))[1].get('--receipt') or ['?'])[0]
        out.append('Section: %s --receipt %s -> %s' % (SECTION_KEYS[change['line']], old, RECORD))
    for m in plan['migrations']:
        out.append('Migration "%s": %s' % (m['heading'], 'mechanical' if m['mechanical'] else 'needs judgment'))
    deps = plan['dependencies']
    out.append('Dependency hits: %d in %d files (%d in recorded evidence)' % (deps['total'], deps['files'], deps['record_hits']))
    for hit in deps['hits']:
        out.append('  %s:%d: %s' % (hit['file'], hit['line'], hit['text'][:100]))
    if deps['total'] > deps['listed']:
        out.append('  %d more: rerun with --max-hits' % (deps['total'] - deps['listed']))
    for r in plan['reasons']:
        out.append('Not clean [%s]: %s' % (r['code'], r['detail']))
    for note in plan['notes']:
        out.append('Note: ' + note)
    out.append('Already current.' if plan['already_current'] else 'Clean: %s' % ('yes' if plan['clean'] else 'no'))
    out.append('plan_sha256: ' + plan['plan_sha256'])
    return '\n'.join(out)


# ---- apply ----

def atomic_write(path, data, mode=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name('.' + path.name + '.update-tmp')
    with open(temporary, 'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.chmod(temporary, mode if mode is not None else 0o644)
    os.replace(temporary, path)


def restore(project, backup, done):
    """Swap step 9: undo only this update's own writes; leave and report a file someone else changed since."""
    left = []
    for relative, written in reversed(done['created']):
        path = project / relative
        if path.is_file() and sha(path.read_bytes()) == written:
            path.unlink()
        elif path.exists():
            left.append(relative)
    for relative, written in reversed(done['changed']):
        path = project / relative
        if path.is_file() and sha(path.read_bytes()) == written:
            saved = backup / relative
            atomic_write(path, saved.read_bytes(), saved.stat().st_mode & 0o777)
        else:
            left.append(relative)
    for relative in reversed(done['deleted']):
        path = project / relative
        if not path.exists():
            saved = backup / relative
            atomic_write(path, saved.read_bytes(), saved.stat().st_mode & 0o777)
        else:
            left.append(relative)
    return left


def run_check(project, command):
    try:
        process = subprocess.run(shlex.split(command), cwd=project, capture_output=True, text=True, timeout=300)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return False, {'status': 'not run', 'gap': str(error)[:300]}
    try:
        result = json.loads(process.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return False, {'status': 'unreadable', 'exit': process.returncode, 'gap': (process.stdout + process.stderr)[-300:]}
    ok = (process.returncode == 0 and result.get('status') == 'evidence_matched'
          and result.get('director_block') == 'unchanged')
    return ok, {key: result.get(key) for key in ('status', 'director_block', 'receipt', 'gap') if key in result}


def apply(args):
    plan, source, state = build_plan(args)
    report = {'tool': TOOL, 'schema_version': SCHEMA, 'operation': 'apply', 'plan_sha256': plan['plan_sha256'],
              'previous_revision': plan['starting_revision'], 'starter_revision': plan['incoming_revision']}
    if plan['plan_sha256'] != args.plan_sha256:
        return REFUSED, dict(report, status='refused', reasons=[{'code': 'plan-changed', 'detail':
                             'the recomputed plan differs from the one reviewed: run plan again and read it'}])
    blocked = [r for r in plan['reasons'] if not (GATES.get(r['code']) and getattr(args, GATES[r['code']]))]
    if blocked:
        return REFUSED, dict(report, status='refused', reasons=blocked)
    if plan['already_current']:
        return OK, dict(report, status='already-current', next='nothing to change; report that and stop')
    project, home = state['project'], state['home']
    files = {e['path']: e for e in plan['files']}
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    name = 'update-%s-to-%s-%s' % (plan['starting_revision'], plan['incoming_revision'], stamp)
    backup = home / 'backups' / name
    suffix = 1
    while backup.exists():
        suffix += 1
        backup = home / 'backups' / ('%s-%d' % (name, suffix))
    done = {'created': [], 'changed': [], 'deleted': []}
    record_rel = '.director/install.json'
    hook_rel = plan['block']['file']

    def unchanged(relative, expected):
        path = project / relative
        actual = sha(read(path)) if path.is_file() else None
        need(actual == expected, 'changed since the plan: ' + relative)

    try:
        # Step 2: seeds first (so backups stay local), then the verified backup.
        for e in plan['files']:
            if e['action'] == 'seed-install':
                path = inside(project, e['path'])
                need(not path.exists(), 'changed since the plan: ' + e['path'])
                atomic_write(path, source['payload'][e['path'][len('.director/'):]])
                done['created'].append((e['path'], e['incoming_sha256']))
        changing = [e['path'] for e in plan['files'] if e['action'] in ('upstream-replace', 'local-edit-set-aside-replace')]
        deleting = [r['path'] for r in plan['removed'] if r['action'] == 'delete']
        saved = {}
        for relative in [hook_rel, 'AGENTS.md', record_rel] + changing + deleting:
            path = inside(project, relative)
            if relative in saved or not path.is_file():
                continue
            data = read(path)
            target = backup / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            os.chmod(target, path.stat().st_mode & 0o777)
            need(sha(target.read_bytes()) == sha(data), 'backup verification failed: ' + relative)
            saved[relative] = sha(data)
        created = [e['path'] for e in plan['files'] if e['action'] == 'missing-install']
        if plan['install_record_sha256'] is None:
            created.append(record_rel)
        (backup / 'UPDATE-BACKUP.json').write_text(json.dumps(
            {'tool': TOOL, 'schema_version': SCHEMA, 'plan_sha256': plan['plan_sha256'], 'saved': saved,
             'creates': created + [p for p, _ in done['created']], 'deletes': deleting}, indent=1) + '\n')
        # Step 3: replace and install.
        for e in plan['files']:
            if e['action'] in ('upstream-replace', 'local-edit-set-aside-replace', 'missing-install'):
                path = inside(project, e['path'])
                data = source['payload'][e['path'][len('.director/'):]]
                if e['action'] == 'missing-install':
                    need(not path.exists(), 'changed since the plan: ' + e['path'])
                    atomic_write(path, data)
                    done['created'].append((e['path'], sha(data)))
                else:
                    unchanged(e['path'], e['installed_sha256'])
                    atomic_write(path, data, path.stat().st_mode & 0o777)
                    done['changed'].append((e['path'], sha(data)))
        # Step 4: delete removed files that hold published bytes.
        for r in plan['removed']:
            if r['action'] == 'delete':
                unchanged(r['path'], r['sha256'])
                (project / r['path']).unlink()
                done['deleted'].append(r['path'])
        # Step 6: the block, byte for byte, and the planned receipt switch on the section's lines; every other byte
        # of the file stays.
        writes = {}
        if plan['block']['status'] != 'current':
            unchanged(hook_rel, plan['block']['file_sha256'])
            writes[hook_rel] = (state['hook'], state['new_hook'])
        if plan['section_changes']:
            unchanged('AGENTS.md', state['agents_sha256'])
            writes['AGENTS.md'] = (state['agents'], state['new_agents'])
        for relative, (path, text) in writes.items():
            data = text.encode()
            atomic_write(path, data, path.stat().st_mode & 0o777)
            done['changed'].append((relative, sha(data)))
        # Step 8: the install record.
        if plan['install_record_sha256']:
            unchanged(record_rel, plan['install_record_sha256'])
        else:
            need(not (home / 'install.json').exists(), 'changed since the plan: ' + record_rel)
        held = sorted(d['path'] for d in plan['held'] if d['held'])
        seeds = {'.director/' + n for n in source['manifest'].get('seed', [])}
        record = {'format': 'director-flat-starter', 'starter_version': 3, 'starter_revision': plan['incoming_revision'],
                  'previous_revision': plan['starting_revision'],
                  'source': {'url': CANONICAL, 'sha': plan['source']['sha'], 'published': plan['source']['published']},
                  'managed_files': {e['path']: e['incoming_sha256'] for e in plan['files']
                                    if e['path'] not in held and e['path'] not in seeds},
                  'director_block_sha256': plan['block']['sha256_after'], 'held': held, 'set_aside': plan['set_aside'],
                  'backup': backup.relative_to(project).as_posix() + '/',
                  'updated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        for key, relative in plan['carried'].items():
            origin = state['previous_record'] if relative == plan['previous_record'] else state['install_record']
            record[key] = origin[key]
        data = (json.dumps(record, indent=1, ensure_ascii=False) + '\n').encode()
        atomic_write(home / 'install.json', data, 0o644)
        (done['changed'] if plan['install_record_sha256'] else done['created']).append((record_rel, sha(data)))
        # Step 9: the check, exactly as the section now states it.
        ok, check = run_check(project, plan['check_command'])
        stopped = None
    except BaseException as error:   # Interruption included: undo this update's own writes before leaving.
        ok, stopped = False, error
        check = {'status': 'not run', 'gap': 'apply stopped: %s: %s' % (type(error).__name__, str(error)[:300])}
    report.update(backup=backup.relative_to(project).as_posix() + '/' if backup.exists() else None,
                  created=[p for p, _ in done['created']], changed=[p for p, _ in done['changed']], deleted=done['deleted'],
                  section_changed=plan['section_changes'] if any(p == 'AGENTS.md' for p, _ in done['changed']) else [],
                  held=sorted(d['path'] for d in plan['held'] if d['held']), set_aside=plan['set_aside'],
                  left_in_place=[r['path'] for r in plan['removed'] if r['action'] == 'left-in-place'],
                  migrations=plan['migrations'], dependency_hits=plan['dependencies']['total'], check=check)
    if ok:
        review = [r['code'] for r in plan['reasons']
                  if r['code'] in ('set-aside', 'migration-judgment', 'migration-undeclared', 'override-used')]
        report.update(status='applied', review_required=bool(review), review_reasons=sorted(set(review)),
                      next=('get the independent review (UPDATES, "Who updates, and when to review"), then commit and report'
                            if review else 'commit under the project\'s own rules and report (swap step 11)'))
        return OK, report
    unfinished = 'the update did not finish: report the actual state and the gap; do not report it finished'
    try:
        left = restore(project, backup, done) if any(done.values()) else []
    except BaseException as error:
        report.update(status='restore-failed', restore={'error': '%s: %s' % (type(error).__name__, str(error)[:300]),
                                                       'backup_manifest': (backup / 'UPDATE-BACKUP.json').relative_to(project).as_posix()},
                      next='restore by hand from ' + (backup / 'UPDATE-BACKUP.json').relative_to(project).as_posix()
                           + ' (saved files, created and deleted paths), then ' + unfinished)
        return RESTORE_FAILED, report
    if left:
        report.update(status='restore-incomplete', restore={'left': left}, next=unfinished)
        return RESTORE_INCOMPLETE, report
    report.update(status='stopped-restored' if stopped else 'restored', restore={'left': []}, next=unfinished)
    return (STOPPED if stopped else RESTORED), report


def apply_summary(report):
    out = ['Director Pattern update %s: %s -> %s' % (report['status'], report['previous_revision'], report['starter_revision'])]
    for key in ('held', 'set_aside', 'left_in_place', 'created', 'changed', 'deleted'):
        if report.get(key):
            out.append('%s: %s' % (key, ', '.join(report[key])))
    for change in report.get('section_changed', []):
        out.append('Section %s: %s' % (SECTION_KEYS[change['line']], change['to'].strip()[:200]))
    for r in report.get('reasons', []):
        out.append('Refused [%s]: %s' % (r['code'], r['detail']))
    if 'check' in report:
        out.append('Check: ' + json.dumps(report['check']))
    if report.get('restore', {}).get('left'):
        out.append('Restore left (changed by someone else): ' + ', '.join(report['restore']['left']))
    if report.get('next'):
        out.append('Next: ' + report['next'])
    return '\n'.join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('operation', choices=['plan', 'apply'])
    parser.add_argument('--source', required=True, help='staged checkout of the pinned commit (swap step 1)')
    parser.add_argument('--pin', help='the full SHA swap step 1 resolved published main to')
    parser.add_argument('--project', help='project root (default: the folder above this .director)')
    parser.add_argument('--previous-record', help='the record the check command read before this update, when the '
                                                  'section no longer names it (project-relative)')
    parser.add_argument('--hold', action='append', default=[], metavar='PATH', help='hold this payload path')
    parser.add_argument('--no-hold', action='append', default=[], metavar='PATH', help='do not hold this payload path')
    parser.add_argument('--max-hits', type=int, default=200, help='dependency hits listed (all are counted)')
    parser.add_argument('--plan-sha256', help='apply: the plan_sha256 of the plan you reviewed')
    parser.add_argument('--allow-set-aside', action='store_true', help='apply: set locally edited files aside')
    parser.add_argument('--allow-judgment', action='store_true', help='apply: the judgment steps were done by hand')
    parser.add_argument('--allow-dependency-hits', action='store_true', help='apply: each hit was fixed or reported')
    parser.add_argument('--allow-unpublished', action='store_true', help='apply: record a source not shown published')
    parser.add_argument('--text', action='store_true', help='print a short human summary instead of JSON')
    args = parser.parse_args(argv)
    try:
        need(args.max_hits > 0, '--max-hits must be positive')
        if args.operation == 'plan':
            plan, _, _ = build_plan(args)
            print(summary(plan) if args.text else json.dumps(plan, indent=1, ensure_ascii=False))
            return OK if plan['clean'] or plan['already_current'] else NOT_CLEAN
        need(bool(args.plan_sha256), 'apply needs --plan-sha256 from the plan you reviewed')
        code, report = apply(args)
        print(apply_summary(report) if args.text else json.dumps(report, indent=1, ensure_ascii=False))
        return code
    except Exception as error:   # Before apply's own writes begin: an input or tool error, nothing changed.
        print(json.dumps({'tool': TOOL, 'schema_version': SCHEMA, 'operation': args.operation, 'status': 'error',
                          'error': str(error)[:600]}))
        return ERROR


if __name__ == '__main__':
    sys.exit(main())
