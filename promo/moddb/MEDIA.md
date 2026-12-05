# ModDB gallery

Upload in this order. ModDB shows the newest image first, so the key art
goes up last and the diagrams first. Each image takes a title and an
optional description. Every image that the news post or a feature article
embeds is in this list, because ModDB's article editor inserts images from
the gallery.

Images 1–22 went up on 2026-12-05 through the summary page's dropzone (see
`PAGE.md`, "Media"), titled, captioned and tagged "FnQL, QuakeLive" plus
"Diagram" or "Screenshot". Each has the URL slug `fnql-<title>`, for example
https://www.moddb.com/mods/fnql/images/fnql-hidden-fortress-vulkan. The key
art (23) goes up last, so it leads the gallery.

A gallery image can be replaced in place from its edit page (the file
field), which keeps its slug and position; ModDB then stores the file with a
`.1` suffix, so update its `file` in `gallery.json` and rebuild the posts
that embed it. The key art was replaced this way on 2026-12-05, when its
line became "Same game. Same servers. Better engine."

| Order | File (`../images/`) | Title | Description | Embedded in |
| --- | --- | --- | --- | --- |
| 1 | `diagrams/fnql-lockstep.png` | The lockstep rig | One server, one script, two game modules: how FnQL-game is compared with retail frame by frame. | Frame by frame |
| 2 | `diagrams/fnql-interop.png` | Both directions | Who runs what: FnQL and retail clients and servers in every pairing. | Same game, same servers |
| 3 | `diagrams/fnql-lineage.png` | Lineage | From id Software's GPL Quake III source to FnQL, and FnQL-game from baseq3a. | Same game, same servers |
| 4 | `fnql-gallery-overview.jpg` | The gallery at a glance | Every shot in this gallery, rendered by FnQL's windowless capture client. | Feel the difference |
| 5 | `screenshots/fnql-almostlost-glx.jpg` | Almost Lost (GLx) | Retail map, FnQL GLx renderer with HDR and 8× MSAA. | |
| 6 | `screenshots/fnql-campgrounds-glx.jpg` | Campgrounds (GLx) | The arena stage under GLx. | |
| 7 | `screenshots/fnql-furiousheights-vk.jpg` | Furious Heights (Vulkan) | Vulkan renderer, HDR and bloom. | |
| 8 | `screenshots/fnql-elder-vk.jpg` | Elder (Vulkan) | Tentacles and a waiting railgun. | |
| 9 | `screenshots/fnql-japanesecastles-vk.jpg` | Japanese Castles (Vulkan) | The dojo hall. | |
| 10 | `screenshots/fnql-overkill-glx.jpg` | Overkill (GLx) | Candlelight and stone under GLx. | |
| 11 | `screenshots/fnql-cure-vk.jpg` | Cure (Vulkan) | Same camera as the GLx shot, for comparison. | See them first |
| 12 | `screenshots/fnql-cure-glx.jpg` | Cure (GLx) | HDR bloom through the hall windows. | |
| 13 | `screenshots/fnql-lostworld-vk.jpg` | Lost World (Vulkan) | A rocket lights the lava pit. | |
| 14 | `screenshots/fnql-highlight.jpg` | Player highlighting | `cl_playerHighlight 3`: rim light and outline on every enemy, in your chosen colours. | |
| 15 | `screenshots/fnql-thunderstruck-action.jpg` | Thunderstruck (Vulkan) | Rockets and rails in the courtyard. | Host it |
| 16 | `features/fnql-feature-hdr.jpg` | HDR and bloom | Classic SDR on the left, FnQL's HDR pipeline with bloom on the right (GLx, Cure). | News, See them first |
| 17 | `features/fnql-feature-dlight-shadows.jpg` | Shadow-mapped dynamic lights | Dynamic lights cast real shadows. Shown with two `r_dlightTest` test lights on Campgrounds. | See them first |
| 18 | `features/fnql-feature-celshading.jpg` | Cel shading | Optional banded model lighting, model outlines and world edge lines, stronger than the defaults. | See them first |
| 19 | `features/fnql-feature-sun-shadows-action.jpg` | Sun shadows | Optional cascaded shadow maps from each map's own sun: players cast shadows across Thunderstruck. | See them first |
| 20 | `features/fnql-feature-highlight-team.jpg` | Team highlighting | Team-coloured highlighting in a Thunderstruck TDM, seen from the blue team. | See them first |
| 21 | `features/fnql-feature-highlight-modes.jpg` | Player highlighting modes | Rim light, outline or both, in your own colours. Same frame in every panel. | News, See them first |
| 22 | `screenshots/fnql-hiddenfortress-rail.jpg` | Hidden Fortress (Vulkan) | A railgun shot cuts across the atrium. | |
| 23 | `keyart/fnql-keyart-1920x1080.jpg` | FnQL | Same game. Same servers. Better engine. | News |

The feature comparisons (16–21) show one moment of play with only the
feature changed. Keep their captions: the dynamic-light image uses test
lights, and the cel-shading image uses stronger-than-default settings.

Add this line to the gallery or page description once:

> All screenshots rendered by FnQL on a retail Steam install of Quake Live,
> using FnQL's windowless capture mode. No retouching.

## Not for the gallery

- `images/previews/*-1280x960.jpg` are the preview images of the news post,
  the file pages and the articles (`NEWS.md`, `FILES.md`, `FEATURES.md`).
  Set them in each post's preview field, not in the gallery.
- `images/cards/` are for the social spotlights (`social/POSTS.md`).
- `images/banners/fnql-moddb-header-950x150.jpg` is the page header and
  `images/banners/fnql-moddb-logo-1280x960.jpg` the profile logo
  (`PAGE.md`).

## Later

After launch, add community screenshots (with permission and credit) and
fresh shots of each release's headline feature. Upload a new image after the
key art and it becomes the hero, so re-upload the key art last whenever you
add a batch, or accept the newest shot as the hero.
