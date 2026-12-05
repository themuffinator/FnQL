# Changelog

This is the player-facing release-note queue for the next FnQL release.

Keep short user-facing bullets under `Unreleased` as changes land. Start with
completed work in [`RELEASE_COMPLETION.md`](./RELEASE_COMPLETION.md), then
distil it here without duplicating every implementation detail. The release
notes publish this queue as written: `Highlights` entries lead (and are all
the Discord announcement shows), then every other entry under its category.
Write each entry as a complete sentence for players and server operators;
wrapped lines must be indented so they stay part of the entry. If `Highlights`
is empty, the first entry of each category is promoted. When a release needs
editorial control, add curated notes under [`releases/`](./releases/README.md).
Generated highlights are used only when this queue is empty. After a
successful release, CI resets `Unreleased` for the next cycle.

## [Unreleased]

### Highlights
- `com_maxfps 250x` works as it does in retail Quake Live: the value is
  kept and lifts the 250 FPS cap, instead of being rejected and reset to
  125. Other bounded game cvars now also accept values with trailing text
  the way retail does.
- Incoming Steam voice chat is as loud as in retail Quake Live. The OpenAL
  backend now mixes it about 6 dB above the loudest game sound and
  independent of `s_volume`, as retail does, and `s_voiceVolume` above 1
  raises it further. Before, voice played much more quietly than in retail
  even at full volume. `s_volume 0` still silences voice.

### Compatibility
- _None yet._

### Rendering and Display
- _None yet._

### Audio
- _None yet._

### Builds and Packaging
- `fnql.exe` shows FnQL's own fn emblem as its icon, replacing the Quake
  Live symbol inherited from earlier builds; source builds use it for their
  window and desktop icons too.
- Releases no longer include x86_64 packages. They had no Steam integration,
  WebUI or retail game modules, so they return once that support exists;
  x86_64 still builds from source. The x86_64 packages briefly published
  with 0.1.0.158 have been withdrawn.

### Fixes
- _None yet._

### Documentation and Tooling
- The README and the HTML readme in every package are rewritten for
  players: what FnQL is, what it looks like, how to install each package
  and what a package contains, with an FnQL theme for the HTML readme.
- The Linux server quick start in both readmes now sets `sv_serverType 2`,
  without which a dedicated server ignores remote players as a retail one
  does, and says that the Linux server has no Steam integration yet: it is
  not listed in Steam's server browser and does not check Steam tickets.
