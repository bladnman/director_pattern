"""Update discovery fixtures: no actual updater or real project state is executed, and no live network is read."""
import concurrent.futures
import email.message
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
import urllib.error
import urllib.request
import urllib.response

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("update_check", ROOT / "pattern/starter/payload/update_check.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
OLD, NEW, TREE, CHANGED = (letter * 40 for letter in "abcd")


def pkt_line(payload):
    """Encode one Git smart-HTTP pkt-line record."""
    data = payload.encode("utf-8") if isinstance(payload, str) else payload
    return f"{len(data) + 4:04x}".encode("ascii") + data


def upload_pack_refs(lines, include_service=True):
    """Build a Git smart-HTTP upload-pack ref advertisement payload."""
    chunks = [pkt_line("# service=git-upload-pack\n"), b"0000"] if include_service else []
    chunks.extend(pkt_line(line) for line in lines)
    chunks.append(b"0000")
    return b"".join(chunks)


def version_payload(sha_value=NEW, revision="3.13", schema_version=1, source=CHECK.SOURCE):
    """Build a Cloudflare version.json payload."""
    return {
        "schema_version": schema_version,
        "source": source,
        "source_sha": sha_value,
        "starter_revision": revision,
    }


def manifest_payload(revision="3.13", fmt="director-flat-starter"):
    """Build an upstream pattern/starter/manifest.json payload."""
    return {"format": fmt, "starter_version": 3, "starter_revision": revision}


class UpdateCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / ".director"
        self.root.mkdir()
        (self.root / "receipts").mkdir()
        self.receipt = self.root / "receipts/current.json"
        self.write_receipt()
        self.calls = []

    def write_receipt(self, path=None, *, sha_value=OLD, revision="3.12", extra=None):
        """Write a published receipt fixture at path (defaults to receipts/current.json)."""
        data = {
            "source": {"url": CHECK.SOURCE, "sha": sha_value, "published": True},
            "managed_files": {"PROJECT.md": {"sha256": "local adaptation"}},
        }
        if revision is not None:
            data["starter_revision"] = revision
        if extra:
            data.update(extra)
        target = path or self.receipt
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data))
        return target

    def fetch(self, url):
        self.calls.append(url)
        if url == CHECK.VERSION_URL:
            return version_payload()
        if url == CHECK.GIT_REFS_URL:
            return upload_pack_refs([
                f"{NEW} HEAD\x00multi_ack thin-pack symref=HEAD:refs/heads/main\n",
                f"{NEW} refs/heads/main\n",
                f"{TREE} refs/tags/v1.1.0\n",
                f"{CHANGED} refs/tags/v1.1.0^{{}}\n",
            ])
        if url == CHECK.RAW_MANIFEST_URL.format(sha=NEW):
            return manifest_payload("3.13")
        if url == CHECK.RAW_MANIFEST_URL.format(sha=OLD):
            return manifest_payload("3.12")
        raise AssertionError(f"Unexpected metadata URL: {url}")

    def run_check(self, now=100_000, fetch=None, receipt=".director/receipts/current.json"):
        return CHECK.check(self.root, receipt, now=now, fetch=fetch or self.fetch)

    def test_cloudflare_primary_returns_versioned_notice_in_one_fetch_and_no_github_api(self):
        rel = "pattern/starter/payload/update_check.py"
        self.assertNotIn("api.github.com", (ROOT / rel).read_text(encoding="utf-8"), rel)

        result = self.run_check()
        self.assertEqual(self.calls, [CHECK.VERSION_URL])
        self.assertTrue(all("api.github.com" not in call for call in self.calls))
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["action"], "notify")
        self.assertEqual(result["metadata_source"], "cloudflare")
        self.assertEqual(result["current_revision"], "3.12")
        self.assertEqual(result["upstream_revision"], "3.13")
        self.assertEqual(result["source_sha"], OLD)
        self.assertEqual(result["upstream_sha"], NEW)
        self.assertNotIn("next_check_at", result)
        self.assertEqual(result["message"],
                         'Director Pattern 3.13 is available (you have 3.12). Say "update director pattern" to update.')

    def test_absent_policy_defaults_to_notify_exact_message_on_every_check(self):
        result = self.run_check()
        self.assertEqual(result["action"], "notify")
        self.assertEqual(result["message"], CHECK.format_notice("3.12", "3.13"))
        self.assertEqual(result["upstream_sha"], NEW)
        self.assertEqual(len(self.calls), 1)
        # Revision 3.25: no window. A second later, a day less a second later, or with the clock set back, the check
        # reads again and gives the same notice (known-bad 3.24: `throttled` with a next_check_at).
        for count, now in enumerate((100_001, 100_000 + 24 * 60 * 60 - 1, 90_000), 2):
            again = self.run_check(now)
            self.assertEqual(again["action"], "notify")
            self.assertNotIn("next_check_at", again)
            self.assertEqual(len(self.calls), count)
        self.assertFalse((self.root / "update-policy.json").exists())

    def test_github_fallback_handles_primary_failures_and_pkt_line_variants(self):
        primary_failures = (
            ("oserror", OSError("primary offline")),
            ("http_502", urllib.error.HTTPError(CHECK.VERSION_URL, 502, "Bad Gateway", {}, None)),
            ("malformed_json", b"{not json"),
            ("non_dict_json", b"[]"),
            ("bad_schema", version_payload(schema_version=2)),
            ("bool_schema", version_payload(schema_version=True)),
            ("wrong_source", version_payload(source="https://example.invalid/repo")),
            ("bad_sha", version_payload(sha_value="not-a-sha")),
            ("bad_revision", version_payload(revision="bad rev")),
        )
        for name, outcome in primary_failures:
            with self.subTest(primary_failure=name):
                (self.root / ".update-check.json").unlink(missing_ok=True)
                self.calls.clear()

                def fallback_fetch(url, _outcome=outcome):
                    self.calls.append(url)
                    if url == CHECK.VERSION_URL:
                        if isinstance(_outcome, Exception):
                            raise _outcome
                        return _outcome
                    if url == CHECK.GIT_REFS_URL:
                        return upload_pack_refs([
                            f"{NEW} refs/heads/main\x00multi_ack thin-pack agent=git/2.0\n",
                            f"{TREE} refs/heads/main^{{}}\n",
                            f"{CHANGED} refs/tags/v1.1.0^{{}}\n",
                        ], include_service=False)
                    if url == CHECK.RAW_MANIFEST_URL.format(sha=NEW):
                        return manifest_payload("3.13")
                    raise AssertionError(f"Unexpected URL: {url}")

                result = self.run_check(fetch=fallback_fetch)
                self.assertEqual(self.calls, [
                    CHECK.VERSION_URL,
                    CHECK.GIT_REFS_URL,
                    CHECK.RAW_MANIFEST_URL.format(sha=NEW),
                ])
                self.assertEqual(result["status"], "available")
                self.assertEqual(result["action"], "notify")
                self.assertEqual(result["metadata_source"], "github-raw")
                self.assertEqual(result["upstream_sha"], NEW)
                self.assertEqual(result["upstream_revision"], "3.13")

    def test_parse_git_refs_handles_valid_pkt_lines_and_rejects_malformed_input(self):
        # Delimiters (0001/0002), empty 0004 packet, non-ASCII ref, CRLF, capabilities, and peeled refs.
        valid_payload = (
            pkt_line("# service=git-upload-pack\n")
            + b"0000"
            + b"0001"
            + b"0004"
            + pkt_line(f"{OLD} refs/heads/caf\xc3\xa9\r\n".encode("utf-8"))
            + pkt_line(f"{NEW} refs/heads/main\x00multi_ack symref=HEAD:refs/heads/main\r\n")
            + pkt_line(f"{TREE} refs/heads/main^{{}}\n")
            + b"0002"
            + pkt_line(f"{NEW} refs/heads/main\n")
            + b"0000"
        )
        self.assertEqual(CHECK.parse_git_refs(valid_payload), NEW)

        malformed = (
            b"",
            b"<html>not pkt-line</html>",
            b"001",
            b"zzzz",
            b"0003",
            b"0010short",
            upload_pack_refs([f"{NEW.upper()} refs/heads/main\n"]),
            upload_pack_refs([f"{'0' * 39}z refs/heads/main\n"]),
            upload_pack_refs([f"{OLD} refs/heads/main-copy\n", f"{NEW} refs/heads/main^{{}}\n"]),
            upload_pack_refs([f"{OLD} refs/heads/main\n", f"{NEW} refs/heads/main\n"]),
            upload_pack_refs(["ERR repository unavailable\n"]),
            b"a" * (CHECK.MAX_RESPONSE_BYTES + 1),
        )
        for bad in malformed:
            with self.subTest(prefix=bad[:24]):
                with self.assertRaises(CHECK.CheckError):
                    CHECK.parse_git_refs(bad)

    def test_same_commit_is_current_in_one_primary_or_one_fallback_request(self):
        def same_primary(url):
            self.calls.append(url)
            if url == CHECK.VERSION_URL:
                return version_payload(sha_value=OLD, revision="3.12")
            raise AssertionError(f"Unexpected URL: {url}")

        primary = self.run_check(fetch=same_primary)
        self.assertEqual(primary["status"], "current")
        self.assertEqual(primary["action"], "none")
        self.assertEqual(primary["metadata_source"], "cloudflare")
        self.assertEqual(self.calls, [CHECK.VERSION_URL])

        # Fallback: identical main SHA + recorded current_revision returns github-git without raw manifest fetch.
        (self.root / ".update-check.json").unlink()
        self.calls.clear()

        def same_fallback(url):
            self.calls.append(url)
            if url == CHECK.VERSION_URL:
                raise OSError("primary offline")
            if url == CHECK.GIT_REFS_URL:
                return upload_pack_refs([f"{OLD} refs/heads/main\n"])
            raise AssertionError(f"Raw manifest fetch must be skipped: {url}")

        fallback = self.run_check(fetch=same_fallback)
        self.assertEqual(fallback["status"], "current")
        self.assertEqual(fallback["action"], "none")
        self.assertEqual(fallback["metadata_source"], "github-git")
        self.assertEqual(self.calls, [CHECK.VERSION_URL, CHECK.GIT_REFS_URL])

        # Fallback at same SHA when receipt predates starter_revision: fetches manifest but still stays current.
        (self.root / ".update-check.json").unlink()
        self.calls.clear()
        self.write_receipt(revision=None)

        def same_unrecorded_fallback(url):
            if url == CHECK.RAW_MANIFEST_URL.format(sha=OLD):
                self.calls.append(url)
                return manifest_payload("3.12")
            if url == CHECK.GIT_REFS_URL:
                self.calls.append(url)
                return upload_pack_refs([f"{OLD} refs/heads/main\n"])
            self.calls.append(url)
            raise OSError("primary offline")

        unrecorded = self.run_check(fetch=same_unrecorded_fallback)
        self.assertEqual(unrecorded["status"], "current")
        self.assertEqual(unrecorded["action"], "none")
        self.assertEqual(unrecorded["metadata_source"], "github-raw")
        self.assertIsNone(unrecorded["current_revision"])
        self.assertEqual(unrecorded["upstream_revision"], "3.12")
        self.assertEqual(self.calls, [CHECK.VERSION_URL, CHECK.GIT_REFS_URL, CHECK.RAW_MANIFEST_URL.format(sha=OLD)])

    def test_website_only_commit_is_current_even_when_receipt_sha_is_newer_than_last_payload_commit(self):
        # Quiet on site/-only or development/-only pushes: NEW != OLD while upstream_revision == current_revision.
        self.write_receipt(sha_value=OLD, revision="3.13")
        primary = self.run_check()
        self.assertEqual(primary["status"], "current")
        self.assertEqual(primary["action"], "none")
        self.assertEqual(primary["source_sha"], OLD)
        self.assertEqual(primary["upstream_sha"], NEW)
        self.assertEqual(primary["current_revision"], "3.13")
        self.assertEqual(primary["upstream_revision"], "3.13")
        self.assertEqual(primary["metadata_source"], "cloudflare")
        self.assertNotIn("message", primary)
        self.assertEqual(self.calls, [CHECK.VERSION_URL])

        (self.root / ".update-check.json").unlink()
        self.calls.clear()

        def fallback_site_only(url):
            if url == CHECK.VERSION_URL:
                self.calls.append(url)
                raise OSError("primary offline")
            return self.fetch(url)

        fallback = self.run_check(fetch=fallback_site_only)
        self.assertEqual(fallback["status"], "current")
        self.assertEqual(fallback["action"], "none")
        self.assertEqual(fallback["metadata_source"], "github-raw")
        self.assertNotIn("message", fallback)
        self.assertEqual(self.calls, [CHECK.VERSION_URL, CHECK.GIT_REFS_URL, CHECK.RAW_MANIFEST_URL.format(sha=NEW)])

    def test_receipt_revision_resolution_and_unrecorded_fallback(self):
        # 1. Receipt lacking starter_revision (starter 3.0 or standalone RECEIPT_setup.json) -> unrecorded notice.
        unrecorded_receipt = self.write_receipt(self.root / "receipts/RECEIPT_setup.json", revision=None)
        result = self.run_check(receipt=".director/receipts/RECEIPT_setup.json")
        self.assertIsNone(result["current_revision"])
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["action"], "notify")
        self.assertEqual(
            result["message"],
            'Director Pattern 3.13 is available (current version unrecorded). Say "update director pattern" to update.',
        )

        # 2. UPSTREAM.json with integration.technical_receipt resolves via both root-relative and project-relative forms.
        tech_path = self.write_receipt(self.root / "receipts/update-3.12.technical.json", revision="3.12")
        for rel in ("receipts/update-3.12.technical.json", ".director/receipts/update-3.12.technical.json"):
            with self.subTest(technical_receipt=rel):
                (self.root / ".update-check.json").unlink(missing_ok=True)
                self.write_receipt(
                    self.root / "UPSTREAM.json",
                    revision=None,
                    extra={"integration": {"technical_receipt": rel}},
                )
                upstream_res = self.run_check(receipt=".director/UPSTREAM.json")
                self.assertEqual(upstream_res["current_revision"], "3.12")
                self.assertEqual(upstream_res["action"], "notify")
                self.assertEqual(
                    upstream_res["message"],
                    'Director Pattern 3.13 is available (you have 3.12). Say "update director pattern" to update.',
                )

        # 3. Traversal or symlink in integration.technical_receipt fails closed without network.
        outside_tech = Path(self.tmp.name) / "outside-tech.json"
        outside_tech.write_text(json.dumps({"starter_revision": "3.12"}))
        project_root_tech = Path(self.tmp.name) / "project-tech.json"
        project_root_tech.write_text(json.dumps({"starter_revision": "3.12"}))
        bad_symlink = self.root / "receipts/link-tech.json"
        bad_symlink.symlink_to(tech_path)
        for bad_rel in ("../outside-tech.json", str(outside_tech), "project-tech.json", "receipts/link-tech.json"):
            with self.subTest(rejected_technical_receipt=bad_rel):
                (self.root / ".update-check.json").unlink(missing_ok=True)
                self.calls.clear()
                self.write_receipt(
                    self.root / "UPSTREAM.json",
                    revision=None,
                    extra={"integration": {"technical_receipt": bad_rel}},
                )
                err = self.run_check(receipt=".director/UPSTREAM.json")
                self.assertEqual(err["status"], "error")
                self.assertEqual(self.calls, [])

        # 4. RECEIPT_setup.json alongside .director/install.json resolves when source.sha matches and ignores mismatch.
        (self.root / ".update-check.json").unlink(missing_ok=True)
        self.write_receipt(self.root / "install.json", sha_value=OLD, revision="3.12")
        matched = self.run_check(receipt=".director/receipts/RECEIPT_setup.json")
        self.assertEqual(matched["current_revision"], "3.12")
        self.assertIn("(you have 3.12)", matched["message"])

        (self.root / ".update-check.json").unlink()
        self.write_receipt(self.root / "install.json", sha_value=CHANGED, revision="3.11")
        mismatched = self.run_check(receipt=".director/receipts/RECEIPT_setup.json")
        self.assertIsNone(mismatched["current_revision"])
        self.assertIn("(current version unrecorded)", mismatched["message"])

        # 5. Symlinked install.json fails closed without network.
        (self.root / ".update-check.json").unlink()
        (self.root / "install.json").unlink()
        (self.root / "install.json").symlink_to(unrecorded_receipt)
        self.calls.clear()
        self.assertEqual(self.run_check(receipt=".director/receipts/RECEIPT_setup.json")["status"], "error")
        self.assertEqual(self.calls, [])

    def test_pre_3_13_cache_with_or_without_pattern_tree_sha_loads_cleanly(self):
        for baseline in ({"source_sha": OLD, "pattern_tree_sha": TREE}, {"source_sha": OLD}):
            with self.subTest(baseline=baseline):
                cache_path = self.root / ".update-check.json"
                cache_path.write_text(json.dumps({"schema_version": 1, "last_attempt": 100_000, "baseline": baseline}))
                self.calls.clear()
                result = self.run_check(now=100_010)
                self.assertEqual(self.calls, [CHECK.VERSION_URL])
                self.assertEqual(result["status"], "available")
                self.assertEqual(result["action"], "notify")
                self.assertNotIn("cache_error", result)
                saved = json.loads(cache_path.read_text())
                self.assertEqual(saved["baseline"], {"source_sha": OLD})
                self.assertEqual(saved["last_attempt"], 100_010)

    def test_failure_and_interrupted_attempt_do_not_suppress_the_next_check_or_advance_receipt(self):
        original = self.receipt.read_bytes()

        def offline(url):
            self.calls.append(url)
            raise OSError("fixture offline")

        self.assertEqual(self.run_check(fetch=offline)["status"], "error")
        # Revision 3.25: the next check, a second later, reads again (known-bad 3.24: `throttled` for 24 hours).
        self.assertEqual(self.run_check(100_001)["action"], "notify")
        self.assertEqual(self.calls, [CHECK.VERSION_URL, CHECK.GIT_REFS_URL, CHECK.VERSION_URL])
        self.assertEqual(original, self.receipt.read_bytes())
        cache = json.loads((self.root / ".update-check.json").read_text())
        cache["result"] = "checking"  # A 3.24 process disappeared after reserving its attempt.
        (self.root / ".update-check.json").write_text(json.dumps(cache))
        self.assertEqual(self.run_check(100_002)["action"], "notify")
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(json.loads((self.root / ".update-check.json").read_text())["result"]["status"], "available")
        self.assertEqual(original, self.receipt.read_bytes())

    def test_automatic_off_notify_persist_and_a_policy_change_applies_at_the_next_check(self):
        self.run_check()
        calls = len(self.calls)
        CHECK.set_policy(self.root, "automatic", "sources/UR-fixture: always update director pattern", now=100_001)
        self.assertEqual(len(self.calls), calls)  # saving a preference makes no read
        self.assertEqual(CHECK.policy(self.root)["mode"], "automatic")
        # Revision 3.25: the next check, a second later, applies it (known-bad 3.24: `throttled` until the window ends).
        auto = self.run_check(100_002)
        self.assertEqual(auto["action"], "request_safe_update")
        self.assertEqual(auto["upstream_sha"], NEW)
        self.assertNotIn("message", auto)
        self.assertEqual(len(self.calls), calls + 1)
        CHECK.set_policy(self.root, "off", "sources/UR-fixture: stop update checks")
        calls = len(self.calls)
        self.assertEqual(self.run_check(100_003)["status"], "off")
        self.assertEqual(len(self.calls), calls)
        CHECK.set_policy(self.root, "notify", "sources/UR-fixture: notify me")
        self.assertEqual(self.run_check(100_004)["action"], "notify")
        # A fresh process reads the same policy, independent of helper module memory. Off keeps it off the network.
        CHECK.set_policy(self.root, "off", "sources/UR-fixture: stop update checks")
        output = subprocess.run(
            [sys.executable, "-B", str(CHECK.__file__), "--root", str(self.root), "check", "--receipt", ".director/receipts/current.json"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(output.stdout), {"status": "off", "action": "none"})

    def test_unreadable_or_unknown_cache_never_blocks_the_check_and_keeps_its_bytes(self):
        # Revision 3.25: the cache gates nothing, so one the helper cannot read or does not understand does not stop
        # the check. It is never written or reset, and the result names it in `cache_error`. Known-bad (3.24): `error`
        # with no read.
        path = self.root / ".update-check.json"
        bad_caches = (
            "{bad",
            "",
            '{"schema_version":2}',
            '{"last_attempt":1}',
            "[]",
            '"cache"',
            json.dumps({"schema_version": 1, "last_attempt": 1, "baseline": {"source_sha": OLD, "pattern_tree_sha": "corrupt"}}),
            '{"schema_version":1,"baseline":false}',
            json.dumps({"schema_version": 1, "baseline": {"source_sha": "not-a-sha"}}),
            json.dumps({"schema_version": 1, "pad": "x" * 2_000_001}),
        )
        for content in bad_caches:
            with self.subTest(content=content[:60]):
                path.write_text(content)
                self.calls.clear()
                result = self.run_check()
                self.assertEqual((result["status"], result["action"]), ("available", "notify"))
                self.assertEqual(self.calls, [CHECK.VERSION_URL])
                self.assertIn(".update-check.json", result["cache_error"])
                self.assertEqual(path.read_text(), content)
        # A symlinked cache is not followed, read or replaced.
        path.unlink()
        outside = Path(self.tmp.name) / "outside-cache.json"
        outside.write_text("private fixture")
        path.symlink_to(outside)
        self.calls.clear()
        result = self.run_check()
        self.assertEqual((result["status"], self.calls), ("available", [CHECK.VERSION_URL]))
        self.assertIn("cache_error", result)
        self.assertTrue(path.is_symlink())
        self.assertEqual(outside.read_text(), "private fixture")

    def test_corrupt_policy_and_missing_authorization_fail_closed_without_network_each_time(self):
        for value in ({"schema_version": 2, "mode": "automatic"}, {"schema_version": 1, "mode": "automatic"}):
            with self.subTest(value=value):
                path = self.root / "update-policy.json"
                path.write_text(json.dumps(value))
                cache = self.root / ".update-check.json"
                cache.unlink(missing_ok=True)
                before = path.read_bytes()
                for now in (100_000, 100_001):
                    result = self.run_check(now)
                    self.assertEqual(result["status"], "error")
                    self.assertNotIn("next_check_at", result)
                self.assertEqual(json.loads(cache.read_text())["result"]["status"], "error")
                self.assertEqual(path.read_bytes(), before)
                self.assertEqual(self.calls, [])
                with self.assertRaises(CHECK.CheckError):
                    CHECK.set_policy(self.root, "notify", "fixture instruction")

    def test_overlapping_checks_get_busy_without_a_read_and_a_later_check_reads_again(self):
        entered, release = threading.Event(), threading.Event()

        def slow(url):
            if url == CHECK.VERSION_URL:
                entered.set()
                self.assertTrue(release.wait(3))
            return self.fetch(url)

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.run_check, fetch=slow)
            self.assertTrue(entered.wait(3))
            second = pool.submit(self.run_check)
            self.assertEqual(second.result(timeout=3)["status"], "busy")
            self.assertEqual(CHECK.set_policy(self.root, "automatic", "fixture instruction")["status"], "busy")
            release.set()
            self.assertEqual(first.result(timeout=3)["action"], "notify")
        self.assertEqual(self.calls, [CHECK.VERSION_URL])
        # Revision 3.25: once the first has finished, another chat's check reads the metadata itself.
        self.assertEqual(self.run_check(100_001)["action"], "notify")
        self.assertEqual(self.calls, [CHECK.VERSION_URL] * 2)

    def test_only_explicit_receipt_is_used_and_legacy_missing_source_needs_review(self):
        (self.root / "receipts/newer.json").write_text('{"source":{"sha":"wrong"}}')
        self.assertEqual(self.run_check()["source_sha"], OLD)
        (self.root / ".update-check.json").unlink()
        self.receipt.write_text('{"source_sha":"' + OLD + '"}')
        calls = len(self.calls)
        self.assertEqual(self.run_check()["status"], "error")
        self.assertEqual(self.run_check(100_001)["status"], "error")
        self.assertEqual(len(self.calls), calls)

        # Outside-.director or symlinked receipts are refused before network.
        outside = Path(self.tmp.name) / "outside-receipt.json"
        self.write_receipt(outside)
        symlink_receipt = self.root / "receipts/link.json"
        symlink_receipt.symlink_to(outside)
        for bad in ("outside-receipt.json", "../outside-receipt.json", str(outside), ".director/receipts/link.json"):
            with self.subTest(receipt=bad):
                (self.root / ".update-check.json").unlink(missing_ok=True)
                self.calls.clear()
                self.assertEqual(self.run_check(receipt=bad)["status"], "error")
                self.assertEqual(self.calls, [])

    def test_changed_receipt_uses_new_baseline_and_optional_tree_identity(self):
        self.run_check()
        value = json.loads(self.receipt.read_text())
        value["source"].update(sha=NEW, pattern_tree_sha=CHANGED)
        value["starter_revision"] = "3.13"
        self.receipt.write_text(json.dumps(value))
        self.assertEqual(CHECK.installed_source(self.root, ".director/receipts/current.json"), (NEW, CHANGED))
        self.calls.clear()
        self.assertEqual(self.run_check(100_001)["status"], "current")
        self.assertEqual(self.calls, [CHECK.VERSION_URL])

    def test_candidate_keeps_published_base_no_fake_promotion_and_all_project_state_is_untouched(self):
        value = json.loads(self.receipt.read_text())
        value["local_candidate"] = {"status": "unpublished", "based_on": OLD, "delta": "fixture source"}
        self.receipt.write_text(json.dumps(value))
        for path in ("PROJECT.md", "ROLE_INDEX.md", "config.json", "roles/custom.md", "requests/open/request.md",
                     "sources/original/input.txt", "activity.md", "decisions.md", "tools/requests.py"):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(("fixture adapted bytes " + path).encode())
        before = {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in self.root.rglob("*") if p.is_file()}
        CHECK.set_policy(self.root, "automatic", "fixture standing authorization")
        self.assertEqual(self.run_check()["action"], "request_safe_update")
        for path, digest in before.items():
            self.assertEqual(hashlib.sha256((self.root / path).read_bytes()).hexdigest(), digest)
        self.assertEqual(json.loads(self.receipt.read_text())["source"]["sha"], OLD)
        self.assertEqual(
            set(p.name for p in self.root.iterdir()) - set(Path(p).parts[0] for p in before),
            {"update-policy.json", ".update-check.json", ".update-check.lock"},
        )

    def test_invalid_response_or_receipt_and_symlinks_fail_closed(self):
        original = self.receipt.read_bytes()
        for source in ({"url": CHECK.SOURCE, "sha": OLD, "published": False},
                       {"url": "https://elsewhere", "sha": OLD, "published": True}):
            self.receipt.write_text(json.dumps({"source": source}))
            (self.root / ".update-check.json").unlink(missing_ok=True)
            self.assertEqual(self.run_check()["status"], "error")
            self.assertEqual(self.calls, [])
        self.receipt.write_bytes(original)

        for bad_manifest in (manifest_payload(fmt="unexpected-format"), manifest_payload(revision="not valid!")):
            (self.root / ".update-check.json").unlink(missing_ok=True)
            result = self.run_check(fetch=lambda url, _m=bad_manifest: (
                {"schema_version": 99} if url == CHECK.VERSION_URL else
                upload_pack_refs([f"{NEW} refs/heads/main\n"]) if url == CHECK.GIT_REFS_URL else _m
            ))
            self.assertEqual(result["status"], "error")

        # Revision 3.25: a symlinked cache is reported and left alone, and does not stop the check.
        (self.root / ".update-check.json").unlink()
        outside = Path(self.tmp.name) / "outside.json"
        outside.write_text("private fixture")
        (self.root / ".update-check.json").symlink_to(outside)
        result = self.run_check()
        self.assertEqual(result["status"], "available")
        self.assertIn("Refusing symlink", result["cache_error"])
        self.assertEqual(outside.read_text(), "private fixture")

    def test_http_get_enforces_https_only_no_redirect_timeout_and_max_bytes(self):
        for bad_url in ("http://director.metal-sole.com/version.json", "file:///etc/passwd", "https:///missing-host"):
            with self.subTest(bad_url=bad_url):
                with self.assertRaisesRegex(CHECK.CheckError, "non-HTTPS"):
                    CHECK.http_get(bad_url)

        real_build_opener = urllib.request.build_opener
        observed = {}

        def fake_build_with(code, body, extra_headers=()):
            class FakeHTTPSHandler(urllib.request.HTTPSHandler):
                def https_open(self, req):
                    observed["user_agent"] = req.get_header("User-agent")
                    observed["timeout"] = req.timeout
                    headers = email.message.Message()
                    for key, val in extra_headers:
                        headers[key] = val
                    response = urllib.response.addinfourl(io.BytesIO(body), headers, req.full_url, code)
                    response.msg = "OK" if code == 200 else "Found"
                    return response

            def build(*handlers):
                return real_build_opener(*handlers, FakeHTTPSHandler())

            return build

        with mock.patch("urllib.request.build_opener", side_effect=fake_build_with(302, b"", [("Location", "https://evil.example/")])):
            with self.assertRaisesRegex(CHECK.CheckError, "Unexpected redirect"):
                CHECK.http_get(CHECK.VERSION_URL)

        exact = b"x" * CHECK.MAX_RESPONSE_BYTES
        with mock.patch("urllib.request.build_opener", side_effect=fake_build_with(200, exact)):
            self.assertEqual(CHECK.http_get(CHECK.VERSION_URL), exact)
            self.assertEqual(observed["user_agent"], CHECK.USER_AGENT)
            self.assertEqual(observed["timeout"], CHECK.TIMEOUT)

        oversized = b"x" * (CHECK.MAX_RESPONSE_BYTES + 1)
        with mock.patch("urllib.request.build_opener", side_effect=fake_build_with(200, oversized)):
            with self.assertRaisesRegex(CHECK.CheckError, "Oversized metadata response"):
                CHECK.http_get(CHECK.VERSION_URL)

    def test_default_root_and_omitted_receipt_read_install_json_via_api_and_cli(self):
        # Python API: omitting receipt_path defaults to <root>/install.json.
        self.write_receipt(
            self.root / "install.json",
            sha_value=OLD,
            revision="3.12",
            extra={"updated_at": "2026-12-09T00:00:00Z"},
        )
        self.assertEqual(CHECK.installed_source(self.root), (OLD, None))
        self.assertEqual(CHECK.installed_revision(self.root), "3.12")
        result = CHECK.check(self.root, now=100_000, fetch=self.fetch)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["action"], "notify")
        self.assertEqual(result["source_sha"], OLD)
        self.assertEqual(result["current_revision"], "3.12")
        self.assertEqual(result["upstream_revision"], "3.13")

        # CLI: copy update_check.py into .director/ so default --root resolves to its parent directory.
        installed_script = self.root / "update_check.py"
        installed_script.write_bytes((ROOT / "pattern/starter/payload/update_check.py").read_bytes())

        # Subprocess with no --root and no --receipt uses self.root's policy (off here, so no live network read).
        cache_path = self.root / ".update-check.json"
        cache_path.write_text(json.dumps({"schema_version": 1, "last_attempt": time.time(), "baseline": {"source_sha": OLD}}))
        CHECK.set_policy(self.root, "off", "fixture instruction")
        off = subprocess.run(
            [sys.executable, "-B", str(installed_script), "check"],
            cwd=self.root.parent,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(off.stdout)["status"], "off")
        (self.root / "update-policy.json").unlink()

        # Subprocess with no cache and missing install.json fails closed naming .director/install.json.
        cache_path.unlink()
        (self.root / "install.json").unlink()
        missing = subprocess.run(
            [sys.executable, "-B", str(installed_script), "check"],
            cwd=self.root.parent,
            capture_output=True,
            text=True,
        )
        self.assertEqual(missing.returncode, 1)
        missing_out = json.loads(missing.stdout)
        self.assertEqual(missing_out["status"], "error")
        self.assertIn(".director/install.json", missing_out["error"])

        # End-to-end CLI main() with no --root and no --receipt reads .director/install.json cleanly.
        cache_path.unlink(missing_ok=True)
        self.write_receipt(
            self.root / "install.json",
            sha_value=OLD,
            revision="3.12",
            extra={"updated_at": "2026-12-09T00:00:00Z"},
        )
        installed_spec = importlib.util.spec_from_file_location("installed_update_check_cli", installed_script)
        installed_mod = importlib.util.module_from_spec(installed_spec)
        installed_spec.loader.exec_module(installed_mod)
        buf = io.StringIO()
        with mock.patch.object(sys, "argv", [str(installed_script), "check"]), \
                mock.patch.object(installed_mod, "http_get", side_effect=lambda url: json.dumps(version_payload()).encode("utf-8")), \
                mock.patch.object(sys, "stdout", buf):
            installed_mod.main()
        cli_out = json.loads(buf.getvalue())
        self.assertEqual(cli_out["status"], "available")
        self.assertEqual(cli_out["source_sha"], OLD)
        self.assertEqual(cli_out["current_revision"], "3.12")
        self.assertEqual(cli_out["upstream_revision"], "3.13")

    def test_stale_receipt_pointer_fails_closed_without_network_when_install_json_is_newer(self):
        self.write_receipt(
            self.root / "install.json",
            sha_value=NEW,
            revision="3.20",
            extra={"updated_at": "2026-12-09T00:00:00Z"},
        )
        self.write_receipt(self.root / "receipts/director-3.15.json", sha_value=OLD, revision="3.15")
        self.write_receipt(
            self.root / "UPSTREAM.json",
            sha_value=OLD,
            revision=None,
            extra={"integration": {"technical_receipt": "receipts/director-3.15.json"}},
        )
        for stale_rel in (".director/receipts/director-3.15.json", ".director/UPSTREAM.json"):
            with self.subTest(stale_receipt=stale_rel):
                (self.root / ".update-check.json").unlink(missing_ok=True)
                self.calls.clear()
                result = self.run_check(receipt=stale_rel)
                self.assertEqual(result["status"], "error")
                self.assertEqual(self.calls, [])
                self.assertIn(stale_rel, result["error"])
                self.assertIn(".director/install.json", result["error"])
                self.assertIn("3.15", result["error"])
                self.assertIn("3.20", result["error"])

    def test_explicit_receipt_backward_compatibility_with_pre_3_18_or_matching_install_json(self):
        # 1. Pre-3.18 install.json without updated_at alongside a newer explicit --receipt still works.
        self.write_receipt(self.root / "install.json", sha_value=CHANGED, revision="3.11")
        self.write_receipt(self.root / "receipts/current.json", sha_value=OLD, revision="3.12")
        pre_318 = self.run_check(receipt=".director/receipts/current.json")
        self.assertEqual(pre_318["status"], "available")
        self.assertEqual(pre_318["source_sha"], OLD)
        self.assertEqual(pre_318["current_revision"], "3.12")

        # 2. 3.18+ install.json with updated_at and matching source.sha alongside explicit --receipt still works.
        (self.root / ".update-check.json").unlink()
        self.calls.clear()
        self.write_receipt(
            self.root / "install.json",
            sha_value=OLD,
            revision="3.12",
            extra={"updated_at": "2026-12-09T00:00:00Z"},
        )
        matching = self.run_check(receipt=".director/receipts/current.json")
        self.assertEqual(matching["status"], "available")
        self.assertEqual(matching["source_sha"], OLD)
        self.assertEqual(matching["current_revision"], "3.12")

        # 3. Explicit --receipt .director/install.json itself works cleanly.
        (self.root / ".update-check.json").unlink()
        self.calls.clear()
        explicit_install = self.run_check(receipt=".director/install.json")
        self.assertEqual(explicit_install["status"], "available")
        self.assertEqual(explicit_install["source_sha"], OLD)
        self.assertEqual(explicit_install["current_revision"], "3.12")

    def test_a_generated_setup_receipt_gives_its_revision_from_source(self):
        # Revision 3.22: a generated project's setup receipt (written by first use) has no top-level starter_revision;
        # it carries the template provenance's `source`, which records the revision. Known-bad (3.21): only the
        # top-level field was read, so the installed revision came back None.
        source = {"url": CHECK.SOURCE, "sha": OLD, "pattern_tree_sha": TREE, "published": True}
        setup = {"schema_version": 1, "kind": "generated-instance-technical-setup",
                 "source": dict(source, starter_revision="3.12"), "managed_files": {}}
        self.assertEqual(CHECK._extract_revision(setup), "3.12")
        # The top-level field wins when both exist; neither, or a source that is not a map, gives None.
        self.assertEqual(CHECK._extract_revision(dict(setup, starter_revision="3.11")), "3.11")
        self.assertIsNone(CHECK._extract_revision(dict(setup, source=source)))
        self.assertIsNone(CHECK._extract_revision(dict(setup, source="3.12")))
        # Through the API and the check, reading the setup receipt with no install.json beside it.
        relative = ".director/receipts/RECEIPT_setup.json"
        (self.root / "receipts/RECEIPT_setup.json").write_text(json.dumps(setup))
        self.assertFalse((self.root / "install.json").exists())
        self.assertEqual(CHECK.installed_revision(self.root, relative), "3.12")
        result = self.run_check(receipt=relative)
        self.assertEqual((result["status"], result["current_revision"], result["upstream_revision"]),
                         ("available", "3.12", "3.13"))
        (self.root / "receipts/RECEIPT_setup.json").write_text(json.dumps(dict(setup, source=source)))
        self.assertIsNone(CHECK.installed_revision(self.root, relative))


    # --- Revision 3.25 (December 17, 2026): no 24-hour throttle; the cache is a diagnostic record -------------------
    # Regression oracle from the R11 December 17 entry. Each known-bad case is what the 3.24 helper did.

    def offline(self, url):
        self.calls.append(url)
        raise OSError("fixture offline")

    def cache(self):
        return json.loads((self.root / ".update-check.json").read_text())

    def test_back_to_back_checks_each_read_the_metadata_and_none_is_throttled(self):
        # Known-bad (3.24): the second call returned `throttled` with no read.
        for fetch_value, status in ((version_payload(), "available"), (version_payload(sha_value=OLD, revision="3.12"), "current")):
            with self.subTest(status=status):
                self.calls.clear()

                def fetch(url, _value=fetch_value):
                    self.calls.append(url)
                    if url == CHECK.VERSION_URL:
                        return _value
                    raise AssertionError(f"Unexpected URL: {url}")

                results = [self.run_check(now=now, fetch=fetch) for now in (100_000, 100_000, 100_001)]
                self.assertEqual(self.calls, [CHECK.VERSION_URL] * 3)
                for result in results:
                    self.assertEqual(result["status"], status)
                    self.assertNotIn("next_check_at", result)
                    self.assertNotIn("last_attempt", result)
                    self.assertNotIn("cache_error", result)
                saved = self.cache()
                self.assertEqual((saved["last_attempt"], saved["last_success"], saved["result"]["status"]),
                                 (100_001, 100_001, status))
                self.assertEqual(saved["baseline"], {"source_sha": OLD})

    def test_a_cache_left_by_the_3_24_helper_still_lets_the_check_read_and_is_then_updated(self):
        # Any last_attempt (a second ago, in the future, not a number, NaN, negative) and a 3.24 reservation
        # (`result: "checking"`, `next_check_at`) gate nothing. Known-bad (3.24): `throttled`, or `error` with no read.
        written_by_324 = {"schema_version": 1, "last_attempt": 99_999, "result": "checking", "next_check_at": 99_999 + 86_400,
                          "last_success": 90_000, "baseline": {"source_sha": OLD, "pattern_tree_sha": TREE}, "project_note": "kept"}
        variants = {"reserved a second ago": written_by_324,
                    "future": dict(written_by_324, last_attempt=10 ** 12),
                    "not a number": dict(written_by_324, last_attempt="yesterday"),
                    "negative": dict(written_by_324, last_attempt=-1)}
        path = self.root / ".update-check.json"
        for name, cache in list(variants.items()) + [("NaN", None)]:
            with self.subTest(cache=name):
                if cache is None:
                    path.write_text('{"schema_version":1,"last_attempt":NaN}')
                else:
                    path.write_text(json.dumps(cache))
                self.calls.clear()
                result = self.run_check(now=100_000)
                self.assertEqual((result["status"], result["action"]), ("available", "notify"))
                self.assertEqual(self.calls, [CHECK.VERSION_URL])
                self.assertNotIn("cache_error", result)
                saved = self.cache()
                self.assertEqual(saved["schema_version"], 1)
                self.assertEqual((saved["last_attempt"], saved["last_success"]), (100_000, 100_000))
                self.assertEqual(saved["result"]["status"], "available")
                self.assertEqual(saved["result"]["upstream_revision"], "3.13")
                self.assertEqual(saved["baseline"], {"source_sha": OLD})
                if cache is not None:
                    self.assertEqual(saved["project_note"], "kept")  # unknown fields are preserved

    def test_off_reads_nothing_and_writes_nothing(self):
        CHECK.set_policy(self.root, "off", "fixture instruction")
        path = self.root / ".update-check.json"
        # No cache: none is created.
        self.assertEqual(self.run_check(), {"status": "off", "action": "none"})
        self.assertFalse(path.exists())
        # A readable cache keeps its bytes; an unreadable one too, and is named.
        for content in (json.dumps({"schema_version": 1, "last_attempt": 1}), "{bad"):
            with self.subTest(content=content):
                path.write_text(content)
                result = self.run_check(now=100_000 + 10 ** 6)
                self.assertEqual((result["status"], result["action"]), ("off", "none"))
                self.assertEqual(path.read_text(), content)
                self.assertEqual("cache_error" in result, content == "{bad")
        self.assertEqual(self.calls, [])

    def test_offline_twice_in_a_row_both_read_and_neither_suppresses_the_next(self):
        original = self.receipt.read_bytes()
        attempt = [CHECK.VERSION_URL, CHECK.GIT_REFS_URL]
        for count, now in enumerate((100_000, 100_001), 1):
            result = self.run_check(now=now, fetch=self.offline)
            self.assertEqual((result["status"], result["action"]), ("error", "none"))
            self.assertNotIn("next_check_at", result)
            self.assertEqual(self.calls, attempt * count)
            saved = self.cache()
            self.assertEqual((saved["last_attempt"], saved["result"]["status"]), (now, "error"))
            self.assertNotIn("last_success", saved)
        # Back online, the very next check reads and finds the revision.
        self.assertEqual(self.run_check(now=100_002)["action"], "notify")
        self.assertEqual(self.calls, attempt * 2 + [CHECK.VERSION_URL])
        self.assertEqual(self.cache()["last_success"], 100_002)
        self.assertEqual(self.receipt.read_bytes(), original)

    def test_a_failed_cache_write_is_reported_and_not_fatal(self):
        with mock.patch.object(CHECK, "atomic_json", side_effect=OSError("fixture disk full")):
            result = self.run_check()
        self.assertEqual((result["status"], result["action"]), ("available", "notify"))
        self.assertEqual(self.calls, [CHECK.VERSION_URL])
        self.assertIn("not written", result["cache_error"])
        self.assertIn("fixture disk full", result["cache_error"])
        self.assertFalse((self.root / ".update-check.json").exists())
        # The next check is not affected by the failed write.
        self.assertEqual(self.run_check(now=100_001)["action"], "notify")
        self.assertEqual(self.cache()["last_attempt"], 100_001)

    def test_helper_source_has_no_time_gate(self):
        # Exact patterns: a `DAY =` constant, a day written out in seconds, or the retired result fields.
        gate = re.compile(r"^\s*DAY\s*=|\b24\s*\*\s*60\s*\*\s*60\b|\b86_?400\b|\bthrottled\b|\bnext_check_at\b", re.M)
        source = (ROOT / "pattern/starter/payload/update_check.py").read_text(encoding="utf-8")
        self.assertIsNone(gate.search(source))
        self.assertFalse(hasattr(CHECK, "DAY"))
        # The detector catches the 3.24 shapes, and not an unrelated word such as DAYS or TODAY.
        for bad in ("DAY = 24 * 60 * 60", "    DAY=86400", 'return {"status": "throttled"}', '"next_check_at": now'):
            self.assertIsNotNone(gate.search(bad), bad)
        for fine in ("TODAY = 1", "DAYS_OLD = 2", "x = 24 * 60"):
            self.assertIsNone(gate.search(fine), fine)

    # A nesting depth far past any interpreter's recursion limit, still under every size cap the helpers apply
    # (64,000 bytes for the startup check's policy read, 65,536 for a metadata response).
    DEPTH = 30_000

    def nested(self):
        return "[" * self.DEPTH + "]" * self.DEPTH

    def test_a_deeply_nested_cache_does_not_stop_the_check_and_keeps_its_bytes(self):
        path = self.root / ".update-check.json"
        path.write_text(self.nested())
        before = path.read_bytes()
        result = self.run_check()
        self.assertEqual((result["status"], result["action"]), ("available", "notify"))
        self.assertEqual(self.calls, [CHECK.VERSION_URL])
        self.assertIn(".update-check.json", result["cache_error"])
        self.assertIn("nested", result["cache_error"])
        self.assertEqual(path.read_bytes(), before)

    def test_a_deeply_nested_policy_gives_an_error_result_without_network(self):
        path = self.root / "update-policy.json"
        path.write_text(self.nested())
        before = path.read_bytes()
        result = self.run_check()
        self.assertEqual((result["status"], result["action"]), ("error", "none"))
        self.assertIn("nested", result["error"])
        self.assertEqual(self.calls, [])
        self.assertEqual(path.read_bytes(), before)
        # The same through the CLI: a JSON error result, no traceback.
        output = subprocess.run(
            [sys.executable, "-B", str(CHECK.__file__), "--root", str(self.root), "check", "--receipt", ".director/receipts/current.json"],
            capture_output=True, text=True,
        )
        self.assertNotIn("Traceback", output.stderr)
        self.assertEqual(json.loads(output.stdout)["status"], "error")

    def test_a_deeply_nested_primary_response_falls_back(self):
        nested = self.nested().encode()
        self.assertLessEqual(len(nested), CHECK.MAX_RESPONSE_BYTES)

        def fetch(url):
            if url == CHECK.VERSION_URL:
                self.calls.append(url)
                return nested
            return self.fetch(url)

        result = self.run_check(fetch=fetch)
        self.assertEqual((result["status"], result["metadata_source"]), ("available", "github-raw"))
        self.assertEqual(self.calls, [CHECK.VERSION_URL, CHECK.GIT_REFS_URL, CHECK.RAW_MANIFEST_URL.format(sha=NEW)])


if __name__ == "__main__":
    unittest.main()
