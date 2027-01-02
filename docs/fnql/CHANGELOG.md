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
- Exact 16:9 screens, such as 1920x1080 and 2560x1440, get retail's 16:9 field
  of view again. The MinGW Windows build took them for 16:10, which narrowed
  the horizontal view and stretched the picture about 11% sideways. Exact
  16:10 and 4:3 screens were misplaced in the same way and are fixed too.

### Audio
- _None yet._

### Builds and Packaging
- _None yet._

### Fixes
- Starting `fnql.exe` directly no longer loses Steam when the Steam client
  leaves a stale process ID in its registration. FnQL corrects it and connects
  to the running Steam, and explains the cause whenever Steam start-up fails.
  Set `com_steamRepairActiveProcess 0` to have it only report the problem.
- The first launch now picks up your retail Quake Live settings and binds.
  Retail keeps them in `<SteamID64>\baseq3\`, which FnQL never read, so it
  started from defaults. FnQL imports them once and saves its own copy;
  retail's files are left unchanged. If FnQL already saved settings of its
  own, delete its `qzconfig.cfg` and `repconfig.cfg` from `<SteamID64>\` to
  import retail's.
- `com_maxfps` now accepts values above 250 at any time, up to 1000. Before,
  a value set in game (on any server, or in a local match) was cut to 250,
  while one set before the match loaded was kept. The settings slider now goes
  to 1000, and `com_maxfps 250x` still removes the cap, as in retail.

### Documentation and Tooling
- _None yet._
