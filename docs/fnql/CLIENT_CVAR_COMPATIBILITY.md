# Client CVar Compatibility

## Scope

This note records the engine-owned `cl_*` compatibility surface. It does not
claim ownership of game-code CVars, and it does not turn UI string references
into authoritative engine state. Retail-compatible behavior remains available
without removing FnQL's established client extensions.

## Evidence

Observed retail facts in this audit came from the user's legitimate Steam
installation:

- executable: `quakelive_steam.exe`
- file version: `0.1.0.739`
- size: `2,107,904` bytes
- SHA-256: `C926FE9F6C851E00B3B9332E88903AD01F28FDD60454873891C0158F5DED1299`

The executable string inventory was classified against the reconstructed
client registration and behavior notes in QLSRP. QLSRP is behavioral evidence,
not implementation text: FnQL's timing and capture code is an independent,
tested implementation fitted to the existing FnQ3-derived client architecture.

The retail binary exposes these client names:

```text
cl_allowConsoleChat cl_anglespeedkey cl_anonymous cl_autoTimeNudge
cl_avidemo cl_avidemo_latch cl_avidemo_maxtime cl_avidemo_mintime
cl_cdkey cl_currentServerAddress cl_debugMove cl_demoRecordMessage
cl_downloadItem cl_downloadName cl_downloadTime cl_forceavidemo
cl_freelook cl_freezeDemo cl_maxpackets cl_maxPing cl_motd
cl_motdString cl_mouseAccel cl_mouseAccelDebug cl_mouseAccelOffset
cl_mouseAccelPower cl_mouseSensCap cl_nodelta cl_packetdup cl_paused
cl_pitchspeed cl_platform cl_quitOnDemoCompleted cl_run cl_running
cl_serverStatusResendTime cl_shownet cl_showSend cl_showTimeDelta
cl_timeNudge cl_timeout cl_viewAccel cl_yawspeed
```

This is not interpreted as a flat `CL_Init` registration list:

- `cl_cdkey` uses the legacy CD-key storage interface and is not a cvar.
- `cl_currentServerAddress` is published dynamically when connecting.
- `cl_paused` and `cl_running` are owned by qcommon, not the client table.
- `cl_downloadCount` and `cl_downloadSize` are retained, non-authoritative UI
  progress publications documented by QLSRP; they do not appear in this retail
  executable's literal-name inventory.

The source regression test fails if any remaining binary-observed cvar loses an
engine owner.

## Resolved Compatibility Gaps

| Contract | FnQL behavior |
|---|---|
| Console chat | `cl_allowConsoleChat` owns the retail bare-console-chat gate. Existing `con_autoSay` and raw-chat handling remain supported. |
| Console access | `com_allowConsole` (`"1"`, flags `0x80801`) gates the console as retail does: `toggleconsole` works only at 1 (`0x4b49d0`); with the console closed the console key is refused at 2 and needs Ctrl+Alt at 0 (`0x4b7b5e`); an open console always closes. A refused key runs the `` ` `` binding. The retail options menu and settings page both write it. |
| Console height | `con_height` (`"0.5"`, bounded to `[0.1, 1]`, flags `0x81800`) is the fraction of the screen the open console covers (`0x4b480e`). Retail `con_opacity` and `con_background` remain covered by FnQL's `con_backgroundOpacity` and `con_backgroundStyle`. |
| Early userinfo | `cg_autoAction` and `cg_autoHop` are registered with flags `0x80803` beside `cg_predictItems` (`0x4bcbac`, `0x4bcbc0`), so the first userinfo a server sees carries them before cgame has loaded. |
| Console notifications | Retail registers no `con_notifytime`; `Con_DrawNotify` renders only the live chat-entry strip and never overlays general console print. The retained `con.times` / `[skipnotify]` bookkeeping remains intact because it is still present in the retail print pipeline. |
| Chat entry overlay | `Con_DrawNotify` reproduces retail's strip at virtual `(6, chatFieldY - 3, chatFieldPixelWidth - 12, 22)`, its `say:` / `say team:` prompt from virtual `(8, chatFieldY)` at 6 and 11 cells, and its field from the console origin in unscaled 12x24 cells, all in the retail prompt color. Retail hides it for a full-screen menu only, refreshes `chatField.widthInChars` from cgame every frame, and reads the origin and width from cgame exports 17 and 18, which return floats in `ST(0)` rather than integers in `EAX`. |
| Time nudge | `cl_timeNudge` uses the retail `[-20, 0]` bound; `cl_autoTimeNudge` applies the spectator/local-server gates and retained negative half-ping selection. |
| Demo capture | `cl_avidemo`, its latch, minimum time, and maximum time drive deterministic silent screenshot capture and fixed frame timing. This stays separate from FnQL's AVI/video-pipe recorder. |
| Demo lifecycle | `cl_quitOnDemoCompleted` queues a clean quit after the next-demo action; `cl_freezeDemo` behavior remains intact. |
| Recording HUD | Retail `cl_demoRecordMessage` modes are canonical. Existing `cl_drawRecording` configurations migrate and remain a synchronized alias. |
| Platform identity | Read-only `cl_platform=1` publishes the retail Steam-client contract without claiming that remote authorization succeeded. |
| Networking | Retail timeout, packet, delta, resend, and diagnostic controls keep their recovered defaults/bounds while retaining compatible FnQL persistence metadata. |
| Download UI | Retail name/item/time publications and the retained byte counters have stable, inert defaults and continue to be updated by existing download paths. |
| Input | Retail yaw, pitch, run, freelook, mouse-acceleration, sensitivity-cap, and debug controls retain their owners and runtime wiring. |
| Hex cvar integers | Retail computes `cvar->integer` with `sscanf( s, "0x%08x" )` when the string contains `0x` (helper at `0x4cccc0` in `quakelive_steam.exe`) and `atoi` otherwise. The retail cgame reads packed colour cvars such as `cg_enemyUpperColor "0x2a8000FF"` through `vmCvar_t::integer`, so `atoi`'s 0 left forced player models untinted (issue #11). `Cvar_ParseInteger` (`code/qcommon/cvar_integer.h`) takes the hex path for strings that start with `0x` and keeps `atoi` for strings that only contain it later (`1920x1080`), where retail would return 0. |
| Bounded cvars and `com_maxfps "250x"` | Retail validates a bounded cvar by comparing the `atof` prefix of the new string with its minimum and maximum, replacing an out-of-range value with the bound and storing anything else verbatim (QLSRP `Cvar_GetValidatedValueString`). Its integer cache uses the helper above with `strstr`, so `"250x"` (which contains `0x`) gets integer 0 while `atof` reads 250 and passes the cgame's `[30, 250]` bound; QLSRP's frame loop limits only when `com_maxfps->integer > 0`, which is why retail players use `com_maxfps 250x` to lift the 250 cap. FnQL's Quake III validators rejected the string and reset the cvar to 125. `CV_RETAIL_BOUNDED` (`code/qcommon/cvar_retail_bounds.h`) restores retail's check and exact integer parse for the cvars retail bounds: the cgame and qagame bounded register imports and the engine's `com_maxfps`, which keeps FnQL's wider `[0, 1000]` engine range. That range is a deliberate superset and holds while a cgame is loaded: the cgame's `[30, 250]` registration is not applied to `com_maxfps`. Applying it made the cap depend on timing, since the forced range check re-sets an unchanged string and so let a value set before the cgame loaded survive, while any value set in game was cut to 250 (observed headless with both the retail and FnQL-game cgames on 0.1.0.166). Engine-registered `CV_INTEGER` / `CV_FLOAT` cvars keep their stricter checks. |
| Player identity | `name` keeps the retail `UnnamedPlayer` default and is published from the signed-in Steam persona, with `country` registered beside it from the same identity and routed to the replicated config as retail does. Local writes are reverted before userinfo is sent, matching a retail UI that has no rename control and a retail engine that never persists a name. FnQL keeps `name` archived anyway so provider-free sessions retain one; `cl_steamNameLock 0` returns `name` to local management. See [STEAM_PROVIDER.md](STEAM_PROVIDER.md). |

FnQL-only controls such as `cl_autoNudge`, `cl_aviFrameRate`,
`cl_allowDownload`, `cl_mouseAccelStyle`, and `cl_renderer` are deliberate
extensions. They remain available, and retail behavior takes ownership only
when its corresponding retail control is selected. Existing explicit user
values remain subject to the cvar system's normal archive/config lifecycle.
Changed retail defaults affect fresh or reset configurations rather than
silently rewriting config files, while recovered retail bounds still clamp
out-of-contract values during registration.

## Non-Regression Gates

The compatibility surface is checked at four levels:

1. `client_cvar_compat_tests` exercises retail time-nudge boundaries,
   spectator/local behavior, retained auto selection, the preserved FnQL auto
   mode, avidemo latch/start/stop boundaries, and invalid numeric inputs.
2. `client_cvar_compat_source_tests.py` inventories all observed retail names,
   their exceptional owners, every recovered default, important flags/ranges,
   behavior wiring, and representative FnQL extensions.
3. `cvar_integer_tests` pins the retail hex parse for packed colours, its
   eight-digit limit and zero default, the unchanged `atoi` result for
   decimal and embedded-`0x` strings, and the retail-exact parse used by
   `CV_RETAIL_BOUNDED` cvars; `cvar_retail_bounds_tests` pins the retail
   range check and the `com_maxfps "250x"` result.
4. A strict-warning full client build compiles and links every affected client
   translation unit. Runtime probes must use `+set r_fullscreen 0`; x64 probes
   can mount and initialize retail assets but cannot load the retail install's
   x86-only native UI module, so complete retail runtime validation remains a
   Win32 gate.
