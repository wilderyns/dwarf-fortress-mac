"""Update the installer and README when compatible releases are available."""

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen


CLASSIC_DOWNLOADS = "https://www.bay12games.com/dwarves/older_versions.html"
DFHACK_RELEASES = "https://api.github.com/repos/DFHack/dfhack/releases?per_page=30"
GAME_VERSION = r"[0-9]+(?:\.[0-9]+)+"
CLASSIC_VERSION = r"[0-9]+(?:_[0-9]+)+"
DFHACK_VERSION = rf"{GAME_VERSION}-r[0-9]+(?:\.[0-9]+)*"


def read_url(url):
    request = Request(url, headers={"User-Agent": "dwarf-fortress-mac-version-check"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode(response.headers.get_content_charset() or "utf-8")


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def dfhack_key(tag):
    game_version, revision = tag.split("-r")
    return version_key(game_version), version_key(revision)


def latest_game_version(downloads_page):
    filenames = re.findall(
        rf"""\bhref\s*=\s*["']?(?:[^"'<>\s]*/)?df_({CLASSIC_VERSION})_win\.zip(?=["'\s>])""",
        downloads_page,
        flags=re.IGNORECASE,
    )
    if not filenames:
        raise ValueError("Bay 12's download page contains no recognised Classic Windows archives.")
    return max((version.replace("_", ".") for version in filenames), key=version_key)


def matching_dfhack_version(releases, game_version):
    candidates = []
    tag_format = rf"{re.escape(game_version)}-r[0-9]+(?:\.[0-9]+)*"
    for release in releases:
        tag = release["tag_name"]
        if release["draft"] or release["prerelease"] or not re.fullmatch(tag_format, tag):
            continue
        windows_zip = f"dfhack-{tag}-Windows-64bit.zip"
        if any(asset["name"] == windows_zip and asset["state"] == "uploaded"
               for asset in release["assets"]):
            candidates.append(tag)
    return max(candidates, key=dfhack_key, default=None)


def select_versions(current_game, current_hack, latest_game, releases):
    if version_key(latest_game) > version_key(current_game):
        latest_hack = matching_dfhack_version(releases, latest_game)
        if latest_hack and dfhack_key(latest_hack) >= dfhack_key(current_hack):
            return latest_game, latest_hack
        print(f"Waiting for a stable DFHack Windows release for Dwarf Fortress {latest_game}.")

    compatible_hack = matching_dfhack_version(releases, current_game)
    if compatible_hack and dfhack_key(compatible_hack) > dfhack_key(current_hack):
        return current_game, compatible_hack
    return current_game, current_hack


def installer_version(text, variable, pattern):
    versions = re.findall(rf'^{variable}="({pattern})"$', text, flags=re.MULTILINE)
    if len(versions) != 1:
        raise ValueError(f"Expected exactly one {variable} assignment in install.sh.")
    return versions[0]


def replace_version_line(text, pattern, replacement, filename):
    updated, count = re.subn(pattern, replacement, text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"Expected exactly one version line matching {pattern!r} in {filename}.")
    return updated


def main():
    root = Path(__file__).resolve().parents[1]
    installer = root / "install.sh"
    readme = root / "README.md"
    script_text = installer.read_text(encoding="utf-8")
    readme_text = readme.read_text(encoding="utf-8")
    current_df = installer_version(script_text, "DF_VERSION", CLASSIC_VERSION).replace("_", ".")
    current_hack = installer_version(script_text, "DFHACK_VERSION", DFHACK_VERSION)

    latest_game = latest_game_version(read_url(CLASSIC_DOWNLOADS))
    releases = json.loads(read_url(DFHACK_RELEASES))
    game, dfhack = select_versions(current_df, current_hack, latest_game, releases)

    archive_version = game.replace(".", "_")
    updated_script = replace_version_line(
        script_text, rf'^DF_VERSION="{CLASSIC_VERSION}"$',
        f'DF_VERSION="{archive_version}"', installer.name,
    )
    updated_script = replace_version_line(
        updated_script, rf'^DFHACK_VERSION="{DFHACK_VERSION}"$',
        f'DFHACK_VERSION="{dfhack}"', installer.name,
    )
    updated_readme = replace_version_line(
        readme_text, rf"^- ✅ Dwarf Fortress {GAME_VERSION}$",
        f"- ✅ Dwarf Fortress {game}", readme.name,
    )
    updated_readme = replace_version_line(
        updated_readme, rf"^- ✅ DFHack {DFHACK_VERSION}$",
        f"- ✅ DFHack {dfhack}", readme.name,
    )

    if (game, dfhack) != (current_df, current_hack):
        script_version = installer_version(script_text, "VERSION", GAME_VERSION)
        tag = f"df{game}_dfh{dfhack}_sv{script_version}_untested"
        print(f"Untested release tag: {tag}")
        if output_file := os.environ.get("GITHUB_OUTPUT"):
            with Path(output_file).open("a", encoding="utf-8") as output:
                print(f"release_tag={tag}", file=output)

    if updated_script != script_text:
        installer.write_text(updated_script, encoding="utf-8")
    if updated_readme != readme_text:
        readme.write_text(updated_readme, encoding="utf-8")
    print(f"Installer and README match Dwarf Fortress {game} and DFHack {dfhack}.")


if __name__ == "__main__":
    main()
