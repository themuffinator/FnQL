# Technical Notes

## Purpose

This file is the maintainer-facing companion to [`README.md`](../../README.md). Keep user installation guidance in the README and use this document for repo structure, release flow, and implementation conventions.

## Headless launch policy

`Com_EarlyParseCmdLine` resolves headless mode before platform console creation.
Dedicated builds always default to headless; client builds infer it from the
last command-line `+set dedicated` value. `+set com_headless 0|1` overrides
that default. Config files cannot select this early platform policy. The
effective `com_headless` cvar is read-only, and headless startup locks
`dedicated` on so a later config or console command cannot initialize a client.
Renderer, audio and game-input initialization remain behind the existing
dedicated boundary. Unix terminal server commands remain available.

Windows skips console window creation, visibility changes and error widgets;
its diagnostic path writes directly to inherited stdout/stderr handles without
allocating or attaching a console. Fatal errors exit with status 1 instead of
waiting in a GUI message loop. Startup choices proceed without a modal prompt
on both platforms. Unix's SDL console refuses creation before SDL video init.

Static reference observation: QLSRP `src/code/win32/win_main.c` creates loading
and console windows before `Com_Init`. This change is FnQL's explicit hosting
policy, not a claim that retail suppresses those windows. The interactive
client path and retail protocol/module contracts are unchanged.

Level 2 (`+set com_headless 2`) is the windowless client: `Com_IsWindowless()`
is true for levels 1 and 2 and guards every console window, prompt and error
widget, while `Com_IsHeadless()` stays level 1 only, so the dedicated lock and
the crash handler's desktop-gamma restore are unchanged. The Windows, X11 and
SDL backends never show, map or raise the client window, never enter fullscreen
and skip hardware gamma; the renderer draws through its framebuffer objects
(`r_fbo`, on by default), which also apply gamma, so screenshots match an
interactive client's. A dedicated launch with level 2 resolves to level 1.
Every automated or investigative client run (gates, probes, captures) uses
level 2; dedicated servers already default to level 1.

Validation: `tests/headless_launch_tests.py` guards the platform UI boundaries;
set `FNQL_HEADLESS_RUNTIME_DIR` to an x86 Windows build and optionally
`FNQL_RETAIL_QL_PATH` to run its window-enumeration, retail-map and fatal-exit
probes. These probes never capture the screen or inject input.

## Project Constraints

FnQL exists to modernize the Quake Live engine without losing retail Steam
compatibility or the useful FnQ3 modernization baseline:

1. Retail Quake Live compatibility is the primary target.
2. Demo, protocol, filesystem, pak/pk3, VM/native module ABI, renderer data,
   and platform-service behavior must be compared against QLSRP before
   compatibility-sensitive changes land.
3. Game-code reconstruction is out of scope for FnQL. Treat inherited
   `qagame`, `cgame`, and UI code as ABI/reference boundaries until a later
   isolation or removal pass proves they are unnecessary. Clean-room game
   modules are developed in the companion FnQL-game repository; FnQL hosts
   them as described in [`GAME_MODULES.md`](GAME_MODULES.md).
4. Performance regressions need a clear reason and measurement.
5. Platform additions should not silently narrow the supported matrix.

Compatibility-sensitive areas include:

- demo parsing and recording
- network protocol behavior
- collision-model handles and server trace hull selection
- filesystem search order and pak/pk3 loading
- VM ABI and bytecode execution
- native module ABI and loader behavior
- renderer defaults that affect demo output or deterministic behavior
- keyboard, mouse, joystick, and text-input translation

Windows retail validation is intentionally Win32: the legitimate retail
`bin.pk3` contains x86 native game modules only. The active Steam account maps
to `<Quake Live>/<SteamID64>`; QL's `qzconfig.cfg` and `repconfig.cfg` are
profile-root files, while normal engine/game writes remain under
`<profile>/baseq3`. Keep those namespaces separate and preserve profile loose
files ahead of install packages in the search order.

## Reference Baselines

Local checkout and install paths are intentionally kept in [`AGENTS.md`](../../AGENTS.md)
so this maintainer document stays portable.

- FnQ3 import baseline: remote `https://github.com/themuffinator/FnQ3.git`,
  commit `91c28d77878302ae67119fc3a29643cc20ce8489`. The initial import copied
  the local working tree named in `AGENTS.md`, which had uncommitted changes.
- QLSRP reference baseline: remote `https://github.com/themuffinator/QL-SRP.git`,
  commit `94bdd7acdce0c90bf890416e23e704795eac716e`. Use this repository as the
  first stop for Quake Live behavior before inferring from Quake III code.
- Retail runtime target: a legitimate Steam install of Quake Live.
- FnQL-game companion: remote `https://github.com/themuffinator/FnQL-game.git`,
  clean-room replacements for the retail game modules built on baseq3a
  (`https://github.com/ec-/baseq3a`, commit
  `a3085f7aa6a9242383795b2806b0124401d8a409`). The engine side of the module
  contract is [`GAME_MODULES.md`](GAME_MODULES.md); the milestone plan lives
  in FnQL-game's `docs/PLAN.md`.

Current migration rule: compare first, reconstruct second, validate third.
Keep observed QLSRP or retail facts distinct from inferred design intent.

The collision-model parity contract reserves handles 254 and 255 for the
temporary capsule and box hulls, respectively. Both handles resolve to the
shared temporary model that owns their bounds; the trace path uses the handle
to choose the shape-specific math. QLSRP records that retail QL additionally
gates an entity's `SVF_CAPSULE` hull on the incoming trace type. Ordinary
`G_TRACE` calls such as shotgun pellets therefore test the entity box, while
`G_TRACECAPSULE` may select the capsule. A reported retail-module server run
exposed the previous FnQL mismatch as `14 < 254 < 256`: the map had 14 inline
models, and FnQL rejected the reserved capsule handle as though it were an
invalid inline-model index.

Observed: QLSRP's reconstructed `cm_trace.c` retains the Quake III cylinder
and two-cap sweep, but the retail executable differs. Inspection of the
legitimate Steam `quakelive_steam.exe` at `0x4c6bd0` and `0x4c6d6b` confirms a
full-height body cylinder and a sphere at the upper bound with 70 percent of
the radius. An earlier sphere hit sets `trace.contents` bit `0x400` at
`0x4c6da0`; retail qagame uses it for the railgun headshot bonus and death type.
The previous conclusion that an unallocated bit in QLSRP's header proved
the absence of retail head-hit metadata was incorrect.

FnQL applies the independently implemented retail profile to point traces.
Moving capsules retain `CM_BuildCapsuleTraceProfile` in
[`cm_trace_contract.h`](../../code/qcommon/cm_trace_contract.h): expanded
radius, positive-height cylinder, and both opposite cap-sphere sweeps.
This is an intentional compatibility boundary: replacing the movement hull
with the retail profile previously allowed approaches from below and at foot
level to pass through players. The behavioral collision gate retains those
movement cases and adds standing/ducked point head hits, torso/foot hits,
misses, and absence of head metadata on box queries. FnQL-game's paired
`ffa_headshot` recordings exercise the bonus, ordinary damage, ducked hits,
and restart with both trace settings. This evidence does not claim full
retail parity for non-point capsule geometry.

Observed: the capsule sweep answers with an analytic radial plane, scaling the
impact vector by `1/(radius + RADIUS_EPSILON)` in single precision, and it
permits a zero-fraction contact with no plane or a sub-unit plane from inside
the one-unit collision epsilon. Measured over 400k random player-vs-player
sweeps, the returned `|normal|^2` holds within `1e-4` of one at movement
scale, spreads to `[0.79, 1.18]` for 16k-unit sweeps, and reaches
`[0.22, 4.75]` at the 64k world limit, because the quadratic loses
significance as the sweep start moves away from the target. Inferred: a debug
build must not assert a unit plane on that path. `CM_ValidateTraceResult`
therefore enforces the unit-plane invariant only for stored brush, patch and
box planes, and holds analytic capsule planes to finite, non-degenerate values
with an in-range fraction.

The subsystem inventory, execution order, and non-regression gates for the
native API, WebUI/Awesomium, protocol/demos, BSP/advertisements, ZMQ, and
Steamworks work are maintained in
[`QL_COMPATIBILITY_ROADMAP.md`](./QL_COMPATIBILITY_ROADMAP.md).
The plan for the dedicated server to replace QLDS, minqlx and their hosting
tools is in
[`DEDICATED_SERVER_REPLACEMENT.md`](./DEDICATED_SERVER_REPLACEMENT.md).
The browser-neutral runtime boundary, external-runtime policy, Windows-x86
default, and deterministic fallback on unsupported targets are detailed in
[`WEBUI_BACKEND.md`](./WEBUI_BACKEND.md).
The closed-source sibling Steam implementation, compiled-binary release policy,
and FnQL's open ABI/loader boundary are documented in
[`STEAM_PROVIDER.md`](./STEAM_PROVIDER.md).
Retail mouse math, UTF-8 character dispatch, the legacy WinMM joystick profile,
and the preserved FnQ3/SDL3 input paths are recorded in
[`INPUT_COMPATIBILITY.md`](./INPUT_COMPATIBILITY.md).
The binary-observed retail client cvar inventory, exceptional ownership cases,
behavioral parity decisions, and non-regression gates are recorded in
[`CLIENT_CVAR_COMPATIBILITY.md`](./CLIENT_CVAR_COMPATIBILITY.md).
The whole-engine retail parity audit, with the gaps still open, is in
[`RETAIL_PARITY_GAPS.md`](./RETAIL_PARITY_GAPS.md).
The binary-observed retail server cvar inventory, engine/module ownership,
lifecycle and entity contracts, provider boundaries, and non-regression gates
are recorded in
[`SERVER_CVAR_COMPATIBILITY.md`](./SERVER_CVAR_COMPATIBILITY.md).
Retail TTF face mapping, UTF-8 host-text semantics, fallback order, and atlas
validation are recorded in [`FONT_COMPATIBILITY.md`](./FONT_COMPATIBILITY.md).
Retail factory definition, CVar override, map/arena rotation, native-module,
dedicated-startup, and WebUI contracts are recorded in
[`FACTORY_COMPATIBILITY.md`](./FACTORY_COMPATIBILITY.md).
The retail renderer/video cvar surface, alias-ownership rules, backend
capability fallbacks, and non-regression contract are recorded in
[`RENDERER_CVAR_COMPATIBILITY.md`](./RENDERER_CVAR_COMPATIBILITY.md).
The opt-in, visual-only per-map fog sidecar grammar, filesystem precedence,
renderer coverage, and feature-local fallback behavior are recorded in
[`GLOBAL_FOG.md`](./GLOBAL_FOG.md).
The default-off dedicated-server lockstep mode behind FnQL-game's full-server
differential (gate G3) -- fixed frames on a virtual clock, pinned seeds,
scripted networkless clients, the scenario grammar, and the per-frame
recording format -- is documented in
[`SERVER_LOCKSTEP.md`](./SERVER_LOCKSTEP.md).

## Repository Layout

- [`code/`](../../code): engine and platform code.
- [`docs/`](../../docs): technical docs, upstream reference material, and README templates.
- [`version/`](../../version): shared project version metadata.
- [`scripts/`](../../scripts): repo-local automation for docs and release packaging.
- [`.install/`](../../.install): tracked distribution docs plus generated manifests and package archives.
- [`.tmp/`](../../.tmp): ignored scratch workspace for temporary outputs.

## Versioning

The canonical metadata lives in [`version/fnql_version.h`](../../version/fnql_version.h).

That header feeds:

- runtime version strings via [`code/qcommon/q_shared.h`](../../code/qcommon/q_shared.h)
- Windows resource metadata via [`code/win32/win_resource.rc`](../../code/win32/win_resource.rc)
- Meson and Make version reporting
- documentation rendering
- manual and tagged release archive naming

Current policy:

- Tagged releases use semantic version tags in the form `vX.Y.Z`.
- Manual release runs produce unique version/date/commit tags (e.g. `0.1.0.42-20240403-abc12345`) and matching package prefixes without a channel word.
- The base version in `fnql_version.h` should always represent the next intended stable release line.
- Completed work first lands in [`docs/fnql/RELEASE_COMPLETION.md`](./RELEASE_COMPLETION.md), then is distilled into the `Unreleased` queue in [`docs/fnql/CHANGELOG.md`](./CHANGELOG.md). GitHub release entries are the durable published history.
- For a release that needs editorially reviewed prose, add a tracked note under [`docs/fnql/releases/`](./releases/README.md), named for the full release tag (preferred) or the display version. The manual release helper uses it before generated notes.
- Use [`scripts/changelog.py`](../../scripts/changelog.py) to extract, clean up, promote, or reset the pending changelog section.

Typical changelog helper usage:

```powershell
python scripts/changelog.py section --version Unreleased
python scripts/changelog.py section --version Unreleased --clean
python scripts/changelog.py cleanup --version Unreleased
python scripts/changelog.py prepare-release --version 0.1.0 --date 2026-04-25
python scripts/changelog.py clear-unreleased
```

## Docs Flow

The user-facing docs are generated from templates:

- [`docs/templates/README.md.in`](../templates/README.md.in)
- [`docs/templates/install-readme.html.in`](../templates/install-readme.html.in)

Refresh them with:

```powershell
python scripts/generate_docs.py
```

That command rewrites:

- [`README.md`](../../README.md)
- [`.install/README.html`](../../.install/README.html)

## Release Packaging

The packaging entry point is [`scripts/release.py`](../../scripts/release.py).
Manual release CI orchestration lives in [`scripts/manual_release.py`](../../scripts/manual_release.py).

Typical local usage:

```powershell
python scripts/manual_release.py summary
python scripts/release.py --channel manual --artifact-root <downloaded-artifacts-dir>
python scripts/release.py --channel release --artifact-root <downloaded-artifacts-dir> --ref-name v0.1.0 --glx-proof-root <reviewed-glx-proof-root>
```

The `--channel manual` command is suitable for a local, unpublished snapshot
and may omit runtime proof. Public manual publishing is stricter: the release
workflow adds `--require-glx-proof` and revalidates a reviewed proof root before
packaging.

The script:

1. refreshes generated docs
2. stages each platform artifact under `.tmp/release/`
3. filters build-system byproducts, debug symbols, editor files, caches, and temporary files out of the staged package
4. injects only the shared package docs needed by players and maintainers
5. deterministically rebuilds the project-owned sparse `fnql-web.pak` settings overlay
6. writes versioned archives into `.install/packages/`: deterministic `.zip`
   for Windows and deterministic permission-preserving `.tar.gz` for Linux
7. emits `.install/release-manifest.json` and `.install/SHA256SUMS.txt`

`fnql-web.pak` is a release-root sidecar, not an entry in `FnQL-pkg.fnz`.
Its source is limited to `code/client/webui/`; `scripts/build_webpak.py`
explicitly rejects retail `bundle.js` and `web.pak` content. Release layout
validation requires both sidecar archives beside the executable.

Archive generation does not trust metadata preserved by CI artifact transfer.
The packager sorts members, normalizes owner/group/timestamps and regular-file
modes, restores mode `0755` to ELF files, and uses mode `0644` for data and
documentation. Linux archive validation reopens the tarball and requires the
`fnql` client, `fnql.ded`, all three public renderer modules, both package
sidecars, `LICENSE`, and `docs/fnql/TECHNICAL.md`; it also rejects links,
non-regular entries, unsafe paths, non-i386 ELF files, and non-canonical modes.
This is necessary because downloaded CI artifacts do not reliably retain Unix
executable bits. Windows ZIP members use fixed timestamps and modes as well, so
identical staged bytes produce identical archives on repeated packaging runs.
Public packaging accepts exactly `windows-mingw-x86`, `windows-msvc-x86`, and
`linux-x86`; missing or additional artifact directories fail packaging.

Every package also carries the FnQL-game modules. The `fnql-game-windows`
(MSVC Win32) and `fnql-game-linux` (Ubuntu 20.04 i686 container) jobs check
out the commit pinned in [`version/fnql_game.json`](../../version/fnql_game.json),
run its complete `meson test` suite against this FnQL checkout (including the
`engine-abi-parity` gate), and stage the modules with
[`scripts/fnql_game.py`](../../scripts/fnql_game.py): `baseq3/fnql_{qagame,cgame,ui}`
plus FnQL-game's licensing documents and a `docs/fnql-game/BUILD-INFO.txt`
naming the source commit. The publish job passes `--game-root game-artifacts
--require-game`; tagged releases require the game too. The packager lays the
platform's set over each package, adds
[`FNQL_GAME_BINARY_NOTICE.txt`](./FNQL_GAME_BINARY_NOTICE.txt), and rejects a
package whose modules are missing, are not i386, lack the `dllEntry` or
`FnQL_GetModuleInfo` export, or name a commit other than the pin. To ship a
newer FnQL-game, push it to FnQL-game `main` and update the pin. The MinGW
and MSVC Windows packages share the MSVC-built modules, the build FnQL-game
validates its movement parity with.
macOS release jobs are absent because retail Quake Live has no macOS game
modules or QVMs. Windows and Linux remain under the strict i386 retail-facing
policy.

Manual release publishing follows the same staged-maintenance model used by
openQ4: completed work is collected in the release-completion list, promoted to
the player-facing `Unreleased` queue, then published. A tracked release note
wins (tag-specific before version-specific). Otherwise
[`scripts/manual_release.py`](../../scripts/manual_release.py) publishes the
queue as written: a `## Highlights` section (the queue's Highlights entries, or
the first entry of each other category when there are none, which is all the
Discord embed shows) and a `## All changes` section with every remaining entry
under its category. Entries are read whole, including their wrapped lines.
Only an empty queue falls back to generated highlights: GitHub Copilot with
[`.github/release-notes-instructions.md`](../../.github/release-notes-instructions.md)
when available, then the repo-local GitHub Models prompt, then cleaned commit
subjects. The body has no title (GitHub shows the release title). Its build
details name the version, date, commit range and bundled FnQL-game commit,
and the collapsed commit list leaves out merges and the bot's changelog
resets. The 0.1.0.117 and 0.1.0.134 notes, made by the old fallback, kept only
the first line of each entry and flattened the categories. After a
release is created from a branch, CI resets
`docs/fnql/CHANGELOG.md` to an empty categorized `Unreleased` template and
commits that reset to the release branch.

For a public manual release, provide Windows and Linux self-hosted GPU runner
labels plus the legitimate retail basepaths and reviewed proof directories when
dispatching `.github/workflows/release.yml`. After all three release artifacts
are built, a matrix downloads the exact same-run `windows-mingw-x86`,
`windows-msvc-x86`, and `linux-x86` artifacts onto the matching proof runner.
Each row runs `rc-smoke`, `rc-parity`, and `rc-proof` against that artifact's
client and sibling GLx module. Publishing depends on all three rows.

Every proof manifest records `proofVariant`, the workflow run and attempt, the
full source commit, and SHA-256/size/PE-or-ELF/bit-width/machine identities for
both the client and GLx module. The packager reads those same two native files
back from each completed release archive and rejects any identity mismatch.
This proves both distributed Windows compiler variants independently instead of
treating generic `windows-x86` evidence as interchangeable. Dry runs, external
runtime executables, stale attempts, missing variants, and failed proof rows
cannot authorize publication.

## Discord Release Announcement

The final stage of manual release publishing announces the release on Discord
through [`scripts/discord_release.py`](../../scripts/discord_release.py). The
step runs after the GitHub release is created and after the pending changelog is
reset, and it only runs when the release itself was created successfully.

The announcement webhook is never stored in the repository. Set the
`DISCORD_RELEASE_WEBHOOK` repository secret; the publish job exposes it to the
script as `FNQL_DISCORD_WEBHOOK_URL` and skips the announcement when the secret
is absent.

The script builds the payload from `.install/release-manifest.json` and
`.tmp/release-notes.md`, so the embed always matches the published archives and
release notes:

- a short headline with the Quake Live emote and the `@quake-live` plus
  playtester role mentions, followed by an embed titled `FnQL <version>`
- a release-focused intro, a `#fnql` feedback line, and a single `Highlights`
  block from the generated or curated release notes
- a `Full release notes and downloads` link, then `Version`, `State`, and
  `Downloads` fields, where downloads are ordered
  Windows MSVC, Windows MinGW, Linux, then the source archive
- a brilliant red (`0xE60000`) embed highlight
- a feedback request in `#fnql`; only the two explicit headline roles are
  allowed to notify, so generated notes can never trigger a mass ping

Optional environment overrides: `FNQL_DISCORD_RELEASE_COLOR`,
`FNQL_DISCORD_RELEASE_EMOJI`, `FNQL_DISCORD_RELEASE_MENTIONS`,
`FNQL_DISCORD_USERNAME`, `FNQL_DISCORD_AVATAR_URL`, and
`FNQL_DISCORD_FEEDBACK_CHANNEL` (a `<#channel-id>` mention). The release
workflow maps the corresponding repository variables when present; its FnQL
defaults use `<:quakelive:1390987057454776481>`,
`<@&1424165541572120647> <@&1390287267276525628>`, and
`<#1528370439997362216>`.

Preview the exact payload before a release without posting anything:

```powershell
python scripts/discord_release.py --dry-run --release-tag 0.1.0.58-20260728-f35445c9
```

The script only posts to official Discord webhook hosts over HTTPS, retries rate
limits and transient failures, and reports the delivery status without echoing
the webhook URL.

## CI Notes

`.github/workflows/linux-verification.yml` runs the complete configured Meson
regression suite for every pull request. `.github/workflows/release.yml` owns
main-branch build validation and manual release publishing; it runs the full
Python source suite plus the full configured Meson suite in both Windows x86
release builds and a Linux i686 Meson build.
`.github/workflows/issue-triage.yml` owns automated new-issue triage, with maintainer tuning documented in [`ISSUE_TRIAGE.md`](./ISSUE_TRIAGE.md).

Expected behavior:

- pull requests build and run the complete x86 regression suite without publishing
- `main` pushes validate the main branch without publishing a release
- manual `workflow_dispatch` runs publish a new version/date/commit release for
  the selected ref only after the supplied Windows and Linux GLx proof runs
  revalidate successfully
- published GitHub releases upload archives whose names match the release tag identity
- a successful manual publish ends by announcing the release on Discord when
  `DISCORD_RELEASE_WEBHOOK` is configured
- FnQL builds, tests and packages the enabled targets only: 32-bit x86 on
  Windows (MSYS2 and MSVC) and Linux, and x86_64 on Windows (MSYS2 MINGW64 and
  MSVC x64) and Linux. `linux-cross-regression` also cross-builds the
  dedicated server for Linux aarch64, armv7l, ppc64le and ppc64 with
  `misc/meson/linux-<arch>.ini` and runs its Meson suite under qemu-user
  (except the host-side Python source suite, which the native jobs run).
  Nothing is packaged for those targets yet, and the FnQL-game jobs for them
  wait for the pin in `version/fnql_game.json` to reach a commit that builds
  them. The x86 jobs are unchanged; Windows x86 matches the
  retail cgame/UI/Awesomium ABI, while Linux i686 dedicated servers match
  retail `qagamei386.so`. The x86_64 jobs build and test the engine and the
  pinned FnQL-game modules for that target and package them without a Steam
  provider. Every FnQL-game job, x86 and x86_64, also builds a server-only
  FnQL dedicated server for its target and runs
  `scripts/synthetic_hosting_gate.py`: the server loads the staged
  `fnql_qagame<ARCH_STRING>` with `vm_gameProvider fnql` on assets the script
  generates (a `default.cfg`, one FFA factory, and an IBSP v47 box room) in
  its own game directory, and must keep running frames. It mounts no retail
  file and no pk3, so it needs no Quake Live install. FnQL-game's full hosting
  gate (`smoke_dedicated.py`: a retail map with a bot) still needs a retail
  install and runs outside CI. ARM, macOS and the other FnQ3 targets are not
  built, tested, packaged, or used as validation
- both Windows packages fetch the provider version pinned in
  `version/fnql_steam_provider.json`, verify its SHA-256 and PE i386 identity,
  and include only `fnql_steam.dll`; provider source and Valve's
  `steam_api.dll` remain excluded
- MinGW release links its compiler, C++ and bundled compression runtimes
  statically, while MSVC uses its static runtime; a PE import audit rejects
  known unshipped compiler/runtime DLL dependencies before artifact upload
- `scripts/release.py` requires the exact supported Windows/Linux artifact set,
  applies platform-specific architecture policy, and verifies recognized PE
  and ELF headers before a public archive is emitted
- Linux release artifacts build inside an Ubuntu 20.04 userspace and run `scripts/check_elf_glibc.py --max-glibc 2.31` before upload so hosted runner image changes do not raise the packaged glibc requirement unexpectedly.

- Linux artifacts are published as `.tar.gz`, not ZIP, so executable modes
  survive installation. `scripts/release.py` recreates canonical tar metadata
  after artifact download and `scripts/verify_release_layout.py` validates the
  resulting tarball as well as staged directories, `.fnz`, and Windows ZIPs.

Renderer-focused verification lives beside the release packaging flow:

- [`docs/fnql/RTX_RENDERER.md`](./RTX_RENDERER.md) defines the optional fifth
  renderer's Quake Live API/BSP boundary, hybrid base/overlay ownership,
  conservative defaults, capability failure policy, and retail-safe runtime
  smoke procedure. [`scripts/rtx_runtime_smoke.py`](../../scripts/rtx_runtime_smoke.py)
  keeps raster-module evidence separate from strict native-RT evidence.
- [`docs/fnql/LIQUID_RENDERING.md`](./LIQUID_RENDERING.md) documents the opt-in liquid scene capture and overlay, GLx/Vulkan parity contract, client visual impulse feed, compatibility boundaries, screen-space limitations, and possible higher tiers.
- [`docs/fnql/UNDERWATER_VIEW.md`](./UNDERWATER_VIEW.md) documents the opt-in submerged-view compositor: the visual-only submersion feed and its `REF_API_VERSION` boundary, the shared wave/dispersion/absorption model, per-backend pass placement across the OpenGL-lineage, Vulkan, and RTX renderers, and the post-process limits.
- [`docs/fnql/MENU_SOFT_FOCUS.md`](./MENU_SOFT_FOCUS.md) documents the `cl_menuBlur` in-game menu soft focus: the client trigger and wall-clock fade, why the connect screen, the console, and cgame overlays cannot be softened, the shared Gaussian-pyramid sampling plan that keeps the OpenGL-lineage, Vulkan, and RTX backends matched, why the backends exchange sigma rather than tap offsets, and the developer-visible decline reasons.
- [`docs/fnql/GLX_FINAL_CONTRACT.md`](./GLX_FINAL_CONTRACT.md) is the accepted target ADR for the final GLx replacement renderer: stable C ABI, GLx-owned draw behavior, five product tiers, deterministic pass order, and a scene-linear color pipeline.
- [`docs/fnql/GLX_COLORSPACE_AUDIT.md`](./GLX_COLORSPACE_AUDIT.md) records the audited sRGB/linear texture classes, framebuffer-sRGB policy, blending expectations, and screenshot capture color space for GLx color-pipeline work.
- [`docs/fnql/DLIGHT_SHADOWMAP_ROADMAP.md`](./DLIGHT_SHADOWMAP_ROADMAP.md) tracks the GLx/Vulkan dynamic-light shadow-map roadmap, current implementation status, test command, launch helper, and RenderDoc checkpoints.
- [`docs/fnql/GLX_PROOF_CORPUS.md`](./GLX_PROOF_CORPUS.md) is the official GLx screenshot/timedemo scene corpus referenced by gate manifests, performance baselines, CI gate-plan artifacts, and release manifests.
- [`docs/fnql/GLX_VISUAL_DOSSIER.md`](./GLX_VISUAL_DOSSIER.md) defines the generated review dossier written beside every GLx sweep manifest, including pipeline flowcharts, backend-state overlays, histograms, false-color sidecars, parity diffs, and driver-tier matrices.
- [`docs/fnql/GLX_PROMOTION.md`](./GLX_PROMOTION.md) and [`docs/fnql/GLX_ROLLBACK_PACKAGE.md`](./GLX_ROLLBACK_PACKAGE.md) preserve the historical GLx promotion and rollback policy. The transition is complete: current public renderer selectors are exactly `glx`, `vk`, and `rtx`, and release packaging rejects renderer modules with any other selector name.
- [`.github/workflows/glx-verification.yml`](../../.github/workflows/glx-verification.yml) builds deterministic GLx logic tests, generates dry-run GLx RC gate artifacts, exposes focused manual self-hosted GLx runtime sweeps, and runs a scheduled mainline `rc-parity` sweep on configured self-hosted GPU runners. Public three-variant proof is owned by the release workflow so it can consume the exact artifacts that will be packaged.
- [`.github/workflows/vulkan-verification.yml`](../../.github/workflows/vulkan-verification.yml) builds the Vulkan-family renderer matrix, verifies RTX shader freshness and source/runtime-smoke contracts, exercises modular and static RTX linkage, generates dry-run Vulkan RC gate artifacts from [`scripts/vk_runtime_sweep.py`](../../scripts/vk_runtime_sweep.py), and exposes manual self-hosted Vulkan, RTX raster-fallback, and strict native-RT runtime gates.

Dry-run renderer gate artifacts are planning evidence only. Blocking release evidence requires non-dry-run runtime artifacts on the documented platform matrix with retail `baseq3` assets. Both public manual publishing (`--require-glx-proof`) and tagged release packaging require `--glx-proof-root`; the release script revalidates passing `rc-smoke`, `rc-parity`, and `rc-proof` manifests for `windows-x86` and `linux-x86` before it writes the release manifest. Each blocking manifest must carry passing versioned `rendererSwitchEvidence` for the generated `renderer_switch` run, including the keep-window `CL_Vid_Restart` path, every expected map/round/step screenshot transition, GLx diagnostics, and GLx performance samples. The `rc-parity` and `rc-proof` manifests must also carry passing versioned `worldProofEvidence` proving the selected stock/high-geometry/lightmap/fog/visibility world maps, GLx screenshot histograms, static-world draw/index counters, zero static packet misses/fallbacks/errors, and lightmap/fog path evidence. The `rc-proof` manifest must carry passing versioned `materialProofEvidence` proving material-stage/tcgen corpus tags, GLx screenshot histograms, material renderer readiness, compile/program activity, zero material failures or unsupported plans, parameter-block fingerprints, required stream-material feature counters, and forbidden screen-map/video-map guards for the conservative proof surface. The `rc-proof` manifest must also carry passing versioned `dynamicProofEvidence` proving dynamic entity, first-person weapon, dynamic-light stream/ownership, and planar-shadow corpus coverage with required stream-category/feature counters, tier-support evidence, screenshots or timedemos for the selected dynamic scenes, and zero stream/category fallbacks. The `rc-proof` manifest must also carry passing versioned `postProofEvidence` proving greyscale and render-scale corpus coverage with found GLx screenshots, histograms, ready FBO state, positive postprocess frame/screenshot counters, render-scale dimension evidence, no minimized output, direct-final post shader diagnostics, and a valid color contract. The staged `rc-stress` material proof additionally covers animated-image, screen-map, and video-map stage flags, staged `rc-stress` dynamic proof covers particle, transient-poly, mark/decal, and beam counters, and staged `rc-stress` post proof keeps greyscale/render-scale evidence active before those content-sensitive paths can be considered for conservative defaults. Promotion proof roots must also carry passing versioned `ownershipProofEvidence` in the non-dry-run `glx-ownership` manifests for both blocking platforms, including executable GLx-owned post/output counts and post shader direct-final diagnostics rather than planned-only post/output diagnostics. The `rc-proof` manifest must also carry the current proof-corpus version, parity-suite version, and the screenshot, demo-playback, HUD, shadow, bloom, cel-shading, greyscale, and render-scale suite records. Release packaging records the GLx promotion report and refuses a source tree that has promoted renderer defaults before `scripts/glx_promotion.py --require-ready --proof-root <dir> --rollback-metadata <json>` can pass. For promoted releases, pass the same reviewed rollback metadata to `scripts/release.py --glx-rollback-metadata <json>` so `.install/release-manifest.json` records the matched rollback archive and checksum. The GLx runtime sweep applies built-in global and per-tier performance budgets by default; use `--performance-budget` only to add reviewed runner-specific thresholds.

## Shadowmapping

Shadowmapping in FnQL is a renderer-local lighting layer. It may improve
how maps, effects, and authored light cues read on screen, but it must not
change retail demo playback, protocol behavior, VM execution, filesystem
search order, map loading, or game-side entity state. Treat every
shadowmapping change as visual and compatibility-sensitive at the same time:
the visuals are optional, while the render order, asset acceptance, and
fallback behavior must stay predictable.

The subsystem is organized around three atlas families:

- Point-light cubemap atlas: transient gameplay lights, renderer-injected test
  lights, and point-capable sidecar/static lights. Each selected light owns six
  atlas faces, and the planner trades light count against face resolution.
- Directional CSM atlas: sky-sun shadows derived from the active world's
  `q3map_sun`, `q3map_sunExt`, or `q3map_sunExt2` shader metadata. Cascades
  are split, laterally snapped, depth-expanded, rendered, cached where valid,
  and sampled by a receiver pass after the atlas is published.
- 2D spotlight atlas: sidecar spot lights and surfacelight proxy lights,
  including large planar emitters that need representative cone projection,
  per-light tile sizing, and bounded atlas fill. The backend caches the
  rendered atlas against a plan/world-caster signature so unchanged frames —
  and the repeated per-view spot pass on portal/mirror frames — skip the
  clear and re-render, while entity casters force a redraw.

`shadowManager_t` is the per-view owner for shadow planning. Front-end scene
work collects candidates, rejects invalid or low-value work, assigns atlas
regions, records publication state, and writes an ordered pass schedule into
the draw command. GLx and Vulkan backends then consume that schedule for
depth-only atlas producer passes and sample only manager-published atlas
generations in lighting or receiver passes. Backend-global atlas readiness is
a compatibility fallback, not the canonical source of truth.

`r_shadowCorrectness 1` is the first-pass diagnostic mode for shadow-map
contract work. It is intentionally default-off and cheat-gated. When enabled,
GLx and Vulkan force the minimal correctness path: point-light shadows only,
one selected dynamic light, hard filtering, no spot atlas, no CSM producer or
receiver pass, and no alpha-tested shadow casters. Use it to validate raw
light-space projection, depth output, compare direction, bias separation, and
backend resource readiness before reintroducing filtering, spot/CSM work, or
multi-light atlas pressure. While enabled, the end-of-frame diagnostics emit
`shadow correctness` records for the point-shadow atlas: backend depth
convention, clear/compare state, publication generation, face viewports and
scissors, API-space viewports and scissors, cache/render status, and the full
projection/model matrices used to write each face.

The shadow coordinate contract is intentionally explicit:

- Shadow atlas plans use a top-left tile origin. `viewParms_t` stores the
  producer viewport in the renderer's historical lower-left convention by
  writing `atlasHeight - atlasY - tileSize`.
- GLx consumes that lower-left `viewParms_t` viewport directly. Dynamic-light
  and CSM sampling compensate by addressing atlas rows from the lower-left
  texture convention.
- Vulkan converts the same lower-left `viewParms_t` viewport back to top-left
  `VkViewport`/`VkRect2D` coordinates, negates the clip-space Y projection row
  before MVP upload, and samples dynamic-light atlas rows directly. Vulkan CSM
  still samples `1.0 - light_coord.z` because the receiver reconstructs a
  light-space atlas coordinate from world space rather than from the producer
  viewport.
- GLx point and spot shadow depths are forward OpenGL depth (`[-1, 1]` clip,
  clear `1.0`, `GL_LEQUAL`). Vulkan point and spot shadow depths are
  zero-to-one clip depths and currently follow the backend's reversed-depth
  build (`clear 0.0`, `VK_COMPARE_OP_GREATER_OR_EQUAL`). Vulkan CSM remains a
  forward-depth producer pass (`clear 1.0`, `VK_COMPARE_OP_LESS_OR_EQUAL`) and
  carries the compare direction as a receiver shader mode.

Bias is also a four-part contract, not one interchangeable tuning knob.
Receiver bias (`r_dlightShadowBias` / `r_csmShadowBias`) is applied only while
sampling and is clamped by angle and texel footprint where the shader has that
information. Constant caster depth bias and slope-scaled caster bias are
applied only while rendering depth producers (`glPolygonOffset` on GLx,
`vkCmdSetDepthBias` on Vulkan). Caster normal bias is a separate vertex offset
before rasterization, using the point/spot light-to-vertex vector or the
negated CSM sunlight direction. `r_shadowCorrectness 1` prints all four
dynamic-light bias values separately so a capture can distinguish receiver
compare tuning from producer raster tuning.

Filtering is reintroduced only after the hard-shadow path is known-good. The
shared filter contract is: hard mode is one effective center sample represented
by four zero-offset taps in the receiver shader, 2x2 PCF uses four half-texel
taps, and four-tap Poisson PCF uses the shared `0.25/0.75` inner/outer offset
pair. GLx and Vulkan both derive dynamic-light and CSM filter offsets from the
same helper, while `r_shadowCorrectness 1` still forces the effective filter to
hard and reports the requested filter, effective filter, tap count, and offsets
in the correctness summary. Ordinary dynamic-light shadow debug output reports
the same effective filter fields for production captures.

Keep the GLx and Vulkan paths mechanically aligned. Shared rules include
angle-aware caster normal bias, texel-limited receiver bias, bounded filter
selection, cascade atlas snapping, atlas publication before sampling, and
explicit fallbacks when there is no world, no active sky sun, no atlas, or no
valid cascade. For CSM, the light direction is an incoming sunlight vector for
planning, while the caster normal-bias helper needs the vector from light to
vertex; GLx and Vulkan must both use the negated `tr.csm.lightDirection` in
that path. A sign drift here can produce healthy-looking planner telemetry and
still leave the final scene visually unshadowed.

CSM cascade planning intentionally snaps only the atlas-facing light-space
axes, not the light-depth axis. Quantizing depth can make static world shadows
appear to shimmer or partially remap even when model shadows are aligned. The
depth bounds are expanded beyond the receiver slice so world geometry just
outside the visible split can still cast into it, while the X/Y atlas footprint
stays texel-snapped for stable sampling. Surface culling also keeps a two-texel
margin around cascade bounds so edge casters do not pop as the camera crosses
snap thresholds.

CSM caster and receiver passes must walk the sorted draw-surface list in the
same order as the main backend, changing entity state inline when the sort key
changes. Do not regroup CSM work by first collecting entities and then
rescanning surfaces per entity: that can change batch/state lifetime from the
main draw order and has caused partial or unstable Vulkan world-shadow output
even when individual model shadows appear aligned.

`r_csmDebug 1` emits both the compact `csm shadows` summary and one
`csm cascade` line per active cascade. The cascade lines are the Round 6
coordinate evidence: split near/far, atlas tile, renderer-space viewport,
API-space viewport, sample-Y rule, clip-Y rule, depth convention, compare
rule, light-space bounds, origin, and texel size. GLx reports native sample Y,
native clip Y, OpenGL `[-1, 1]` clip depth, and `lequal` forward-depth CSM.
Vulkan reports inverted CSM sample Y, flipped clip Y, `[0, 1]` clip depth, and
the same forward `lequal` CSM producer/receiver compare. Keep these lines in
sync with the CSM producer and receiver shader contract when changing cascade
math.

`r_dlightShadowDebug 1`, `r_spotShadowDebug 1`, or `r_csmDebug 1` also emits
`shadow atlas contract` lines for the point, spot, and CSM atlases. These
Round 7 lines report whether the atlas is active, tile size, atlas dimensions,
record count, fill pressure, filter padding in texels, UV clamp inset, sampler
wrap policy, and deterministic allocation policy. Point lights allocate by
priority with `dlightIndex` tie-breaks, spot lights allocate by priority with
source/source-index tie-breaks, and CSM allocates by cascade index. Current PCF
kernels never sample beyond one texel, and the receiver shaders clamp UVs
inside the tile before applying taps, so the logged clamp must remain at least
as large as the logged filter pad.

The GLx and Vulkan runtime sweep analyzers derive a `shadowProfile` object
from the same debug stream only after the correctness contracts above are
present and passing. It records raster work, sampler pressure, pass
orchestration, and CPU timing buckets from the dlight, spot, CSM, atlas, and
manager samples. Treat `profileReady: true` as permission to start looking for
cost reductions in captures or vendor profilers; a failed profile means the
correctness evidence is still incomplete or unstable and should be fixed first.

CSM producer and receiver projection must stay a single contract. GLx writes
OpenGL-style atlas depth directly from the planned light-space bounds; Vulkan
converts the same projection to Vulkan clip space by negating the full clip-Y
row (`projectionMatrix[1]`, `[5]`, `[9]`, and `[13]`) before MVP upload. The
`[13]` term is important because CSM orthographic projections store the
atlas-vertical light-space offset there. Receiver shaders then sample the
published atlas with `light_coord.y` as atlas X. GLx samples
`light_coord.z` as atlas Y because its FBO texture coordinates use the same
bottom-left convention as the producer viewport. Vulkan samples
`1.0 - light_coord.z` because the rendered depth image is addressed with a
top-left image origin after the clip-Y conversion. Keep that difference local
to the Vulkan CSM receiver shader, and clamp the PCF center inside the cascade
tile to avoid cross-cascade taps.

Documentation and evidence are split by audience. Player-facing controls live
in [`docs/DISPLAY.md`](../DISPLAY.md#dynamic-lighting-and-shadowing). The
maintainer implementation ledger lives in
[`DLIGHT_SHADOWMAP_ROADMAP.md`](./DLIGHT_SHADOWMAP_ROADMAP.md), with the
broader historical plan in
[`docs-dev/plans/2026-06-03-vk-shadowmapping.md`](../../docs-dev/plans/2026-06-03-vk-shadowmapping.md).
Before enabling real shadow maps by default, require non-dry-run GLx and
Vulkan runtime evidence with retail assets, passing release-gate summaries,
reviewed screenshots or diffs, and RenderDoc inspection notes for atlas
contents, receiver sampling, and combined point/spot/CSM scheduling.

Useful focused checks for ordinary shadowmapping changes:

```powershell
python tests\shadow_correctness_source_tests.py
python tests\dlight_shadow_bias_tests.py
python tests\shadow_manager_source_tests.py
python tests\vulkan\vk_runtime_sweep_tests.py
python tests\glx\glx_runtime_sweep_tests.py
meson compile -C .tmp\meson-dlight fnql_glx_x86 fnql_vk_x86
```

## Audio Backend Notes

- [`AUDIO_ENGINE.md`](./AUDIO_ENGINE.md) is the detailed architecture and source-layout reference for the modern audio engine.
- The default client audio path is the OpenAL backend selected by `s_backend openal`.
- `s_backend legacy` keeps the original software mixer/device backend available as a fallback path while implementing the retail QL voice and timing surface.
- Client audio now lives under [`code/client/audio`](../../code/client/audio): the stable `S_*` facade is at the module root, the original mixer is in `legacy/`, codecs are in `codecs/`, the OpenAL backend is in `openal/`, and reusable policy/sidecar headers used by tools and tests are in `shared/`.
- OpenAL headers are provided through the Meson `openal-soft` subproject fallback or a system OpenAL development package. The client still loads the OpenAL runtime dynamically so startup can fall back to the legacy mixer when the runtime is unavailable.
- The runtime reporting cvar is `s_backendActive`. Device selection for the OpenAL backend uses `s_alDevice`.
- Retail Steam receive audio uses `S_AddVoiceSamples`, not the raw/cinematic PCM stream. Both backends expose five identity-preserving remote-speaker lanes, apply `s_voiceVolume` independently at retail loudness (about 6 dB above a full-volume world sound and unaffected by `s_volume`; OpenAL raises `AL_MAX_GAIN` for voice lanes, or scales the samples on runtimes that cap source gain at 1.0), prebuffer with `s_voiceStep`, and refuse to steal a lane that still has queued audio. OpenAL reserves lanes above a protected gameplay-source floor; the legacy backend resamples from Steam's reported decoder rate into its DMA clock. `s_pvs` is an off-by-default, fail-open retail compatibility cull for positional world sounds, and `s_mixPreStep` restores the retail legacy-mixer cursor lead without removing the existing developer `s_mixOffset` override. Keep retail native cgame's `S_ClearLoopingSoundsFrame` import distinct from the older `S_ClearLoopingSounds(killall)` operation: every loop must be refreshed after a frame clear, while OpenAL must defer release until update so re-added loops remain sample-continuous.
- The OpenAL backend also exposes `s_alReverb`, `s_alOcclusion`, `s_alReverbGain`, and `s_alOcclusionStrength` for the environmental spatial layer. Reverb enablement is latched because the EFX reverb slot is created at backend init. Listener environment changes blend EFX preset parameters and per-source wet/tone values over a short transition, with the active-to-target environment visible in the spatial debug overlay and `s_alDebugDump`. Occlusion traces feed a smoothed per-voice target; direct-path attenuation is kept separate from tone-filter sweeps so wall transitions do not zipper. The per-voice EFX filters are intentionally limited to low-pass, high-pass, and band-pass presets chosen by source class and occlusion/environment state.
- Modern OpenAL startup requests are exposed as latched cvars: `s_alHrtf`, `s_alHrtfId`, `s_alOutputMode`, `s_alDistanceModel`, `s_alFrequency`, `s_alRefresh`, `s_alMonoSources`, `s_alStereoSources`, `s_alOutputLimiter`, and `s_alSpatializeStereo`. Context creation first tries requested modern attributes, then standard source/frequency hints, then default attributes before the outer backend fallback can select legacy. Keep `s_info` as the canonical place to compare requested values against active runtime/device values. When `ALC_SOFT_device_clock` is available, `s_info` should refresh the clock/latency query live so latency diagnostics are current instead of just an init-time snapshot.
- Runtime OpenAL device ergonomics are intentionally conservative. The backend polls `ALC_CONNECTED` when `ALC_EXT_disconnect` is available, reports disconnect state in `s_info`, and uses `ALC_SOFT_reopen_device` for `s_alRecoverDevice` and `s_alAutoRecover` live recovery attempts. If live reopen/reset is unsupported or fails, `snd_restart` remains the deterministic full rebuild path. `s_alConfigHints` is a diagnostic command only; it should point users at OpenAL Soft config-file options such as stereo/HRTF mode, resampler, period, limiter, and surround decoder settings without moving those library-global policies into engine cvars.
- OpenAL enumeration is available through `s_alListDevices` and `s_alListHrtfs`. The HRTF command uses the live OpenAL device when possible and otherwise opens the requested/default device temporarily for diagnostics.
- Mono world sounds use true OpenAL positional sources driven by Quake listener/source coordinates. They use the active standard OpenAL distance model with reference distance `80`, max distance `1330`, and rolloff `1`. Keep local/UI/announcer, raw/music streams, and authored multi-channel samples non-spatial. Two-channel world samples also stay direct by default and may only enter positional routing through the opt-in `s_alSpatializeStereo` compatibility switch when `AL_SOFT_source_spatialize` is available. Stereo and surround samples/streams should request `AL_DIRECT_CHANNELS_SOFT` when `AL_SOFT_direct_channels` is available, and prefer `AL_REMIX_UNMATCHED_SOFT` when `AL_SOFT_direct_channels_remix` is available so unmatched authored channels are folded into narrower output layouts. `AL_EXT_MCFORMATS` gates native quad/5.1/6.1/7.1 PCM submission; runtimes without it must keep playing authored surround content through the stereo downmix fallback.
- The OpenAL backend reads `sound/fnql-weapon-sounds.sndshd` as a small idTech4-style sound shader subset. Supported tuning keys include `minDistance`, `maxDistance`, `volume`, `volumeDb`, `shakes`, `reverb`, `wetLevel`, `frequencyShift`, and raw `sound/...` sample entries. The shipped `baseq3` file lives under `pkg/<game>/sound/`, is packed into `FnQL-pkg.fnz`, and imports FnQ3's weapon-sample tuning exactly apart from project-owned declaration names. A digest regression gate prevents its gain, falloff, pitch, shake, and wet-send values from drifting.
- UHJ and B-Format are an opt-in authoring ceiling, not a reinterpretation of normal assets. Registered WAV samples with delimited filename tags such as `uhj`, `uhj3`, `bformat2d`, `bformat3d`, or `ambisonic` use `AL_SOFT_UHJ` or `AL_EXT_BFORMAT` buffer formats when available. Encoded sound-field samples do not request `AL_DIRECT_CHANNELS_SOFT`, because their channels are encoded sound-field components rather than authored speaker feeds. Unsupported encoded samples fall back to stereo: UHJ keeps the stereo-compatible first two channels, while B-Format uses the W/omni channel.
- World voice property updates are batched with `AL_SOFT_deferred_updates` when available. Keep streaming queue updates outside that batch so music/raw buffer progress remains straightforward to reason about.
- `FNQL_AUDIO_LOOPBACK_TESTS` builds the deterministic audio test targets under [`tests/audio`](../../tests/audio). `fnql_audio_zone_tests` validates `.azb` runtime parsing, v1/v2 compatibility, zone priority selection, portal blend bounds, and invalid sidecar rejection; CTest registers it as `fnql_audio_zones`. `fnql_audio_recovery_tests` validates device-loss policy, `fnql_audio_tone_tests` validates source-class tone policy including the diegetic boundary and underwater shaping, `fnql_audio_voice_queue_tests` validates retail lane selection and bounded legacy resampling, and `fnql_audio_loopback_tests` dynamically loads OpenAL Soft to validate HRTF, distance and speaker routing, encoded/multichannel buffers, filters, EAXREVERB fallback, calibrated wet sends, and air absorption. The loopback test skips with exit code `77` when `ALC_SOFT_loopback` is unavailable.
- `AL_SOFT_source_latency` is optional. When present, `s_alDebugDump` should use `AL_SEC_OFFSET_LATENCY_SOFT` for the selected OpenAL source so voice-level offset/latency diagnostics line up with the device-level clock/latency values printed by `s_info`.
- `s_alSourceClassDebug` is a developer cvar for dump-only source-class aggregation. It should not affect source allocation, routing, filters, or playback state.
- Per-voice tone classification and band shaping live in [`code/client/audio/shared/AudioTonePolicy.h`](../../code/client/audio/shared/AudioTonePolicy.h) so the policy can be exercised without an OpenAL device; `fnql_audio_tone_tests` is its regression gate. The class boundary that matters is diegetic versus non-diegetic: only `announcer`, `local`-only channels, and `sound/feedback/` samples are exempt from environment, medium, and occlusion shaping. Sounds carried by the listener's own entity are the `self` class: non-positional and dry like local audio, but still shaped by the medium the listener is in, so a first-person weapon loop is muffled under water like every other world sound. Do not fold `self` back into `local`.
- `fnql-audiozonesc` builds the optional audio-zone sidecar compiler under [`code/tools/audiozones`](../../code/tools/audiozones). It compiles `maps/<mapname>.audiozones` text files into little-endian `maps/<mapname>.azb` files with AABB zones, preset index, reverb gain, occlusion multiplier, LF/HF tone multipliers, transition time, priority, and a short debug name. It can also generate a first-pass sidecar directly from an IBSP v46/v47 map with `--from-bsp`, using BSP leaves, clusters, areas, draw surfaces, brushes, shader contents, and surface flags to classify room bounds, environment presets, material class metadata, generated portal hints, and per-portal blend tuning. `--material-map <path>` layers maintainer shader-pattern overrides into BSP classification; material votes are weighted by whether evidence came from visible draw surfaces, brush bodies, or brush sides, and coarsened zones recompute dominant material metadata from accumulated weights. Use `--audit [--samples N]` on generated sidecars before listening passes; it runs the client runtime parser, summarizes preset/material/portal/tuning coverage, warns about suspicious overlaps or portal patterns, reports deterministic lookup/profile timing, and emits confidence/anomaly scores for triage. Runtime loading uses normal `FS_ReadFile` search semantics, so sidecars can live loose or in packages without creating a new asset path.
- Keep dedicated-server builds free of the OpenAL runtime dependency.

### Audio Zone Sidecars

Audio zones are an optional polishing path, not a map requirement. Missing files, invalid files, disabled zones, and listener positions outside every authored zone must fall back to the generic listener-probe environment heuristics.

Runtime behavior:

- Current map `maps/foo.bsp` maps to sidecar `maps/foo.azb`.
- `FnQL-pkg.fnz` next to the executable has priority for packaged FnQL data-only sidecars. The loader tries game-dir-prefixed archive entries first, such as `baseq3/maps/foo.azb`, `baseq3/sound/fnql-weapon-sounds.sndshd`, `<gamedir>/maps/foo.azb`, or `<gamedir>/sound/fnql-weapon-sounds.sndshd`, then falls back to normal filesystem and pak search.
- `s_alAudioZones 1` enables sidecar loading; `s_alAudioZones 0` forces generic heuristics.
- The sidecar is rechecked when the active map path or the cvar state changes.
- Higher `priority` wins for overlapping zones. Equal priorities prefer the smaller AABB so nested rooms override broader area zones naturally.
- The selected zone overrides only the audio environment values. It does not affect collision, visibility, demos, protocol, VM behavior, entity state, or asset compatibility.
- If a selected zone uses the `outdoors` or `underwater` preset, or a version 2 sidecar marks it with the matching flag, the corresponding environment flag is set so the existing tone-class logic keeps behaving consistently.
- `s_info`, `s_alDebugOverlay 2`, and `s_alDebugDump` expose whether zones are active, which material metadata they carried, and which values they contributed.
- The runtime accepts version 1, version 2, and version 3 `.azb` sidecars. Version 2 adds material class and portal metadata for generated maps; version 3 adds per-portal blend distance, minimum threshold, maximum crossfade, and blend-curve metadata. Material tuning is baked into the zone values by the compiler, and portal hints provide a bounded crossfade toward adjacent zones near generated boundaries. Version 2 portals inherit the default 192-unit smooth blend, 0.02 minimum threshold, and 0.45 maximum crossfade.
- Generated BSP zones use negative priorities. Hand-authored overrides merged with `fnql-audiozonesc --from-bsp --merge maps/foo.audiozones maps/foo.bsp` therefore win with their default priority `0`, while still allowing broader generated fallback coverage.
- `fnql-audiozonesc --audit --samples 32768 maps/foo.azb` is the maintainer-facing preflight for large generated sidecars. Treat warnings, low confidence, and high anomaly scores as prompts for manual listening, merge overrides, or compiler tuning; `--strict` can make warnings fail in temporary sweep jobs.
- `python scripts/audio_zone_sweep.py --tool path/to/fnql-audiozonesc --relative-root baseq3 --override-root baseq3 --output-root .tmp/audio-zone-sweeps/baseq3 --strict baseq3/maps` is the bulk migration path for map estates. It preserves map-relative output names, merges matching `.audiozones` overrides, runs `--audit` on each generated sidecar, and emits JSON/CSV reports for review or CI artifacts. Use `--dry-run` first when validating a new map tree.
- The canonical stock Quake Live map inventory is the 149 `maps/*.bsp` members actually present in the legitimate retail Steam `baseq3/pak00.pk3`; it is recorded in `scripts/stock_ql_maps.py`. Menu metadata for optional and holiday Workshop maps is excluded when its BSP is absent. A matching `.azb` and conservative, opt-in `.fog` sidecar for every canonical map is tracked under `pkg/baseq3/maps/` and packed into `FnQL-pkg.fnz` as `baseq3/maps/` entries for installs/releases. Regenerate and audit the complete set from a local retail install with `python scripts/generate_stock_ql_sidecars.py --tool path/to/fnql-audiozonesc --prune path/to/QuakeLive`; the helper validates the retail inventory, extracts BSPs only into `.tmp/`, derives both sidecar types, records audit confidence and advisory warnings, checks exact coverage, and publishes only after a successful staged run. `--strict` is available for tuning work where every advisory should block publication; generated stock geometry commonly produces non-fatal overlap or sampled-coverage advisories. The standard weapon sound shader remains tracked under `pkg/baseq3/sound/` and is packed as `baseq3/sound/fnql-weapon-sounds.sndshd`.
- Material maps use one rule per line: `shader/pattern material [preset name] [flag outdoor] [weight N]`. Patterns are case-insensitive substrings unless they contain `*` or `?`, where they become simple wildcards. Use them for custom shader packs whose names do not advertise their acoustic material.

The source format intentionally stays small, but it can express the version 2
and version 3 metadata needed for production overrides:

```text
audiozones 1

zone "atrium" {
  bounds -512 -512 -64 512 512 384
  environment hall
  material stone
  flag outdoor
  reverbGain 1.10
  occlusionMultiplier 0.85
  lpfBias 0.95
  hpfBias 1.00
  transitionMs 900
  priority 10

  portal "hallway" {
    bounds 512 -128 -64 512 128 192
    openness 0.80
    blendDistance 128
    minBlend 0.03
    maxBlend 0.35
    curve ease-out
  }
}
```

Accepted environment names are `small-room`, `room`, `stone-room`, `hallway`, `hall`, `outdoors`, and `underwater`. `bounds` may be replaced by separate `mins` and `maxs` properties. `directHF`/`wetHF` and `directLF`/`wetLF` are available when a zone needs separate low-pass or high-pass bias instead of the combined `lpfBias`/`hpfBias` shortcuts. `material` accepts `unknown`, `neutral`, `stone`, `metal`, `liquid`, `sky`, or `soft`; `flag outdoor`, `flag underwater`, `outdoor true`, and `underwater true` set runtime environment flags. `portal "<target>" { bounds ... openness ... }` defines an explicit transition surface. Optional portal tuning accepts `blendDistance`, `minBlend`, `maxBlend`, and `curve`; curves are `smooth`, `linear`, `ease-in`, or `ease-out`. Merged override files keep authored materials, flags, portals, and portal tuning while clearing only the internal generated flag.

### Audio Migration Expectations

- Treat the modern audio work as client render-side only. It must not alter demo formats, network protocol behavior, filesystem search order, VM ABI behavior, or which sound assets/mods are accepted.
- Preserve existing player controls and config behavior when adding OpenAL features. `s_backend`, `s_backendActive`, `s_alDevice`, `s_alReverb`, `s_alOcclusion`, `s_alReverbGain`, `s_alOcclusionStrength`, `s_alAutoRecover`, `s_doppler`, `s_info`, `s_alDebugDump`, `s_alRecoverDevice`, and `s_alConfigHints` are compatibility surfaces now, not throwaway diagnostics.
- Keep new OpenAL startup cvars latched and request-oriented. The runtime may legitimately choose a different active HRTF state, output mode, source count, limiter state, frequency, or refresh rate; `s_info` should remain the canonical requested-vs-active report.
- Keep fallback deterministic and observable: requested device first, system default device if the requested device cannot be opened, safer OpenAL context attributes next, then legacy backend fallback. Console warnings should explain denied or unsupported requests without treating normal OpenAL capability differences as fatal errors.
- Keep mono world sounds positional and keep local/UI/announcer, raw/music streams, and stereo samples on the direct non-spatial path by default. `s_alSpatializeStereo` is an opt-in compatibility escape hatch for two-channel world samples only, and only on runtimes with `AL_SOFT_source_spatialize`; authored surround layouts must remain direct. UHJ/B-Format tags must stay explicit and additive so existing multichannel content is never silently reclassified.
- Keep audio-zone sidecars optional and data-only. They may refine environmental rendering, but must not become required content or a gameplay contract.
- For large map collections, prefer the audio-zone sweep script over one-off shell loops so generation, material-map usage, strict audit status, override usage, warnings, confidence/anomaly scores, and lookup-profile metrics land in reproducible JSON/CSV reports.
- Update [`docs/AUDIO.md`](../AUDIO.md) for player-facing defaults and troubleshooting, and update the README templates rather than hand-editing generated README outputs. After template changes, run `python scripts/generate_docs.py`.
- Validate audio-facing migration changes with a normal client build. Run `fnql_audio_zones` for sidecar parser/runtime changes and `fnql_audio_recovery` for device-loss policy changes; when OpenAL Soft loopback is available, also run `fnql_audio_loopback` so HRTF reporting, distance gain, direct stereo routing, idle silence, and EFX filters stay covered.

## Naming

Active build, packaging, and distribution surfaces should use `FnQL` naming consistently.
Historical upstream references should only remain where they are part of provenance, copyright notices, or archived material.
