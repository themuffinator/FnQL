# FnQL Messaging Guide

Every post, page and caption in this folder draws on this file. When a
release changes the facts, update this file first, then the copy.

Release-specific facts (version, files, checksums, what's new) live in
[`release.json`](release.json) and reach every post through placeholders;
the kit is pinned to **0.1.0.166**, the launch release, cut 2026-12-05. Decisions
about the launch release and its known limitations are in
[`RELEASE.md`](RELEASE.md). Reviewed 2026-12-05.

## Positioning

**One line (9 words):** A modern, open-source engine for Quake Live on Steam.

**Short pitch (about 30 words):** FnQL is an open-source replacement engine for
retail Quake Live on Steam. It keeps the game you know (servers, demos, maps,
WebUI, Workshop) and adds modern renderers, input, audio and quality-of-life.

**Paragraph (about 90 words):** FnQL (Fappin' Quake Live) is a modernized engine
for the retail Steam release of Quake Live. It descends from id Software's
GPL Quake III source through ioquake3, Quake3e and FnQ3, and it is built
around one rule: retail compatibility comes first. FnQL players join retail
protocol-91 servers, retail players join FnQL servers hosted on Windows, and your demos, maps,
profile and Workshop content keep working. On top of that you get GLx and
Vulkan renderers, HDR and anti-aliasing, raw input with Quake Live's own mouse
math, HRTF audio and a far better console. It is free, GPL-2.0, and needs
only your own Steam copy of Quake Live.

## Taglines

Pick one per surface; don't stack them.

Don't lead with "the Quake Live you already own": the maintainer finds it
reads oddly (2026-12-05). Say "Quake Live on Steam", and state the
requirement plainly where it matters ("needs your own Steam copy of Quake
Live").

- Quake Live, rebuilt for today. Still Quake Live.
- Same game. Same servers. Better engine.
- Modern engine. Retail rules.

## Key messages

1. **It is still Quake Live.** Retail compatibility is the target, not a side
   goal. Retail servers, retail clients, `.dm_91` demos, BSP v47 maps, the
   WebUI, factories, profiles and Workshop content all keep working.
2. **It plays both ways.** FnQL clients join retail servers; retail clients
   join FnQL servers hosted on Windows and see exactly what a retail server
   sends. (The Linux server has no Steam integration yet; see Guardrails.)
3. **It looks and feels modern.** GLx and Vulkan renderers, HDR, MSAA and
   supersampling, bloom, tone mapping, high-refresh and high-DPI displays,
   raw mouse input with QL-accurate CPI scaling, HRTF and surround audio.
4. **It is open.** GPL-2.0 engine with a public lineage from id's Quake III
   source. The game modules it ships by default come from the companion
   open-source FnQL-game project.
5. **It respects your copy.** You need a legitimate Steam install. FnQL ships
   no retail assets, no Valve redistributables, and never fakes Steam
   authentication.

## The launch hook

Launch copy introduces FnQL to people who have never heard of it: what it is,
that it is still Quake Live, what it adds, how to install it, and the
straight answers (platforms, the closed Steam provider, what's unfinished).
What's new in the release is a short section, filled from
`release.json` → `whats_new` by `{{whats_new}}`. 0.1.0.166 ships
`com_maxfps 250x` working as in retail and incoming Steam voice at retail
loudness, both strong hooks for QL players. When the kit is re-pinned to a
newer release, write its `whats_new` and `headlines` from the changelog's
Highlights, and keep anything that is in main but not in a release out of
the copy.

## Proof points (safe to quote)

| Claim | Source |
| --- | --- |
| Lineage: Quake III SDK → ioquake3 → Quake3e → FnQ3 → FnQL | `CREDITS.md`, `README.md` |
| Protocol 91, `.dm_91` demos, BSP v47, factories, WebUI, Workshop | `README.md` Features |
| Renderers: GLx, Vulkan raster, Vulkan RTX module | `README.md`, `docs/DISPLAY.md`, `docs/RTX.md` |
| Player highlighting: rim light, stencil outline or both, in team or custom colours | `docs/VISUALS.md` |
| Cel shading: banded model lighting, model outlines, world depth-edge outlines | `docs/DISPLAY.md` (Cel Shading) |
| Shadow-mapped dynamic lights (weapon, projectile and muzzle-flash lights cast shadows) | `docs/DISPLAY.md` (Dynamic Lighting And Shadowing) |
| Sun shadows: cascaded shadow maps driven by each map's `q3map_sun` sky | `docs/DISPLAY.md` (`r_csmShadows`) |
| Enhanced liquids: refraction, reflection and ripples on water, slime and lava | `docs/DISPLAY.md` (Enhanced Liquids) |
| Audio: OpenAL, HRTF, surround, reverb, occlusion, software fallback | `docs/AUDIO.md` |
| Screenshots: PNG/TGA/JPEG/BMP, cubemaps, arbitrary-size levelshots, FFmpeg video piping | `docs/SCREENSHOTS.md`, `README.md` |
| Windowless capture mode (`com_headless 2`) renders real frames | `README.md` Getting Started |
| FnQL-game parity gates: lockstep harness requires zero divergence from retail qagame | FnQL-game `README.md` |
| Official packages: Windows x86 client, Linux i686 dedicated server | release 0.1.0.166 assets |
| Retail-client joins validated against Windows hosts with the Steam provider | `docs/fnql/STEAM_PROVIDER.md`, FnQL-game interop gates |
| Linux server: no Steam logon, tickets, listing or unattended Workshop yet | `docs/fnql/DEDICATED_SERVER_REPLACEMENT.md` ("Where FnQL stands") |
| A dedicated server needs `sv_serverType 1` or `2`, as retail does | `docs/fnql/SERVER_CVAR_COMPATIBILITY.md` |
| Lockstep rig: virtual clock, seeded chance, scripted players, per-frame recording | `docs/fnql/SERVER_LOCKSTEP.md` |

## Guardrails (don't say these)

- **Don't call FnQL official** or imply endorsement by id Software, Bethesda,
  ZeniMax or Valve. Every long-form post ends with the trademark note below.
- **Don't use the Quake Live logo** as FnQL branding. In-game screenshots
  that happen to show map banners are fine; key art and thumbnails use the
  fn emblem and FnQL wordmark only.
- **Don't headline ray tracing.** The RTX module's native ray-tracing path
  covers a conservative opaque world subset and keeps raster for the rest.
  On our test machine (RTX 4060 Laptop, driver 591.74) the 32-bit driver did
  not expose the ray-tracing extensions, so the Win32 release fell back to
  raster. Describe it as "an experimental RTX renderer module", never as
  "ray-traced Quake Live".
- **Don't promise platforms that don't ship.** Official packages are the
  Windows x86 client and the Linux i686 dedicated server. There is no
  supported Linux or macOS client for retail play, and x86_64 packages are
  withheld until Steam, WebUI and the retail-equivalent game path work there.
- **Don't promise account safety or anti-cheat outcomes.** Say what is true:
  FnQL is unofficial, authenticates through Steam's normal session tickets,
  never synthesizes a ticket, and server operators decide which clients they
  accept.
- **Don't hide the closed piece.** The Windows package includes a compiled,
  closed-source Steam provider (`fnql_steam.dll`). The engine is GPL-2.0; the
  provider is a separate binary that talks to Steam. Say so when asked.
- **Don't say retail players can find or join the Linux server.** The Linux
  i686 server has no Steam integration yet: it is not listed in Steam's
  server browser, does not check Steam tickets and has no unattended Workshop
  downloads, and players connect by address. Retail-client joins are
  validated against Windows hosts, where the Steam provider runs Steam's
  game-server side. The kit said otherwise until 2026-12-05.
- **Every server command carries `+set sv_serverType 2`.** A dedicated server
  at the default `0` ignores remote players, as a retail one does.
- **Don't call FnQL-game "finished".** Its milestones are tracked publicly;
  bots in some modes still part from retail after 20–40 seconds, and a few
  cgame cvars remain open.

## Visual identity

- **The Quake Live mesh.** Retail Quake Live's menus sit on a charcoal plate
  punched with staggered round holes, darker toward the middle, and FnQL's
  art carries the same look: every darkened area of the key art, banners,
  previews and cards, the background of every diagram, and the press kit
  page. It is drawn from scratch (`mesh()` in `tools/compose_art.py`, CSS
  gradients in `presskit.html`); never paste a texture from the retail
  install into FnQL art.
- **Marks.** The fn emblem and the FnQL wordmark only; never the Quake Live
  logo.
- **Colour.** FnQL red `#d0141b` for bars and stripes, bright red `#ff3b30`
  for the second line of a headline, white type, grey `#b8bac2` for detail.
- **Type.** Montserrat ExtraBold Italic for headlines, Bahnschrift for
  detail and labels, Consolas for commands.
- **Shape.** Slanted red stripes at the right edge; a slanted red kicker bar
  over each title plate.
- **Truth in pictures.** Screenshots are FnQL's own renders, never retouched;
  comparisons change one setting and say so in their captions.

## Name and tone

- Lead with **FnQL**. Spell out "Fappin' Quake Live" once, in long-form copy,
  where the venue's culture allows it. Some subreddits and moderators may
  read the word as crude; the acronym alone is always safe.
- Voice: confident, technical, plain. Show, don't hype. Quake players spot
  marketing fluff instantly; specific facts (protocol 91, CPI scaling, demo
  compatibility) earn more trust than adjectives.
- Credit upstream generously (id Software's GPL release, ioquake3, Quake3e,
  FnQ3). The lineage is a feature.
- Answer criticism with facts and a link to the relevant doc or issue.

## Links

| What | URL |
| --- | --- |
| Latest release | https://github.com/themuffinator/FnQL/releases/latest |
| Source | https://github.com/themuffinator/FnQL |
| Game modules | https://github.com/themuffinator/FnQL-game |
| Quake Live on Steam | https://store.steampowered.com/app/282440/Quake_Live/ |
| Issues / bug reports | https://github.com/themuffinator/FnQL/issues |
| Project homepage (repo setting) | https://www.darkmatter-quake.com |
| Getting started | https://github.com/themuffinator/FnQL#3-getting-started |
| Game modules and providers | https://github.com/themuffinator/FnQL/blob/main/docs/fnql/GAME_MODULES.md |
| Hosting plan and Linux gaps | https://github.com/themuffinator/FnQL/blob/main/docs/fnql/DEDICATED_SERVER_REPLACEMENT.md |
| Community Discord | `links.discord` in `release.json` (TODO: a permanent invite before launch) |

## Trademark note (append to long-form posts)

> FnQL is an independent project and is not affiliated with, endorsed by, or
> sponsored by id Software, Bethesda, ZeniMax Media, or Valve. Quake, Quake III
> Arena, and Quake Live are trademarks of their respective owners. A legitimate
> Steam copy of Quake Live is required; FnQL ships no retail game content.
