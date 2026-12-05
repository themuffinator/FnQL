From id's GPL Quake III source to Quake Live: FnQL is a Quake3e-lineage engine for retail QL
---
Quake Live's engine never got the sourceport treatment Quake III did. FnQL is my attempt at that: an engine for **retail Quake Live on Steam** that follows the family tree

**Quake III Arena GPL source → ioquake3 → Quake3e → FnQ3 → FnQL**

and then does the Quake Live-specific work: protocol 91, `.dm_91` demos, BSP v47 maps, factories, Steam integration, Workshop content and the retail WebUI menus.

What it is **not**: a remake or an asset pack. You need your own Steam copy of Quake Live, and FnQL ships no game content.

A few things sourceport people might find interesting:

- **Two renderers you'd actually use:** GLx (an OpenGL path with GPU-cached world geometry, HDR, MSAA and supersampling, bloom and tone mapping) and Vulkan raster. An RTX module exists too, but it's experimental and not the point.
- **Lighting the maps never had:** optional shadow-mapped dynamic lights, and cascaded sun shadows driven by each map's own `q3map_sun` sky.
- **Retail-accurate input:** raw mouse with Quake Live's CPI scaling, signed acceleration and sensitivity caps, while the classic Quake3e and ioquake3 mouse styles remain available.
- **Proof, not vibes, for game code:** the default game modules come from the companion [FnQL-game](https://github.com/themuffinator/FnQL-game) project, which starts from the baseq3a baseline and rewrites Quake Live behaviour from observed retail behaviour. A lockstep harness runs the retail server module and FnQL-game's side by side, and a milestone only closes at zero divergence. FnQL clients still join retail servers, and retail clients still join FnQL servers.
- **A windowless client:** `+set com_headless 2` renders real frames without ever opening a window. Every screenshot in this post was captured that way.
- **Dedicated servers beyond x86:** the server builds from source for Linux aarch64, armv7l, ppc64le and ppc64 and moves players exactly as a retail x86 server does, so retail clients predict them without error. Release packages are the Windows x86 client and the Linux i686 server, which has no Steam integration yet.

Latest release (0.1.0.158, 16 November 2026): https://github.com/themuffinator/FnQL/releases/latest

Source (GPL-2.0): https://github.com/themuffinator/FnQL

Game modules: https://github.com/themuffinator/FnQL-game

Huge thanks to id Software for the GPL release and to the ioquake3, Quake3e and FnQ3 maintainers. FnQL wouldn't exist without them.

*FnQL is an independent project and is not affiliated with, endorsed by, or sponsored by id Software, Bethesda, ZeniMax Media, or Valve. Quake, Quake III Arena, and Quake Live are trademarks of their respective owners. A legitimate Steam copy of Quake Live is required; FnQL ships no retail game content.*
