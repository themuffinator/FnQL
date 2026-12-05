# Launch release

What the campaign tells people about the release it points them at. The
facts that change per release (version, tag, files, sizes, checksums, the
what's-new list) live in [`release.json`](release.json) and reach every post
through `{{placeholders}}`; this page holds the decisions and the wording
that sits around them. Reviewed 2026-12-05.

## Which release

The kit is pinned to **0.1.0.158** (published 2026-11-16), the newest release
on GitHub. Main has moved on since, with changes worth launching on:

| In main, not in 0.1.0.158 | Why it matters for the launch |
| --- | --- |
| `com_maxfps 250x` lifts the 250 FPS cap, as in retail | The first thing many QL players type; on 0.1.0.158 it is rejected and reset to 125 |
| Incoming Steam voice at retail loudness | A player-reported regression against retail; on 0.1.0.158 voice is much quieter |
| FnQL's own fn emblem icon | The packages match the promo art instead of showing the Quake Live symbol |
| README and HTML readme rewritten for players | Launch visitors land on a page written for them |
| README states the Linux server's Steam gap and sets `sv_serverType 2` in the server quick start | Server operators learn both before they host, not after |

**Recommendation: cut a release from main before launch day**, then re-pin:

```bash
python promo/tools/pin_release.py           # the new latest release
python promo/tools/build_copy.py            # refresh every paste-ready file
python promo/tools/compose_promo.py         # redraw the version plates
```

Then replace the `whats_new` list in `release.json` with the new release's
highlights (the changelog's Highlights section is already written for it:
[`docs/fnql/CHANGELOG.md`](../docs/fnql/CHANGELOG.md)) and rebuild. The
press kit's "Latest release" row in [`presskit.html`](presskit.html) is
hand-written: update it too. If the
launch has to go out on 0.1.0.158, the kit works as it is; leave 250x and the
voice fix out of every post until they ship.

## What the release is, for someone new

FnQL is an open-source replacement engine for the retail Steam release of
Quake Live. A release is a set of packages you extract into your Steam
Quake Live folder; the retail game keeps working beside it.

| Package | Who it's for | On ModDB? |
| --- | --- | --- |
| Windows x86 client, MSVC build | Players. The one to recommend | Yes, "Full Version" |
| Windows x86 client, MinGW build | The same client from another toolchain, for testing | No, GitHub only (two Windows files make people ask which) |
| Linux i686 dedicated server | Server operators | Yes, "Server" |

The current files, sizes and SHA-256 checksums are in
[`press/out/release-facts.md`](press/out/release-facts.md), built from
`release.json`.

## Known limitations to state, not bury

Each of these is true of 0.1.0.158 and is in the copy wherever it matters.

- **Client platforms.** Windows x86 only. Retail's client and WebUI modules
  are Win32-only, so there is no Linux or macOS client for retail play.
- **x86_64.** Builds from source, but packages are withheld until Steam, the
  WebUI and the retail-equivalent game path work there (the x86_64 packages
  briefly attached to 0.1.0.158 were withdrawn).
- **The Linux server has no Steam yet.** It does not log on to Steam, so it is
  not listed in Steam's server browser, does not check Steam tickets and has
  no unattended Workshop downloads; players connect by address. Retail match
  stats from retail `qagamei386.so` are not produced on Linux; FnQL-game's are.
  Retail-client joins have been validated against Windows hosts, where the
  Steam provider runs Steam's game-server side
  ([`DEDICATED_SERVER_REPLACEMENT.md`](../docs/fnql/DEDICATED_SERVER_REPLACEMENT.md),
  "Where FnQL stands"). The kit used to say retail clients join the Linux
  server "as normal"; that was unverified and is gone.
- **One closed piece.** The Windows package carries the compiled,
  closed-source Steam provider `fnql_steam.dll`. The engine is GPL-2.0.
- **FnQL-game is not finished.** Bots in some modes part from retail after 20
  to 40 seconds, and a few cgame cvars remain open (FnQL-game README,
  milestone table at `7a6af1d`).
- **RTX is experimental.** On the test machine's 32-bit NVIDIA driver the
  ray-tracing extensions were not exposed, so the Win32 RTX module fell back
  to raster. Never headline ray tracing.

## Hosting: `sv_serverType` is enforced

Since 0.1.0.158 a dedicated server left at the default `sv_serverType 0`
(Offline) ignores every remote packet, exactly as retail does, and prints a
warning when a map starts ([`SERVER_CVAR_COMPATIBILITY.md`](../docs/fnql/SERVER_CVAR_COMPATIBILITY.md)).
Retail's own `server.cfg` sets 2. The 0.1.0.158 release notes do not mention
it, and the README's Linux quick start lacked it until 2026-12-05, so a
server started as documented could be joined by nobody. Every server command
in the kit now carries `+set sv_serverType 2`, and the Linux file page says
why. Expect this as a launch-day question from operators who upgrade.

## Upgrading from an earlier FnQL

0.1.0.158 moves an archived `vm_gameProvider "retail"` (the old default) to
the new default `auto` once, and says so in the console. Command-line and
`server.cfg` settings are left alone. Setting `vm_gameProvider retail` again
sticks from then on. The file pages carry this paragraph; drop it once the
launch release is a later one and the migration is old news.

## The GitHub release page

Launch visitors who click through land on the GitHub release, whose notes are
written for existing users. After publishing the launch release, prepend the
short "New to FnQL?" block from
[`press/out/github-release-intro.md`](press/out/github-release-intro.md) to
its body (Edit release on GitHub). It is optional, reversible, and the only
manual edit the release needs.

## Where each piece of release information is used

| Piece | Built from | Used in |
| --- | --- | --- |
| Version, tag, date, notes link | `release.json` → `release.*` | Every post and file page |
| Files, sizes, SHA-256 | `release.json` → `release.packages.*` | ModDB file pages, `release-facts.md` |
| What's new | `release.json` → `whats_new` | File pages, news post, Reddit, Steam, Discord |
| Known limitations | this page | News post "Straight answers", file pages, Reddit replies, FAQ |
| Upgrade note | this page | ModDB Windows file page |
