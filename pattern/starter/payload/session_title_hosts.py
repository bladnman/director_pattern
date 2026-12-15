"""Host adapters for session_title.py, in the order they are tried.

Each adapter module beside this file serves one host family. Adding or fixing a
host is one adapter module (plus its test) and one line in ADAPTERS; the core and
the card stay as they are.

Environment markers are inherited by every child process, including programs that
another host later starts, so a host counts only when its own process is among the
helper's ancestors (session_title_ancestry.py reads the chain). When several detected
hosts are ancestors, the nearest one wins: the nearest harness is the one whose
conversation this process belongs to. ADAPTERS order breaks ties at the same process,
and it is the fallback when the chain cannot be read; there the first detected host
is chosen only if every other detected host is one it embeds.

An adapter is an object with these members. `ctx` is session_title.Context: its
`env` (a mapping), `home` (a Path), `ancestry()` (the process chain as
(chain, complete)), `http_post(url, headers, body, timeout)` (a localhost JSON
POST that returns the decoded reply or raises HostError),
`open_stdio(argv, env, timeout)` (a line-delimited JSON-RPC session with
`request(method, params)`, `notify(method, params)` and `close()`) and `cache` (a
dict the adapter may use between calls in one run). Tests replace any of them.

    name                      stable host label, such as "claude-desktop"
    records_author            optional, default False: True when the host records who set a title,
                              so the core may write even when its own ledger cannot be saved
    detect(env) -> bool       this host's markers are in the environment; env only, no I/O
    runs(chain) -> int|None   optional: the index in `chain` (session_title_ancestry Proc records,
                              nearest first) of the process that shows this host runs the helper,
                              or None; pure, no I/O. Without it the adapter is chosen only when
                              the chain cannot be read
    embeds                    optional tuple, default (): names of other adapters whose markers this
                              host is expected to carry with its own (the engines it runs)
    session_id(env) -> str|None   the id of this conversation, or None
    read(ctx, sid) -> dict    {"title": str or None (None: the host offers no read),
                               "set_by": "user" | "host" | "agent" | "unknown",
                               "skip": None or a reason to leave this conversation alone,
                               "note": optional text for the reason}
    write(ctx, sid, title) -> dict
                              {"result": "applied"} after a direct write;
                              {"result": "use_host_tool", "tool": {"name", "arguments",
                               "verified": bool}} when the Director must call a tool;
                              {"result": "unsupported" | "skipped", "reason": text}
    probe(ctx, sid) -> dict   facts for `session_title.py probe`; no writes, no processes,
                              no host calls; secrets only as "present" or "absent"
    close(ctx)                optional; release anything read() opened

"set_by" is what the host records: "user" (a person named it), "host" (the host's
own automatic title), "agent" (an agent set it through the host) or "unknown" (the
host records nothing). Every adapter returns quietly: an error becomes "skip",
"unsupported" or a None title with a note, never an exception out of the adapter.
"""
import importlib

# Module and attribute of each adapter, tried in this order.
ADAPTERS = (
    ("session_title_host_t3", "ADAPTER"),
    ("session_title_host_codex", "ADAPTER"),
    ("session_title_host_antigravity", "ADAPTER"),
    ("session_title_host_claude", "DESKTOP"),
    ("session_title_host_claude", "CLI"),
)


class HostError(Exception):
    """A host call failed; the message never carries a secret."""


def load():
    """The adapter objects, in order. A module that fails to import raises HostError naming it: skipping it
    could let a later adapter claim that host's conversations."""
    found = []
    for module_name, attribute in ADAPTERS:
        try:
            found.append(getattr(importlib.import_module(module_name), attribute))
        except Exception as error:  # noqa: BLE001
            raise HostError(f"{module_name} ({type(error).__name__})") from None
    return found
