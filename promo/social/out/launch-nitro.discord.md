# FnQL 0.1.0.158
### A modern, open-source engine for the Quake Live you already own

FnQL replaces only the engine of your Steam copy of Quake Live. Your install, profile, configs and Workshop content stay where they are; extract FnQL into the Quake Live folder, leave Steam running and launch `fnql.exe`. `quakelive_steam.exe` keeps working beside it.

## Still Quake Live
- **Joins retail servers** over protocol 91, and **retail players join FnQL servers hosted on Windows** and get exactly what a retail server sends.
- `.dm_91` demos, BSP v47 maps, factories, profiles, the WebUI menus, Steam integration and Workshop downloads keep working.
- Steam session tickets go through Steam's normal path. Nothing is faked.

## A better engine underneath
- **GLx and Vulkan** renderers with HDR, MSAA and supersampling, bloom, tone mapping, shadow-mapped dynamic lights and sun shadows from each map's sky.
- **Raw mouse input** with Quake Live's own CPI scaling and acceleration, so your sens carries over.
- **Player highlighting**: rim light, outlines or both, in your own colours.
- **OpenAL audio** with HRTF, surround, reverb and occlusion.
- **A modern console**, high-refresh displays, fast Alt+Enter, and screenshots or video at any size.

## Open game modules
The open-source [FnQL-game](<https://github.com/themuffinator/FnQL-game>) modules run by default, rewritten from observed retail behaviour and checked by a lockstep harness that requires zero divergence from retail before a milestone closes. One cvar per slot (`vm_gameProvider retail` and friends) brings back retail's.

## New in 0.1.0.158
- FnQL-game is on by default: servers host its open-source game module and players get its cgame and UI. FnQL players still join retail servers, and retail clients still join FnQL servers hosted on Windows. `vm_gameProvider retail` (and the cgame and UI equivalents) switches a slot back.
- A tougher dedicated server: hostile downloaded maps, models, images, videos and sounds are refused instead of corrupting memory, and rcon crashes, ghost players and Steam-less ban collisions are fixed.
- `sv_statsJournal` writes every match-stats publication to a JSON-lines file, no libzmq needed.
- The dedicated server builds from source for Linux aarch64, armv7l, ppc64le and ppc64 and moves players exactly as a retail x86 server does.
- No more Windows keyboard-hook stutter, correct 5.1 and 6.1 WAV channel order, and Steam working from install folders with non-ASCII names.

## Get it
- **Download:** https://github.com/themuffinator/FnQL/releases/latest
- **Release notes:** <https://github.com/themuffinator/FnQL/releases/tag/0.1.0.158-20261116-28e575d7>
- **Source (GPL-2.0):** <https://github.com/themuffinator/FnQL>
- **Bugs:** <https://github.com/themuffinator/FnQL/issues>
- **Community:** <TODO: permanent Discord invite>

> Official packages: the Windows x86 client, and a Linux i686 dedicated server that has no Steam integration yet. The Windows package includes a small closed-source Steam bridge, `fnql_steam.dll`; no package contains Valve's files or any Quake Live content.

-# FnQL is an independent project and is not affiliated with, endorsed by, or sponsored by id Software, Bethesda, ZeniMax Media, or Valve. A legitimate Steam copy of Quake Live is required.
