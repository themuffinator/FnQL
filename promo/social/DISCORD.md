# Discord announcements

Paste from `out/`; edit `src/` and rebuild with
`python promo/tools/build_copy.py`. The build refuses a message over 2,000
characters (4,000 for the Nitro one).

| File | Where | Notes |
| --- | --- | --- |
| `out/announce-own.discord.md` | Our own server's announcements channel | Fits a regular account's 2,000 characters. Attach `../images/keyart/fnql-keyart-1920x1080.jpg`. Every link is wrapped in `<>` so only the attached image shows |
| `out/showcase.discord.md` | Other communities' showcase, projects or self-promo channels | Short and personal. One link unfurls (the latest release). Post only where self-promotion is allowed; ask a moderator if unsure |
| `out/launch-nitro.discord.md` | A long announcement for servers where we have a Nitro account | Over 2,000 characters, so it needs Nitro's 4,000. Uses headings, a blockquote and `-#` subtext. Only the download link unfurls |

None of them uses role mentions or server-specific emoji, so they paste
anywhere. Add an `@everyone` or role ping by hand in our own server if
wanted.

## Our own server

`release.json`'s `links.discord` still needs a permanent invite; the build
reports it until then. Suggested channels: announcements, general, support,
bugs, screenshots, servers, dev.
