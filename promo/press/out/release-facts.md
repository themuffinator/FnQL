# FnQL 0.1.0.158: release facts

Built from `promo/release.json` by `promo/tools/build_copy.py`; do not edit
`out/` by hand. Background and decisions: `promo/RELEASE.md`.

| | |
| --- | --- |
| Version | 0.1.0.158 |
| Released | 16 November 2026 |
| Tag | `0.1.0.158-20261116-28e575d7` |
| Engine commit | `28e575d7` |
| FnQL-game modules | `7a6af1d1` |
| Release notes | https://github.com/themuffinator/FnQL/releases/tag/0.1.0.158-20261116-28e575d7 |
| Latest release | https://github.com/themuffinator/FnQL/releases/latest |

## Packages

| Package | File | Size | SHA-256 |
| --- | --- | --- | --- |
| Windows x86 client (MSVC build) | `fnql-0.1.0.158-20261116-28e575d7-windows-msvc-x86.zip` | 8.4 MB | `08bab862e7614b41cd3f0b0e98ab9b4c08325892abe48077b8b6ac3e2cc153a9` |
| Windows x86 client (MinGW build) | `fnql-0.1.0.158-20261116-28e575d7-windows-mingw-x86.zip` | 12.2 MB | `a015f3c8f236637c2d4ab1c231595d29e3a67b270d64987e06e085ba8dd61ea3` |
| Linux i686 dedicated server | `fnql-0.1.0.158-20261116-28e575d7-linux-x86.tar.gz` | 6.5 MB | `defb752635f3ffb07249038e14ff3ac7002795a11ee9900e0034324f14b056d4` |

Recommend the MSVC Windows build to players. The MinGW build is the same
client from another toolchain. Mirror the MSVC zip and the Linux tarball on
ModDB exactly as GitHub published them, so these checksums still match.

## What's new

- FnQL-game is on by default: servers host its open-source game module and players get its cgame and UI. FnQL players still join retail servers, and retail clients still join FnQL servers hosted on Windows. `vm_gameProvider retail` (and the cgame and UI equivalents) switches a slot back.
- A tougher dedicated server: hostile downloaded maps, models, images, videos and sounds are refused instead of corrupting memory, and rcon crashes, ghost players and Steam-less ban collisions are fixed.
- `sv_statsJournal` writes every match-stats publication to a JSON-lines file, no libzmq needed.
- The dedicated server builds from source for Linux aarch64, armv7l, ppc64le and ppc64 and moves players exactly as a retail x86 server does.
- No more Windows keyboard-hook stutter, correct 5.1 and 6.1 WAV channel order, and Steam working from install folders with non-ASCII names.

## Install

**Windows client.** Install Quake Live on Steam and launch it once. In Steam,
right-click Quake Live → Manage → Browse local files, extract the zip there,
leave Steam running and launch `fnql.exe`.

**Linux i686 dedicated server.** Install the 32-bit libraries `ldd ./fnql.ded`
reports, extract with `tar -xzf fnql-0.1.0.158-20261116-28e575d7-linux-x86.tar.gz -C "<Quake
Live folder>"`, then run
`./fnql.ded +set fs_steampath "$PWD" +set sv_serverType 2 +set dedicated 2 +map campgrounds ffa`
from that folder. `sv_serverType 2` (Internet) or `1` (LAN) is required; the
default `0` (Offline) ignores remote players, as retail does. It has no Steam integration yet: not listed in Steam's
server browser, no Steam ticket checks; players connect by address.

## Known limitations

- Windows x86 is the only client package; there is no Linux or macOS client
  for retail play.
- x86_64 builds from source; its packages are withheld until Steam, the WebUI
  and the retail game path work there.
- The Linux server has no Steam integration yet (see above). Retail-client
  joins have been validated against Windows hosts.
- The Windows package carries the compiled, closed-source Steam provider
  `fnql_steam.dll`; the engine is GPL-2.0.
- FnQL-game bots in some modes part from retail after 20 to 40 seconds, and a
  few cgame cvars remain open.
- The RTX renderer module is experimental.
