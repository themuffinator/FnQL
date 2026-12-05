# ModDB launch news

The launch post that introduces FnQL on ModDB. Submit it as a draft once the
page is approved (Articles → Add article). News is moderated too. Publish it
on **Thursday 17 December** with the other launch posts (`PLAN.md`, Phase 1).

| Field | Value |
| --- | --- |
| Title | `out/news-launch-title.txt` |
| Summary (teaser) | `out/news-launch-summary.txt` |
| Type | News |
| Category | Releases |
| Platforms | Windows, Linux |
| Preview image | `images/previews/fnql-release-preview-1280x960.jpg` |
| Body | `out/news-launch.html`, pasted with the editor in source (HTML) mode |

## Images

ModDB features a post on its front page only if it has images or video and
relevant links. The body has the links already. Add the images listed in
`out/news-launch.images.txt`, each after the heading it names:

1. Upload them to the gallery first (they are all in `MEDIA.md`).
2. In the article editor, put the cursor at the start of the paragraph
   that follows the heading, insert the image from the gallery, and give it
   the caption from the list.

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
