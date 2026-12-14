"""Antigravity hosts: the desktop app and the agy CLI.

Both run a local language server whose address and CSRF token the host gives
the agent's shell. The conversation service reads and writes the title
(annotations.title); the write sets that field alone. The host records no author
for a title, so the core's ledger decides who owns it.
"""
import re
import urllib.parse

from session_title_hosts import HostError

SERVICE = "/product.v1.ConversationService/"
LOCAL = {"localhost", "127.0.0.1", "::1"}
TIMEOUT = 3


def _surface(env):
    if env.get("ANTIGRAVITY_LS_VERSION", "").startswith("hub-") or \
            env.get("ANTIGRAVITY_APP_DATA_DIR", "").rstrip("/").endswith("/antigravity"):
        return "desktop"
    return "cli"


def _base(env):
    """http://host:port of the local server, or None when it is absent or not on this machine."""
    address = env.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    if not address:
        return None
    url = address if re.match(r"https?://", address) else "http://" + address
    try:
        parsed = urllib.parse.urlsplit(url)
        parsed.port  # noqa: B018 - raises on a malformed port
    except ValueError:
        return None
    if parsed.scheme != "http" or (parsed.hostname or "") not in LOCAL:
        return None
    return url.rstrip("/")


def _failure(message):
    """A reason for a failed read: not found, refused, or not reached."""
    if message.startswith("HTTP 404"):
        return ("the host's conversation service does not serve this conversation (a subagent's conversation is "
                "not served there); left the title alone")
    if message.startswith("HTTP "):
        return "the host's conversation service refused the read (" + message + "); left the title alone"
    return "could not reach the host's local conversation service (" + message + "); left the title alone"


class Antigravity:
    name = "antigravity"

    def detect(self, env):
        return env.get("ANTIGRAVITY_AGENT") == "1" or bool(env.get("ANTIGRAVITY_LS_ADDRESS"))

    def session_id(self, env):
        value = env.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
        return value or None

    def _call(self, ctx, method, body):
        base, token = _base(ctx.env), ctx.env.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
        if not base or not token:
            raise LookupError
        return ctx.http_post(base + SERVICE + method,
                             {"Connect-Protocol-Version": "1", "x-antigravity-csrf-token": token}, body, TIMEOUT)

    def read(self, ctx, sid):
        try:
            reply = self._call(ctx, "GetConversation", {"conversationId": sid})
        except LookupError:
            return {"title": None, "set_by": "unknown", "note": "the current title could not be read (no local service address or token)"}
        except HostError as error:
            return {"skip": _failure(str(error))}
        annotations = reply.get("annotations") if isinstance(reply, dict) else None
        title = annotations.get("title") if isinstance(annotations, dict) else None
        return {"title": title if isinstance(title, str) else "", "set_by": "unknown"}

    def write(self, ctx, sid, title):
        try:
            self._call(ctx, "UpdateConversation", {"conversationId": sid, "annotations": {"title": title}})
        except LookupError:
            return {"result": "unsupported", "reason": "the host's local service address or token is missing"}
        except HostError as error:
            return {"result": "skipped", "reason": "the host's conversation service refused the title (" + str(error) + ")"}
        return {"result": "applied"}

    def probe(self, ctx, sid):
        return {"surface": _surface(ctx.env),
                "local_service": "present" if _base(ctx.env) else "absent",
                "csrf_token": "present" if ctx.env.get("ANTIGRAVITY_CSRF_TOKEN", "").strip() else "absent",
                "set_by_recorded": False,
                "write": "direct (conversation service)" if _base(ctx.env) else "unsupported"}


ADAPTER = Antigravity()
