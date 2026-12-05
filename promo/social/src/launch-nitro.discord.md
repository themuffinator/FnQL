# FnQL {{release.version}}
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
The open-source [FnQL-game](<{{links.game_repo}}>) modules run by default, rewritten from observed retail behaviour and checked by a lockstep harness that requires zero divergence from retail before a milestone closes. One cvar per slot (`vm_gameProvider retail` and friends) brings back retail's.

## New in {{release.version}}
{{whats_new}}

## Get it
- **Download:** {{links.latest}}
- **Release notes:** <{{release.notes_url}}>
- **Source (GPL-2.0):** <{{links.repo}}>
- **Bugs:** <{{links.issues}}>
- **Community:** <{{links.discord}}>

> Official packages: the Windows x86 client, and a Linux i686 dedicated server that has no Steam integration yet. The Windows package includes a small closed-source Steam bridge, `fnql_steam.dll`; no package contains Valve's files or any Quake Live content.

-# FnQL is an independent project and is not affiliated with, endorsed by, or sponsored by id Software, Bethesda, ZeniMax Media, or Valve. A legitimate Steam copy of Quake Live is required.
