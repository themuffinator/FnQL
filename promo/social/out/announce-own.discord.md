## FnQL 0.1.0.158 is out

The open-source engine for the Quake Live you already own: it joins retail servers, hosts retail players, and keeps your demos, maps and Workshop content working.

**New in this release**
- FnQL-game is on by default: servers host its open-source game module and players get its cgame and UI. FnQL players still join retail servers, and retail clients still join FnQL servers hosted on Windows. `vm_gameProvider retail` (and the cgame and UI equivalents) switches a slot back.
- A tougher dedicated server: hostile downloaded maps, models, images, videos and sounds are refused instead of corrupting memory, and rcon crashes, ghost players and Steam-less ban collisions are fixed.
- `sv_statsJournal` writes every match-stats publication to a JSON-lines file, no libzmq needed.
- The dedicated server builds from source for Linux aarch64, armv7l, ppc64le and ppc64 and moves players exactly as a retail x86 server does.
- No more Windows keyboard-hook stutter, correct 5.1 and 6.1 WAV channel order, and Steam working from install folders with non-ASCII names.

**Download:** <https://github.com/themuffinator/FnQL/releases/latest>
**Release notes:** <https://github.com/themuffinator/FnQL/releases/tag/0.1.0.158-20261116-28e575d7>
-# Windows x86 client, plus a Linux i686 dedicated server with no Steam integration yet. Found a bug? Tell us in the support channel or open an issue with your console log: <https://github.com/themuffinator/FnQL/issues>
