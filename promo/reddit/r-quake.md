# r/quake: second-wave post

| | |
| --- | --- |
| **Paste** | `out/quake-lineage.md`, or the Copy buttons in `out/quake-lineage-richtext.html` |
| **Source** | `src/quake-lineage.md`; rebuild with `python promo/tools/build_copy.py` |
| **When** | About four days after the r/QuakeLive post, 15:00–18:00 UTC |
| **Angle** | Lineage and engine craft, for sourceport fans who may not play Quake Live daily. Don't reuse the r/QuakeLive text |
| **Rules** | Check r/quake's self-promotion rules and flair first |

## Format

A **gallery post** of four to six images, with the body as the first
comment:

- two or three logo-free screenshots from `../images/screenshots/` (for
  example `fnql-elder-vk.jpg`, `fnql-overkill-glx.jpg`, `fnql-cure-glx.jpg`;
  not Almost Lost, Campgrounds, Furious Heights, Japanese Castles, Lost
  World or Thunderstruck, which show Quake Live signage)
- `../images/features/fnql-feature-celshading-closeup.jpg`
- `../images/features/fnql-feature-hdr.jpg`

Leave out `fnql-feature-celshading.jpg` and `fnql-feature-dlight-shadows.jpg`:
each shows a QUAKE LIVE billboard or banner.

The body says every screenshot was captured with the windowless client; keep
it to FnQL's own shots so that stays true.

## Other titles

- FnQL: what happens when you take Quake3e's lineage and aim it at retail Quake Live
- Quake Live on a modern id Tech 3 engine: GLx and Vulkan shots from FnQL

## Prepared replies

**"How is this different from Quake3e / ioq3?"**
> Those target Quake III Arena. FnQL targets the retail Quake Live runtime:
> its protocol, demo format, BSP version, module ABI, WebUI and Steam
> services, so it runs the game Quake Live players actually play and talks
> to retail servers and clients.

**"Can I use it for Quake III?"**
> It keeps much of the Q3 heritage, but its target and testing are retail
> Quake Live. For Q3A, Quake3e or FnQ3 are the right tools.

**"Why 32-bit?"**
> Retail Quake Live's modules and WebUI are 32-bit Windows binaries, and
> loading them needs a 32-bit process. FnQL builds for x86_64 too, but those
> packages are withheld until Steam, the WebUI and the retail-equivalent
> game path work there.

**"Is the game code a decompile?"**
> No. FnQL-game starts from the baseq3a baseline and writes Quake Live
> behaviour fresh from what retail observably does; its clean-room rule
> forbids copying reconstructed implementation text. The lockstep harness
> compares behaviour, not code.
