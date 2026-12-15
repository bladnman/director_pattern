"""Claude Code hosts: the desktop app's Code tab, then the terminal CLI.

Desktop: the app keeps the title and who set it in its own session record, read
here and never written; a title change is a call to the app's own tool. A `claude`
run started from a desktop conversation's shell keeps that conversation's desktop
markers but has its own session id, so it is left alone. CLI: a sidecar records who
set a custom title; no route lets a helper rename it.
"""
import json
from pathlib import Path
import re

from session_title_ancestry import engine_under, is_claude_desktop_launcher, is_claude_engine, nearest

SAFE_ID = re.compile(r"[A-Za-z0-9_.-]{1,200}")
MAX_RECORD = 32_000_000
MAX_SIDECAR = 100_000
DESKTOP_TOOL = "mcp__ccd_session_mgmt__set_session_title"
DESKTOP_SET_BY = {"user": "user", "auto": "host", "tool": "agent"}
CLI_SET_BY = {"user": "user", "command": "user", "remote": "user", "auto": "host", "model": "host", "hook": "host"}


def _id(value):
    value = (value or "").strip()
    return value if SAFE_ID.fullmatch(value) and value not in (".", "..") else None


def _json_file(path, limit):
    if not path.is_file() or path.is_symlink() or path.stat().st_size > limit:
        return None
    value = json.loads(path.read_bytes())
    return value if isinstance(value, dict) else None


class Desktop:
    name = "claude-desktop"
    records_author = True
    embeds = ("claude-cli",)

    def detect(self, env):
        return (env.get("CLAUDE_CODE_HOST_SESSION_ID", "").startswith("local_")
                or env.get("CLAUDE_CODE_ENTRYPOINT") == "claude-desktop")

    def runs(self, chain):
        # The nearest Claude engine, started by the desktop app itself. A nearest engine whose parent is a
        # shell is a `claude` run started from a conversation's shell, not the desktop conversation.
        return engine_under(chain, is_claude_engine, is_claude_desktop_launcher)

    def session_id(self, env):
        return _id(env.get("CLAUDE_CODE_HOST_SESSION_ID"))

    def record_path(self, ctx, sid):
        account, org = _id(ctx.env.get("CLAUDE_CODE_ACCOUNT_UUID")), _id(ctx.env.get("CLAUDE_CODE_ORGANIZATION_UUID"))
        if not (account and org):
            return None
        return (ctx.home / "Library" / "Application Support" / "Claude" / "claude-code-sessions"
                / account / org / (sid + ".json"))

    def read(self, ctx, sid):
        path = self.record_path(ctx, sid)
        try:
            record = _json_file(path, MAX_RECORD) if path else None
        except (OSError, ValueError):
            record = None
        if record is None or not isinstance(record.get("title", ""), str):
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (no readable session record)"}
        own, here = record.get("cliSessionId"), ctx.env.get("CLAUDE_CODE_SESSION_ID", "").strip()
        if isinstance(own, str) and own and here and own != here:
            return {"skip": "a child run started from a desktop conversation's shell "
                            "(only that conversation's own Director shows its state)"}
        source = record.get("titleSource")
        return {"title": record.get("title") or "",
                "set_by": DESKTOP_SET_BY.get(source, "unknown") if isinstance(source, str) else "unknown"}

    def write(self, ctx, sid, title):
        return {"result": "use_host_tool",
                "tool": {"name": DESKTOP_TOOL, "arguments": {"session_id": "self", "title": title}, "verified": True}}

    def probe(self, ctx, sid):
        path = self.record_path(ctx, sid) if sid else None
        reading = self.read(ctx, sid) if path else {"title": None}
        return {"surface": "desktop", "title_readable": reading.get("title") is not None,
                "set_by_recorded": reading.get("set_by", "unknown") != "unknown",
                "write": "use_host_tool " + DESKTOP_TOOL}


class Cli:
    name = "claude-cli"
    records_author = True
    embeds = ()

    def detect(self, env):
        return env.get("CLAUDECODE") == "1"

    def runs(self, chain):
        # The nearest Claude engine, whoever started it.
        return nearest(chain, is_claude_engine)

    def session_id(self, env):
        return _id(env.get("CLAUDE_CODE_SESSION_ID"))

    def sidecar(self, ctx, sid):
        config = Path(ctx.env["CLAUDE_CONFIG_DIR"]) if ctx.env.get("CLAUDE_CONFIG_DIR") else ctx.home / ".claude"
        projects = config / "projects"
        cwd = ctx.env.get("PWD") or ""
        guess = projects / re.sub(r"[^A-Za-z0-9]", "-", cwd) / sid / "custom-title.json"
        if cwd and guess.is_file():
            return guess
        return next(iter(sorted(projects.glob("*/" + sid + "/custom-title.json"))), None) if projects.is_dir() else None

    def read(self, ctx, sid):
        try:
            path = self.sidecar(ctx, sid)
            value = _json_file(path, MAX_SIDECAR) if path else None
        except (OSError, ValueError):
            value = None
        if value is None or not isinstance(value.get("customTitle"), str):
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (no custom-title record)"}
        by = value.get("by")
        return {"title": value["customTitle"], "set_by": CLI_SET_BY.get(by, "unknown") if isinstance(by, str) else "unknown"}

    def write(self, ctx, sid, title):
        return {"result": "unsupported", "reason": "this host offers a helper no rename route"}

    def probe(self, ctx, sid):
        reading = self.read(ctx, sid) if sid else {"title": None}
        return {"surface": "cli", "title_readable": reading["title"] is not None,
                "set_by_recorded": reading.get("set_by", "unknown") != "unknown", "write": "unsupported"}


DESKTOP = Desktop()
CLI = Cli()
