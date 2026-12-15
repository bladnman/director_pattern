"""T3 Code: it keeps its own thread titles, changed through its thread-update tool.

T3 runs other agents (Codex and Claude Code among them) and gives their shells
T3CODE_THREAD_ID, so their markers come with its own (`embeds`) and it is tried
before them. A helper cannot read T3's title, so the core works from --title and
its ledger.
"""
import re

from session_title_ancestry import engine_under, is_claude_engine, is_codex, is_t3_backend

SAFE_ID = re.compile(r"[A-Za-z0-9_.:-]{1,200}")

# Name and arguments as read from T3's public source; not exercised live.
TOOL = "t3_thread_update"


class T3:
    name = "t3"
    embeds = ("codex", "claude-desktop", "claude-cli")

    def detect(self, env):
        return bool(env.get("T3CODE_THREAD_ID", "").strip())

    def runs(self, chain):
        # An engine (codex or claude) started directly by T3's backend. The engine's index, so at a tie T3
        # wins by ADAPTERS order, and an engine started nearer, from one of T3's shells, wins by nearness.
        # Unverified: T3's process layout is read from its public source, not seen running.
        return engine_under(chain, lambda p: is_codex(p) or is_claude_engine(p), is_t3_backend, nearest_only=False)

    def session_id(self, env):
        value = env.get("T3CODE_THREAD_ID", "").strip()
        return value if SAFE_ID.fullmatch(value) else None

    def read(self, ctx, sid):
        return {"title": None, "set_by": "unknown", "note": "the current title could not be read (this host offers no read)"}

    def write(self, ctx, sid, title):
        return {"result": "use_host_tool",
                "tool": {"name": TOOL, "arguments": {"threadId": sid, "title": title}, "verified": False}}

    def probe(self, ctx, sid):
        return {"surface": "t3", "title_readable": False, "set_by_recorded": False, "write": "use_host_tool " + TOOL}


ADAPTER = T3()
