# Short-form social posts

Threads for Bluesky, Mastodon and X. Paste each post from `out/`, which
numbers the posts, shows each one's length and lists its image and alt text
in brackets above the text. Edit `src/` and rebuild with
`python promo/tools/build_copy.py`; the build refuses a post over 280
characters as X counts them (each link counts 23) or over 300 characters in
full, as Bluesky counts them.

| File | Use |
| --- | --- |
| `out/launch-x.thread.txt` | Launch thread for X: five posts, one hashtag, the release link in the first post |
| `out/launch.thread.txt` | Launch thread for Bluesky and Mastodon: five posts, CamelCase hashtags in the first post for discovery on Mastodon and for screen readers, and the platform note in the last |
| `out/spotlights.thread.txt` | Eight feature-spotlight posts, posted one at a time, not as a thread |

## Launch

Post the launch thread on launch day, after the Reddit post. Attach the
image named in each post's `[image ...]` line and paste its `[alt ...]` line
as the alt text; Mastodon users rely on alt text, so never skip it. Reply to
questions with the prepared replies in `../reddit/r-QuakeLive.md`.

## Spotlights

One post every two weeks, rotating through the eight themes of `PLAN.md`
(section 6, Phase 3): renderers and HDR, mouse input, HRTF audio, player
highlighting, the console, screenshots and capture, server hardening, and
FnQL-game parity. Each post links the doc that backs it.

Three posts show their feature directly: the HDR comparison, the
highlighting modes and the gallery contact sheet. The other five (mouse,
audio, console, server, FnQL-game) carry their card from `../images/cards/`,
since a screenshot can't show input, sound or a server. Replace a card with
a real capture when one exists (a console with completion open, for
example), and keep any Quake Live signage out of the frame (see
`../images/README.md`, Visual identity).

## Captions to keep

- The dynamic-light comparison (`../images/features/fnql-feature-dlight-shadows.jpg`)
  uses two `r_dlightTest` test lights; say so if you post it.
- The cel-shading comparison uses stronger-than-default settings.
- Never headline ray tracing; see `../MESSAGING.md`.
