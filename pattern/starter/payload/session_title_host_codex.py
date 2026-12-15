"""Codex hosts: the desktop app and the CLI, told apart by the thread's originator.

One short-lived `codex app-server` on stdio reads the thread (thread/read) and, for
a CLI thread, sets its name (thread/name/set). The desktop app shows a title only
through its own tool, so a desktop thread gets that tool call instead. The server
records no author for a name, so the core's ledger decides who owns it. Subagent
threads and non-interactive runs are left alone.
"""
import shutil

from session_title_ancestry import is_codex, nearest
from session_title_hosts import HostError

TIMEOUT = 5
# For this one short-lived process only: no plugins load. The core also caps the process's whole lifetime.
LAUNCH = ["app-server", "--disable", "plugins", "--listen", "stdio://"]
DESKTOP_ORIGINATOR = "Codex Desktop"
# Name and arguments as read from the desktop app's source; not exercised live.
DESKTOP_TOOL = "mcp__codex_app__set_thread_title"


def _binary(env):
    return shutil.which("codex", path=env.get("PATH"))


class Codex:
    name = "codex"
    embeds = ()

    def detect(self, env):
        return bool(env.get("CODEX_THREAD_ID", "").strip())

    def runs(self, chain):
        # The nearest codex process: the desktop app's app-server, the TUI or `codex exec`.
        return nearest(chain, is_codex)

    def session_id(self, env):
        return env.get("CODEX_THREAD_ID", "").strip() or None

    def _session(self, ctx):
        if "session" not in ctx.cache:
            binary = _binary(ctx.env)
            if not binary:
                raise LookupError
            session = ctx.open_stdio([binary, *LAUNCH], ctx.env, TIMEOUT)
            ctx.cache["session"] = session
            session.request("initialize", {"clientInfo": {"name": "director-session-title", "version": "1"}})
            session.notify("initialized")
        return ctx.cache["session"]

    def read(self, ctx, sid):
        try:
            reply = self._session(ctx).request("thread/read", {"threadId": sid})
        except LookupError:
            ctx.cache["surface"] = "unknown"
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (no codex command)"}
        except (HostError, OSError) as error:
            ctx.cache["surface"] = "unknown"
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (" + str(error) + ")"}
        thread = reply.get("thread") if isinstance(reply, dict) else None
        if not isinstance(thread, dict):
            ctx.cache["surface"] = "unknown"
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (no thread in the reply)"}
        source = thread.get("source")
        if thread.get("parentThreadId") or thread.get("threadSource") == "subagent" or \
                (isinstance(source, dict) and "subAgent" in source) or \
                (isinstance(source, str) and source.lower() == "subagent"):
            return {"skip": "a subagent thread; only a Director's own conversation shows its state"}
        originator = thread.get("originator") or ""
        if originator == "codex_exec" or source == "exec":
            return {"skip": "a non-interactive run has no conversation list to show a title in"}
        if thread.get("threadSource") == "automation":
            return {"skip": "an automation's thread; only a Director's own conversation shows its state"}
        ctx.cache["surface"] = "desktop" if originator == DESKTOP_ORIGINATOR else "cli"
        name = thread.get("name")
        return {"title": name if isinstance(name, str) else "", "set_by": "unknown"}

    def write(self, ctx, sid, title):
        surface = ctx.cache.get("surface")
        if surface == "desktop":
            return {"result": "use_host_tool",
                    "tool": {"name": DESKTOP_TOOL, "arguments": {"title": title, "threadId": sid}, "verified": False}}
        if surface != "cli":
            return {"result": "unsupported", "reason": "could not tell which Codex app holds this thread"}
        try:
            self._session(ctx).request("thread/name/set", {"threadId": sid, "name": title})
        except (LookupError, HostError, OSError) as error:
            return {"result": "skipped", "reason": "the thread name was not set (" + str(error) + ")"}
        return {"result": "applied"}

    def close(self, ctx):
        session = ctx.cache.pop("session", None)
        if session is not None:
            session.close()

    def probe(self, ctx, sid):
        return {"surface": "read from the thread at set time", "codex_command": "present" if _binary(ctx.env) else "absent",
                "set_by_recorded": False, "write": "thread/name/set for a CLI thread; use_host_tool for a desktop thread"}


ADAPTER = Codex()
