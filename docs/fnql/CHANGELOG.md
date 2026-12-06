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
- _None yet._

### Rendering and Display
- _None yet._

### Audio
- _None yet._

### Builds and Packaging
- _None yet._

### Fixes
- Starting `fnql.exe` directly no longer loses Steam when the Steam client
  leaves a stale process ID in its registration. FnQL corrects it and connects
  to the running Steam, and explains the cause whenever Steam start-up fails.
  Set `com_steamRepairActiveProcess 0` to have it only report the problem.
- `com_maxfps` now accepts values above 250 at any time, up to 1000. Before,
  a value set in game (on any server, or in a local match) was cut to 250,
  while one set before the match loaded was kept. The settings slider now goes
  to 1000, and `com_maxfps 250x` still removes the cap, as in retail.

### Documentation and Tooling
- _None yet._
