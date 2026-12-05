# r/QuakeLive and the Steam hub: server-operator post

| | |
| --- | --- |
| **Paste (Reddit)** | `out/quakelive-servers.md`, or the Copy buttons in `out/quakelive-servers-richtext.html` |
| **Paste (Steam hub)** | `../steam/out/servers-title.txt` and `../steam/out/servers.bbcode`, the same post in Steam BBCode |
| **Sources** | `src/quakelive-servers.md` and `../steam/src/servers.bbcode`; keep the two in step, then rebuild with `python promo/tools/build_copy.py` |
| **When** | About a week after launch |
| **Type** | Text post |

## Scope: say only what holds

The post states where FnQL hosting stands in the pinned release, and every
answer in the thread must too (`docs/fnql/DEDICATED_SERVER_REPLACEMENT.md`,
"Where FnQL stands", gaps 1 and 2):

- **Windows hosts** running `fnql.exe +set sv_serverType 2 +set dedicated 2` with the bundled
  Steam provider log on to Steam as a game server and publish to the server
  browser. Retail-client joins have been validated only on that setup.
- **The Linux i686 server has no Steam integration**: no GameServer logon,
  ticket validation, VAC, server-browser listing or unattended Workshop.
  Players connect by address. Never say retail players join it "as normal"
  or find it in the browser.
- **With retail's `qagamei386.so` on Linux there are no match stats** (ZMQ,
  QLStats or the journal); FnQL-game, the default, produces them.
- Every server command needs `sv_serverType 1` or `2`: since 0.1.0.158 a
  server left at the default 0 ignores remote players, as retail does.

## Prepared replies

**"Will it show in the server browser?"**
> On Windows, yes: with the bundled Steam provider an FnQL dedicated server
> logs on to Steam and publishes like a retail one. The Linux package has no
> Steam integration yet, so players connect to it by address. Steam on Linux
> is a known gap in the server plan.

**"Does minqlx work?"**
> Not yet. FnQL has no extension host, so nothing replaces minqlx today; the
> server plan has one as a milestone. FnQL-game does carry retail's admin
> and access commands.

**"QLStats / ZMQ stats?"**
> ZMQ stats and rcon work with strict framing, and `sv_statsJournal` keeps
> the same stream in a file without libzmq. With FnQL-game they work on
> every target; with retail's game module, only on Windows for now.

**"Is it a drop-in for QLDS?"**
> Not yet: SteamCMD installs, the usual launch names and hosting tools don't
> find FnQL, and the Linux server lacks Steam. The plan for closing those
> gaps is in the server notes.
