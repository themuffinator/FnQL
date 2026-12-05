# ModDB mod page

The page is **https://www.moddb.com/mods/fnql**, created on 2026-12-05 under
the Quake Live game listing. A new ModDB profile starts in **setup mode**:
visitors see "Mod Awaiting Authorisation" until the owner presses **Go Live**
under "Setup Steps" on the summary page, which hands the page to ModDB's
moderators. While in setup mode the summary page shows only the header, the
summary and the setup steps; the description, the screenshot strip and the
two-column layout appear after Go Live.

FnQL's page is public. On 2026-12-05, when the maintainer approved Go Live,
the setup steps had already gone. Signed out, the full summary page, both
file pages (with working downloads) and the launch news loaded, and FnQL
was listed under Quake Live's mods.

Paste the text from `out/`, never from `src/`. The build fills in the
release facts, flattens the HTML to the single line ModDB's editor keeps,
and checks that the text survived. Run `python tools/build_copy.py` first if
`release.json` or any source changed.

## Setup steps

| Step | State on 2026-12-05 |
| --- | --- |
| Profile details | Done |
| Add 5 images | Done: 23 gallery images (`MEDIA.md`, `gallery.json`) |
| Add video | Recommended, optional |
| Upload demo or release | Done: 0.1.0.166's two file pages (`FILES.md`), public |
| Post article | Done: the launch news for 0.1.0.166 (`NEWS.md`), public |
| Set up your X feed | Optional |
| Go Live | Done: the page was already public when checked on 2026-12-05 |

## Fields

| Field | Value |
| --- | --- |
| Name | FnQL |
| Game | Quake Live. The add form's game search finds nothing for it; open `https://www.moddb.com/mods/add/?game=60361` instead |
| Developer | DarkMatter QUAKE |
| Homepage | https://github.com/themuffinator/FnQL |
| Released | Jul 19, 2026 (the first public build, 0.1.0.17) |
| Genre / theme / players | First Person Shooter, Sci-Fi, Single & Multiplayer |
| Logo | `images/banners/fnql-moddb-logo-1280x960.jpg`. ModDB wants 4:3, at least 1024×768 and under 8 MB, so the square wordmark does not fit; `python tools/compose_promo.py logo` draws this one |
| Icon | `images/logo/fnql-icon-256.png` (64×64 or larger, under 1 MB) |
| Header image | `images/banners/fnql-moddb-header-950x150.jpg` (950×150, under 1 MB) |
| Summary | `out/summary.txt` (one line, at most 250 characters) |
| Description | `out/description.html` (see below) |
| Tags | quakelive, quake, idtech3, sourceport, opensource, vulkan, opengl, arena, multiplayer, engine |

ModDB draws the page title over the header's lower left, so that corner is
left as plain mesh plate.

## Description

1. Open the description editor (TinyMCE) and its **Source code** dialog.
2. Clear whatever is there.
3. Paste the whole of `out/description.html` and press OK, then save.
4. Reopen the edit page and check the stored length: 6,664 characters on
   2026-12-05.

The summary field's counter ignores text set by a script; one real
keystroke in the box (a space, then Backspace) makes it register.

The description covers what FnQL is, retail compatibility (retail clients
on Windows hosts), the renderers, input and audio, FnQL-game, the server
with its Linux Steam gap, getting started, package contents, platforms,
credits and the trademark line. It names no version, so it only needs
editing when a fact changes. Make the change in `src/description.src.html`
and rebuild; don't edit it on ModDB, or the two drift apart.

## Theme

`src/theme.css` is the page's custom style, built to `out/theme.css`: the
Quake Live mesh plate, FnQL red, Montserrat ExtraBold Italic titles and
Barlow Semi Condensed labels (Bahnschrift's web stand-in), with the fluid
layout, one-strip header and site-menu fixes that openQ4's page proved.
Paste **`out/theme.css`** into https://www.moddb.com/mods/fnql/customize and
save, then reload that page and check the stored length.

The page title is the FnQL logo, not text. The build inlines
`misc/branding/fnql-logo.svg` and `src/header-ring.svg` as base64 data URLs
(`url(inline:...)`), which ModDB accepts and serves. The ring overlay slides
the emblem's steel plates round under fixed light (one turn in 24 s), and a
faint red wave leaves the emblem every 5 s. Both stop for visitors who ask
for reduced motion. The logo follows the brand file automatically. If the
logo's ring changes, change `header-ring.svg` to match.

Last saved 2026-12-05 with the logo header: the stored CSS (36,267
characters) is byte-identical to `out/theme.css`, and signed-out visitors
get it on the summary, file and news pages. Paste it again whenever
`src/theme.css` or an inlined SVG changes; `--check` reports
`out/theme.css` stale when one does.

- ModDB's validator rejects the whole field for any `<` or `>` (even in a
  comment), any non-ASCII character, any backslash (so no CSS escapes) and
  `@import`. It silently drops a save whose CSS names one of its
  advertising classes. The build refuses all of these.
- Never hide or restyle ModDB's advertising boxes. Check the page as a
  signed-out visitor as well as the owner: visitors get a leaderboard under
  the top strip and promo boxes in the sidebar.
- If the focus-and-Return save does nothing, submit with
  `document.getElementById('profilecss').form.requestSubmit(document.getElementById('profilesubmit'))`
  and look for "Your changes have been saved."
- To preview without saving, inject `out/theme.css` into the page in the
  browser only, after removing the profile's own `<style>` (ModDB inlines
  it). Check the summary, gallery, a file page, the articles, comments and
  the forum, at 1440 px and at 980 px.

Round 1 hides the same optional boxes as openQ4's page: Embed Buttons,
Style, Tags and "You may also like". Delete that rule to bring them back.

## Media

Upload gallery images through the **dropzone on the summary page** (the
"Required" or "Add images" button beside the setup step reveals it), then
press **Save images**. The separate multi-file form at `/images/add` saved
nothing on 2026-12-05. Uploads arrive two at a time, so their "Image N"
numbers can swap in pairs; the stored file names keep the numeric prefix of
each staged file, which is how to match titles to pictures. Each image's
title, URL slug, tags and caption are set on its edit page
(`/mods/fnql/images/<slug>/edit`). See `MEDIA.md` for the list.

## After Go Live

- Turn on comments, and watch the page so replies reach you.
- Check the theme once on the live summary page, as owner (done
  2026-12-05) and as a signed-out visitor.
- Consider switching off community downloads on the edit page, so only the
  release's own file pages are offered.
