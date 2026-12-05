# FnQL {{release.version}}: release facts

Built from `promo/release.json` by `promo/tools/build_copy.py`; do not edit
`out/` by hand. Background and decisions: `promo/RELEASE.md`.

| | |
| --- | --- |
| Version | {{release.version}} |
| Released | {{release.date_long}} |
| Tag | `{{release.tag}}` |
| Engine commit | `{{release.commit}}` |
| FnQL-game modules | `{{release.fnql_game_commit}}` |
| Release notes | {{release.notes_url}} |
| Latest release | {{links.latest}} |

## Packages

| Package | File | Size | SHA-256 |
| --- | --- | --- | --- |
| {{release.packages.windows.label}} | `{{release.packages.windows.file}}` | {{release.packages.windows.size_mb}} MB | `{{release.packages.windows.sha256}}` |
| {{release.packages.windows_mingw.label}} | `{{release.packages.windows_mingw.file}}` | {{release.packages.windows_mingw.size_mb}} MB | `{{release.packages.windows_mingw.sha256}}` |
| {{release.packages.linux.label}} | `{{release.packages.linux.file}}` | {{release.packages.linux.size_mb}} MB | `{{release.packages.linux.sha256}}` |

Recommend the MSVC Windows build to players. The MinGW build is the same
client from another toolchain. Mirror the MSVC zip and the Linux tarball on
ModDB exactly as GitHub published them, so these checksums still match.

## What's new

{{whats_new}}

## Install

**Windows client.** Install Quake Live on Steam and launch it once. In Steam,
right-click Quake Live → Manage → Browse local files, extract the zip there,
leave Steam running and launch `fnql.exe`.

**Linux i686 dedicated server.** Install the 32-bit libraries `ldd ./fnql.ded`
reports, extract with `tar -xzf {{release.packages.linux.file}} -C "<Quake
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
