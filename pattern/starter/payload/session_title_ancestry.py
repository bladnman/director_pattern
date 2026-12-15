"""Process ancestry for session_title.py: which programs this helper runs under.

A host's environment markers are inherited by every program started below it, even
programs a different host later starts, so a marker alone does not show which host
runs this conversation. The helper reads its own chain of parent processes here and
an adapter counts only when its host's own process is in that chain.

    read(pid=None, proc_root="/proc", platform=None) -> (chain, complete)

`chain` lists Proc records nearest first, starting at the parent of `pid` (default:
this process), so the helper itself is never in it. `complete` is True when the walk
reached PID 1 or a parent of 0. A chain that cannot be read at all is (None, False);
a walk that fails part-way returns what it has with complete False. Nothing here
raises, starts a process or touches the network: macOS uses sysctl and libproc
through ctypes (a sandbox may refuse /bin/ps, which is setuid), Linux reads /proc,
and every other system is unreadable.

The matchers below are shared by the adapters. Each takes one Proc and is pure.
"""
import collections
import os
import sys

Proc = collections.namedtuple("Proc", "pid name path args")
MAX_HOPS = 64
MAX_ARGS = 256           # arguments kept per process
MAX_ARG_CHARS = 4096     # characters kept per argument


# --- reading the chain -----------------------------------------------------------------

def read(pid=None, proc_root="/proc", platform=None):
    """(chain, complete) for the parents of `pid`; never raises."""
    try:
        start = os.getpid() if pid is None else int(pid)
        system = sys.platform if platform is None else platform
        if system == "darwin":
            info = _darwin_reader()
        elif system.startswith("linux"):
            info = lambda p: linux_info(p, proc_root)  # noqa: E731
        else:
            return None, False
        if info is None:
            return None, False
        return walk(start, info)
    except Exception:  # noqa: BLE001 - an unreadable chain, never an error out of the helper
        return None, False


def walk(start, info, max_hops=MAX_HOPS):
    """Follow parent links from `start`. `info(pid)` gives (ppid, name, path, args) or None.

    A process other than PID 1 shown with neither a path nor arguments (as under a sandbox that
    allows the parent links but hides the rest) makes the chain partial even when the walk reaches
    the top: a host could be hiding there, so the chain cannot show that none runs this process.
    """
    first = _safe(info, start)
    if first is None:
        return None, False
    chain, seen, pid, blind = [], {start}, first[0], False
    while len(chain) < max_hops:
        if not isinstance(pid, int) or pid < 0:
            return chain, False
        if pid == 0:
            return chain, not blind         # the top: a parent of 0
        if pid in seen:
            return chain, False             # a loop; stop rather than trust it
        seen.add(pid)
        record = _safe(info, pid)
        if record is None:
            return chain, pid == 1 and not blind   # PID 1 reached even if it cannot be read
        ppid, name, path, args = record
        proc = Proc(pid, name or "", path or "", list(args or []))
        chain.append(proc)
        if pid == 1:
            return chain, not blind
        blind = blind or not (proc.path or proc.args)
        pid = ppid
    return chain, False                     # the hop cap


def _safe(info, pid):
    try:
        record = info(pid)
    except Exception:  # noqa: BLE001
        return None
    return record if isinstance(record, tuple) and len(record) == 4 else None


def _clip(args):
    return [a[:MAX_ARG_CHARS] for a in args[:MAX_ARGS]]


def linux_info(pid, proc_root="/proc"):
    """(ppid, name, path, args) from /proc/<pid>; None when the process cannot be read."""
    base = os.path.join(proc_root, str(pid))
    try:
        with open(os.path.join(base, "stat"), "rb") as handle:
            stat = handle.read(4096).decode("utf-8", "replace")
        # "pid (name) state ppid ...": the name may hold spaces and parentheses, so split after the last ")".
        ppid = int(stat[stat.rindex(")") + 1:].split()[1])
    except (OSError, ValueError, IndexError):
        return None
    name = path = ""
    args = []
    try:
        with open(os.path.join(base, "comm"), "rb") as handle:
            name = handle.read(256).decode("utf-8", "replace").rstrip("\n")
    except OSError:
        name = stat[stat.find("(") + 1:stat.rindex(")")]
    try:
        path = os.readlink(os.path.join(base, "exe"))
    except OSError:
        pass
    try:
        with open(os.path.join(base, "cmdline"), "rb") as handle:
            raw = handle.read(1_000_000)
        args = _clip([a.decode("utf-8", "replace") for a in raw.rstrip(b"\0").split(b"\0")]) if raw.strip(b"\0") else []
    except OSError:
        pass
    return ppid, name, path, args


# struct kinfo_proc on 64-bit Darwin: 648 bytes; extern_proc.p_comm at 243 (17 bytes); eproc.e_ppid at 560.
KINFO_SIZE, COMM_AT, COMM_LEN, PPID_AT = 648, 243, 17, 560


def kinfo_fields(raw):
    """(ppid, name) from a sysctl KERN_PROC_PID reply; None for a reply of any other size (an unknown layout)."""
    if len(raw) != KINFO_SIZE:
        return None
    ppid = int.from_bytes(raw[PPID_AT:PPID_AT + 4], sys.byteorder, signed=True)
    name = raw[COMM_AT:COMM_AT + COMM_LEN].split(b"\0")[0].decode("utf-8", "replace")
    return ppid, name


def parse_procargs(raw):
    """(executable path, argv) from a KERN_PROCARGS2 reply; ("", []) when it is too short.

    The reply is argc (a native int), the executable path, NUL padding, then argc arguments, then
    the environment. Only as many strings as the argument count are kept, so the environment that
    follows is left out; an empty argument stays an empty string. A process that rewrote its
    argument area (Node does when its title is set longer than its arguments), or whose first
    argument is empty, can still show environment strings here, as ps does. The lists are used only
    for matching and are never printed.
    """
    if len(raw) < 4:
        return "", []
    argc = int.from_bytes(raw[:4], sys.byteorder, signed=True)
    exe, _, rest = raw[4:].partition(b"\0")
    body = rest.lstrip(b"\0")                      # the padding after the executable path
    parts = body.split(b"\0")[:-1] if body.endswith(b"\0") else body.split(b"\0") if body else []
    argv = [part.decode("utf-8", "replace") for part in parts[:max(0, min(argc, MAX_ARGS))]]
    return exe.decode("utf-8", "replace"), _clip(argv)


def _darwin_reader():
    """A function giving (ppid, name, path, args) for a pid on macOS, or None when libc cannot be used."""
    import ctypes
    import ctypes.util

    libc = ctypes.CDLL(ctypes.util.find_library("c") or "/usr/lib/libSystem.B.dylib", use_errno=True)
    CTL_KERN, KERN_PROC, KERN_PROC_PID, KERN_PROCARGS2 = 1, 14, 1, 49

    def kinfo(pid):
        mib = (ctypes.c_int * 4)(CTL_KERN, KERN_PROC, KERN_PROC_PID, pid)
        buf = ctypes.create_string_buffer(KINFO_SIZE)
        size = ctypes.c_size_t(KINFO_SIZE)
        if libc.sysctl(mib, 4, buf, ctypes.byref(size), None, 0) != 0:
            return None                     # refused or gone
        return kinfo_fields(buf.raw[:size.value])

    def pidpath(pid):
        buf = ctypes.create_string_buffer(4096)
        return buf.value.decode("utf-8", "replace") if libc.proc_pidpath(pid, buf, 4096) > 0 else ""

    def procargs(pid):
        """(executable path, argv) from KERN_PROCARGS2, best effort; see parse_procargs for what is kept."""
        mib = (ctypes.c_int * 3)(CTL_KERN, KERN_PROCARGS2, pid)
        size = ctypes.c_size_t(0)
        if libc.sysctl(mib, 3, None, ctypes.byref(size), None, 0) != 0 or not 4 <= size.value <= 4_000_000:
            return "", []
        buf = ctypes.create_string_buffer(size.value)
        if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) != 0:
            return "", []
        return parse_procargs(buf.raw[:size.value])

    # The layout check: our own parent as sysctl reads it must be the one the OS reports.
    own = kinfo(os.getpid())
    if own is None or own[0] != os.getppid():
        return None

    def info(pid):
        found = kinfo(pid)
        if found is None:
            return None
        try:
            exe, args = procargs(pid)
        except Exception:  # noqa: BLE001
            exe, args = "", []
        return found[0], found[1], pidpath(pid) or exe, args

    return info


# --- matchers shared by the adapters ---------------------------------------------------

def basename(proc):
    """The last part of the process's executable path, or "" without one."""
    return proc.path.rstrip("/").rsplit("/", 1)[-1] if proc.path else ""


def nearest(chain, test):
    """Index of the first process in `chain` that passes `test`, or None."""
    for index, proc in enumerate(chain):
        if test(proc):
            return index
    return None


def is_codex(proc):
    """The Codex native binary: the desktop app's app-server, the TUI and `codex exec` alike; also a
    release binary kept under its `codex-<target>` name and the desktop app's `codex-code-mode-host`."""
    return any(n == "codex" or n.startswith("codex-") for n in (proc.name, basename(proc)))


def is_claude_engine(proc):
    """A Claude Code engine: a `claude` binary; the native CLI, whose process name is its version
    string, under .../claude/versions/; the desktop app's engine under .../Claude/claude-code...;
    or Node running the npm package."""
    if proc.name == "claude" or basename(proc) == "claude":
        return True
    if "/claude/versions/" in proc.path or "/Claude/claude-code" in proc.path:
        return True
    return (proc.name == "node" or basename(proc) == "node") and \
        any("@anthropic-ai/claude-code" in arg for arg in proc.args)


def is_claude_desktop_launcher(proc):
    """Claude Desktop's own process that starts a conversation's engine: its `disclaimer` helper or
    the app itself, both inside Claude.app."""
    return (basename(proc) == "disclaimer" and "Claude.app" in proc.path) or "/Claude.app/" in proc.path


def is_t3_backend(proc):
    """T3 Code's backend (Electron run as Node), by its product name in the executable path or the
    first two arguments (the executable and its script); a later argument, such as a shell command
    that mentions a t3code folder, does not count. Unverified: read from T3's public source, not
    seen running."""
    text = " ".join([proc.path, *proc.args[:2]]).lower()
    return "t3 code" in text or "t3code" in text


def engine_under(chain, engine_test, parent_test, nearest_only=True):
    """Index of an engine (a process passing `engine_test`) whose parent, the next process up, passes
    `parent_test`; else None. With nearest_only, only the nearest engine is considered: an engine
    started from a shell below another engine belongs to that shell's run, not to the program above."""
    for index, proc in enumerate(chain):
        if engine_test(proc):
            if index + 1 < len(chain) and parent_test(chain[index + 1]):
                return index
            if nearest_only:
                return None
    return None
