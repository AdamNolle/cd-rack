#!/usr/bin/env python3
"""
Save GitHub-friendly copies of the original paper sketch into sketch/
and build a crisp side-by-side Before & After comparison graphic:
  renders/before_after_sketch_to_model.png

Run via:
  uv run --with pillow python3 scripts/make_before_after.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
SKETCH_DIR = ROOT / "sketch"
RENDERS_DIR = ROOT / "renders"
SKETCH_DIR.mkdir(parents=True, exist_ok=True)
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

SCRATCH = Path("/Users/adamnolle/.gemini/antigravity/brain/fb2f6bdc-bb3a-441f-b558-b4b8656ea901/scratch")
SRC_CROP = SCRATCH / "sketch_crop.png"
SRC_FULL = SCRATCH / "sketch_upright.png"


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for path in candidates:
        p = Path(path)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def rounded_card(draw: ImageDraw.ImageDraw, box, radius=22, fill="#ffffff", outline="#cbd5e1", width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def paste_rounded_cover(canvas: Image.Image, img: Image.Image, box, radius=14, centering=(0.5, 0.5)):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    fitted = ImageOps.fit(img.convert("RGB"), (w, h), method=Image.Resampling.LANCZOS, centering=centering)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, w, h), radius=radius, fill=255)
    canvas.paste(fitted, (x0, y0), mask)


def paste_rounded_contain(canvas: Image.Image, img: Image.Image, box, radius=14, bg="#f1f5f9"):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    framed = Image.new("RGB", (w, h), bg)
    src = img.convert("RGB")
    src.thumbnail((w, h), Image.Resampling.LANCZOS)
    ox = (w - src.width) // 2
    oy = (h - src.height) // 2
    framed.paste(src, (ox, oy))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, w, h), radius=radius, fill=255)
    canvas.paste(framed, (x0, y0), mask)


def draw_label_pill(draw: ImageDraw.ImageDraw, xy, text: str, font, bg="#0f172a", fg="#ffffff", pad_x=16, pad_y=8):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = xy
    draw.rounded_rectangle((x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y), radius=(th + 2 * pad_y) // 2, fill=bg)
    draw.text((x + pad_x, y + pad_y - bbox[1]), text, font=font, fill=fg)


def save_sketch_assets():
    # 1. Cropped sketch PNG (max width 1600 px)
    crop = Image.open(SRC_CROP).convert("RGB")
    if crop.width > 1600:
        nh = int(crop.height * (1600 / crop.width))
        crop = crop.resize((1600, nh), Image.Resampling.LANCZOS)
    out_crop = SKETCH_DIR / "original_sketch.png"
    crop.save(out_crop, optimize=True)

    # 2. Full upright legal-pad photo JPG (max 1600 px)
    full = Image.open(SRC_FULL).convert("RGB")
    full.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    out_full = SKETCH_DIR / "original_sketch_full_pad.jpg"
    full.save(out_full, quality=90, optimize=True)

    print("Saved:", out_crop, f"({crop.size})", "|", out_full, f"({full.size})")
    return out_crop


def build_before_after(sketch_path: Path):
    W, H = 2200, 1240
    canvas = Image.new("RGB", (W, H), "#f8fafc")
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(48, bold=True)
    f_sub = load_font(23, bold=False)
    f_badge = load_font(20, bold=True)
    f_cap = load_font(18, bold=True)
    f_pill = load_font(21, bold=True)

    # Header
    title = "From Paper Sketch to 3D-Printable Modular CD Rack"
    tb = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((W - (tb[2] - tb[0])) // 2, 42 - tb[1]), title, font=f_title, fill="#0f172a")

    sub = "10° Tilted 3.82 ft Tower  ·  Solid Flat-Top Alternating U-Shelves  ·  100% Pure Friction-Fit  ·  Prusa i3 MK3S+"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    draw.text(((W - (sb[2] - sb[0])) // 2, 108 - sb[1]), sub, font=f_sub, fill="#475569")

    # Main cards geometry
    card_top = 166
    card_bot = 1110
    left_box = (56, card_top, 956, card_bot)      # 900 x 944
    right_box = (1044, card_top, 2144, card_bot)  # 1100 x 944

    rounded_card(draw, left_box, radius=24, fill="#ffffff", outline="#cbd5e1", width=2)
    rounded_card(draw, right_box, radius=24, fill="#ffffff", outline="#cbd5e1", width=2)

    # Card header pills
    draw_label_pill(draw, (84, card_top + 24), "BEFORE  —  Original Paper Sketch", f_badge, bg="#334155", fg="#f8fafc", pad_x=20, pad_y=10)
    draw_label_pill(draw, (1072, card_top + 24), "AFTER  —  Verified 3D Model (v3)", f_badge, bg="#0f766e", fg="#ffffff", pad_x=20, pad_y=10)

    # Left image: cropped sketch (cleanly aspect-fitted)
    sketch_img = Image.open(sketch_path)
    paste_rounded_contain(canvas, sketch_img, (84, card_top + 86, 928, card_bot - 68), radius=16, bg="#f1f5f9")
    note = "Hand sketch: 10° tilt, paired holes, U-shelf w/ one-sided lip, circular base"
    nb = draw.textbbox((0, 0), note, font=load_font(18, bold=False))
    draw.text(((left_box[0] + left_box[2] - (nb[2] - nb[0])) // 2, card_bot - 46 - nb[1]), note, font=load_font(18, bold=False), fill="#64748b")

    # Center arrow badge bridging Before -> After
    ax, ay = (left_box[2] + right_box[0]) // 2, (card_top + card_bot) // 2
    r_arr = 36
    draw.ellipse((ax - r_arr, ay - r_arr, ax + r_arr, ay + r_arr), fill="#0f766e", outline="#f8fafc", width=6)
    # Crisp vector right arrow inside circle
    draw.line((ax - 15, ay, ax + 11, ay), fill="#ffffff", width=6)
    draw.polygon([(ax + 18, ay), (ax + 4, ay - 12), (ax + 4, ay + 12)], fill="#ffffff")

    # Right card: Hero tall crop on left + two stacked square detail insets on right
    r_inner_top = card_top + 86
    r_inner_bot = card_bot - 28
    hero_box = (1072, r_inner_top, 1650, r_inner_bot)  # 578 x 830
    inset_x0, inset_x1 = 1672, 2116                    # 444 wide
    gap = 20
    inset_h = (r_inner_bot - r_inner_top - gap) // 2   # 405 tall
    inset_top_box = (inset_x0, r_inner_top, inset_x1, r_inner_top + inset_h)
    inset_bot_box = (inset_x0, r_inner_top + inset_h + gap, inset_x1, r_inner_bot)

    img_hero = Image.open(RENDERS_DIR / "render_01_hero_assembly.png")
    hw, hh = img_hero.size
    # Tightly frame the 3.82 ft tower from base to top with balanced margin
    hero_crop = img_hero.crop((int(hw * 0.28), int(hh * 0.08), int(hw * 0.72), int(hh * 0.92)))
    paste_rounded_cover(canvas, hero_crop, hero_box, radius=16, centering=(0.5, 0.5))
    draw_label_pill(draw, (hero_box[0] + 16, hero_box[3] - 48), "Full Tower · 48 Mixed Discs", f_cap, bg="#0f172a", fg="#f8fafc", pad_x=14, pad_y=7)

    img_shelves = Image.open(RENDERS_DIR / "render_02_modular_shelves_closeup.png")
    paste_rounded_cover(canvas, img_shelves, inset_top_box, radius=16, centering=(0.52, 0.5))
    draw_label_pill(draw, (inset_top_box[0] + 14, inset_top_box[3] - 46), "Solid Alternating U-Shelves", f_cap, bg="#0f172a", fg="#f8fafc", pad_x=14, pad_y=7)

    img_rear = Image.open(RENDERS_DIR / "render_03_base_and_rear_joints.png")
    paste_rounded_cover(canvas, img_rear, inset_bot_box, radius=16, centering=(0.48, 0.52))
    draw_label_pill(draw, (inset_bot_box[0] + 14, inset_bot_box[3] - 46), "Flush Rear Joints & Base", f_cap, bg="#0f172a", fg="#f8fafc", pad_x=14, pad_y=7)

    # Footer spec pills
    specs = [
        "3.82 ft (1,165 mm) · 66 Slots",
        "2,444 g PLA · 0 Supports",
        "8.39 kg Shelf Yield",
        "77.5 N Friction Lock",
    ]
    pill_boxes = []
    total_w = 0
    pill_gap = 24
    for s in specs:
        b = draw.textbbox((0, 0), s, font=f_pill)
        pw = (b[2] - b[0]) + 44
        pill_boxes.append((s, pw, b))
        total_w += pw
    total_w += pill_gap * (len(specs) - 1)
    cx = (W - total_w) // 2
    py = 1142
    ph = 54
    for s, pw, b in pill_boxes:
        draw.rounded_rectangle((cx, py, cx + pw, py + ph), radius=27, fill="#e2e8f0", outline="#cbd5e1", width=1)
        tw, th = b[2] - b[0], b[3] - b[1]
        draw.text((cx + (pw - tw) // 2, py + (ph - th) // 2 - b[1]), s, font=f_pill, fill="#0f172a")
        cx += pw + pill_gap

    out_path = RENDERS_DIR / "before_after_sketch_to_model.png"
    canvas.save(out_path, optimize=True)
    print("Saved:", out_path, f"({canvas.size})")


def main():
    sketch_path = save_sketch_assets()
    build_before_after(sketch_path)


if __name__ == "__main__":
    main()
