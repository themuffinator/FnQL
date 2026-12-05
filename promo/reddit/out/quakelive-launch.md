FnQL: an open-source engine for the Quake Live you already own. It still joins retail servers (GLx/Vulkan, HDR, raw input, HRTF)
---
Hey all. FnQL is an open-source replacement engine for **retail Quake Live on Steam**. You keep your install, profile, configs and Workshop content: extract FnQL into the Quake Live folder and launch `fnql.exe` instead of the retail exe. `quakelive_steam.exe` keeps working beside it.

The rule the whole project follows: **retail compatibility comes first.**

- **FnQL players join retail servers** (protocol 91), and **retail players join FnQL servers hosted on Windows** and get exactly what a retail server would send them.
- `.dm_91` demos, BSP v47 maps, factories, player profiles, the WebUI menus, Steam integration and Workshop downloads all keep working.
- Steam authentication goes through Steam's normal session tickets. FnQL never fakes one.

**What you get on top** (all of it optional):

- **Renderers:** GLx (modern OpenGL) and Vulkan, with HDR, MSAA and supersampling, render scaling, bloom, tone mapping, soft particles, enhanced liquids and per-map fog.
- **Lighting:** shadow-mapped dynamic lights, and sun shadows from each map's own sky.
- **Visibility:** enemy and team rim lighting, outlines or both, in your own colours. Cel shading too, if that's your thing.
- **Input:** raw mouse input with Quake Live's own CPI scaling and acceleration math, so your sens carries over. The classic Quake3e and ioquake3 mouse styles are still there, and controllers work with Quake Live's analog mapping.
- **Audio:** OpenAL with HRTF for headphones, surround, reverb and occlusion, output-device selection and live device recovery, with the classic mixer as a fallback.
- **Console and quality of life:** scalable TTF console, mouse selection and clipboard, live command, cvar and map completion, high-resolution and high-refresh displays, fast Alt+Enter, lower background CPU.
- **Capture:** PNG, TGA, JPEG and BMP screenshots at any size, cubemaps and FFmpeg video piping.

**Open game modules.** FnQL runs the open-source [FnQL-game](https://github.com/themuffinator/FnQL-game) modules by default: servers host its game module and players get its cgame and UI. They are rewritten from observed retail behaviour, and a lockstep harness runs them beside retail's server module and requires zero divergence before a milestone closes. On retail servers FnQL loads the retail cgame and UI, and one cvar per slot (`vm_gameProvider retail`, plus the cgame and UI equivalents) brings back retail's modules anywhere.

**New in 0.1.0.158:**

- FnQL-game is on by default: servers host its open-source game module and players get its cgame and UI. FnQL players still join retail servers, and retail clients still join FnQL servers hosted on Windows. `vm_gameProvider retail` (and the cgame and UI equivalents) switches a slot back.
- A tougher dedicated server: hostile downloaded maps, models, images, videos and sounds are refused instead of corrupting memory, and rcon crashes, ghost players and Steam-less ban collisions are fixed.
- `sv_statsJournal` writes every match-stats publication to a JSON-lines file, no libzmq needed.
- The dedicated server builds from source for Linux aarch64, armv7l, ppc64le and ppc64 and moves players exactly as a retail x86 server does.
- No more Windows keyboard-hook stutter, correct 5.1 and 6.1 WAV channel order, and Steam working from install folders with non-ASCII names.

**Download:** https://github.com/themuffinator/FnQL/releases/latest (the Windows x86 client, plus a Linux i686 dedicated server that has no Steam integration yet). Install is "extract into your Quake Live folder, leave Steam running, run `fnql.exe`". Full notes for this release: https://github.com/themuffinator/FnQL/releases/tag/0.1.0.158-20261116-28e575d7

**What's in the box, honestly:** the engine is GPL-2.0. The Windows package also carries a small compiled Steam bridge, `fnql_steam.dll`, which is closed source and talks to the `steam_api.dll` from your own install. No package contains Valve's files or any Quake Live content, so you need your own Steam copy.

**Source:** https://github.com/themuffinator/FnQL

FnQL stands on id Software's GPL Quake III source, ioquake3, Quake3e and FnQ3, so a lot of the credit goes to those projects.

Bug reports with steps (and your console log if you can) are hugely appreciated: https://github.com/themuffinator/FnQL/issues

Community Discord: TODO: permanent Discord invite

*FnQL is an independent project and is not affiliated with, endorsed by, or sponsored by id Software, Bethesda, ZeniMax Media, or Valve. Quake, Quake III Arena, and Quake Live are trademarks of their respective owners. A legitimate Steam copy of Quake Live is required; FnQL ships no retail game content.*
