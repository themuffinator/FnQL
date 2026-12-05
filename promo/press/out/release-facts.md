# FnQL 0.1.0.166: release facts

Built from `promo/release.json` by `promo/tools/build_copy.py`; do not edit
`out/` by hand. Background and decisions: `promo/RELEASE.md`.

| | |
| --- | --- |
| Version | 0.1.0.166 |
| Released | 5 December 2026 |
| Tag | `0.1.0.166-20261205-3a26655d` |
| Engine commit | `3a26655d` |
| FnQL-game modules | `7a6af1d1` |
| Release notes | https://github.com/themuffinator/FnQL/releases/tag/0.1.0.166-20261205-3a26655d |
| Latest release | https://github.com/themuffinator/FnQL/releases/latest |

## Packages

| Package | File | Size | SHA-256 |
| --- | --- | --- | --- |
| Windows x86 client (MSVC build) | `fnql-0.1.0.166-20261205-3a26655d-windows-msvc-x86.zip` | 8.5 MB | `6f475762e9a0128e9da1c4b56a7af9477df3112632a96a18341b7e50fa0cd144` |
| Windows x86 client (MinGW build) | `fnql-0.1.0.166-20261205-3a26655d-windows-mingw-x86.zip` | 12.3 MB | `aa3f521bd06c70a03bacdacb99847bdcc793b5d77be9e3e30c7742b742fdba3b` |
| Linux i686 dedicated server | `fnql-0.1.0.166-20261205-3a26655d-linux-x86.tar.gz` | 6.5 MB | `7d8a54dbed139dff321fba48fafb9c6f88042baabc508af9f1f7874fe9031db3` |

Recommend the MSVC Windows build to players. The MinGW build is the same
client from another toolchain. Mirror the MSVC zip and the Linux tarball on
ModDB exactly as GitHub published them, so these checksums still match.

## What's new

- `com_maxfps 250x` works as it does in retail Quake Live: the value is kept and lifts the 250 FPS cap instead of being reset to 125, and other bounded game cvars accept trailing text the way retail does.
- Incoming Steam voice chat plays at retail loudness, about 6 dB above the loudest game sound and independent of `s_volume`. `s_voiceVolume` above 1 raises it further, and `s_volume 0` still silences it.
- `fnql.exe` shows FnQL's own fn emblem as its icon instead of the Quake Live symbol.
- The README and the HTML readme in every package are rewritten for players. The Linux server quick start now sets `sv_serverType 2` and says that the Linux server has no Steam integration yet.
- Releases ship only fully supported targets: the x86_64 packages briefly attached to 0.1.0.158 are withdrawn until Steam, the WebUI and retail modules work there. x86_64 still builds from source.

## Install

**Windows client.** Install Quake Live on Steam and launch it once. In Steam,
right-click Quake Live → Manage → Browse local files, extract the zip there,
leave Steam running and launch `fnql.exe`.

**Linux i686 dedicated server.** Install the 32-bit libraries `ldd ./fnql.ded`
reports, extract with `tar -xzf fnql-0.1.0.166-20261205-3a26655d-linux-x86.tar.gz -C "<Quake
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
