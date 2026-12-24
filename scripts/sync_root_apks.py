#!/usr/bin/env python3
"""Mirror the latest official release APKs and generate Server download links."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
from typing import NamedTuple
import urllib.error
import urllib.parse
import urllib.request
import zipfile


class Project(NamedTuple):
    name: str
    repository: str
    directory: str


PROJECTS = (
    Project("KernelSU", "tiann/KernelSU", "kernelsu"),
    Project("BakaSU", "Baka-SU/BakaSU", "bakasu"),
    Project("APatch", "bmax121/APatch", "apatch"),
    Project("Magisk", "topjohnwu/Magisk", "magisk"),
    Project("SukiSU-Nova", "SukiSU-Nova/SukiSU-Nova", "sukisu-ultra"),
    Project("KernelSU-Next", "KernelSU-Next/KernelSU-Next", "kernelsunext"),
)
ARM64 = re.compile(r"(?:^|[-_.])(arm64(?:-v8a)?|aarch64)(?:[-_.]|$)", re.I)
OTHER_ABI = re.compile(r"(?:^|[-_.])(armeabi|armv7|arm32|x86|x64|riscv64)", re.I)
UNWANTED = re.compile(r"debug|spoof|(?:^|[-_.])(wear|watch|androidtv)(?:[-_.]|$)", re.I)
RELEASE = re.compile(r"(?:^|[-_.])release(?:[-_.]|$)", re.I)
MAX_APK_SIZE = 100 * 1024 * 1024 - 1
JSDELIVR_LIMIT = 20_000_000


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def select_asset(assets: list[dict]) -> dict:
    candidates = []
    for asset in assets:
        name = asset.get("name", "")
        if not name.lower().endswith(".apk") or UNWANTED.search(name):
            continue
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+\-]*\.apk", name, re.I):
            continue
        if OTHER_ABI.search(name):
            continue
        architecture = 3 if ARM64.search(name) else (2 if "universal" in name.lower() else 1)
        score = (architecture, bool(RELEASE.search(name)))
        candidates.append((score, asset))
    if not candidates:
        raise ValueError("No non-debug ARM64 or universal release APK was found")
    highest = max(score for score, _ in candidates)
    winners = [asset for score, asset in candidates if score == highest]
    if len(winners) != 1:
        raise ValueError("Ambiguous APK selection: " + ", ".join(a["name"] for a in winners))
    return winners[0]


def request(url: str, api: bool = False):
    headers = {"User-Agent": "oplusmutools-root-apk-sync/1.0"}
    if api:
        if urllib.parse.urlparse(url).netloc != "api.github.com":
            raise ValueError("API requests must target api.github.com")
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
    for attempt in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=90)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError("HTTP {} while fetching {}".format(error.code, url)) from error
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)
    raise RuntimeError("Request retry exhausted")


def latest_release(project: Project) -> dict:
    url = "https://api.github.com/repos/{}/releases/latest".format(project.repository)
    with request(url, api=True) as response:
        release = json.load(response)
    if release.get("draft") or release.get("prerelease"):
        raise ValueError(project.name + ": latest release is not a stable public release")
    return release


def validate_apk(path: Path, asset: dict) -> tuple[str, list[str]]:
    size = path.stat().st_size
    if not 0 < size <= MAX_APK_SIZE or size != asset.get("size"):
        raise ValueError("APK size mismatch or GitHub file size limit exceeded: " + path.name)
    actual = sha256(path)
    expected = asset.get("digest")
    if expected and expected.startswith("sha256:") and actual != expected.split(":", 1)[1].lower():
        raise ValueError("Upstream SHA-256 mismatch: " + path.name)
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if "AndroidManifest.xml" not in names:
            raise ValueError("Missing AndroidManifest.xml: " + path.name)
        abis = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and n.endswith(".so")})
        if "arm64-v8a" not in abis:
            raise ValueError("APK does not contain arm64-v8a native libraries: " + path.name)
        broken = archive.testzip()
        if broken:
            raise ValueError("APK ZIP CRC failed: " + broken)
    return actual, abis


def download(asset: dict, target: Path) -> None:
    url = asset["browser_download_url"]
    if urllib.parse.urlparse(url).netloc != "github.com" or not url.startswith("https://"):
        raise ValueError("Expected an official github.com release download")
    for attempt in range(3):
        try:
            with request(url) as response, target.open("wb") as output:
                count = 0
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    count += len(chunk)
                    if count > MAX_APK_SIZE:
                        raise ValueError("APK exceeds the repository file size limit")
                    output.write(chunk)
            return
        except (OSError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def links(repository: str, path: str, size: int) -> list[tuple[str, str]]:
    encoded = urllib.parse.quote(path, safe="/")
    raw = "https://raw.githubusercontent.com/{}/main/{}".format(repository, encoded)
    result = [
        ("GitHub Raw", raw),
        ("gh-proxy", "https://gh-proxy.com/" + raw),
        ("ghproxy.net", "https://ghproxy.net/" + raw),
    ]
    if size <= JSDELIVR_LIMIT:
        result.append(("jsDelivr", "https://cdn.jsdelivr.net/gh/{}@main/{}".format(repository, encoded)))
    return result


def render_readme(repository: str, records: list[dict]) -> str:
    lines = [
        "# ROOT 管理器 APK 下载", "",
        "由 [同步工作流](https://github.com/{}/actions/workflows/sync-root-apks.yml) 自动维护。".format(repository), "",
        "每 6 小时检查一次，也可在 Actions 页面手动运行。只同步各官方仓库标记的最新正式 Release；排除 debug、Wear 和 spoofed 变体。",
        "优先选择 arm64-v8a 专用 release APK；上游仅提供通用包时，检查 APK 内确实包含 arm64-v8a。",
        "下载时验证上游提供的 SHA-256、文件大小及 APK 完整性。保留历史 APK，下面仅列出最新版本。", "",
        "第三方加速服务的缓存和可用性可能不同，下载后可核对下方 SHA-256；超过 20 MB 的 APK 不提供 jsDelivr 链接。", "",
        "| 项目 | 最新正式版本 | APK | 大小 |", "| --- | --- | --- | --- |",
    ]
    for record in records:
        lines.append("| {name} | [{tag}]({release_url}) | `{filename}` | {size:.2f} MiB |".format(
            size=record["size"] / 1024 / 1024, **{k: v for k, v in record.items() if k != "size"}))
    for record in records:
        lines.extend(["", "## " + record["name"], "",
                      "- 官方发布：[{0}]({1})".format(record["tag"], record["release_url"]),
                      "- 仓库文件：[`{0}`]({1})".format(record["path"], "../" + record["path"]),
                      "- 架构：" + ("arm64-v8a 专用包" if record["abis"] == ["arm64-v8a"] else "通用包，包含 arm64-v8a"),
                      "- SHA-256：`" + record["sha256"] + "`", "",
                      "| 下载线路 | 地址 |", "| --- | --- |"])
        for label, url in links(repository, record["path"], record["size"]):
            lines.append("| {} | [下载]({}) |".format(label, url))
    lines.extend(["", "SukiSU-Nova（原 SukiSU Ultra）沿用 `Server/sukisu-ultra` 目录。", ""])
    return "\n".join(lines)


def write_if_changed(path: Path, content: str) -> None:
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def cache_identity_matches(asset: dict, previous: dict) -> bool:
    if (asset.get("digest") or "").startswith("sha256:"):
        return True
    return bool(asset.get("updated_at") and previous.get("asset_id") == asset["id"]
                and previous.get("asset_updated_at") == asset["updated_at"]
                and previous.get("filename") == asset["name"]
                and previous.get("upstream_url") == asset["browser_download_url"])


def sync(root: Path, repository: str, plan: bool = False) -> list[dict]:
    root = root.resolve()
    choices = [(project, latest_release(project)) for project in PROJECTS]
    selections = [(project, release, select_asset(release.get("assets", []))) for project, release in choices]
    if plan:
        result = [{"project": p.name, "tag": r["tag_name"], "apk": a["name"]} for p, r, a in selections]
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return result
    previous = {}
    previous_manifest = root / "Server/latest.json"
    if previous_manifest.is_file():
        previous_data = json.loads(previous_manifest.read_text(encoding="utf-8"))
        previous = {record["path"]: record for record in previous_data.get("projects", [])}
    prepared = []
    with tempfile.TemporaryDirectory(prefix="root-apk-sync-") as temporary:
        for project, release, asset in selections:
            destination = root / "Server" / project.directory / asset["name"]
            destination.resolve().relative_to(root)
            staged = Path(temporary) / (project.directory + ".apk")
            cached = False
            prior = previous.get(destination.relative_to(root).as_posix(), {})
            if destination.is_file() and cache_identity_matches(asset, prior):
                try:
                    digest, abis = validate_apk(destination, asset)
                    cached = ((asset.get("digest") or "").startswith("sha256:")
                              or digest == prior.get("sha256"))
                except (ValueError, zipfile.BadZipFile):
                    pass
            if not cached:
                print("Downloading {}: {}".format(project.name, asset["name"]), flush=True)
                download(asset, staged)
                digest, abis = validate_apk(staged, asset)
            else:
                print("Already current: " + asset["name"], flush=True)
            record = {
                "name": project.name, "repository": project.repository,
                "tag": release["tag_name"], "release_url": release["html_url"],
                "release_published_at": release.get("published_at"),
                "asset_id": asset["id"], "asset_updated_at": asset.get("updated_at"),
                "filename": asset["name"], "path": destination.relative_to(root).as_posix(),
                "size": asset["size"], "sha256": digest, "abis": abis,
                "upstream_url": asset["browser_download_url"],
            }
            prepared.append((record, None if cached else staged, destination))
        # Prepare every project's output before writing to the repository.
        records = [record for record, _, _ in prepared]
        manifest = json.dumps({"schema_version": 1, "repository": repository, "projects": records},
                              ensure_ascii=False, indent=2) + "\n"
        readme = render_readme(repository, records)
        for record, staged, destination in prepared:
            if staged is not None:
                destination.parent.mkdir(parents=True, exist_ok=True)
                temporary_target = destination.with_name(destination.name + ".download")
                shutil.copyfile(staged, temporary_target)
                os.replace(str(temporary_target), str(destination))
        write_if_changed(root / "Server/latest.json", manifest)
        write_if_changed(root / "Server/README.md", readme)
    print("Validated and synchronized {} projects.".format(len(records)), flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write("## ROOT APK sync\n\n| Project | Release | APK |\n| --- | --- | --- |\n")
            for record in records:
                output.write("| {name} | {tag} | `{filename}` |\n".format(**record))
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "daxiaamu/oplusmutools"))
    parser.add_argument("--plan", action="store_true", help="Only display upstream release/APK selections")
    arguments = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", arguments.repository):
        parser.error("Invalid destination repository")
    sync(arguments.root, arguments.repository, arguments.plan)


if __name__ == "__main__":
    main()
