# Zero divergence: testing an open-source Quake Live game module against the original, frame by frame

*For a blog, Hacker News or r/programming. Suggested HN title: "Testing a
clean-room Quake Live game module against the original, frame by frame".
Facts are as of FnQL 0.1.0.166 and FnQL-game
7a6af1d1; sources: FnQL `docs/fnql/SERVER_LOCKSTEP.md`
and `docs/fnql/GAME_MODULES.md`, FnQL-game `README.md`, `docs/PLAN.md` and
`docs/COMPATIBILITY.md`. No retail addresses or disassembly appear here, by
design.*

---

I maintain [FnQL](https://github.com/themuffinator/FnQL), an open-source engine for the Steam
release of Quake Live. It descends from id Software's GPL Quake III source
through ioquake3, Quake3e and FnQ3, and it has one rule: retail compatibility
comes first. FnQL players join retail servers, retail players join FnQL
servers hosted on Windows, and demos, maps and Workshop content keep working.

For most of its life FnQL hosted the retail game modules, the DLLs that hold
Quake Live's actual rules: `qagame` (the server game), `cgame` (the client
game) and `ui`. Since release 0.1.0.166 it runs open-source
replacements by default, from a companion project called
[FnQL-game](https://github.com/themuffinator/FnQL-game). This post is about how we convinced
ourselves that was safe, because the requirement is harsh: a retail Quake Live
client connecting to an FnQL server running FnQL-game must not be able to tell.

## Why "close enough" doesn't exist here

Quake III's architecture splits the work cleanly. The engine owns the wire:
protocol 91's field tables, delta compression, the netchan, snapshots. The
game module owns what the fields *mean*: which integer is which item, what
each configstring holds, how a server command is spelled, and where a player
ends up after one frame of movement.

That second half is where a replacement can go wrong silently. The client
runs its own copy of the movement code to predict your motion and compares
it with what the server says. If our server module moves a player one ulp
differently from retail's, a retail client sees a prediction error every
frame. If an item index is off by one, the retail client draws the wrong
pickup. Nobody files a bug saying "the 17th configstring has a different key
order"; they just say the game feels wrong.

So the target isn't "plays like Quake Live". It's "produces the same bytes as
the retail module, given the same inputs", and every milestone in FnQL-game's
plan closes on gates that check exactly that.

## The rig: a dedicated server that runs like a pure function

The core tool is a mode in FnQL's dedicated server called `sv_lockstep`. It
is engine tooling, off by default, and it can only be enabled from the command
line of a dedicated server; every hook it adds is a guarded call that does
nothing while it's off.

When it's on, the server stops behaving like a game server and starts
behaving like a function from (map, seed, script, module) to a recording:

- **No sleeping, virtual time.** `Com_Frame` never waits. A virtual clock
  starts at a fixed value and advances exactly one server frame per step:
  25 ms at Quake Live's default `sv_fps 40`. `timescale` and `fixedtime` don't
  apply.
- **Pinned entropy.** Everything the game can ask the engine for that would
  otherwise vary is derived from one seed: the game's random seed at init, the
  engine's `rand()` seed and checksum feed, the millisecond clock, the
  real-time date (it's always early 2026 inside the rig), the match GUID, server
  IDs and map-pool draws.
- **Scripted players.** A scenario declares clients that are ordinary,
  non-bot players to the game but have no network channel at all. The script
  says what each does, frame by frame.

A scenario looks like this:

```
fnql-lockstep 1
client alpha name Alpha cg_autoHop 1
client bravo name Bravo
clientcmd 1 alpha team f
clientcmd 1 bravo team f
at 0   alpha weapon=2
at 20  alpha forward=127
at 60  alpha right=127 dyaw=1.5
at 150 alpha buttons=attack
```

Every frame, the server records what a client could observe: each scripted
player's `playerState_t`, every linked, client-visible entity that changed
(as raw `entityState_t`), every configstring change, every reliable server
command the game issued, and, optionally, two more channels. One records the
answers to the game module's query exports (can client A see client B,
should voice be suppressed, are they enemies, who's an admin, what's the
score), which the engine uses for snapshot culling and voice relay. The other
records the module's Steam statistic and achievement calls along with the
engine's answers.

Then you run the same scenario twice, once with the retail `qagame` and once
with FnQL-game's, and diff the recordings frame by frame. The output is the
first frame where they part and which field differs. The goal is that there
isn't one.

### What the engine can't pin

Some nondeterminism is out of the engine's reach, and the rig is explicit
about it rather than pretending:

- A module can read the wall clock itself. The retail server module stores
  the C runtime's time in a serverinfo key at level start, so the differ
  compares that one key by shape (decimal digits) only.
- Flood protection measures real time, so the runner turns it off; otherwise a
  burst of scripted commands could be dropped on one run and not the other.
- Real network clients could still connect, so lockstep runs use only
  scripted clients and bots.
- Scripted clients hold no Steam ticket. With platform authentication
  available, the retail server module's connect-time auth query would be
  answered from a session they don't have, so the harness runs without the
  Steam provider. It's the one place in the project where Steam is off, and
  we don't synthesize a ticket to get around it.

### Trusting the differ

A differential that never fails proves nothing. Two controls keep it honest.

The **self-check** runs the retail module against itself. On the first
scenario (Campgrounds FFA, two scripted players, 400 frames) two retail runs
produced identical recordings apart from that wall-clock key. If retail
can't match retail, the rig is broken, not the module.

The **negative control** runs a bot match past a frame where FnQL-game is
known to differ from retail, and that test must *fail*. If it ever passes,
the gate has gone blind.

## What it found

The first differential failed on frame 0. Retail puts a freshly connected
player on the spectator team; the Quake III code we started from spawned
them straight into the game. That set the tone: every assumption inherited
from Quake III had to be checked.

**Floating point.** Movement turned out to be the strictest part. The retail
module does its arithmetic in x87 registers at double precision and rounds
only where it stores to memory. To match it bit for bit, FnQL-game's
movement code writes every expression in double, in retail's operation
order, with retail-shaped versions of the vector helpers. GCC and Clang
builds use `-ffp-contract=off` so the compiler can't fuse a multiply and add
into an FMA, plus SSE math on x86. SSE2 and x87 builds both match.

**π.** Our shared header defined `M_PI` only if nothing else had. On Linux,
glibc's `math.h` had already defined it as a double, while Windows builds,
and retail, used the single-precision literal. The difference was enough to
move sine-driven platforms, angle conversions and weapon spread on Linux
servers. It showed up when we ran a recorded movement corpus on every target
architecture, and the fix shipped in 0.1.0.166.

**Bots, which are mostly about language.** In Capture the Flag, FnQL-game's
bots fought as if it were deathmatch. One cause: Quake Live prefixes chat text
with a two-digit client number, and retail's bots strip it before parsing a
teammate's order. Ours didn't, so they never understood an order. In Clan
Arena, where there are no items to roam between, retail's bots hunt the
nearest enemy; the Quake III bot code just stood at its spawn until an enemy
wandered into view. A two-a-side bot match went from one kill in five minutes
to two rounds in 47 seconds; retail's bots play the same match in 46.

**Randomness.** When two runs part because their random streams diverged,
you want to know where. On Windows the rig can log every `rand()` the game
module draws from the shared C runtime, with the frame and the caller's offset
inside the module, so a divergence can be traced to the first draw that
differs.

## Beyond the server

The server differential is gate G3 in FnQL-game's plan. It sits among
others:

- **G3a, movement lockstep.** The retail module's movement function and
  FnQL-game's run the same scripted and fuzzed input streams in one process;
  every output field must match bit for bit. At its milestone that was 54
  scenarios and 45,710 frames: strafe jumping in both Quake Live movement
  styles, stairs, ramps, slopes, ice, water, ladders, flight, the grapple,
  weapons, powerups, death, spectating, intermission and fuzzed state.
- **G3c, every architecture.** The retail movement output, recorded once,
  must be reproduced bit for bit by FnQL-game built for each enabled target,
  including Linux aarch64, armv7l, ppc64le and big-endian ppc64, which run
  under qemu-user.
- **G4, prediction.** The retail cgame must predict FnQL-game's server with
  zero prediction errors on stock maps, and FnQL-game's cgame must predict
  both retail and FnQL-game servers with zero misses.
- **G4v, pixels.** A recorded bot match is replayed under `timedemo` through
  the retail cgame and FnQL-game's, and twelve gameplay frames plus the
  scoreboard are compared pixel by pixel in FFA, TDM, Clan Arena and CTF.
  Retail against itself is pixel-identical, so any difference is ours.
- **G5, interop.** Real joins in every pairing that matters: retail and
  FnQL clients against retail and FnQL servers, pure and unpure, with and
  without FnQL-game's client package. The retail Steam client itself joined a
  Windows-hosted FnQL server running FnQL-game on Campgrounds with
  `sv_pure 1` and stayed in the game.

FnQL flipped its defaults to FnQL-game only after these passed. On that
release's gates, the server differential, match-flow, bot and interop-play
suites passed 170 of 171 tests; the 171st was the negative control, failing
as designed. Even then the default is `auto`: FnQL loads an FnQL-game module
only if it declares retail wire parity, and falls back to retail otherwise.
One cvar per slot (`vm_gameProvider`, `vm_cgameProvider`, `vm_uiProvider`)
goes back to retail.

## Honest about purity, too

There's a social version of the same problem. A pure server checks which
package a client's cgame came from, and retail clients report the package
holding the retail cgame. An FnQL client running FnQL-game's cgame could
simply report the retail checksum and nobody would know. It doesn't. It
keeps FnQL-game's cgame only on a pure FnQL server that explicitly lists
FnQL-game's client package, and reports that package. Everywhere else,
retail servers included, it loads the retail cgame. The rule in both
repositories is "no synthesized success": authorization, purity and
capability answers reflect what actually ran.

## What's still open

Bots. Bots-only differentials now hold FnQL-game's bots to retail's frame by
frame for a full minute (2,400 frames) in Duel, TDM and Domination. Other
modes are gated up to the frame where they still part: Harvester, instagib
FFA, Attack and Defend and CTF after 20 to 40 seconds, for reasons not yet
traced, and Freeze Tag after about nine, where a thawed player's respawn event
expires one frame early.

Clan Arena and Red Rover part within about two seconds, and FFA after about
28, and those we can't fix. When botlib's movement call fails, or needs no
direction, it leaves the result's direction field untouched, and retail's
bot code then reads whatever was left on its stack. In Attack and Defend,
621 of 624 failed moves left an address-like value there. FnQL-game
substitutes a fixed direction and documents it; reproducing another
program's uninitialised stack isn't a goal.

Also open: the training tour's bots, a few cgame cvars, and measured
differences in bot weapon choice. It's all in the public plan.

## What I'd tell anyone doing this

- **Make the system deterministic before you test it.** Most of the work
  was in the engine: pinning every clock and seed the game can reach,
  then documenting what still can't be pinned.
- **Record observables, not internals.** The recording holds what a client
  could see, the answers the engine gets back, and calls the game makes into
  the platform. That's the contract that matters.
- **Gate the gates.** A self-check and a negative control cost almost
  nothing and stop a differ from silently going blind.
- **Write down every difference you can't fix.** The stack-residue case is
  in the plan with its counts, so nobody rediscovers it as a regression.

The code is all open: FnQL is GPL-2.0, and FnQL-game's own code is
GPL-2.0-or-later, on a baseq3a baseline (by ec-, also the author of
Quake3e) that keeps id Software's Quake III game-source licence. FnQL-game's
behaviour is rewritten from evidence about the retail game, never ported line
by line; its evidence rules are in its plan.

- FnQL: https://github.com/themuffinator/FnQL
- FnQL-game: https://github.com/themuffinator/FnQL-game
- The lockstep mode: https://github.com/themuffinator/FnQL/blob/main/docs/fnql/SERVER_LOCKSTEP.md
- FnQL-game's plan and gate results: https://github.com/themuffinator/FnQL-game/blob/main/docs/PLAN.md

*FnQL is an independent project and is not affiliated with, endorsed by, or
sponsored by id Software, Bethesda, ZeniMax Media, or Valve. Quake, Quake III
Arena, and Quake Live are trademarks of their respective owners. A legitimate
Steam copy of Quake Live is required; FnQL ships no retail game content.*
