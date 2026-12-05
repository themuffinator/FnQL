# ModDB launch news

The launch post that introduces FnQL on ModDB (Articles → Add article).
News is moderated too. The plan had it on Thursday 17 December with the
other launch posts; on 2026-12-05 the maintainer had it posted with the
launch release instead, to back that release's file pages.

| Field | Value |
| --- | --- |
| Title | `out/news-launch-title.txt` |
| Summary (teaser) | `out/news-launch-summary.txt` |
| Type | News |
| Tags | `Release, Open Source, Engine` (News has no category: ModDB's article subtypes apply to tutorials only) |
| Platforms | Windows, Linux |
| Preview image | `images/previews/fnql-release-preview-1280x960.jpg` |
| Body | `out/news-launch.html`, pasted through the editor's Source code dialog |

Posted 2026-12-05 at
https://www.moddb.com/mods/fnql/news/fnql-an-open-source-engine-for-the-quake-live-you-already-own,
and public the same day. Later that day the body gained links to both
ModDB file pages beside the GitHub ones, as ModDB asks for "links to
relevant downloads". They come from `release.moddb.*` in `release.json`.
To change the live post, open its Edit page, replace the body with
`out/news-launch.html` and save; the other fields keep their values.

The title was reworded the same day (it no longer says "the Quake Live you
already own"), and the preview image was redrawn. The URL slug keeps the
old wording: changing it would break links to the post.

## Images

ModDB features a post on its front page only if it has images or video and
relevant links. The body carries both: the key art, the HDR comparison and
the highlighting modes are embedded from the gallery with their captions
(the build writes ModDB's embed for every image listed in `gallery.json`).
If `out/news-launch.images.txt` appears, an image is missing from the
gallery: upload it, add it to `gallery.json` and rebuild.

The preview image carries the version number. Redraw it after a re-pin with
`python tools/compose_promo.py previews` (from `promo/`).

## What the post says

A hook, what FnQL is, "Still Quake Live" (retail clients join Windows
hosts), the modern engine, FnQL-game, the release's `whats_new` list, how to
install, the Linux server's Steam gap, "Straight answers" (platforms, what is
closed, what is unfinished, what you need), links, credits and the trademark
line. "Straight answers" is drawn from `RELEASE.md`'s known limitations;
keep the two in step.

## Later releases

Every release gets a shorter news post: a two-line hook, the `whats_new`
list, the download links and the trademark line. Copy `news-launch.src.html`
to `news-<version>.src.html` in `src/`, cut it down, give it a title and
summary file, and build. Publish it the day the file pages go up.

## After publishing

- Link the post from the Reddit and Steam threads in a reply, not by editing
  the original post.
- Answer comments for the first two hours (`PLAN.md`, §7).
