Running a Quake Live server? FnQL's dedicated server is open source and hardened. Here's where it stands for admins
---
If you host Quake Live servers, FnQL might be worth a look. It's an open-source (GPL-2.0) engine for retail Quake Live, and its dedicated server is the part I'd most like admins to try and report on. Here's what works today and what doesn't yet.

**Hosting for retail clients: Windows today.** On a Windows host, `fnql.exe +set sv_serverType 2 +set dedicated 2 ...` with the bundled Steam provider (`fnql_steam.dll`, closed source, talking to the `steam_api.dll` from your own install) logs on to Steam as a game server and publishes to the server browser. Retail clients joining an FnQL server have been validated on exactly that setup, and they receive what a retail server would send them. FnQL players can negotiate extras with each other that retail peers never see.

**Linux: no Steam yet.** The Linux i686 dedicated server package has no Steam integration in this release: no GameServer logon, ticket validation, VAC, Steam server-browser listing or unattended Workshop downloads. Players connect by address. With retail's `qagamei386.so` it also produces no match stats; the default FnQL-game module does. Steam on the Linux server is a known gap, tracked in the server plan linked below.

**What's in it for admins:**

- **Hostile content stays out:** damaged or hostile maps, models, TGA images, RoQ videos and Ogg or WAV sounds in downloaded packages are refused at load instead of corrupting memory, and match statistics can't push script into the menu browser.
- **Stability:** no crash when `killserver` or a failed map change arrives over rcon, and no ghost player after a refused Steam-ticket reconnect. On a Steam-published Windows host, player listings and voice keepalives survive `sv_idleRestart`, and a live `sv_maxclients` change doesn't trip up the Steam integration.
- **Fair access lists:** players without a Steam identity each get their own anonymous id, so banning one doesn't ban all of them, and nobody can change the SteamID the game sees through userinfo.
- **Stats without libzmq:** `+set sv_statsJournal matches.jsonl` appends every stats publication (kills, deaths, medals, player stats, the match report) as one JSON document per line in the home game directory. It works with FnQL-game everywhere, and with retail's game module on Windows.
- **ZMQ rcon that doesn't lock you out:** monitoring tools on short-lived connections no longer use up the peer table.
- **Linux friendliness:** clean shutdown on SIGTERM or SIGINT with `sv_idleExit 0`. The package is i686, so it can load retail's `qagamei386.so` directly when you choose the retail module.
- **Your choice of game module:** the open-source FnQL-game module is the default, and `+set vm_gameProvider retail` keeps retail's.
- **More hardware:** the dedicated server builds from source for Linux aarch64, armv7l (hard-float), ppc64le and ppc64 with FnQL-game's modules. There are no packages for those; Meson builds them.

**Quick start (Linux, connect by address):** install the 32-bit runtime libraries that `ldd ./fnql.ded` asks for, then:

    tar -xzf fnql-0.1.0.166-20261205-3a26655d-linux-x86.tar.gz -C "<Quake Live folder>"
    cd "<Quake Live folder>"
    ./fnql.ded +set fs_steampath "$PWD" +set dedicated 2 +set sv_serverType 2 +map campgrounds ffa

`sv_serverType 2` matters: like retail, a server left at the default 0 (Offline) ignores every remote player. The package is 6.5 MB; its SHA-256 is `7d8a54dbed139dff321fba48fafb9c6f88042baabc508af9f1f7874fe9031db3`.

**Quick start (Windows, Steam-published):** extract the Windows package into your Quake Live folder, keep Steam running, and start `fnql.exe +set dedicated 2 +set sv_serverType 2 +map campgrounds ffa`.

Download: https://github.com/themuffinator/FnQL/releases/latest

Server notes and plan, including the Linux Steam gap: https://github.com/themuffinator/FnQL/blob/main/docs/fnql/DEDICATED_SERVER_REPLACEMENT.md

Game module providers: https://github.com/themuffinator/FnQL/blob/main/docs/fnql/GAME_MODULES.md

If you run one publicly, tell me and I'll list it. Issues and logs welcome: https://github.com/themuffinator/FnQL/issues

*FnQL is an independent project and is not affiliated with, endorsed by, or sponsored by id Software, Bethesda, ZeniMax Media, or Valve. Quake, Quake III Arena, and Quake Live are trademarks of their respective owners. Retail game files come from your own Steam install; FnQL ships no retail game content.*
