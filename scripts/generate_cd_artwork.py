#!/usr/bin/env python3
"""
Procedurally generate 16 crisp, original 90s/modern album covers (1024x1024)
and matching printed CD spines (1024x128) for photorealistic Blender Cycles renders.

Run via:
  uv run --with pillow python3 scripts/generate_cd_artwork.py
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
ART_DIR = ROOT / "renders" / "cd_artwork"
ART_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = True, serif: bool = False):
    if serif:
        paths = ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/System/Library/Fonts/Times.ttc"] if bold else ["/System/Library/Fonts/Supplemental/Georgia.ttf"]
    else:
        paths = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"] if bold else ["/System/Library/Fonts/Supplemental/Arial.ttf"]
    for p in paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


ALBUMS = [
    ("01_midnight_blue", "BLUE HORIZON", "MILES CARTER QUARTET", "#0d2847", "#38bdf8", "#f8fafc", "jazz"),
    ("02_bauhaus_red", "CONCRETE ECHO", "THE MODULARS", "#f4f1ea", "#d93829", "#171717", "bauhaus"),
    ("03_synth_sunset", "NEON DRIVE '94", "CHROME WAVE", "#1b1035", "#f97316", "#fde047", "synth"),
    ("04_velvet_noir", "GLASS & RAIN", "CLARA VANCE", "#18181b", "#e4e4e7", "#a1a1aa", "minimal"),
    ("05_emerald_dub", "STATIC GARDEN", "SOLAR ECHO", "#064e3b", "#34d399", "#ecfdf5", "rings"),
    ("06_amber_classic", "OPUS NO. 9", "VIENNA ENSEMBLE", "#f5efe6", "#92400e", "#292524", "classic"),
    ("07_cobalt_indie", "NORTHBOUND", "HARBOR LIGHTS", "#1e3a8a", "#fbbf24", "#ffffff", "stripes"),
    ("08_rose_dream", "SOFT SIGNAL", "VELVET ROOM", "#4c1d3d", "#f472b6", "#fdf2f8", "glow"),
    ("09_ochre_vinyl", "DESERT TAPE", "SANDSTONE TRIO", "#b45309", "#fef3c7", "#1c1917", "bauhaus"),
    ("10_slate_ambient", "NORTHERN DRIFT", "K. LINDQVIST", "#1f2937", "#93c5fd", "#f3f4f6", "minimal"),
    ("11_crimson_rock", "REDLINE", "AMPLIFIER CLUB", "#7f1d1d", "#facc15", "#ffffff", "stripes"),
    ("12_teal_electr", "SIGNAL PATH", "MODULO 98", "#0f766e", "#f0fdfa", "#042f2e", "rings"),
    ("13_ivory_folk", "CEDAR HOUSE", "HANNAH BROOKS", "#efe9dc", "#3f6212", "#1a2e05", "classic"),
    ("14_plum_box", "ANTHOLOGY '90-'99", "STUDIO ARCHIVE", "#3b0764", "#e9d5ff", "#fbbf24", "glow"),
    ("15_silver_tek", "FREQUENCY 07", "MONO SYSTEM", "#374151", "#e5e7eb", "#10b981", "synth"),
    ("16_coral_pop", "SUMMER STATIC", "TAPE DECKS", "#be123c", "#ffe4e6", "#fecdd3", "bauhaus"),
]


def draw_cover(style, bg, fg1, fg2, title, artist, out_path: Path):
    S = 1024
    img = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(img)

    if style == "jazz":
        d.rectangle((0, 0, S, int(S * 0.62)), fill=fg1)
        d.rectangle((60, 60, S - 60, int(S * 0.62) - 40), fill=bg)
        for i in range(6):
            r = 80 + i * 52
            d.ellipse((S // 2 - r, 320 - r, S // 2 + r, 320 + r), outline=fg1, width=8)
        d.ellipse((S // 2 - 42, 320 - 42, S // 2 + 42, 320 + 42), fill=fg2)
    elif style == "bauhaus":
        d.rectangle((70, 70, 470, 600), fill=fg1)
        d.ellipse((420, 160, 940, 680), fill=fg2)
        d.polygon([(70, 600), (500, 600), (285, 210)], fill=bg)
        d.rectangle((0, 660, S, 682), fill=fg2)
    elif style == "synth":
        for y in range(0, 640):
            t = y / 640.0
            r = int(27 + 215 * t)
            g = int(16 + 70 * t)
            b = int(53 + 35 * (1 - t))
            d.line((0, y, S, y), fill=(r, g, b))
        d.ellipse((S // 2 - 220, 210, S // 2 + 220, 650), fill=fg2)
        for i in range(7):
            yy = 430 + i * 32
            d.rectangle((0, yy, S, yy + 10 + i * 2), fill=bg)
        d.rectangle((0, 640, S, S), fill=bg)
        for x in range(-4, 13):
            d.line((S // 2 + (x - 4) * 14, 640, -160 + x * 135, S), fill=fg1, width=3)
    elif style == "rings":
        for i in range(10):
            pad = 75 + i * 36
            d.ellipse((pad, 60 + i * 26, S - pad, 680 - i * 10), outline=fg1, width=10)
        d.rectangle((0, 660, S, S), fill=bg)
    elif style == "stripes":
        cols = [fg1, fg2, bg, fg1, fg2]
        for i in range(12):
            x0 = 60 + i * 76
            h = 460 + int(140 * math.sin(i * 0.65))
            d.rectangle((x0, 70, x0 + 52, h), fill=cols[i % 2])
    elif style == "classic":
        d.rectangle((48, 48, S - 48, S - 48), outline=fg1, width=6)
        d.rectangle((72, 72, S - 72, S - 72), outline=fg1, width=2)
        d.ellipse((340, 180, 684, 524), fill=fg1)
        d.ellipse((370, 210, 654, 494), fill=bg)
        d.line((220, 610, S - 220, 610), fill=fg1, width=3)
    elif style == "glow":
        for i in range(160, 0, -2):
            r = i * 2
            mix = 1.0 - i / 160.0
            c = (
                int(int(bg[1:3], 16) * (1 - mix) + int(fg1[1:3], 16) * mix),
                int(int(bg[3:5], 16) * (1 - mix) + int(fg1[3:5], 16) * mix),
                int(int(bg[5:7], 16) * (1 - mix) + int(fg1[5:7], 16) * mix),
            )
            d.ellipse((S // 2 - r, 360 - r, S // 2 + r, 360 + r), fill=c)
        d.rectangle((0, 660, S, S), fill=bg)
    else:  # minimal
        d.rectangle((180, 140, 844, 580), outline=fg1, width=10)
        d.line((180, 580, 844, 140), fill=fg1, width=6)
        d.ellipse((460, 310, 564, 414), fill=fg2)

    serif = style == "classic"
    ft = load_font(74 if len(title) < 15 else 60, bold=True, serif=serif)
    fa = load_font(34, bold=False, serif=serif)
    tb = d.textbbox((0, 0), title, font=ft)
    d.text((74, 735 - tb[1]), title, font=ft, fill=fg2 if style in ("jazz", "synth", "glow", "minimal", "rings", "stripes", "silver") else fg2)
    d.line((74, 835, S - 74, 835), fill=fg1, width=4)
    ab = d.textbbox((0, 0), artist, font=fa)
    d.text((74, 865 - ab[1]), artist, font=fa, fill=fg1)
    img.save(out_path, quality=92)


def draw_spine(bg, fg1, fg2, title, artist, out_path: Path):
    W, H = 1024, 128
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # Accent color blocks on ends like real 90s CD spines
    d.rectangle((0, 0, 42, H), fill=fg1)
    d.rectangle((W - 96, 0, W, H), fill=fg1)
    d.rectangle((42, 0, 52, H), fill=fg2)

    f_art = load_font(38, bold=True)
    f_tit = load_font(36, bold=False)
    text_a = artist.upper()
    text_t = f"  —  {title}"
    ab = d.textbbox((0, 0), text_a, font=f_art)
    d.text((78, H // 2 - (ab[3] - ab[1]) // 2 - ab[1]), text_a, font=f_art, fill=fg2)
    x_next = 78 + (ab[2] - ab[0]) + 8
    tb = d.textbbox((0, 0), text_t, font=f_tit)
    d.text((x_next, H // 2 - (tb[3] - tb[1]) // 2 - tb[1]), text_t, font=f_tit, fill=fg1)
    # Fake catalog code on right endcap
    fc = load_font(22, bold=True)
    code = out_path.stem[:2] + "94"
    cb = d.textbbox((0, 0), code, font=fc)
    d.text((W - 48 - (cb[2] - cb[0]) // 2, H // 2 - (cb[3] - cb[1]) // 2 - cb[1]), code, font=fc, fill=bg)
    img.save(out_path, quality=92)


def main():
    for slug, title, artist, bg, fg1, fg2, style in ALBUMS:
        draw_cover(style, bg, fg1, fg2, title, artist, ART_DIR / f"{slug}_cover.jpg")
        draw_spine(bg, fg1, fg2, title, artist, ART_DIR / f"{slug}_spine.jpg")
    print(f"Generated {len(ALBUMS) * 2} CD artwork textures in {ART_DIR}")


if __name__ == "__main__":
    main()
