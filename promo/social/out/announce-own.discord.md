## FnQL 0.1.0.166 is out

The open-source engine for the Quake Live you already own: it joins retail servers, hosts retail players, and keeps your demos, maps and Workshop content working.

**New in this release**
- `com_maxfps 250x` works as it does in retail Quake Live: the value is kept and lifts the 250 FPS cap instead of being reset to 125, and other bounded game cvars accept trailing text the way retail does.
- Incoming Steam voice chat plays at retail loudness, about 6 dB above the loudest game sound and independent of `s_volume`. `s_voiceVolume` above 1 raises it further, and `s_volume 0` still silences it.
- `fnql.exe` shows FnQL's own fn emblem as its icon instead of the Quake Live symbol.
- The README and the HTML readme in every package are rewritten for players. The Linux server quick start now sets `sv_serverType 2` and says that the Linux server has no Steam integration yet.
- Releases ship only fully supported targets: the x86_64 packages briefly attached to 0.1.0.158 are withdrawn until Steam, the WebUI and retail modules work there. x86_64 still builds from source.

**Download:** <https://github.com/themuffinator/FnQL/releases/latest>
**Release notes:** <https://github.com/themuffinator/FnQL/releases/tag/0.1.0.166-20261205-3a26655d>
-# Windows x86 client, plus a Linux i686 dedicated server with no Steam integration yet. Found a bug? Tell us in the support channel or open an issue with your console log: <https://github.com/themuffinator/FnQL/issues>
