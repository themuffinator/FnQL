# FnQL promo kit

Everything needed to launch and keep promoting FnQL. The kit is pinned to
the release in [`release.json`](release.json), currently **0.1.0.158**
(2026-11-16). Start with the plan and the messaging guide, check the release
page, then post from the channel folders.

| File | What it's for |
| --- | --- |
| [PLAN.md](PLAN.md) | Goals, baseline, audiences, the dated launch timeline, engagement rules, risks, metrics |
| [MESSAGING.md](MESSAGING.md) | Pitches, taglines, key messages, proof points, **guardrails** and the visual identity. Every post draws on it |
| [RELEASE.md](RELEASE.md) | Which release the campaign points at, its packages, the known limitations to state, the `sv_serverType` hosting note, the upgrade note |
| [release.json](release.json) | The facts every post quotes: version, tag, files, sizes, checksums, links, what's new, headlines |
| [presskit.html](presskit.html) | One-page press kit: open it in a browser, or host it with `images/` |

## How the copy is built

Each channel folder has a guide (`*.md`, where and when to post), sources in
`src/` and paste-ready copy in `out/`. Edit `src/` or `release.json`, never
`out/`, then rebuild:

```bash
python promo/tools/pin_release.py        # after a release: refresh release.json from GitHub
python promo/tools/build_copy.py         # src/ + release.json -> out/
python promo/tools/build_copy.py --check # fail if any out/ file is stale
```

The build fills `{{placeholders}}` from `release.json` and checks each
format against its venue: ModDB HTML is flattened to one line, limited to
the tags ModDB keeps, and checked for lost text; summaries fit 250
characters; Discord messages fit 2000 (4000 with Nitro); each post of a
thread fits X's 280 and Bluesky's 300; Steam BBCode tags balance. Every
`{{links.*}}` still marked `TODO` in `release.json` is listed as a warning.

## Channels

| Folder | Guides | Built copy |
| --- | --- | --- |
| **moddb/** | [PAGE.md](moddb/PAGE.md) (mod page and theme), [FILES.md](moddb/FILES.md) (file pages), [NEWS.md](moddb/NEWS.md) (launch news), [FEATURES.md](moddb/FEATURES.md) (five feature articles), [MEDIA.md](moddb/MEDIA.md) (gallery) | Page description, summary and custom style (`theme.css`), two file pages, the news post, five articles, each with its image list |
| **steam/** | [DISCUSSION.md](steam/DISCUSSION.md), [GUIDE.md](steam/GUIDE.md) | Hub discussion, server post, ten guide sections, all in Steam BBCode |
| **reddit/** | [r-QuakeLive.md](reddit/r-QuakeLive.md), [r-quake.md](reddit/r-quake.md), [r-QuakeLive-servers.md](reddit/r-QuakeLive-servers.md) | Each post as Markdown, plus a rich-text page with copy buttons for the fancy-pants editor |
| **social/** | [POSTS.md](social/POSTS.md), [DISCORD.md](social/DISCORD.md), [VIDEO.md](social/VIDEO.md) | X and Bluesky/Mastodon launch threads, eight spotlights, three Discord messages, the YouTube title and description |
| **press/** | [FACT_SHEET.md](press/FACT_SHEET.md), [OUTREACH.md](press/OUTREACH.md) | Release facts, the "New to FnQL?" block for the GitHub release, the tech write-up |
| **images/** | [README.md](images/README.md) | Screenshots, feature comparisons, key art, banners, 4:3 previews, diagrams, cards, logo |

## Tools

| Tool | What it does |
| --- | --- |
| [tools/pin_release.py](tools/pin_release.py) | Rewrites `release.json`'s `release` block from the latest GitHub release (or a tag), keeping the hand-written keys |
| [tools/build_copy.py](tools/build_copy.py) | Builds every channel's `out/` from `src/` and checks it |
| [tools/capture_shots.py](tools/capture_shots.py) | Windowless screenshot capture from each map's intermission camera |
| [tools/compose_compare.py](tools/compose_compare.py) | Builds the before/after feature comparisons in `images/features/` |
| [tools/compose_art.py](tools/compose_art.py) | Key art, social banners and the video thumbnail, on the mesh plate |
| [tools/compose_promo.py](tools/compose_promo.py) | ModDB header, square image, previews, diagrams and cards; only from logo-free shots |

## Before launch

Open items only the maintainer can settle are `TODO` values in
`release.json` (the Discord invite, a press contact) and `TODO` lines in the
guides. `build_copy.py` lists the posts waiting on them. Find the rest with:

```bash
grep -rn "TODO" promo --include=*.md --include=*.json
```

## Each release

1. Re-pin and rebuild (above), then replace `whats_new` and `headlines` in
   `release.json` with the new release's highlights and build again.
2. Redraw the version plates: `python tools/compose_promo.py previews cards`
   (from `promo/`).
3. Update the version in `presskit.html`'s fact sheet, which is hand-written.
4. Post the ModDB file pages and a news update (`moddb/FILES.md`,
   `moddb/NEWS.md`), and a short social post.

Re-capture screenshots when a renderer changes noticeably;
`images/README.md` records how.
