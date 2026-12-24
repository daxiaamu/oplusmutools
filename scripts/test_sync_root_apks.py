from pathlib import Path
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import sync_root_apks as sync


def asset(name, **values):
    return dict({"id": 123, "name": name, "size": 1, "updated_at": "2026-01-01T00:00:00Z",
                 "browser_download_url": "https://github.com/example/project/releases/download/v1/" + name}, **values)


def apk(path, abi="arm64-v8a"):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"test manifest")
        archive.writestr("lib/" + abi + "/libtest.so", b"test native library")


class SelectionTests(unittest.TestCase):
    def test_bakasu_selects_phone_arm64_release(self):
        names = ["BakaSU-arm64-v8a-debug.apk", "BakaSU-armeabi-v7a-release.apk",
                 "BakaSU-wear-arm64-v8a-release.apk", "BakaSU-universal-release.apk",
                 "BakaSU-arm64-v8a-release.apk", "BakaSU-x86_64-release.apk"]
        self.assertEqual(sync.select_asset([asset(n) for n in names])["name"], names[4])

    def test_magisk_excludes_debug_without_requiring_release_word(self):
        self.assertEqual(sync.select_asset([asset("app-debug.apk"), asset("Magisk-v31.1.apk")])["name"],
                         "Magisk-v31.1.apk")

    def test_next_prefers_regular_not_spoofed(self):
        names = ["KernelSU_Next_v3.4.2-spoofed_33355-release.apk", "KernelSU_Next_v3.4.2_33355-release.apk"]
        self.assertEqual(sync.select_asset([asset(n) for n in names])["name"], names[1])

    def test_release_over_debug_and_unsigned_variant(self):
        names = ["manager.apk", "manager-release.apk", "manager-debug.apk"]
        self.assertEqual(sync.select_asset([asset(n) for n in names])["name"], names[1])

    def test_wrong_arch_only_fails(self):
        with self.assertRaises(ValueError):
            sync.select_asset([asset("manager-x86_64-release.apk"), asset("manager-armeabi-v7a-release.apk")])

    def test_ambiguous_selection_fails(self):
        with self.assertRaises(ValueError):
            sync.select_asset([asset("manager-release.apk"), asset("other-release.apk")])

    def test_path_names_cannot_escape_destination(self):
        with self.assertRaises(ValueError):
            sync.select_asset([asset("../manager-release.apk")])


class ValidationTests(unittest.TestCase):
    def test_matching_arm64_apk_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manager.apk"
            apk(path)
            expected = hashlib.sha256(path.read_bytes()).hexdigest()
            digest, abis = sync.validate_apk(path, asset(path.name, size=path.stat().st_size, digest="sha256:" + expected))
            self.assertEqual((digest, abis), (expected, ["arm64-v8a"]))

    def test_wrong_arch_rejected_even_if_filename_says_arm64(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "arm64-release.apk"
            apk(path, "x86_64")
            with self.assertRaisesRegex(ValueError, "arm64-v8a"):
                sync.validate_apk(path, asset(path.name, size=path.stat().st_size))

    def test_bad_digest_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manager.apk"
            apk(path)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                sync.validate_apk(path, asset(path.name, size=path.stat().st_size, digest="sha256:" + "0" * 64))

    def test_truncated_download_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manager.apk"
            apk(path)
            with self.assertRaisesRegex(ValueError, "size"):
                sync.validate_apk(path, asset(path.name, size=path.stat().st_size + 1))

    def test_jsdelivr_omitted_for_oversized_apk(self):
        small = dict(sync.links("owner/repo", "Server/a/a.apk", 100))
        large = dict(sync.links("owner/repo", "Server/a/a.apk", sync.JSDELIVR_LIMIT + 1))
        self.assertIn("jsDelivr", small)
        self.assertNotIn("jsDelivr", large)
        self.assertIn("https://gh-proxy.com/https://raw.githubusercontent.com/", small["gh-proxy"])

    def test_asset_replaced_without_digest_does_not_reuse_old_cache(self):
        item = asset("manager-release.apk")
        self.assertFalse(sync.cache_identity_matches(item, {}))
        prior = {"asset_id": item["id"], "asset_updated_at": item["updated_at"],
                 "filename": item["name"], "upstream_url": item["browser_download_url"]}
        self.assertTrue(sync.cache_identity_matches(item, prior))
        changed = dict(item, updated_at="2026-01-02T00:00:00Z")
        self.assertFalse(sync.cache_identity_matches(changed, prior))


class SyncTests(unittest.TestCase):
    @patch.dict(sync.os.environ, {"GITHUB_STEP_SUMMARY": ""})
    def test_full_sync_idempotence_and_no_partial_publish(self):
        projects = (sync.Project("First", "owner/first", "first"), sync.Project("Second", "owner/second", "second"))
        releases = {}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "upstream.apk"
            apk(source)
            payload = source.read_bytes()
            for project in projects:
                item = asset(project.directory + "-release.apk", size=len(payload),
                             digest="sha256:" + hashlib.sha256(payload).hexdigest())
                releases[project.name] = {"tag_name": "v1", "html_url": "https://github.com/" + project.repository + "/releases/tag/v1",
                                          "published_at": "2026-01-01T00:00:00Z", "assets": [item]}
            def fetch(project):
                return releases[project.name]
            def download(item, destination):
                destination.write_bytes(payload)
            with patch.object(sync, "PROJECTS", projects), patch.object(sync, "latest_release", side_effect=fetch), \
                    patch.object(sync, "download", side_effect=download) as downloader:
                sync.sync(root, "owner/destination")
                self.assertEqual(downloader.call_count, 2)
                self.assertEqual(len(json.loads((root / "Server/latest.json").read_text())["projects"]), 2)
                self.assertTrue((root / "Server/README.md").is_file())
                before = {p: p.read_bytes() for p in (root / "Server").rglob("*") if p.is_file()}
                sync.sync(root, "owner/destination")
                self.assertEqual(downloader.call_count, 2)
                self.assertTrue(all(p.read_bytes() == value for p, value in before.items()))
                # The second new download fails: neither new APK is published and prior output survives.
                for project in projects:
                    releases[project.name]["assets"][0]["name"] = project.directory + "-v2-release.apk"
                def fail_second(item, destination):
                    if item["name"].startswith("second"):
                        raise OSError("network failed")
                    destination.write_bytes(payload)
                with patch.object(sync, "download", side_effect=fail_second):
                    with self.assertRaises(OSError):
                        sync.sync(root, "owner/destination")
                self.assertTrue(all(p.read_bytes() == value for p, value in before.items()))
                self.assertFalse(list((root / "Server").rglob("*v2*")))


if __name__ == "__main__":
    unittest.main()
