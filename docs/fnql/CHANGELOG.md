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
- _None yet._

### Compatibility
- `com_maxfps 250x` works as it does in retail Quake Live: the value is
  kept and lifts the 250 FPS cap, instead of being rejected and reset to
  125. Other bounded game cvars now also accept values with trailing text
  the way retail does.

### Rendering and Display
- _None yet._

### Audio
- _None yet._

### Builds and Packaging
- Releases no longer include x86_64 packages. They had no Steam integration,
  WebUI or retail game modules, so they return once that support exists;
  x86_64 still builds from source. The x86_64 packages briefly published
  with 0.1.0.158 have been withdrawn.

### Fixes
- _None yet._

### Documentation and Tooling
- _None yet._
