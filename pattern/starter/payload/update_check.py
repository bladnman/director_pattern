#!/usr/bin/env python3
"""Project-local daily discovery. No payload downloads, installation, or request-store I/O."""
import argparse
import contextlib
import fcntl
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request

VERSION_URL = "https://director.metal-sole.com/version.json"
GIT_REFS_URL = "https://github.com/bladnman/director_pattern/info/refs?service=git-upload-pack"
RAW_MANIFEST_URL = "https://raw.githubusercontent.com/bladnman/director_pattern/{sha}/pattern/starter/manifest.json"
SOURCE = "https://github.com/bladnman/director_pattern"
DAY = 24 * 60 * 60
TIMEOUT = 4
MAX_RESPONSE_BYTES = 65_536
USER_AGENT = "Director-Pattern-update-check"
MODES = {"notify", "automatic", "off"}
SHA = re.compile(r"[0-9a-f]{40}\Z")
REVISION = re.compile(r"[0-9A-Za-z._-]{1,32}\Z")
PKT_LEN = re.compile(r"[0-9a-fA-F]{4}\Z")


class CheckError(ValueError):
    pass


def sha(value):
    """Validate a 40-character lowercase Git SHA."""
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise CheckError("Expected a full lowercase Git SHA")
    return value


def valid_revision(value):
    """Validate and normalize a starter_revision string."""
    if not isinstance(value, str):
        raise CheckError("Expected a starter_revision string")
    normalized = value.strip()
    if not REVISION.fullmatch(normalized):
        raise CheckError("Invalid starter_revision")
    return normalized


def _extract_revision(value):
    """The record's top-level starter_revision, otherwise its source's (where a generated project's setup receipt and
    provenance record it). None when neither is a valid revision."""
    source = value.get("source")
    for rev in (value.get("starter_revision"), source.get("starter_revision") if isinstance(source, dict) else None):
        if isinstance(rev, str) and REVISION.fullmatch(rev.strip()):
            return rev.strip()
    return None


def read_json(path, default=None):
    """Read a bounded JSON object while refusing symlinks."""
    if path.is_symlink():
        raise CheckError(f"Refusing symlink: {path.name}")
    if not path.exists():
        return default
    if path.stat().st_size > 2_000_000:
        raise CheckError(f"Oversized local metadata: {path.name}")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise CheckError(f"Expected object: {path.name}")
    return value


def atomic_json(path, value):
    """Atomically write a JSON object without following symlinks."""
    if path.is_symlink():
        raise CheckError(f"Refusing symlink: {path.name}")
    fd, temporary = tempfile.mkstemp(prefix=".update-check-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextlib.contextmanager
def lock(root):
    # One nonblocking lock covers check and preference writes on this machine.
    # Never unlink it: another process may already hold its inode.
    path = root / ".update-check.lock"
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        yield True
    finally:
        os.close(fd)


def policy(root):
    """Read and validate the project-local update policy."""
    value = read_json(root / "update-policy.json", {"schema_version": 1, "mode": "notify"})
    if value.get("schema_version") != 1 or value.get("mode") not in MODES:
        raise CheckError("Unsupported update policy; preserve it for review")
    if value["mode"] == "automatic" and (not isinstance(value.get("authorization"), str) or not value["authorization"].strip()):
        raise CheckError("Automatic policy needs a recorded user authorization source")
    return value


def set_policy(root, mode, authorization, now=None):
    """Persist the project-local update policy under the nonblocking lock."""
    if mode not in MODES or not authorization.strip():
        raise CheckError("A supported mode and user-source reference are required")
    with lock(root) as acquired:
        if not acquired:
            return {"status": "busy", "action": "none"}
        existing = policy(root)  # Do not overwrite an unknown schema or corrupted policy.
        value = dict(existing, schema_version=1, mode=mode,
                     authorization=authorization, changed_at=time.time() if now is None else now)
        atomic_json(root / "update-policy.json", value)
        # Deliberately do not reset last_attempt or launch a same-day retry.
        return {"status": "policy_saved", "mode": mode, "action": "none"}


def http_get(url):
    """Fetch bounded HTTPS metadata without redirects or credentials."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise CheckError("Refusing non-HTTPS metadata URL")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, request, fp, code, msg, headers, newurl):
            raise CheckError("Unexpected redirect")

    with urllib.request.build_opener(NoRedirect()).open(request, timeout=TIMEOUT) as response:
        body = response.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise CheckError("Oversized metadata response")
        return body


def _bounded_bytes(raw):
    if isinstance(raw, bytes):
        data = raw
    elif isinstance(raw, str):
        data = raw.encode("utf-8")
    else:
        raise CheckError("Unexpected metadata response")
    if len(data) > MAX_RESPONSE_BYTES:
        raise CheckError("Oversized metadata response")
    return data


def _fetch_json(getter, url):
    raw = getter(url)
    if isinstance(raw, dict):
        _bounded_bytes(json.dumps(raw))
        return raw
    value = json.loads(_bounded_bytes(raw).decode("utf-8"))
    if not isinstance(value, dict):
        raise CheckError("Unexpected JSON metadata response")
    return value


def parse_git_refs(raw):
    """Extract refs/heads/main SHA from a Git smart-HTTP pkt-line response."""
    data = _bounded_bytes(raw)
    pos = 0
    main_sha = None
    while pos < len(data):
        if pos + 4 > len(data):
            raise CheckError("Truncated Git pkt-line header")
        header = data[pos:pos + 4].decode("ascii")
        if not PKT_LEN.fullmatch(header):
            raise CheckError("Invalid Git pkt-line header")
        pos += 4
        if header in ("0000", "0001", "0002"):
            continue
        length = int(header, 16)
        if length < 4 or pos + (length - 4) > len(data):
            raise CheckError("Truncated or invalid Git pkt-line record")
        payload = data[pos:pos + length - 4]
        pos += length - 4
        if payload.startswith(b"#"):
            continue
        line = payload.split(b"\x00", 1)[0].rstrip(b"\r\n").decode("utf-8")
        parts = line.split(" ")
        if len(parts) == 2 and parts[1] == "refs/heads/main":
            parsed_sha = sha(parts[0])
            if main_sha is not None and main_sha != parsed_sha:
                raise CheckError("Conflicting refs/heads/main entries")
            main_sha = parsed_sha
    if main_sha is None:
        raise CheckError("Missing refs/heads/main in Git refs")
    return main_sha


def discover_upstream(previous_sha, current_revision, http_get=http_get):
    """Resolve upstream main SHA and starter_revision with Cloudflare primary and GitHub fallback."""
    try:
        primary = _fetch_json(http_get, VERSION_URL)
        if type(primary.get("schema_version")) is not int or primary["schema_version"] != 1:
            raise CheckError("Unsupported version metadata schema")
        source = primary.get("source")
        if not isinstance(source, str) or source.rstrip("/") != SOURCE:
            raise CheckError("Unexpected version metadata source")
        main_sha = sha(primary.get("source_sha"))
        upstream_rev = valid_revision(primary.get("starter_revision"))
        return main_sha, upstream_rev, "cloudflare"
    except (CheckError, OSError, ValueError):
        pass
    main_sha = parse_git_refs(http_get(GIT_REFS_URL))
    if main_sha == previous_sha and current_revision is not None:
        return main_sha, current_revision, "github-git"
    manifest = _fetch_json(http_get, RAW_MANIFEST_URL.format(sha=main_sha))
    if manifest.get("format") != "director-flat-starter":
        raise CheckError("Unexpected upstream starter manifest format")
    upstream_rev = valid_revision(manifest.get("starter_revision"))
    return main_sha, upstream_rev, "github-raw"


def format_notice(current_revision, upstream_revision):
    """Format the user-facing update notice for notify mode."""
    if current_revision is not None:
        return (f'Director Pattern {upstream_revision} is available '
                f'(you have {current_revision}). Say "update director pattern" to update.')
    return (f'Director Pattern {upstream_revision} is available '
            f'(current version unrecorded). Say "update director pattern" to update.')


def _normalize_absolute(path):
    normalized = Path(os.path.abspath(path))
    if sys.platform == "darwin":
        for alias in ("/tmp", "/var", "/etc"):
            if str(normalized).startswith(alias + "/") and os.path.realpath(alias) == "/private" + alias:
                normalized = Path("/private" + str(normalized))
                break
    return normalized


def _resolve_root_path(root, raw_path, label="Receipt"):
    root = Path(root).resolve(strict=True)
    raw = Path(raw_path)
    path = _normalize_absolute(raw) if raw.is_absolute() else _normalize_absolute(root.parent / raw)
    if not path.resolve().is_relative_to(root):
        raise CheckError(f"{label} must be inside this installation")
    if path.is_symlink():
        raise CheckError(f"Refusing symlink: {path.name}")
    cur = path
    while cur != root and cur.is_relative_to(root):
        if cur.is_symlink():
            raise CheckError(f"Refusing symlink: {cur.name}")
        cur = cur.parent
    return path


def _resolve_receipt(root, receipt_path):
    """Resolve the receipt path inside root, defaulting to root/install.json when omitted."""
    root = Path(root).resolve(strict=True)
    target = root / "install.json" if receipt_path is None else receipt_path
    return _resolve_root_path(root, target, "Receipt")


def _check_stale_receipt_pointer(root, receipt_path, previous_sha, current_revision):
    """Fail closed when an explicit --receipt points elsewhere than a newer 3.18+ install.json."""
    if receipt_path is None:
        return
    root = Path(root).resolve(strict=True)
    receipt = _resolve_root_path(root, receipt_path, "Receipt")
    install_path = root / "install.json"
    if receipt == _normalize_absolute(install_path):
        return
    if not install_path.exists() or install_path.is_symlink() or not install_path.is_file():
        return
    try:
        install_value = read_json(install_path)
    except (CheckError, OSError, ValueError):
        return
    if not isinstance(install_value, dict):
        return
    updated_at = install_value.get("updated_at")
    if not isinstance(updated_at, str) or not updated_at.strip():
        return
    install_source = install_value.get("source")
    if not isinstance(install_source, dict):
        return
    install_sha = install_source.get("sha")
    if not isinstance(install_sha, str) or not SHA.fullmatch(install_sha):
        return
    if install_sha == previous_sha:
        return
    receipt_rel = receipt.relative_to(root.parent).as_posix()
    receipt_rev = current_revision if current_revision is not None else previous_sha[:12]
    install_rev = _extract_revision(install_value) or install_sha[:12]
    raise CheckError(
        f"Update check points to {receipt_rel} ({receipt_rev}) while "
        f".director/install.json records {install_rev}; "
        "switch the project section's Update check line to .director/install.json or omit --receipt"
    )


def installed_source(root, receipt_path=None):
    """Validate and return the installed receipt's published source SHA and optional tree SHA."""
    # The Director supplies the project section's exact current pointer (or defaults to install.json). No newest-file guesses.
    receipt = _resolve_receipt(root, receipt_path)
    value = read_json(receipt)
    if value is None:
        raise CheckError("Installed receipt is missing; check the project section's Update check line and .director/install.json")
    source = value.get("source")
    if not isinstance(source, dict) or source.get("url", "").rstrip("/") != SOURCE:
        raise CheckError("Receipt needs source.url and source.sha for the canonical repository")
    if source.get("published") is not True:
        raise CheckError("Receipt needs an authoritative published base; retain local deltas separately")
    revision = sha(source.get("sha"))
    tree = source.get("pattern_tree_sha")
    if tree is not None:
        tree = sha(tree)
    return revision, tree


def installed_revision(root, receipt_path=None):
    """Resolve the installed starter_revision from the receipt, technical receipt, or install.json."""
    root = Path(root).resolve(strict=True)
    receipt = _resolve_receipt(root, receipt_path)
    value = read_json(receipt)
    if value is None:
        raise CheckError("Installed receipt is missing; check the project section's Update check line and .director/install.json")
    rev = _extract_revision(value)
    if rev is not None:
        return rev
    integration = value.get("integration")
    if isinstance(integration, dict) and isinstance(integration.get("technical_receipt"), str):
        rel = integration["technical_receipt"]
        rel_path = Path(rel)
        if not rel.strip() or rel_path.is_absolute() or ".." in rel_path.parts:
            raise CheckError("Technical receipt must be a safe relative path inside this installation")
        for candidate in (root / rel_path, root.parent / rel_path):
            if candidate.is_symlink():
                raise CheckError(f"Refusing symlink: {candidate.name}")
            if candidate.exists():
                resolved_candidate = _resolve_root_path(root, candidate, "Technical receipt")
                tech = read_json(resolved_candidate)
                if tech is not None:
                    rev = _extract_revision(tech)
                    if rev is not None:
                        return rev
                break
    source = value.get("source")
    previous_sha = source.get("sha") if isinstance(source, dict) else None
    install_path = root / "install.json"
    if install_path.is_symlink():
        raise CheckError("Refusing symlink: install.json")
    if install_path.exists() and isinstance(previous_sha, str):
        install_value = read_json(install_path)
        if install_value is not None:
            install_source = install_value.get("source")
            if isinstance(install_source, dict) and install_source.get("sha") == previous_sha:
                rev = _extract_revision(install_value)
                if rev is not None:
                    return rev
    return None


def check(root, receipt_path=None, *, now=None, fetch=None):
    """Run the rolling 24-hour update discovery check and return a bounded JSON-ready dict."""
    root = Path(root).resolve(strict=True)
    now = time.time() if now is None else now
    if not isinstance(now, (int, float)) or not math.isfinite(now) or now < 0:
        raise CheckError("Invalid current time")
    getter = http_get if fetch is None else fetch
    with lock(root) as acquired:
        if not acquired:
            return {"status": "busy", "action": "none"}
        cache_usable = False
        try:
            cache = read_json(root / ".update-check.json", {"schema_version": 1})
            if cache.get("schema_version") != 1:
                raise CheckError("Unsupported daily cache; preserve it for review")
            if "baseline" in cache:
                baseline = cache["baseline"]
                if not isinstance(baseline, dict):
                    raise CheckError("Invalid cached baseline; preserve cache for review")
                sha(baseline.get("source_sha"))
                if "pattern_tree_sha" in baseline:
                    sha(baseline.get("pattern_tree_sha"))
            last = cache.get("last_attempt")
            if last is not None:
                if not isinstance(last, (int, float)) or not math.isfinite(last) or last < 0:
                    raise CheckError("Invalid last_attempt; preserve cache for review")
                if now - last < DAY:
                    return {"status": "throttled", "action": "none", "last_attempt": last, "next_check_at": last + DAY}
            cache_usable = True
            mode = policy(root)["mode"]
            if mode == "off":
                return {"status": "off", "action": "none"}
            # Persist before network/receipt work; interruption/failure also consumes this window.
            cache.update(last_attempt=now, result="checking")
            atomic_json(root / ".update-check.json", cache)
            previous, _ = installed_source(root, receipt_path)
            current_revision = installed_revision(root, receipt_path)
            _check_stale_receipt_pointer(root, receipt_path, previous, current_revision)
            main_sha, upstream_rev, metadata_source = discover_upstream(previous, current_revision, getter)
            if main_sha == previous:
                available = False
            elif current_revision is not None:
                available = upstream_rev != current_revision
            else:
                available = True
            result = {
                "status": "available" if available else "current",
                "action": "none",
                "mode": mode,
                "current_revision": current_revision,
                "upstream_revision": upstream_rev,
                "source_sha": previous,
                "upstream_sha": main_sha,
                "metadata_source": metadata_source,
                "next_check_at": now + DAY,
            }
            if available:
                if mode == "notify":
                    result.update(action="notify", message=format_notice(current_revision, upstream_rev))
                else:
                    result["action"] = "request_safe_update"
            cache["baseline"] = {"source_sha": previous}
            cache.update(result=result, last_success=now)
            atomic_json(root / ".update-check.json", cache)
            return result
        except (CheckError, OSError, ValueError, TypeError, AttributeError) as error:
            # Corrupt cache cannot safely establish a daily window: no network and no repair.
            # If our attempt reservation succeeded, retain its timestamp and failure.
            if cache_usable:
                cache["last_attempt"] = now
                cache["result"] = {"status": "error", "error": str(error)}
                atomic_json(root / ".update-check.json", cache)
            return {"status": "error", "action": "none", "error": str(error),
                    "next_check_at": now + DAY if cache_usable else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="Installed .director directory")
    commands = parser.add_subparsers(dest="command", required=True)
    daily = commands.add_parser("check")
    daily.add_argument("--receipt", default=None,
                       help="Exact receipt pointer from project section, relative to project root (defaults to <root>/install.json)")
    preference = commands.add_parser("set-policy")
    preference.add_argument("mode", choices=sorted(MODES))
    preference.add_argument("--authorization", required=True, help="Reference to the user's policy instruction")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        result = (check(root, args.receipt) if args.command == "check" else
                  set_policy(root, args.mode, args.authorization))
    except (CheckError, OSError, ValueError) as error:
        result = {"status": "error", "action": "none", "error": str(error)}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 1 if result["status"] == "error" else 0


if __name__ == "__main__":
    raise SystemExit(main())
