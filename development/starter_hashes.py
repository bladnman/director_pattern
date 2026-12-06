#!/usr/bin/env python3
"""Regenerate or verify pattern/starter/hashes.json from this repository's Git history.

For every starter_revision found in the history of HEAD (commits from before the
revision number existed are grouped as "unrecorded"), record the SHA-256 of each
installed payload file under its installed path (".director/<name>") and of
agents/block.md. The working tree's bytes count for its own manifest revision, so
a revision being prepared is covered before it is committed. The manifest's
"removed" list is every payload name of a recorded revision that the current payload
lacks; a name only the unrecorded pre-3.1 commits shipped is left out of both
files. Output is sorted and deterministic. Run on a full clone; a shallow clone lacks the older revisions.

    python3 development/starter_hashes.py           # write pattern/starter/hashes.json
    python3 development/starter_hashes.py --check   # exit 1 if the file or the manifest's
                                                    # "removed" list differs from history
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parent.parent
STARTER = "pattern/starter"
OUTPUT = REPO / STARTER / "hashes.json"
MANIFEST = REPO / STARTER / "manifest.json"


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True).stdout


def revision_key(label):
    return (0, ()) if label == "unrecorded" else (1, tuple(int(part) for part in label.split(".")))


def tree_blobs(commit):
    """Map of starter-relative path to blob ID for one commit's pattern/starter tree."""
    blobs = {}
    for line in git("ls-tree", "-r", "-z", commit, "--", STARTER + "/").split(b"\0"):
        if line:
            meta, path = line.split(b"\t", 1)
            _, kind, blob = meta.split()
            if kind == b"blob":
                blobs[path.decode()[len(STARTER) + 1:]] = blob.decode()
    return blobs


def collect():
    blob_sha = {}

    def digest(blob):
        if blob not in blob_sha:
            blob_sha[blob] = hashlib.sha256(git("cat-file", "blob", blob)).hexdigest()
        return blob_sha[blob]

    revisions = {}
    names_seen = set()  # Payload names of recorded revisions (3.1 on), the ones an update can meet.

    def add(label, payload, file_hash):
        entry = revisions.setdefault(label, {"director_block": set(), "files": {}})
        for name in payload:
            if label != "unrecorded":
                names_seen.add(name)
            value = file_hash("payload/" + name)
            if value is not None:
                entry["files"].setdefault(".director/" + name, set()).add(value)
        block = file_hash("agents/block.md")
        if block is not None:
            entry["director_block"].add(block)

    commits = git("rev-list", "--full-history", "HEAD", "--", STARTER).decode().split()
    for commit in commits:
        blobs = tree_blobs(commit)
        if "manifest.json" not in blobs:
            continue
        manifest = json.loads(git("cat-file", "blob", blobs["manifest.json"]))
        label = manifest.get("starter_revision") or "unrecorded"
        add(label, manifest["payload"], lambda rel: digest(blobs[rel]) if rel in blobs else None)

    current = json.loads(MANIFEST.read_bytes())

    def worktree(rel):
        path = REPO / STARTER / rel
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

    add(current["starter_revision"], current["payload"], worktree)
    removed = sorted(names_seen - set(current["payload"]))
    # Only paths an update can meet are listed: the current payload and the removed list.
    listed = {".director/" + name for name in [*current["payload"], *removed]}
    data = {"schema_version": 1, "revisions": {}}
    for label in sorted(revisions, key=revision_key):
        entry = revisions[label]
        data["revisions"][label] = {
            "director_block": sorted(entry["director_block"]),
            "files": {path: sorted(values) for path, values in sorted(entry["files"].items()) if path in listed},
        }
    return data, removed


def render(data):
    return json.dumps(data, indent=1, sort_keys=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify instead of writing")
    args = parser.parse_args()
    data, removed = collect()
    text = render(data)
    manifest_removed = json.loads(MANIFEST.read_bytes()).get("removed")
    if args.check:
        problems = []
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != text:
            problems.append(f"{OUTPUT.relative_to(REPO)} differs from history; rerun without --check")
        if manifest_removed != removed:
            problems.append(f"manifest 'removed' should be {removed}, found {manifest_removed}")
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1 if problems else 0
    OUTPUT.write_text(text, encoding="utf-8")
    if manifest_removed != removed:
        print(f"note: set manifest 'removed' to {removed}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
