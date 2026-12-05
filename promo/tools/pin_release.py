#!/usr/bin/env python3
"""Pin the promo kit to a published FnQL release.

    python promo/tools/pin_release.py                 # the latest release
    python promo/tools/pin_release.py <release-tag>   # a given release

Reads the release, its SHA256SUMS.txt and its release-manifest.json through
the GitHub CLI (`gh`, signed in or not; the repository is public) and
rewrites the "release" block of promo/release.json. Every other block in that
file (what's new, campaign links, launch dates) is written by hand and kept.
Run promo/tools/build_copy.py afterwards to refresh the paste-ready copy.

release.moddb holds the release's ModDB file pages, which exist only after
they are posted (promo/moddb/FILES.md). Pinning a new tag resets them to
TODO, so the build lists the copy waiting for them; re-pinning the same tag
keeps them.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = "themuffinator/FnQL"
PROMO = Path(__file__).resolve().parents[1]
RELEASE_JSON = PROMO / "release.json"

# Package keys used by the copy, keyed by the archive name's platform suffix.
PACKAGES = {
    "windows-msvc-x86.zip": ("windows", "Windows x86 client (MSVC build)"),
    "windows-mingw-x86.zip": ("windows_mingw", "Windows x86 client (MinGW build)"),
    "linux-x86.tar.gz": ("linux", "Linux i686 dedicated server"),
}


def gh(*args: str) -> str:
    try:
        return subprocess.run(
            ["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout
    except FileNotFoundError:
        sys.exit("pin_release: the GitHub CLI (gh) is not on PATH")
    except subprocess.CalledProcessError as err:
        sys.exit(f"pin_release: gh {' '.join(args)} failed:\n{err.stderr.strip()}")


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B')} {d.year}"


def main() -> None:
    tag = sys.argv[1] if len(sys.argv) > 1 else None
    view = ["release", "view", "-R", REPO, "--json", "tagName,url,publishedAt,assets"]
    if tag:
        view.insert(2, tag)
    release = json.loads(gh(*view))
    tag = release["tagName"]

    sums = {}
    for line in gh("release", "download", tag, "-R", REPO, "-p", "SHA256SUMS.txt", "-O", "-").splitlines():
        parts = line.split()
        if len(parts) == 2:
            sums[parts[1].lstrip("*")] = parts[0]
    manifest = json.loads(
        gh("release", "download", tag, "-R", REPO, "-p", "release-manifest.json", "-O", "-")
    )

    packages = {}
    for asset in release["assets"]:
        for suffix, (key, label) in PACKAGES.items():
            if asset["name"].endswith(suffix):
                if asset["name"] not in sums:
                    sys.exit(f"pin_release: {asset['name']} is missing from SHA256SUMS.txt")
                packages[key] = {
                    "label": label,
                    "file": asset["name"],
                    "size_bytes": asset["size"],
                    "size_mb": f"{asset['size'] / 1_000_000:.1f}",
                    "sha256": sums[asset["name"]],
                    "url": asset["url"],
                }
    missing = {key for key, _ in PACKAGES.values()} - packages.keys()
    if missing:
        sys.exit(f"pin_release: release {tag} has no package for {', '.join(sorted(missing))}")

    game = manifest.get("fnql_game") or {}
    game_commit = str(game.get("commit") or game.get("revision") or "")
    build_date = manifest.get("build_date") or release["publishedAt"][:10]
    block = {
        "version": manifest["version"],
        "tag": tag,
        "date": build_date,
        "date_long": long_date(build_date),
        "commit": manifest["commit"],
        "fnql_game_commit": game_commit[:8],
        "notes_url": release["url"],
        "packages": packages,
    }

    data = json.loads(RELEASE_JSON.read_text(encoding="utf-8")) if RELEASE_JSON.exists() else {}
    old = data.get("release") or {}
    if old.get("tag") == tag and isinstance(old.get("moddb"), dict):
        block["moddb"] = old["moddb"]
    else:
        block["moddb"] = {
            key: f"TODO: ModDB file page for the {key} package (moddb/FILES.md)"
            for key in ("windows", "linux")
        }
    data["release"] = block
    RELEASE_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"pinned {tag}: {', '.join(sorted(packages))}")
    if not game_commit:
        print("pin_release: the manifest names no FnQL-game commit; fill release.fnql_game_commit by hand")


if __name__ == "__main__":
    main()
