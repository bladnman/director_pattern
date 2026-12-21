#!/usr/bin/env python3
"""Show a Director's state in its own conversation title.

    python3 .director/session_title.py set --state active|waiting|action|done [--title "short task name"]
    python3 .director/session_title.py probe

`set` prints one JSON object: result (applied, use_host_tool, skipped, unsupported
or off), title, host, tool, reason and passed_over (hosts whose markers were present
but which do not run this conversation). `use_host_tool` carries the exact tool name
and arguments for the Director to call. `probe` prints what this host offers. Both
always exit 0 (argument errors aside), call no model and reach no network beyond
the host's own local service.

Host markers in the environment are inherited by child processes, so a detected
host counts only when its own process is among this helper's ancestors; the nearest
such host wins. Where the process chain cannot be read, the first detected host is
used only when the other markers are ones it carries with its own; otherwise the
answer is unsupported, as it is when no detected host runs this process.

Formats, with the animal fixed per conversation: active `🐺 RECENT VIDEO`, waiting
`🐺❓ RECENT VIDEO`, action `🐺🖐️ RECENT VIDEO`, done `🐺 Recent Video`. A title the user wrote keeps their exact
words; the markers go to its left and nothing is recased. Turn this off for a
project with "session_title": {"enabled": false} in .director/config.json.

--root names the .director folder that holds config.json and the local ledger; it
defaults to the folder this file is in, and exists for tests.
"""
import argparse
import atexit
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import session_title_hosts  # noqa: E402
except Exception:  # noqa: BLE001 - a missing or broken adapter list still answers in JSON
    session_title_hosts = None
try:
    import session_title_ancestry  # noqa: E402
except Exception:  # noqa: BLE001 - never a crash here; the adapters import it too, so their loading then
    session_title_ancestry = None  # fails and the helper answers unsupported
# A host call failed; the message never carries a secret.
HostError = getattr(session_title_hosts, "HostError", None) or type("HostError", (Exception,), {})

try:
    import fcntl
except ImportError:  # pragma: no cover - POSIX is the supported runtime
    fcntl = None

STATES = ("active", "waiting", "action", "done")
WAITING = "❓"
ACTION = "🖐️"
STATE_MARKERS = {"waiting": WAITING, "action": ACTION}
# Single-codepoint animals, so a leading marker parses exactly.
ANIMALS = ("🐺", "🦊", "🦉", "🦦", "🦡", "🐻", "🦅", "🐢", "🐙", "🦀", "🐝", "🦋",
           "🐳", "🦒", "🦓", "🐧", "🦩", "🐨", "🐼", "🦁", "🐯", "🦘", "🦥", "🐸",
           "🦜", "🦭", "🐘", "🦫", "🐬", "🦌")
LEDGER_DIR = ".session-title"
LEDGER_FILE = "ledger.json"
LEDGER_LIMIT = 300          # conversations kept; the oldest go first
LOCK_WAIT = 2.0             # seconds to wait for another run's ledger lock
JOINERS = ("\u200d", "\ufe0e", "\ufe0f")   # after an animal, these make it part of the user's emoji
MAX_CONFIG = 1_000_000
MAX_LEDGER = 2_000_000
MAX_GITFILE = 4096
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
STDIO_LIFETIME = 10          # seconds a host process may live, whatever it is asked
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")


# --- host access, replaceable in tests -------------------------------------------------

def http_post(url, headers, body, timeout):
    """POST JSON to a host's own local service; never through a proxy, never off this machine."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "http" or (parsed.hostname or "") not in LOCAL_HOSTS:
        raise HostError("refused a non-local address")
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json", **headers}, method="POST")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=timeout) as response:
            raw = response.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        raise HostError(f"HTTP {error.code}") from None
    except (urllib.error.URLError, OSError, ValueError) as error:
        raise HostError(type(error).__name__) from None
    try:
        return json.loads(raw) if raw.strip() else {}
    except ValueError:
        raise HostError("reply was not JSON") from None


class StdioSession:
    """Line-delimited JSON-RPC with a short-lived local process, in its own process group."""

    def __init__(self, argv, env, timeout):
        self.timeout = timeout
        self.end = time.monotonic() + STDIO_LIFETIME   # a fixed limit on the whole session
        self.next_id = 0
        self.buffer = b""
        self.closed = False
        self.process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, env=dict(env), start_new_session=True)
        atexit.register(self.close)
        if self.process.stdin is None or self.process.stdout is None:
            self.close()
            raise HostError("no pipe to the host process")
        self.stdin, self.stdout = self.process.stdin, self.process.stdout

    def _send(self, message):
        try:
            self.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
            self.stdin.flush()
        except (OSError, ValueError) as error:
            raise HostError(type(error).__name__) from None

    def _line(self, deadline, method):
        while b"\n" not in self.buffer:
            left = min(deadline, self.end) - time.monotonic()
            if left <= 0:
                raise HostError(f"{method} timed out")
            ready, _, _ = select.select([self.stdout], [], [], left)
            if not ready:
                raise HostError(f"{method} timed out")
            chunk = os.read(self.stdout.fileno(), 65536)
            if not chunk:
                raise HostError(f"{method}: the host process ended")
            self.buffer += chunk
            if len(self.buffer) > 8_000_000:
                raise HostError(f"{method}: reply too large")
        line, self.buffer = self.buffer.split(b"\n", 1)
        return line

    def notify(self, method, params=None):
        self._send({"method": method, **({"params": params} if params is not None else {})})

    def request(self, method, params=None):
        self.next_id += 1
        wanted = self.next_id
        self._send({"id": wanted, "method": method, **({"params": params} if params is not None else {})})
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                message = json.loads(self._line(deadline, method))
            except ValueError:
                continue
            if not isinstance(message, dict) or message.get("id") != wanted:
                continue  # a notification or another reply
            if "error" in message:
                error = message["error"] if isinstance(message["error"], dict) else {}
                raise HostError(f"{method}: {str(error.get('message', 'error'))[:200]}")
            return message.get("result")

    def close(self):
        """Stop the host process and its process group; safe to call more than once."""
        if self.closed:
            return
        self.closed = True
        with contextlib.suppress(Exception):
            if self.process.stdin is not None:
                self.process.stdin.close()
        with contextlib.suppress(Exception):
            os.killpg(self.process.pid, signal.SIGTERM)
        with contextlib.suppress(Exception):
            self.process.wait(timeout=0.5)
        if self.process.poll() is None:  # still unreaped, so its group id is still its own
            with contextlib.suppress(Exception):
                os.killpg(self.process.pid, signal.SIGKILL)
                self.process.wait(timeout=1)


def read_ancestry():
    """(chain, complete): this process's parents, nearest first; (None, False) when unreadable."""
    if session_title_ancestry is None:
        return None, False
    return session_title_ancestry.read()


class Context:
    def __init__(self, env=None, home=None, http=None, stdio=None, ancestry=None):
        self.env = dict(os.environ if env is None else env)
        self.home = Path(home) if home else Path(self.env.get("HOME") or Path.home())
        self.http_post = http or http_post
        self.open_stdio = stdio or StdioSession
        self.ancestry = ancestry or read_ancestry
        self.cache = {}


# --- title formats --------------------------------------------------------------------

def animal_for(host, sid):
    digest = hashlib.sha256(f"{host}:{sid}".encode("utf-8")).digest()
    return ANIMALS[int.from_bytes(digest[:8], "big") % len(ANIMALS)]


def split_markers(title):
    """(animal or None, words): only our own leading animal and ❓ or 🖐️ are removed."""
    for animal in ANIMALS:
        if title.startswith(animal) and not title[len(animal):].startswith(JOINERS):
            rest = title[len(animal):]
            for marker in (WAITING, ACTION[0]):
                if rest.startswith(marker):
                    rest = rest[len(marker):]
                    rest = rest[1:] if rest.startswith("\ufe0f") else rest
                    break
            return animal, rest[1:] if rest.startswith(" ") else rest
    return None, title


def clean_title(text):
    """A title the Director gives: one line, no control or invisible characters."""
    text = " ".join(text.split())
    return " ".join("".join(ch for ch in text if unicodedata.category(ch) not in ("Cc", "Cf")).split())


def title_case(base):
    """Capitalize each lowercase word; an all-uppercase base is lowered first; mixed-case words stay as written."""
    shouting = base == base.upper() and base != base.lower()

    def word(match):
        value = match.group(0)
        if shouting and value[0].isalpha():
            value = value.lower()
        elif value != value.lower():
            return value            # iOS, macOS, API: already cased by whoever wrote it
        return value[0].upper() + value[1:]
    return WORD.sub(word, base)


def format_title(animal, state, base, owner):
    marker = animal + STATE_MARKERS.get(state, "")
    if owner == "user":
        return f"{marker} {base}"
    words = " ".join(base.split())
    return f"{marker} {title_case(words) if state == 'done' else words.upper()}"


# --- project files ---------------------------------------------------------------------

def read_config(root):
    """(enabled, problem): absent file or key means on; a problem means the switch is unknown."""
    path = root / "config.json"
    if not path.exists():
        return True, None
    try:
        if path.is_symlink() or path.stat().st_size > MAX_CONFIG:
            return None, "config.json is not a plain file of readable size"
        value = json.loads(path.read_bytes())
    except (OSError, ValueError):
        return None, "config.json could not be read"
    section = value.get("session_title") if isinstance(value, dict) else None
    if section is None:
        return True, None
    if not isinstance(section, dict) or not isinstance(section.get("enabled", True), bool):
        return None, 'config.json "session_title" is not {"enabled": true|false}'
    return section.get("enabled", True), None


def ledger_dir_for(root):
    """The ledger folder for `root`, sharing the main checkout's folder from a linked Git worktree."""
    fallback = root / LEDGER_DIR
    try:
        resolved = root.resolve()
        project = resolved.parent
        dot_git = project / ".git"
        if dot_git.is_symlink() or not dot_git.is_file() or dot_git.stat().st_size > MAX_GITFILE:
            return fallback
        raw_gitdir = None
        for line in dot_git.read_text(encoding="utf-8").splitlines():
            if line.startswith("gitdir:"):
                raw_gitdir = line[len("gitdir:"):].strip()
                break
        if not raw_gitdir:
            return fallback
        gitdir = (project / raw_gitdir).resolve()
        commondir = gitdir / "commondir"
        if commondir.is_symlink() or not commondir.is_file() or commondir.stat().st_size > MAX_GITFILE:
            return fallback
        raw_common = commondir.read_text(encoding="utf-8").strip()
        if not raw_common or "\n" in raw_common or "\r" in raw_common:
            return fallback
        common = (gitdir / raw_common).resolve()
        if not common.is_dir() or common.name != ".git":
            return fallback
        main_root = common.parent / resolved.name
        if not main_root.is_symlink() and main_root.is_dir() and main_root != resolved:
            return main_root / LEDGER_DIR
    except (OSError, UnicodeDecodeError, ValueError):
        return fallback
    return fallback


class Ledger:
    """Machine-local memory of the titles this helper wrote, per host and conversation."""

    def __init__(self, root):
        self.dir = ledger_dir_for(root)
        self.path = self.dir / LEDGER_FILE
        self.entries = {}
        self.problem = None
        self.corrupt = False
        self.lock = None
        self.writable = False

    def open(self):
        try:
            self.dir.mkdir(exist_ok=True)
            ignore = self.dir / ".gitignore"
            if not ignore.exists():
                ignore.write_text("# Machine-local; never committed.\n*\n")
            if fcntl is not None:
                self.lock = open(self.dir / ".lock", "a")
                end = time.monotonic() + LOCK_WAIT
                while True:
                    try:
                        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        if time.monotonic() >= end:
                            self.problem = "the local ledger is busy with another run"
                            return self
                        time.sleep(0.05)
        except OSError:
            self.problem = "the local ledger is not writable"
            return self
        self.writable = True
        try:
            if self.path.exists() or self.path.is_symlink():
                if self.path.is_symlink() or self.path.stat().st_size > MAX_LEDGER:
                    raise ValueError
                data = json.loads(self.path.read_bytes())
                entries = data.get("entries") if isinstance(data, dict) else None
                if not isinstance(entries, dict):
                    raise ValueError
                self.entries = {k: v for k, v in entries.items() if valid_entry(v)}
                if len(self.entries) != len(entries):
                    self.corrupt = True
                    self.problem = "the local ledger had invalid entries that were ignored"
        except (OSError, ValueError):
            self.problem = "the local ledger was unreadable and starts again"
            self.corrupt = True
            self.entries = {}
        return self

    def save(self):
        """True when the ledger is on disk."""
        if not self.writable:
            return False
        if len(self.entries) > LEDGER_LIMIT:
            keep = sorted(self.entries.items(), key=lambda item: item[1].get("updated", 0))[-LEDGER_LIMIT:]
            self.entries = dict(keep)
        try:
            handle, temp = tempfile.mkstemp(prefix=".ledger-", dir=self.dir)
            with os.fdopen(handle, "w") as out:
                json.dump({"schema": 1, "entries": self.entries}, out, ensure_ascii=False, indent=1, sort_keys=True)
            os.replace(temp, self.path)
        except OSError:
            self.problem = "the local ledger could not be saved"
            self.writable = False
            return False
        return True

    def close(self):
        if self.lock is not None:
            with contextlib.suppress(OSError):
                self.lock.close()


def valid_entry(value):
    return (isinstance(value, dict) and value.get("animal") in ANIMALS and isinstance(value.get("base"), str)
            and value.get("owner") in ("ours", "user") and isinstance(value.get("known"), list)
            and all(isinstance(t, str) for t in value["known"]))


# --- the decision ----------------------------------------------------------------------

def decide(reading, entry, given, ledger_corrupt=False, records_author=False):
    """(base, owner, note) from the current title, the ledger entry and --title; base None means skip."""
    current = reading.get("title")
    set_by = reading.get("set_by", "unknown")
    if current is None:  # the adapter's note says why
        if entry:
            base = given if (given and entry["owner"] == "ours") else entry["base"]
            return base, entry["owner"], None
        if given:
            return given, "ours", None
        return None, None, "no --title was given"
    if not current.strip():
        base = given or (entry["base"] if entry and entry["owner"] == "ours" else "")
        return (base or None), "ours", (None if base else "the title is empty and no --title was given")
    animal, words = split_markers(current)
    if not words.strip():
        return decide({"title": "", "set_by": set_by}, entry, given,
                      ledger_corrupt=ledger_corrupt, records_author=records_author)
    if set_by == "user":
        return words, "user", "kept the user's title" if given else None
    if entry and current in entry["known"]:
        if entry["owner"] == "ours":
            return given or entry["base"], "ours", None
        return entry["base"], "user", "kept the user's title" if given else None
    if set_by in ("host", "agent"):
        return given or words, "ours", None
    if set_by == "unknown" and not records_author and entry is None and not ledger_corrupt and animal is None:
        return given or words, "ours", None
    return words, "user", "kept the title as the user's words" + ("; --title not used" if given else "")


INHERITED = "the host markers here were inherited from another program; no known host runs this process"
AMBIGUOUS = "markers of several hosts are present and the helper cannot tell which one runs this conversation"


def chain_of(ctx):
    """(chain, complete) from ctx.ancestry(), read once per run; anything malformed counts as unreadable."""
    if "ancestry" not in ctx.cache:
        value = safe(ctx.ancestry)
        chain, complete = value if isinstance(value, tuple) and len(value) == 2 else (None, False)
        if not isinstance(chain, list):
            chain, complete = None, False
        ctx.cache["ancestry"] = (chain, complete is True)
    return ctx.cache["ancestry"]


def runs_at(adapter, chain):
    """The chain index at which this adapter's host runs the helper, or None (also for an adapter without runs)."""
    runs = getattr(adapter, "runs", None)
    index = safe(runs, chain) if callable(runs) else None
    return index if type(index) is int and 0 <= index < len(chain) else None


def choose(adapters, env, ctx):
    """(adapter or None, passed_over names, outcome) for this process.

    outcome: "chosen" (an adapter is returned), "none" (no host's markers are present), "inherited" (the
    whole chain was read and no detected host runs this process) or "ambiguous" (the chain could not be
    read, or not to its top, and markers of several hosts are present that the first does not embed).
    """
    detected = [a for a in adapters if safe(a.detect, env)]
    if not detected:
        return None, [], "none"
    chain, complete = chain_of(ctx)
    if chain is not None:
        found = [(index, order, a) for order, a in enumerate(detected) if (index := runs_at(a, chain)) is not None]
        if found:
            winner = min(found, key=lambda item: item[:2])[2]     # nearest process; ADAPTERS order at a tie
            return winner, [a.name for a in detected if a is not winner], "chosen"
        if complete:
            return None, [a.name for a in detected], "inherited"
    # The chain cannot be read (or stops short of a host): environment order, only where the markers fit together.
    first, others = detected[0], [a.name for a in detected[1:]]
    embeds = getattr(first, "embeds", ()) or ()
    if all(name in embeds for name in others):
        return first, others, "chosen"
    return None, [a.name for a in detected], "ambiguous"


def run_set(state, title, root, ctx):
    out = {"result": "skipped", "title": None, "host": None, "tool": None, "reason": None, "passed_over": []}
    enabled, problem = read_config(root)
    if enabled is False:
        return {**out, "result": "off", "reason": 'conversation titles are off for this project (config.json "session_title")'}
    if enabled is None:
        return {**out, "reason": f"{problem or 'config.json could not be read'}; left the title alone"}
    adapters, problem = load_adapters()
    if problem:
        return {**out, "result": "unsupported", "reason": problem}
    adapter, passed_over, outcome = choose(adapters, ctx.env, ctx)
    out["passed_over"] = passed_over
    if outcome == "inherited":
        return {**out, "result": "unsupported", "reason": INHERITED}
    # unsupported leaves the rename to the Director's own harness, which names the Director's conversation
    # directly rather than through markers a process inherited.
    if outcome == "ambiguous":
        return {**out, "result": "unsupported", "reason": AMBIGUOUS}
    if adapter is None:
        return {**out, "result": "unsupported", "reason": "no known host; use your own rename ability if you have one"}
    out["host"] = adapter.name
    sid = safe(adapter.session_id, ctx.env)
    if not sid:
        return {**out, "result": "unsupported", "reason": "this host gave no conversation id"}
    try:
        reading = safe(adapter.read, ctx, sid) or {
            "title": None, "set_by": "unknown", "note": "the current title could not be read (the host read failed)"}
        if not isinstance(reading, dict):
            reading = {"title": None, "set_by": "unknown", "note": "the current title could not be read"}
        if reading.get("skip"):
            return {**out, "reason": str(reading["skip"])}
        if not isinstance(reading.get("title"), (str, type(None))):
            reading = {**reading, "title": None}
        ledger = Ledger(root).open()
        try:
            key = f"{adapter.name}:{sid}"
            entry = ledger.entries.get(key)
            given = clean_title(title) if title else ""
            base, owner, note = decide(reading, entry, given, ledger_corrupt=ledger.corrupt,
                                       records_author=bool(getattr(adapter, "records_author", False)))
            notes = list(dict.fromkeys(n for n in (reading.get("note"), note, ledger.problem) if n))
            if base is None:
                return {**out, "reason": "; ".join(notes)}
            current = reading.get("title")
            animal = (split_markers(current)[0] if current else None) or (entry or {}).get("animal") \
                or animal_for(adapter.name, sid)
            new = format_title(animal, state, base, owner)
            out["title"] = new
            # Ours from now on: the title we write or ask for, and the title observed just before it.
            known = [new] + ([current] if current else [])
            ledger.entries[key] = {"animal": animal, "base": base, "owner": owner,
                                   "known": list(dict.fromkeys(known)), "updated": int(time.time())}
            saved = ledger.save()   # before the write, so a later run knows this title is ours
            if current is not None and new == current:
                return {**out, "reason": "; ".join(notes + ["the title already shows this state"])}
            if not saved and not getattr(adapter, "records_author", False):
                return {**out, "title": None, "reason": "; ".join(notes + [
                    "the local ledger could not be saved, so a later run would take this title for the user's; "
                    "left the title alone"])}
            written = safe(adapter.write, ctx, sid, new) or {"result": "skipped", "reason": "the host write failed"}
            result = written.get("result")
            if result == "use_host_tool":
                out["tool"] = written.get("tool")
            if written.get("reason"):
                notes.append(written["reason"])
            out["result"] = result if result in ("applied", "use_host_tool", "unsupported", "skipped") else "skipped"
            out["reason"] = "; ".join(notes) or None
            return out
        finally:
            ledger.close()
    finally:
        closer = getattr(adapter, "close", None)
        if closer:
            safe(closer, ctx)


def run_probe(root, ctx):
    enabled, problem = read_config(root)
    adapters, load_problem = load_adapters()
    adapter, passed_over, _ = choose(adapters, ctx.env, ctx)
    chain, complete = chain_of(ctx)
    sid = safe(adapter.session_id, ctx.env) if adapter else None
    facts = safe(adapter.probe, ctx, sid) if adapter else None
    return {"host": adapter.name if adapter else None,
            "session_id": "present" if sid else "absent",
            "config": "on" if enabled else ("off" if enabled is False else f"unknown: {problem}"),
            "ledger": str(ledger_dir_for(root) / LEDGER_FILE),
            "adapters": [a.name for a in adapters],
            "ancestry": "unreadable" if chain is None else ("read" if complete else "partial"),
            "detected": [a.name for a in adapters if safe(a.detect, ctx.env)],
            "passed_over": passed_over,
            "facts": facts if not load_problem else load_problem}


def load_adapters():
    """(adapters, problem): any adapter that cannot load stops the helper, so no host is misread as another."""
    if session_title_hosts is None:
        return [], "session_title_hosts.py is missing or broken; reinstall the Director Pattern payload"
    try:
        return list(session_title_hosts.load()), None
    except Exception as error:  # noqa: BLE001
        return [], f"a host adapter could not be loaded ({str(error)[:200] or type(error).__name__})"


def safe(function, *args):
    """Run one adapter call; an adapter error is treated as no answer, never a crash."""
    try:
        return function(*args)
    except Exception:  # noqa: BLE001
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="the .director folder with config.json and the ledger (default: this file's folder)")
    commands = parser.add_subparsers(dest="command", required=True)
    setter = commands.add_parser("set", help="show a state in this conversation's title")
    setter.add_argument("--state", required=True, choices=STATES)
    setter.add_argument("--title", help="a short task name, used when the title is ours to write")
    commands.add_parser("probe", help="report what this host offers; writes nothing")
    args = parser.parse_args(argv)   # argument errors exit 2 here; nothing below exits non-zero
    with contextlib.suppress(Exception):
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))   # so cleanup runs if the host stops us
    try:
        ctx = Context()
        root = args.root.resolve()
        result = run_set(args.state, args.title, root, ctx) if args.command == "set" else run_probe(root, ctx)
    except BaseException as error:  # noqa: BLE001 - always one JSON object and exit 0
        result = {"result": "skipped", "title": None, "host": None, "tool": None,
                  "reason": f"internal error ({type(error).__name__}); left the title alone", "passed_over": []}
    emit(result)
    return 0


def emit(result):
    """Exactly one JSON object on stdout, in UTF-8 whatever the console encoding; ASCII escapes as the fallback."""
    try:
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8") + b"\n")
        sys.stdout.buffer.flush()
        return
    except Exception:  # noqa: BLE001
        pass
    with contextlib.suppress(Exception):
        sys.stdout.write(json.dumps(result, ensure_ascii=True) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    raise SystemExit(main())
