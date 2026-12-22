#!/usr/bin/env python3
"""
Editorial Before & After (Paper Sketch -> Matte Black PLA 3D Model) graphic
styled per AdamNolle/my-skills (design-ui):
  - Archival paper #f0f0f0, obsidian ink #0b0b0c, single #ec5a2b italic accent
  - House type: Instrument Serif (400 roman/italic) + Archivo + JetBrains Mono
  - Clean 1px hairline rules, shared optical grid axes, zero rounded badge pills

Run via:
  uv run --with pillow python3 scripts/make_before_after.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
SKETCH_DIR = ROOT / "sketch"
RENDERS_DIR = ROOT / "renders"
FONT_DIR = Path("/Users/adamnolle/.gemini/antigravity/brain/fb2f6bdc-bb3a-441f-b558-b4b8656ea901/scratch/fonts")

PAPER = (240, 240, 240)
INK = (11, 11, 12)
MUTED = (82, 82, 91)
RULE = (196, 196, 200)
RULE_DARK = (11, 11, 12)
CHERRY = (236, 90, 43)


def load_fonts():
    f_serif_reg = ImageFont.truetype(str(FONT_DIR / "InstrumentSerif-Regular.ttf"), 78)
    f_serif_ita = ImageFont.truetype(str(FONT_DIR / "InstrumentSerif-Italic.ttf"), 78)

    f_eyebrow = ImageFont.truetype(str(FONT_DIR / "Archivo.ttf"), 15)
    f_eyebrow.set_variation_by_axes([600, 112])

    f_cap = ImageFont.truetype(str(FONT_DIR / "Archivo.ttf"), 16)
    f_cap.set_variation_by_axes([500, 100])

    f_mono = ImageFont.truetype(str(FONT_DIR / "JetBrainsMono.ttf"), 15)
    f_mono.set_variation_by_axes([400])
    return f_serif_reg, f_serif_ita, f_eyebrow, f_cap, f_mono


def draw_tracked(draw: ImageDraw.ImageDraw, xy, text: str, font, fill, tracking: float = 2.4):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking


def draw_rich_line(draw: ImageDraw.ImageDraw, x, y, parts, f_reg, f_ita):
    cx = float(x)
    for txt, is_accent in parts:
        font = f_ita if is_accent else f_reg
        color = CHERRY if is_accent else INK
        draw.text((cx, y), txt, font=font, fill=color)
        cx += draw.textlength(txt, font=font)


def main():
    W, H = 2200, 1260
    canvas = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(canvas)
    f_reg, f_ita, f_eye, f_cap, f_mono = load_fonts()

    margin = 84

    # Header (exact shared optical axis x = margin)
    draw_tracked(d, (margin, 54), "CD RACK  ·  PRUSA I3 MK3S+", f_eye, MUTED, tracking=2.6)
    draw_rich_line(
        d, margin, 82,
        [("Sketch ", False), ("to", True), (" 3D print", False)],
        f_reg, f_ita,
    )
    d.line((margin, 182, W - margin, 182), fill=RULE_DARK, width=1)

    # Column geometry (2 clean editorial columns + slim hairline divider)
    left_x0, left_x1 = margin, 930
    right_x0, right_x1 = 984, W - margin
    col_top = 216
    img_top = 252
    img_bot = 1094

    # Left column: 01 · ORIGINAL SKETCH
    draw_tracked(d, (left_x0, col_top), "01  ·  SKETCH", f_eye, MUTED, tracking=2.4)
    sketch = Image.open(SKETCH_DIR / "original_sketch.png").convert("RGB")
    sk_w, sk_h = left_x1 - left_x0, img_bot - img_top
    sk_frame = Image.new("RGB", (sk_w, sk_h), (231, 231, 229))
    sketch.thumbnail((sk_w - 24, sk_h - 24), Image.Resampling.LANCZOS)
    sk_frame.paste(sketch, ((sk_w - sketch.width) // 2, (sk_h - sketch.height) // 2))
    canvas.paste(sk_frame, (left_x0, img_top))
    d.rectangle((left_x0, img_top, left_x1, img_bot), outline=RULE, width=1)
    d.text((left_x0, img_bot + 14), "Original hand sketch", font=f_cap, fill=MUTED)

    # Subtle vertical hairline divider between Before and After
    d.line((957, col_top, 957, img_bot + 40), fill=RULE, width=1)

    # Right column: 02 · MATTE BLACK PLA + REAL CDS
    draw_tracked(d, (right_x0, col_top), "02  ·  3D MODEL", f_eye, MUTED, tracking=2.4)

    hero_src = RENDERS_DIR / "render_black_pla_01_hero.png"
    close_src = RENDERS_DIR / "render_black_pla_02_closeup_cds.png"
    rear_src = RENDERS_DIR / "render_black_pla_03_base_and_rear.png"

    hero_x0, hero_x1 = right_x0, right_x0 + 628
    in_x0, in_x1 = hero_x1 + 22, right_x1
    in_gap = 22
    in_h = (img_bot - img_top - in_gap) // 2

    img_hero = Image.open(hero_src).convert("RGB")
    hw, hh = img_hero.size
    hero_crop = img_hero.crop((int(hw * 0.27), int(hh * 0.05), int(hw * 0.73), int(hh * 0.94)))
    hero_fit = ImageOps.fit(hero_crop, (hero_x1 - hero_x0, img_bot - img_top), method=Image.Resampling.LANCZOS)
    canvas.paste(hero_fit, (hero_x0, img_top))
    d.rectangle((hero_x0, img_top, hero_x1, img_bot), outline=RULE, width=1)
    d.text((hero_x0, img_bot + 14), "6-segment tower (3.86 ft)", font=f_cap, fill=MUTED)

    img_close = ImageOps.fit(Image.open(close_src).convert("RGB"), (in_x1 - in_x0, in_h), method=Image.Resampling.LANCZOS, centering=(0.50, 0.50))
    canvas.paste(img_close, (in_x0, img_top))
    d.rectangle((in_x0, img_top, in_x1, img_top + in_h), outline=RULE, width=1)

    in_bot_y0 = img_top + in_h + in_gap
    img_rear = ImageOps.fit(Image.open(rear_src).convert("RGB"), (in_x1 - in_x0, img_bot - in_bot_y0), method=Image.Resampling.LANCZOS, centering=(0.48, 0.52))
    canvas.paste(img_rear, (in_x0, in_bot_y0))
    d.rectangle((in_x0, in_bot_y0, in_x1, img_bot), outline=RULE, width=1)
    d.text((in_x0, img_bot + 14), "Jewel cases, solid tenons, 400 mm base", font=f_cap, fill=MUTED)

    # Editorial bottom hairline spec ledger (zero rounded pills!)
    foot_rule_y = 1158
    d.line((margin, foot_rule_y, W - margin, foot_rule_y), fill=RULE_DARK, width=1)
    specs = [
        ("HEIGHT", "1,177 mm / 3.86 ft"),
        ("BASE", "400 mm · 17.9° tip"),
        ("FILAMENT", "2,983 g PLA · 0 sup"),
        ("SHELF LOAD", "8.3 kg yield"),
        ("TOWER JOINT", "78.6 N dovetail"),
    ]
    col_w = (W - 2 * margin) / len(specs)
    for i, (k, val) in enumerate(specs):
        sx = margin + int(i * col_w)
        draw_tracked(d, (sx, foot_rule_y + 20), k, f_eye, MUTED, tracking=2.0)
        d.text((sx, foot_rule_y + 44), val, font=f_mono, fill=INK)

    out_path = RENDERS_DIR / "before_after_sketch_to_model.png"
    canvas.save(out_path, optimize=True)
    print("Saved editorial before/after:", out_path, canvas.size)


if __name__ == "__main__":
    main()
