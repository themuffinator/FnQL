# ModDB mod page

Create the page at https://www.moddb.com/mods/add **by Monday 14 December**.
ModDB moderates new pages, and the launch news can only be attached to an
approved page. The field names below follow ModDB's add-mod form. Check them
against the live form, which changes from time to time.

Paste the text from `out/`, never from `src/`. The build fills in the
release facts, flattens the HTML to the single line ModDB's editor keeps,
and checks that the text survived. Run `python tools/build_copy.py` first if
`release.json` or any source changed.

## Fields

| Field | Value |
| --- | --- |
| Name | FnQL |
| Game | Quake Live. If ModDB has no Quake Live listing, add the mod under the id Tech 3 engine page and keep "Quake Live" in the summary |
| Homepage | https://github.com/themuffinator/FnQL |
| Status | Released (early development) |
| Genre | First Person Shooter |
| Theme | Sci-Fi |
| Players | Single & Multiplayer |
| Project | Engine / sourceport ("Other" if the form has no engine option) |
| Boxshot / logo | `images/logo/fnql-logo-1332.png` |
| Icon | `images/logo/fnql-icon-256.png` |
| Header image | `images/banners/fnql-moddb-header-950x150.jpg` |
| Summary | `out/summary.txt` (one line, at most 250 characters) |
| Description | `out/description.html` (see below) |
| Tags | quakelive, quake, idtech3, sourceport, opensource, vulkan, opengl, arena, multiplayer, engine |

The header is 950×150 because ModDB shows it at that size. ModDB draws the
page title over its lower left, so that corner is left as plain mesh plate.
Check it once on the live page after upload.

## Description

1. Open the description editor and switch it to source (HTML) mode.
2. Clear whatever is there.
3. Paste the whole of `out/description.html` and save.
4. Preview: the headings should render as headings and the lists as bullets.
   If the editor changed nothing else, the result matches the README.

The description covers what FnQL is, retail compatibility (retail clients
on Windows hosts), the renderers, input and audio, FnQL-game, the server
with its Linux Steam gap, getting started, package contents, platforms,
credits and the trademark line. It names no version, so it only needs
editing when a fact changes. Make the change in `src/description.src.html`
and rebuild; don't edit it on ModDB, or the two drift apart.

## After approval

- Upload the gallery from `MEDIA.md`.
- Add the two file pages from `FILES.md`.
- Queue the launch news from `NEWS.md` as a draft.
- Turn on comments, and watch the page so replies reach you.
