# FnQL Promotion Plan

Campaign for FnQL's public launch and the releases after it. Owner: project
maintainer. Drafted 2026-11-17; re-planned 2026-12-05, after the first launch
date (2026-11-19) passed without a launch.

## 1. Goals

1. **Players:** get Quake Live players to try FnQL as their everyday client.
2. **Server operators:** get FnQL servers running publicly, so retail and
   FnQL players meet on them.
3. **Contributors and testers:** bring in bug reports, retail-parity
   evidence, renderer testing on varied GPUs, and code contributions.
4. **Credibility:** be known as the careful, compatibility-first Quake Live
   engine, not "another sourceport fork".

## 2. Baseline

| Metric | 2026-11-17 | 2026-12-05 |
| --- | --- | --- |
| FnQL GitHub stars | 18 | 21 |
| FnQL-game GitHub stars | 0 | 1 |
| 0.1.0.158 package downloads | 8 (day 1) | 107 |
| 0.1.0.134 package downloads (lifetime) | 27 | 27 |
| 0.1.0.117 package downloads (lifetime) | 31 | 31 |
| ModDB / Reddit / Steam presence | none | ModDB page live; no Reddit or Steam posts |

0.1.0.158 reached 107 downloads with no promotion at all, which is the
number the campaign has to beat. Re-measure with:

```bash
gh api repos/themuffinator/FnQL/releases --jq ".[0:3][] | .tag_name + \" \" + ([.assets[] | select(.name | test(\"zip|tar\")) | .download_count] | add | tostring)"
```

## 3. Targets (60 days from launch, to 2027-02-15)

| Metric | Target |
| --- | --- |
| GitHub stars (FnQL) | 150+ |
| Package downloads for the launch release | 500+ |
| ModDB watchers | 100+ |
| Public FnQL servers (Windows-hosted, Steam-listed) | 3+ |
| New contributors or regular testers | 5+ |
| Issues with retail-evidence reports | 10+ |

## 4. Audiences and what each one needs to hear

| Audience | Where they are | What they care about | Lead message |
| --- | --- | --- | --- |
| Active QL players | Steam QL hub, r/QuakeLive, QL Discords, pickup communities | Feel, FPS, high refresh, not breaking anything, "will it work on my servers?" | Same game, same servers, better engine |
| Server operators | QL admin Discords, r/QuakeLive, GitHub | Stability, security, Linux hosting, stats, retail clients still joining | Hardened server; retail clients join Windows hosts; stats journal; honest Linux gap |
| Quake veterans and sourceport fans | r/quake, ModDB, Quake3e/ioq3 circles | Lineage, renderers, faithfulness | From id's GPL source to Quake Live, with Quake3e's speed |
| Developers and reverse engineers | GitHub, r/programming, Hacker News, dev Discords | How retail parity is proven | Lockstep harness, zero-divergence gates, clean-room modules |
| Content creators | YouTube, Twitch | Something fresh to show; capture tools | Better visuals, windowless capture, FFmpeg piping |

## 5. Channels and assets

Paste-ready copy is built from each folder's `src/` into its `out/` by
`tools/build_copy.py`; each folder's guide says where and when to post it.

| Channel | Guide | Built copy | Notes |
| --- | --- | --- | --- |
| ModDB | `moddb/PAGE.md`, `FILES.md`, `NEWS.md`, `FEATURES.md`, `MEDIA.md` | `moddb/out/` | Page description, two file pages, launch news, five feature articles, gallery. New pages and articles are moderated; submit the page at least three days before launch |
| Steam | `steam/DISCUSSION.md`, `steam/GUIDE.md` | `steam/out/` | Hub discussion, server post, ten-section guide, all in Steam BBCode |
| Reddit | `reddit/*.md` | `reddit/out/` | Each post as Markdown plus a rich-text page with copy buttons |
| Social | `social/POSTS.md`, `DISCORD.md`, `VIDEO.md` | `social/out/` | X and Bluesky/Mastodon launch threads, eight spotlights, three Discord messages, YouTube |
| Press | `press/FACT_SHEET.md`, `OUTREACH.md` | `press/out/` | Release facts, GitHub release intro, the tech write-up |
| GitHub | repo settings | | Social preview `.github/social-preview.png`; topics |
| All | `images/README.md` | `images/` | Screenshots, comparisons, key art, banners, 4:3 previews, diagrams, cards |

## 6. Timeline

Launch on **Thursday 2026-12-17**, 15:00–18:00 UTC (European evening, US
daytime; the QL community is EU-heavy). Shift the whole table if the launch
release or the ModDB page slips. The holiday weeks after it are good for
players and quiet for press, so press outreach waits for January.

### Phase 0: Prep (Mon 7 – Wed 16 Dec)

- [x] **Cut the launch release from main** (see `RELEASE.md`), then
      `python promo/tools/pin_release.py`, write the new `whats_new` and
      `headlines` in `release.json`, and run `build_copy.py` and
      `compose_promo.py previews cards`. Done 2026-12-05: 0.1.0.166.
- [ ] Create a permanent Discord invite and put it in `release.json` →
      `links.discord`; add a press contact to `links.contact`. The build
      lists every post still waiting for them.
- [ ] Confirm the project homepage URL (`darkmatter-quake.com` is the current
      repo setting) and whether it should carry an FnQL page.
- [ ] GitHub: upload `.github/social-preview.png` in Settings → Social
      preview; check the topics (`quake-live`, `quakelive`, `quake3e`,
      `idtech3`, `sourceport` are set; consider adding `vulkan`, `opengl`,
      `game-engine`).
- [x] **By Mon 14 Dec:** create the ModDB page from `moddb/PAGE.md`; upload
      the gallery from `moddb/MEDIA.md`; mirror the two packages with the
      file pages from `moddb/FILES.md`; queue the launch news as a draft.
      Done 2026-12-05 at https://www.moddb.com/mods/fnql: page, 23 gallery
      images, and (at the maintainer's request) the launch release's file
      pages and news posted the day the release was cut. The page, file
      pages and news were all public the same day.
- [ ] Read the posting rules of r/QuakeLive, r/quake and the Steam QL hub;
      message moderators first where the rules ask for it.
- [ ] Host one Windows FnQL server (`fnql.exe +set sv_serverType 2 +set
      dedicated 2`) for launch weekend and check a retail client can join.
- [ ] Record the trailer (`social/VIDEO.md`) if it is ready; it is not a
      launch blocker.

### Phase 1: Launch (Thu 17 – Sun 20 Dec)

- [ ] **Thu 17:** post `reddit/out/quakelive-launch`; post the Steam
      discussion; send the Discord announcement; post the launch threads.
      The ModDB news is already up (posted with 0.1.0.166 on 2026-12-05):
      link it in a reply. Prepend the "New to
      FnQL?" block to the GitHub release. Reply to every comment for the
      first two hours.
- [ ] **Fri 18:** publish the Steam Guide; publish the ModDB feature
      "Same game, same servers"; add the questions you didn't anticipate to
      `press/FACT_SHEET.md`.
- [ ] **Sat 19 – Sun 20:** weekend play on the launch server. Screenshots
      from it become the next gallery update.

### Phase 2: Second wave (Mon 21 Dec – Fri 15 Jan)

- [ ] **Mon 21 Dec:** `reddit/out/quake-lineage` on r/quake; ModDB feature
      "See them first".
- [ ] **Wed 23 Dec:** the server-operator post (Reddit and Steam); ModDB
      feature "Host it".
- [ ] **Mon 28 Dec:** ModDB feature "Feel the difference".
- [ ] **Mon 4 Jan:** ModDB feature "Frame by frame"; the tech write-up
      (`press/out/tech-writeup.md`) on a blog, then Hacker News and
      r/programming.
- [ ] **From Tue 5 Jan:** send `press/OUTREACH.md` to Quake creators and
      community newsletters, with the press kit.
- [ ] Publish the trailer on YouTube when it exists, then share it as a
      reply in each existing thread rather than as a new post.

### Phase 3: Ongoing (every release)

- [ ] A ModDB news post and file pages per release: re-pin, update
      `whats_new`, rebuild.
- [ ] One spotlight every two weeks from `social/out/spotlights.thread.txt`,
      each with the image its post names, rotating through renderers
      and HDR, mouse input, HRTF audio, player highlighting, the console,
      capture, server hardening and FnQL-game parity.
- [ ] Monthly metrics check against §3.

## 7. Engagement rules

- Be present: the first two hours after any Reddit or Steam post decide its
  reach. Answer questions with specifics and links.
- Don't ask for upvotes, and don't cross-post the same text everywhere. Each
  venue gets its own angle (the posts in this folder already differ).
- Turn every bug report in a thread into a GitHub issue and reply with the
  link. Visible follow-through is the best promotion a young project has.
- Stay out of comparisons that disparage other engines or communities.
  Credit Quake3e, ioquake3 and FnQ3; FnQL is built on them.
- When someone asks about bans, anti-cheat or "is this legal", answer with
  the wording in `MESSAGING.md` (Guardrails) and the FAQ in
  `press/FACT_SHEET.md`.

## 8. Risks and responses

| Risk | Response |
| --- | --- |
| Confusion over affiliation or trademarks | Trademark note on every long-form post; no QL logo in FnQL art |
| "Is this a cheat? Will I get banned?" | It is an engine replacement with Steam auth intact; server operators decide which clients they accept; FnQL never fakes authentication. Don't promise more |
| Name read as crude ("Fappin'") | Lead with FnQL; spell the name out only where the venue tolerates it |
| RTX expectations | Never headline ray tracing; call the RTX module experimental |
| Platform disappointment (Linux/macOS client, 64-bit) | State plainly: Windows x86 client and Linux i686 dedicated server ship; other targets build from source |
| Operators expect retail players on the Linux server | Say up front that it has no Steam yet (not listed, no ticket checks, connect by address) and point to Windows hosting; every post already does |
| A server nobody can join | Every server command carries `sv_serverType 2`; the README's quick start does too since 2026-12-05 |
| Closed-source Steam provider criticism | Be upfront: the engine is GPL-2.0; the Steam bridge is a separate compiled binary |
| Reverse-engineering legal questions in developer venues | Describe FnQL-game as rewritten from observed retail behaviour with no copied code, link its rules, and post no retail disassembly or addresses in promotional material |
| Subreddit self-promotion rules | Read rules first; message moderators before posting if the rules ask for it |
| Launch-day bug reports | Have the issue tracker and the known limitations (`RELEASE.md`) ready; ship a fix release quickly and say so in the threads |

## 9. Measuring

Record weekly:

| Week of | Stars | Release downloads | ModDB watchers | Reddit (votes/comments) | Notes |
| --- | --- | --- | --- | --- | --- |
| 2026-11-16 | 18 | 8 | – | – | baseline |
| 2026-11-30 | 21 | 107 | – | – | no promotion yet |
