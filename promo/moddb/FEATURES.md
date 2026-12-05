# ModDB feature articles

Five long-form articles that keep the page active through the weeks after
launch, one or two a week (`PLAN.md`, Phases 1 and 2). Each one goes deep on
one part of FnQL, with images, and ends with links and the trademark line.
The page is live (since 2026-12-05), so submit them as drafts whenever they
are ready. Articles are moderated, so
queue each one at least two days before its date.

For each article, paste from `out/`:

- `<slug>-title.txt` into Title;
- `<slug>-summary.txt` into Summary;
- `<slug>.html` into the body, through the editor's Source code dialog.

The body already carries its images: every image the articles use is in
the gallery, so the build writes ModDB's gallery embed and the caption
where the source's `<!-- image: ... -->` note sits (`gallery.json`). A
`<slug>.images.txt` appears only if an article names an image that is not
in the gallery yet; upload it, add it to `gallery.json` and rebuild.

Type is always **Feature**. The preview image is
`images/previews/fnql-article-<slug>-1280x960.jpg`.

| Publish | Slug | Title | Category | Embedded images |
| --- | --- | --- | --- | --- |
| Fri 18 Dec | `feature-same-game-same-servers` | Same game, same servers: how FnQL stays compatible with retail Quake Live | Client Side Coding (Server Side Coding if Client is taken that week) | `diagrams/fnql-lineage.png`, `diagrams/fnql-interop.png` |
| Mon 21 Dec | `feature-see-them-first` | See them first: player highlighting, cel shading and lighting in FnQL | Graphics | Six feature comparisons and `screenshots/fnql-cure-vk.jpg` |
| Wed 23 Dec | `feature-host-it` | Host it: running an FnQL dedicated server for Quake Live | Server Side Coding | `screenshots/fnql-thunderstruck-action.jpg` |
| Mon 28 Dec | `feature-feel` | Feel the difference: mouse, display, audio and the console in FnQL | Client Side Coding | `fnql-gallery-overview.jpg` |
| Mon 4 Jan | `feature-proving-parity` | Frame by frame: how FnQL-game is proven against retail Quake Live | Server Side Coding | `diagrams/fnql-lockstep.png` |

The preview slugs drop the `feature-` prefix:
`fnql-article-same-game-same-servers-1280x960.jpg`, and so on.

## Notes per article

- **Same game, same servers** answers the first question every QL player
  asks. It is the one to link from Reddit and Steam replies about
  compatibility, so publish it the day after launch.
- **See them first** is image-heavy. Keep every caption: the dynamic-light
  comparison uses `r_dlightTest` lights, and the cel-shading shot uses
  stronger-than-default settings. Each caption says so.
- **Host it** goes out the same day as the server-operator posts on Reddit
  and Steam, and they link to each other. It carries the Linux Steam gap and
  `sv_serverType 2`; don't cut either.
- **Feel the difference** names the cvar behind each claim, so readers can
  check it.
- **Frame by frame** is the technical one, published the same day as the
  tech write-up (`press/out/tech-writeup.md`). Expect "how did you get
  retail's behaviour?" in the comments. Answer that FnQL-game is rewritten
  from observed retail behaviour with no copied code, link its rules, and
  post no retail disassembly or addresses (`PLAN.md`, §8).

## Facts that age

The articles quote FnQL-game's status at the pinned commit
(`release.fnql_game_commit`): open bot items, open cgame cvars, milestone
state. If a release lands between now and an article's date, check those
lines against FnQL-game's README before publishing. A wrong "still open"
line costs more credibility than a missing one.
