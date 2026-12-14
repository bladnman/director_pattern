"""T3 Code: it keeps its own thread titles, changed through its thread-update tool.

T3 runs other agents (Codex among them) and gives their shells T3CODE_THREAD_ID,
so it is tried before them. A helper cannot read T3's title, so the core works
from --title and its ledger.
"""
import re

SAFE_ID = re.compile(r"[A-Za-z0-9_.:-]{1,200}")

# Name and arguments as read from T3's public source; not exercised live.
TOOL = "t3_thread_update"


class T3:
    name = "t3"

    def detect(self, env):
        return bool(env.get("T3CODE_THREAD_ID", "").strip())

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
