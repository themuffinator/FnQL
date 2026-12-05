#!/usr/bin/env python3
"""Draw FnQL's campaign graphics from the committed screenshots.

    python promo/tools/compose_promo.py            # draw everything
    python promo/tools/compose_promo.py previews   # one group: header,
                                                   # logo, previews,
                                                   # diagrams, cards, square

Writes into promo/images/:

  banners/fnql-moddb-header-950x150.jpg   ModDB profile header, the size ModDB
                                          shows it. No text: ModDB draws the
                                          page title over its lower left,
                                          which is kept dark.
  banners/fnql-moddb-logo-1280x960.jpg    ModDB profile logo, the 4:3 image
                                          shown when browsing mods. No
                                          version, so it outlives releases.
  previews/fnql-release-preview-1280x960.jpg
                                          4:3 preview for the ModDB file pages
                                          and news post, with the version from
                                          release.json on its plate.
  previews/fnql-article-<slug>-1280x960.jpg
                                          4:3 previews for the feature articles.
  diagrams/fnql-*.png                     1600x900 diagrams for ModDB's 620 px
                                          article embeds: every label is at
                                          least 32 px, about 12 px on the page.
  cards/fnql-spotlight-<theme>-1600x900.jpg
                                          Feature-spotlight cards for social.
  cards/fnql-whats-new-1600x900.jpg       The release's headlines from
                                          release.json.
  banners/fnql-square-1080.jpg            Square identity image.

Sources are the screenshots in promo/images/screenshots (rendered by FnQL;
see images/README.md). Only shots in LOGO_FREE are used: several retail maps
carry Quake Live signage (Almost Lost, Campgrounds, Furious Heights, Japanese
Castles, Lost World, Thunderstruck), and FnQL art never shows the Quake Live
logo. Needs Pillow and the fonts compose_art.py uses, plus
Consolas for console text (FNQL_FONTS_DIR overrides the Windows fonts folder).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compose_art import (  # noqa: E402  (shared look with the key art)
    BRIGHT, FONTS, HEAD, ICON, LOGO, RED, SUB, WHITE,
    bottom_fade, cover, darken, grade, mesh, paste_logo, side_fade, stripes, text,
)

PROMO = Path(__file__).resolve().parents[1]
IMAGES = PROMO / "images"
SHOTS = IMAGES / "screenshots"
BOLD = str(FONTS / "Montserrat-ExtraBold.ttf")
MONO = str(FONTS / "consola.ttf")

INK = (13, 14, 17)
PANEL = (27, 29, 35)
PANEL_EDGE = (58, 61, 70)
GREY = (184, 186, 194)
DIM = (128, 131, 140)
GOOD = (88, 196, 120)

# Screenshots with no Quake Live signage in frame. The others are fine in the
# gallery, as untouched captures of the retail maps, but not behind FnQL art.
# Thunderstruck (fnql-thunderstruck-action.jpg, fnql-highlight.jpg) has a
# QUAKE LIVE billboard on the courtyard's far wall, small but readable.
LOGO_FREE = {
    "fnql-cure-glx.jpg", "fnql-cure-vk.jpg", "fnql-elder-vk.jpg",
    "fnql-hiddenfortress-rail.jpg", "fnql-overkill-glx.jpg",
}
# The four distinct scenes (the two Cure shots share one view).
COLLAGE = ["fnql-hiddenfortress-rail.jpg", "fnql-cure-glx.jpg",
           "fnql-elder-vk.jpg", "fnql-overkill-glx.jpg"]

ARTICLES = {
    # slug: (screenshot, focus, plate lines, kicker)
    "same-game-same-servers": ("fnql-cure-vk.jpg", (0.5, 0.5), ["SAME GAME,", "SAME SERVERS"], "COMPATIBILITY"),
    "proving-parity": ("fnql-overkill-glx.jpg", (0.5, 0.5), ["FRAME", "BY FRAME"], "UNDER THE HOOD"),
    "see-them-first": ("fnql-cure-glx.jpg", (0.4, 0.5), ["SEE THEM", "FIRST"], "VISUALS"),
    "feel": ("fnql-hiddenfortress-rail.jpg", (0.55, 0.5), ["FEEL THE", "DIFFERENCE"], "INPUT · AUDIO · DISPLAY"),
    "host-it": ("fnql-elder-vk.jpg", (0.6, 0.5), ["HOST", "IT"], "SERVER OPERATORS"),
}

SPOTLIGHTS = {
    # theme: (screenshot, focus, headline lines, detail line, command line)
    "renderers": ("fnql-cure-glx.jpg", (0.5, 0.5), ["TWO RENDERERS.", "YOUR LOOK."],
                  "GLx and Vulkan, with optional HDR, MSAA, supersampling and bloom", "cl_renderer glx   |   cl_renderer vk"),
    "mouse": ("fnql-hiddenfortress-rail.jpg", (0.55, 0.5), ["YOUR AIM,", "UNTOUCHED."],
              "Raw input with Quake Live's own CPI scaling and acceleration maths", None),
    "audio": ("fnql-cure-vk.jpg", (0.5, 0.5), ["HEAR WHERE", "THEY ARE."],
              "OpenAL with HRTF headphone positioning, surround and occlusion", None),
    "highlighting": ("fnql-hiddenfortress-rail.jpg", (0.6, 0.5), ["SEE THEM", "FIRST."],
                     "Rim light, outline or both, in your own enemy and team colours", "cl_playerHighlight 3"),
    "console": ("fnql-overkill-glx.jpg", (0.5, 0.5), ["A BETTER", "CONSOLE."],
                "Scalable TTF text, live completion, clipboard and mouse selection", None),
    "capture": ("@collage", (0.5, 0.5), ["SHOOT IT", "AT ANY SIZE."],
                "Screenshots at any resolution, cubemaps, FFmpeg video piping", None),
    "server": ("fnql-elder-vk.jpg", (0.5, 0.5), ["A SERVER", "THAT SAYS NO."],
               "Hostile downloads refused, rcon crashes fixed, identities kept apart", None),
    "fnql-game": ("fnql-elder-vk.jpg", (0.35, 0.5), ["OPEN MODULES,", "ZERO DIVERGENCE."],
                  "FnQL-game is held to retail frame by frame in a lockstep harness", None),
}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def shot(name: str) -> Image.Image:
    if name == "@collage":
        return collage()
    if name not in LOGO_FREE:
        sys.exit(f"{name} shows Quake Live signage; pick a shot from LOGO_FREE")
    return Image.open(SHOTS / name).convert("RGB")


def collage(w: int = 1920, h: int = 1080, cols: int = 2, gap: int = 10) -> Image.Image:
    """A 2x2 contact sheet of logo-free shots, for the capture card."""
    rows = (len(COLLAGE) + cols - 1) // cols
    cw, ch = (w - gap * (cols + 1)) // cols, (h - gap * (rows + 1)) // rows
    im = Image.new("RGB", (w, h), (10, 10, 12))
    for i, name in enumerate(COLLAGE):
        x = gap + (i % cols) * (cw + gap)
        y = gap + (i // cols) * (ch + gap)
        im.paste(cover(shot(name), cw, ch), (x, y))
    return im


def release() -> dict:
    return json.loads((PROMO / "release.json").read_text(encoding="utf-8"))


def save(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".png":
        im.save(path, optimize=True)
    else:
        im.convert("RGB").save(path, quality=92, subsampling=0)
    print(f"wrote {path.relative_to(PROMO).as_posix()} ({im.width}x{im.height})")


def paste_icon(im: Image.Image, size: int, xy: tuple[int, int]) -> None:
    icon = ICON.resize((size, size), Image.LANCZOS)
    im.paste(icon, xy, icon)


def wrap(draw: ImageDraw.ImageDraw, words: str, f, width: int) -> list[str]:
    lines, line = [], ""
    for word in words.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=f) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def disclaimer(im: Image.Image, size: int) -> None:
    d = ImageDraw.Draw(im, "RGBA")
    f = font(SUB, size)
    s = "Unofficial. Not affiliated with id Software, Bethesda or Valve. Requires Quake Live on Steam."
    w = d.textlength(s, font=f)
    x1, y1 = im.width - size * 1.2, im.height - size * 0.6
    d.rectangle([x1 - w - size * 1.6, y1 - size * 1.9, im.width, im.height], fill=(0, 0, 0, 175))
    text(im, (im.width - size * 2, im.height - size * 1.4),
         "Unofficial. Not affiliated with id Software, Bethesda or Valve. Requires Quake Live on Steam.",
         size, font=SUB, fill=(160, 160, 165), anchor="rs", shadow=False)


# --------------------------------------------------------------------------
# ModDB header, previews, square


def moddb_header() -> None:
    w, h = 950, 150
    im = grade(cover(shot("fnql-overkill-glx.jpg"), w, h, (0.5, 0.42)))
    im = darken(im, side_fade(w, h, 0.25, 0.75, 225))
    im = darken(im, bottom_fade(w, h, 0.55, 120))
    stripes(im, w - 120, 12, n=3, slant=-h * 0.32)
    save(im, IMAGES / "banners" / "fnql-moddb-header-950x150.jpg")


def plate(im: Image.Image, lines: list[str], kicker: str, y_bottom: int, size: int, x: int = 72) -> None:
    """Bottom-left title plate: a red kicker bar, then the title lines."""
    d = ImageDraw.Draw(im, "RGBA")
    f = font(HEAD, size)
    line_h = int(size * 1.02)
    top = y_bottom - line_h * len(lines)
    kf = font(SUB, max(24, size // 3))
    kw = d.textlength(kicker, font=kf) + 36
    kh = int(kf.size * 1.6)
    d.polygon([(x, top - kh - 18), (x + kw + 14, top - kh - 18), (x + kw, top - 18), (x - 14, top - 18)], fill=RED + (255,))
    d.text((x + 10, top - 18 - kh / 2), kicker, font=kf, fill=WHITE, anchor="lm")
    for i, line in enumerate(lines):
        text(im, (x, top + i * line_h), line, size, fill=WHITE if i == 0 else BRIGHT)


def preview_frame(bg: Image.Image, focus) -> Image.Image:
    w, h = 1280, 960
    im = grade(cover(bg, w, h, focus))
    im = darken(im, bottom_fade(w, h, 0.62, 235))
    im = darken(im, side_fade(w, h, 0.0, 0.55, 120))
    stripes(im, w - 170, 26, n=3, slant=-h * 0.2)
    return im


def release_preview() -> None:
    rel = release()["release"]
    im = preview_frame(shot("fnql-hiddenfortress-rail.jpg"), (0.6, 0.5))
    paste_logo(im, 470, (64, 56))
    plate(im, ["RELEASE", rel["version"]], "FREE · OPEN SOURCE", 820, 118)
    text(im, (76, 872), "THE ENGINE FOR THE QUAKE LIVE YOU OWN ON STEAM", 30, font=SUB, fill=(225, 225, 230), spacing=3)
    disclaimer(im, 15)
    save(im, IMAGES / "previews" / "fnql-release-preview-1280x960.jpg")


def moddb_logo() -> None:
    """ModDB's 4:3 profile logo: the wordmark large enough to read as a
    listing thumbnail, and the tagline under it."""
    w, h = 1280, 960
    im = preview_frame(shot("fnql-hiddenfortress-rail.jpg"), (0.6, 0.5))
    size, gap = 62, 76
    y = h - 96 - size - gap          # top of the first tagline line
    lw = 700
    lh = round(LOGO.height * lw / LOGO.width)
    paste_logo(im, lw, (68, y - 40 - lh))
    text(im, (82, y), "THE QUAKE LIVE YOU OWN.", size, fill=WHITE)
    text(im, (82, y + gap), "REBUILT ENGINE.", size, fill=BRIGHT)
    disclaimer(im, 15)
    save(im, IMAGES / "banners" / "fnql-moddb-logo-1280x960.jpg")


def lockstep_strip(im: Image.Image, x: int, y: int, cells: int, cell: int) -> None:
    """Two matching rows of frame cells, a picture of 'zero divergence'."""
    d = ImageDraw.Draw(im, "RGBA")
    lf = font(SUB, 26)
    for row, label in enumerate(("RETAIL", "FNQL-GAME")):
        yy = y + row * (cell + 14)
        d.text((x, yy + cell / 2), label, font=lf, fill=(230, 230, 235), anchor="lm")
        for i in range(cells):
            cx = x + 170 + i * (cell + 8)
            shade = 90 + (i * 37) % 120
            d.rectangle([cx, yy, cx + cell, yy + cell], fill=(shade, shade // 3, shade // 4, 235), outline=(255, 255, 255, 70))
    end = x + 170 + cells * (cell + 8) + 10
    d.text((end, y + cell + 7), "= 0", font=font(BOLD, 44), fill=GOOD, anchor="lm")


def article_previews() -> None:
    for slug, (name, focus, lines, kicker) in ARTICLES.items():
        im = preview_frame(shot(name), focus)
        paste_icon(im, 112, (1280 - 112 - 56, 48))
        text(im, (64, 92), "FnQL", 54, font=BOLD, fill=WHITE)
        if slug == "proving-parity":
            lockstep_strip(im, 72, 372, 14, 44)
        plate(im, lines, kicker, 860, 128)
        disclaimer(im, 15)
        save(im, IMAGES / "previews" / f"fnql-article-{slug}-1280x960.jpg")


def square() -> None:
    w = 1080
    im = grade(cover(shot("fnql-hiddenfortress-rail.jpg"), w, w, (0.62, 0.5)))
    im = darken(im, bottom_fade(w, w, 0.6, 230))
    im = darken(im, side_fade(w, w, 0.0, 0.5, 110))
    stripes(im, w - 150, 24, n=3, slant=-w * 0.18)
    paste_logo(im, 560, (64, 600))
    text(im, (76, 940), "THE QUAKE LIVE YOU OWN. REBUILT ENGINE.", 34, font=SUB, fill=(230, 230, 235), spacing=2)
    save(im, IMAGES / "banners" / "fnql-square-1080.jpg")


# --------------------------------------------------------------------------
# Diagrams


def calm_centre(w: int, h: int, strength: int = 200) -> Image.Image:
    """Radial mask, strongest in the middle: retail QL's menus fade their
    mesh into a smooth dark centre, which also keeps text clean."""
    small = Image.new("L", (64, 36))
    for y in range(36):
        for x in range(64):
            dx, dy = (x - 31.5) / 32, (y - 17.5) / 18
            r = min(1.0, (dx * dx + dy * dy) ** 0.5)
            small.putpixel((x, y), int(strength * (1 - r) ** 1.3))
    return small.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))


def canvas(w: int = 1600, h: int = 900) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = mesh(w, h, pitch=9)
    im = Image.composite(Image.new("RGB", (w, h), INK), im, calm_centre(w, h, 215))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, w, 10], fill=RED)
    return im, d


def title(d: ImageDraw.ImageDraw, s: str, sub: str | None = None) -> None:
    d.text((64, 52), s, font=font(BOLD, 52), fill=WHITE)
    if sub:
        d.text((66, 120), sub, font=font(SUB, 32), fill=GREY)


def box(d, xy, label, sub=None, accent=RED, fill=PANEL, label_size=36, sub_size=32, align="center", tick=False):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, 14, fill=fill, outline=PANEL_EDGE, width=2)
    d.rectangle([x0, y0 + 12, x0 + 8, y1 - 12], fill=accent)
    lf, sf = font(BOLD, label_size), font(SUB, sub_size)
    lines = [(label, lf, WHITE)]
    if sub:
        for line in wrap(d, sub, sf, x1 - x0 - 48):
            lines.append((line, sf, GREY))
    heights = [int(f.size * 1.25) for _, f, _ in lines]
    y = (y0 + y1) / 2 - sum(heights) / 2
    for n, ((s, f, c), lh) in enumerate(zip(lines, heights)):
        cx, cy = (x0 + x1) / 2 + 4, y + lh / 2
        if n == 0 and tick:
            # Neither Montserrat nor Bahnschrift has U+2713, so draw the tick.
            tw = d.textlength(s, font=f)
            tx = (cx - tw / 2 - 30) if align == "center" else x0 + 32
            u = f.size * 0.45
            d.line([(tx - u, cy), (tx - u * 0.45, cy + u * 0.6), (tx + u * 0.6, cy - u * 0.7)], fill=accent, width=max(4, f.size // 8), joint="curve")
            cx += 30 if align == "center" else 0
        if align == "center":
            d.text((cx, cy), s, font=f, fill=c, anchor="mm")
        else:
            d.text((x0 + 32 + (u * 2 if n == 0 and tick else 0), cy), s, font=f, fill=c, anchor="lm")
        y += lh


def arrow(d, a, b, color=GREY, width=5, dashed=False, head=18):
    import math
    (x0, y0), (x1, y1) = a, b
    ang = math.atan2(y1 - y0, x1 - x0)
    ex, ey = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    if dashed:
        length = math.hypot(ex - x0, ey - y0)
        steps = int(length // 22)
        for i in range(0, steps, 2):
            t0, t1 = i / steps, min(1, (i + 1) / steps)
            d.line([(x0 + (ex - x0) * t0, y0 + (ey - y0) * t0), (x0 + (ex - x0) * t1, y0 + (ey - y0) * t1)], fill=color, width=width)
    else:
        d.line([(x0, y0), (ex, ey)], fill=color, width=width)
    left = (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    right = (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
    d.polygon([(x1, y1), left, right], fill=color)


def lineage() -> None:
    im, d = canvas()
    title(d, "Where FnQL comes from", "Each step is open source, and FnQL credits every one")
    y0, y1 = 250, 420
    nodes = [
        ("Quake III", "id Software's GPL source"),
        ("ioquake3", "community upkeep"),
        ("Quake3e", "speed and renderers"),
        ("FnQ3", "modernized engine"),
        ("FnQL", "for Quake Live"),
    ]
    w, gap, x = 262, 48, 64
    centers = []
    for i, (label, sub) in enumerate(nodes):
        last = i == len(nodes) - 1
        box(d, (x, y0, x + w, y1), label, sub, accent=BRIGHT if last else RED,
            fill=(52, 20, 22) if last else PANEL, label_size=40)
        centers.append((x, x + w))
        if not last:
            arrow(d, (x + w + 6, (y0 + y1) / 2), (x + w + gap - 6, (y0 + y1) / 2))
        x += w + gap
    fx0, fx1 = centers[-1]
    gx0, gy0 = 64 + (w + gap) * 2, 560
    box(d, (gx0, gy0, gx0 + w + gap + w, gy0 + 150), "baseq3a", "Quake III 1.32 game code", label_size=38)
    box(d, (fx0, gy0, fx1, gy0 + 150), "FnQL-game", "open game modules", accent=BRIGHT, label_size=34)
    arrow(d, (gx0 + 2 * w + gap + 6, gy0 + 75), (fx0 - 6, gy0 + 75))
    arrow(d, ((fx0 + fx1) / 2, gy0 - 6), ((fx0 + fx1) / 2, y1 + 8))
    d.text(((fx0 + fx1) / 2 - 18, (y1 + gy0) / 2), "ships with", font=font(SUB, 32), fill=GREY, anchor="rm")
    tx0 = 64
    box(d, (tx0, gy0, tx0 + w + gap + w - 120, gy0 + 150), "Quake Live", "on Steam: the target", accent=DIM, label_size=38)
    d.text((tx0, gy0 + 190), "FnQL loads your own retail install. It ships no retail content.", font=font(SUB, 32), fill=GREY)
    save(im, IMAGES / "diagrams" / "fnql-lineage.png")


def interop() -> None:
    im, d = canvas()
    title(d, "Who plays with whom", "Protocol 91 both ways. What each client runs, by server")
    cx0, cw, ch = 400, 560, 250
    heads = ["Retail server", "FnQL server on Windows"]
    rows = ["FnQL client", "Retail client"]
    cells = [
        [("Joins", "Loads the retail cgame and UI, as a pure retail server expects"),
         ("Joins", "Runs FnQL-game's cgame and UI from fnql_game_client.pk3")],
        [("Retail as usual", "Nothing changes"),
         ("Joins", "Gets exactly what a retail server would send")],
    ]
    for j, head in enumerate(heads):
        x = cx0 + j * (cw + 32)
        d.text((x + cw / 2, 200), head, font=font(BOLD, 38), fill=WHITE, anchor="mm")
    for i, row in enumerate(rows):
        y = 240 + i * (ch + 28)
        d.text((360, y + ch / 2), row, font=font(BOLD, 38), fill=WHITE, anchor="rm")
        for j in range(2):
            x = cx0 + j * (cw + 32)
            label, sub = cells[i][j]
            accent = DIM if (i, j) == (1, 0) else GOOD
            box(d, (x, y, x + cw, y + ch), label, sub, accent=accent, label_size=40,
                sub_size=32, tick=accent == GOOD)
    note = ("Linux FnQL server: no Steam yet, so it is not in Steam's server browser and does not check tickets. "
            "Players connect by address. Retail-client joins are validated on Windows hosts.")
    y = 800
    for line in wrap(d, note, font(SUB, 32), 1470):
        d.text((64, y), line, font=font(SUB, 32), fill=GREY)
        y += 40
    save(im, IMAGES / "diagrams" / "fnql-interop.png")


def lockstep() -> None:
    im, d = canvas()
    title(d, "How FnQL-game is held to retail", "One scripted match, run twice, compared frame by frame")
    box(d, (64, 230, 520, 520), "sv_lockstep", "one map, one seed, one script, a virtual clock: 25 ms per frame", label_size=40)
    runs = [("Run A", "retail game module"), ("Run B", "FnQL-game module")]
    for i, (label, sub) in enumerate(runs):
        y = 230 + i * 160
        box(d, (620, y, 1000, y + 130), label, sub, accent=DIM if i == 0 else BRIGHT, label_size=38)
        arrow(d, (526, 375), (612, y + 65))
        arrow(d, (1006, y + 65), (1086, 375))
    box(d, (1094, 270, 1536, 480), "Differ", "first frame that differs, and which field", label_size=40)
    rec = ("Each frame records player state, changed entities, configstrings, server commands, "
           "visibility and hearing answers, and Steam stat calls")
    y = 580
    for line in wrap(d, rec, font(SUB, 32), 1470):
        d.text((64, y), line, font=font(SUB, 32), fill=GREY)
        y += 42
    d.rounded_rectangle([64, 700, 1536, 830], 14, fill=(20, 44, 30), outline=GOOD, width=2)
    d.text((100, 765), "Goal: zero divergence", font=font(BOLD, 40), fill=GOOD, anchor="lm")
    d.text((700, 745), "Self-check: retail against itself must match", font=font(SUB, 32), fill=GREY, anchor="lm")
    d.text((700, 790), "Negative control: a known difference must fail", font=font(SUB, 32), fill=GREY, anchor="lm")
    save(im, IMAGES / "diagrams" / "fnql-lockstep.png")


# --------------------------------------------------------------------------
# Cards


def card_frame(name: str, focus) -> Image.Image:
    w, h = 1600, 900
    im = grade(cover(shot(name), w, h, focus))
    im = darken(im, side_fade(w, h, 0.05, 0.72, 232))
    im = darken(im, bottom_fade(w, h, 0.3, 140))
    stripes(im, w - 190, 28, n=3, slant=-h * 0.22)
    return im


def spotlight_cards() -> None:
    for theme, (name, focus, lines, detail, command) in SPOTLIGHTS.items():
        im = card_frame(name, focus)
        d = ImageDraw.Draw(im, "RGBA")
        paste_icon(im, 96, (72, 64))
        d.text((188, 112), "FnQL SPOTLIGHT", font=font(SUB, 34), fill=(230, 230, 235), anchor="lm")
        y = 300
        for i, line in enumerate(lines):
            text(im, (72, y), line, 104, fill=WHITE if i == 0 else BRIGHT)
            y += 112
        y += 30
        for line in wrap(d, detail, font(SUB, 40), 900):
            text(im, (76, y), line, 40, font=SUB, fill=(230, 230, 235))
            y += 52
        if command:
            y += 24
            cf = font(MONO, 36)
            tw = d.textlength(command, font=cf)
            d.rounded_rectangle([72, y, 72 + tw + 48, y + 64], 10, fill=(0, 0, 0, 170), outline=(255, 255, 255, 60))
            d.text((96, y + 32), command, font=cf, fill=WHITE, anchor="lm")
        text(im, (76, 900 - 64), "github.com/themuffinator/FnQL", 30, font=SUB, fill=(200, 200, 205), spacing=2)
        disclaimer(im, 16)
        save(im, IMAGES / "cards" / f"fnql-spotlight-{theme}-1600x900.jpg")


def whats_new_card() -> None:
    data = release()
    rel, heads = data["release"], data.get("headlines", [])
    if not heads:
        print("skipped cards/fnql-whats-new: release.json has no headlines")
        return
    im = card_frame("fnql-cure-glx.jpg", (0.5, 0.5))
    d = ImageDraw.Draw(im, "RGBA")
    paste_logo(im, 330, (72, 60))
    text(im, (72, 290), "WHAT'S NEW IN", 56, fill=WHITE)
    text(im, (72, 352), rel["version"], 96, fill=BRIGHT)
    y = 500
    for head in heads[:5]:
        d.polygon([(76, y + 8), (100, y + 8), (92, y + 34), (68, y + 34)], fill=RED)
        text(im, (120, y), head, 40, font=SUB, fill=WHITE)
        y += 62
    text(im, (76, 900 - 64), "github.com/themuffinator/FnQL/releases", 30, font=SUB, fill=(200, 200, 205), spacing=2)
    disclaimer(im, 16)
    save(im, IMAGES / "cards" / "fnql-whats-new-1600x900.jpg")


GROUPS = {
    "header": [moddb_header],
    "logo": [moddb_logo],
    "previews": [release_preview, article_previews],
    "diagrams": [lineage, interop, lockstep],
    "cards": [spotlight_cards, whats_new_card],
    "square": [square],
}


def main() -> None:
    for path in (HEAD, SUB, BOLD, MONO):
        if not Path(path).is_file():
            sys.exit(f"missing font {path}; set FNQL_FONTS_DIR")
    groups = sys.argv[1:] or list(GROUPS)
    for group in groups:
        if group not in GROUPS:
            sys.exit(f"unknown group {group}; choose from {', '.join(GROUPS)}")
        for draw in GROUPS[group]:
            draw()


if __name__ == "__main__":
    main()
