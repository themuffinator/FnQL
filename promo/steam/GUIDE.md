# Steam Guide: "Installing and tuning FnQL"

**Where:** Quake Live Community Hub → Guides → Create Guide. Guides stay
discoverable far longer than discussions, rank in Steam search and allow
images. Publish the day after launch.

| Field | Value |
| --- | --- |
| Title | FnQL: install the open-source Quake Live engine and tune it |
| Category | Multiplayer, Settings, Modding |
| Language | English |
| Guide icon | `../images/logo/fnql-icon-256.png` |
| Description | Install FnQL into your Steam copy of Quake Live in two minutes, then set up Vulkan or HDR, raw input, HRTF audio and player highlighting. |

Steam guides are built from sections in the guide editor. Each row below is
one section: type its title, paste its file from `out/` into the body, and
upload its image through the editor's image tool. Edit the sources in `src/`
and rebuild with `python promo/tools/build_copy.py`; the install section
fills in the pinned release's package name, size and checksum.

| # | Section title | Paste | Image |
| --- | --- | --- | --- |
| 1 | What FnQL is | `out/guide-01-what-fnql-is.bbcode` | `../images/keyart/fnql-keyart-1920x1080.jpg` |
| 2 | Install (Windows) | `out/guide-02-install.bbcode` | none |
| 3 | Pick a renderer | `out/guide-03-renderer.bbcode` | `../images/screenshots/fnql-cure-glx.jpg` and `fnql-cure-vk.jpg`, the same camera on each renderer |
| 4 | A good-looking starting point | `out/guide-04-starting-point.bbcode` | `../images/features/fnql-feature-hdr.jpg` |
| 5 | Mouse and controllers | `out/guide-05-mouse.bbcode` | none |
| 6 | See players better | `out/guide-06-highlighting.bbcode` | `../images/features/fnql-feature-highlight-modes.jpg` |
| 7 | Optional looks: shadows and cel shading | `out/guide-07-shadows-cel.bbcode` | `../images/features/fnql-feature-sun-shadows-action.jpg` and `fnql-feature-celshading.jpg` |
| 8 | Headphones? Turn on HRTF | `out/guide-08-audio.bbcode` | none |
| 9 | Going back to retail modules | `out/guide-09-retail-modules.bbcode` | none |
| 10 | Problems? | `out/guide-10-problems.bbcode` | none |

Captions: section 7's cel-shading image uses stronger-than-default settings,
so caption it as an example look rather than the default.

## Before publishing

Check every cvar in sections 3 to 9 against the docs of the release the kit
is pinned to (`promo/release.json`). They were checked against 0.1.0.158:
`docs/DISPLAY.md`, `docs/VISUALS.md`, `docs/AUDIO.md`,
`docs/fnql/INPUT_COMPATIBILITY.md` and `docs/fnql/GAME_MODULES.md`.
