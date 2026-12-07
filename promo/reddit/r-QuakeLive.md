# r/QuakeLive: launch post

| | |
| --- | --- |
| **Paste** | `out/quakelive-launch.md` (title on the first line, body after `---`), or open `out/quakelive-launch-richtext.html` and use its Copy buttons for Reddit's Rich Text editor |
| **Source** | `src/quakelive-launch.md`; edit it and run `python promo/tools/build_copy.py`, never edit `out/` |
| **When** | Launch day, 15:00–18:00 UTC (European evening, US daytime) |
| **Flair** | Whatever the sub uses for news or tools; check the flair list |
| **Rules** | Read the sidebar's self-promotion rules first; message the moderators beforehand if they ask for it |

## Format

Reddit's default Rich Text editor shows Markdown literally. Either switch the
editor to Markdown mode and paste `out/quakelive-launch.md`'s body, or paste
from the rich-text page, which puts formatted text on the clipboard.

Recommended: a **gallery post** with these images in this order and these
captions (Reddit allows 180 characters), with the body in the post's body
field, or as the first comment straight away where the sub's image posts
have none.

1. `../images/screenshots/fnql-hiddenfortress-rail.jpg`: "Hidden Fortress
   under Vulkan: a railgun shot cuts across the atrium."
2. `../images/features/fnql-feature-highlight-modes.jpg`: "Optional player
   highlighting: rim light, outline or both, in your own colours. Same frame
   in every panel."
3. `../images/features/fnql-feature-hdr.jpg`: "HDR and bloom on Cure: classic
   SDR on the left, FnQL's HDR pipeline on the right (GLx)."
4. `../images/features/fnql-feature-highlight-team.jpg`: "Team-coloured
   highlighting in a TDM, seen from the blue team."
5. `../images/features/fnql-feature-celshading-closeup.jpg`: "Optional cel
   shading: banded model lighting and outlines. Off on the left."
6. `../images/screenshots/fnql-elder-vk.jpg`: "Elder under Vulkan. Every shot
   here is FnQL, captured with its windowless client."

Every image here is free of Quake Live signage (`../images/README.md`).
Don't swap in the cel-shading, sun-shadows or split highlighting comparisons
on Thunderstruck, or the dynamic-lights one on Campgrounds: each shows a
QUAKE LIVE billboard or banner.

A text post allows the full body in the post itself; image posts get more
reach.

## Other titles

The source uses a neutral title. If you are comfortable posting as the
developer, a first-person one invites questions:

- I've been building a modern, open-source engine for Quake Live: FnQL is out
- FnQL: Quake Live on a modern open-source engine. Same servers, same demos, better everything else

## After posting

Stay in the comments for the first two hours. Turn every bug report into a
GitHub issue and reply with its link.

## Prepared replies

**"Will I get banned / is this a cheat?"**
> FnQL is an engine replacement, not a cheat: no wallhacks, no aim
> assistance. It logs in through Steam's normal session tickets and never
> fakes them. It is unofficial, though, so server admins decide which
> clients they accept.

**"Why not just use the retail client?"**
> If retail works for you, great. FnQL is for people who want Vulkan or HDR,
> high-refresh displays, better audio and a modern console without leaving
> the retail servers and community.

**"Linux / Mac client?"**
> The supported packages are the Windows x86 client and a Linux i686
> dedicated server. Retail's client-side modules and WebUI are Win32-only,
> so a native Linux client can't run the retail game path, and retail ships
> nothing for macOS. Some players run the Windows build under Proton; that
> isn't a validated path yet, so reports are welcome.

**"64-bit?"**
> FnQL builds for x86_64, but those packages are withheld until Steam, the
> WebUI and the retail-equivalent game path work there. Retail's modules
> and WebUI are 32-bit, so the retail game needs a 32-bit process.

**"Ray tracing?"**
> There's an experimental RTX renderer module, but it's not the headline.
> Its native RT path covers a conservative subset of world geometry, and the
> 32-bit driver on our test machine didn't expose the ray-tracing
> extensions. GLx and Vulkan are the renderers to use.

**"What's FnQL-game?"**
> Open-source game modules (server game, client game and UI) rewritten from
> observed retail behaviour. A lockstep harness runs them side by side with
> retail's server module and requires zero divergence before a milestone
> closes. It's the default, and one cvar per module brings back retail's.
> It isn't finished: bots in some modes still part from retail after 20 to
> 40 seconds.

**"Is it open source? What's fnql_steam.dll?"**
> The engine is GPL-2.0. The Windows package also includes a small compiled
> Steam bridge (`fnql_steam.dll`) that isn't open source; it talks to the
> `steam_api.dll` from your own retail install. Without it, FnQL runs in
> non-Steam mode.

**"Can I host a server retail players join?"**
> Yes, on Windows: `fnql.exe +set dedicated 2 +set sv_serverType 2` with the
> bundled Steam provider publishes to the server browser, and that's the
> validated path for retail clients. The Linux server package has no Steam
> integration yet, so players connect to it by address.
