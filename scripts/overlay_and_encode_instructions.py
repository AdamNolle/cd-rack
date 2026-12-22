#!/usr/bin/env python3
"""
Silent gallery-grade 1920x1080 (16:9, 24 fps, 15.0 s) editorial instruction film
following AdamNolle/my-skills (design-video + design-ui):
  - ZERO AUDIO (-an)
  - Archival paper #f0f0f0, obsidian ink #0b0b0c, single #ec5a2b italic accent
  - House type: Instrument Serif (400 roman/italic) + Archivo + JetBrains Mono
  - Shared left: 120px optical grid axis, 1px hairline rules, line-mask reveals
  - Right focal photorealistic Blender Cycles stage feathered into #f0f0f0 paper

Run via:
  uv run --with pillow --with numpy python3 scripts/overlay_and_encode_instructions.py
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/adamnolle/Desktop/Code/cd-rack")
RENDERS_DIR = ROOT / "renders"
FRAMES_DIR = RENDERS_DIR / "instr_frames"
OUT_FRAMES_DIR = RENDERS_DIR / "instr_overlay_frames"
FONT_DIR = Path("/Users/adamnolle/.gemini/antigravity/brain/fb2f6bdc-bb3a-441f-b558-b4b8656ea901/scratch/fonts")
FFMPEG = "/opt/homebrew/bin/ffmpeg"

W, H = 1920, 1080
FPS = 24
TOTAL_FRAMES = 360
DURATION_S = TOTAL_FRAMES / FPS  # 15.0 s

PAPER_RGB = (240, 240, 240)
INK = (11, 11, 12)
MUTED = (82, 82, 91)
BODY = (52, 52, 58)
RULE_TRACK = (203, 213, 225)
CHERRY = (236, 90, 43)  # #ec5a2b — restrained single italic accent

ACTS = [
    (
        1, 84,
        "01 / 04  ·  BASE",
        [("Build the", False)],
        [("base", True)],
        [
            "Press the 2 side junctions and",
            "4 outer arcs onto the center hub.",
        ],
    ),
    (
        85, 174,
        "02 / 04  ·  TOWER",
        [("Stack the", False)],
        [("tower", True)],
        [
            "Slide 6 segments down the 6°",
            "dovetail joints until flush.",
        ],
    ),
    (
        175, 264,
        "03 / 04  ·  SHELVES",
        [("Insert", False)],
        [("shelves", True)],
        [
            "Press left and right shelves in.",
            "Solid friction fit with rear stop.",
        ],
    ),
    (
        265, 360,
        "04 / 04  ·  LOAD",
        [("Load", False)],
        [("CDs", True)],
        [
            "66 slots. Fits standard 10.4 mm",
            "jewel cases or wider multi-packs.",
        ],
    ),
]


def ease_out_quart(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 4


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def load_fonts():
    f_serif_reg = ImageFont.truetype(str(FONT_DIR / "InstrumentSerif-Regular.ttf"), 82)
    f_serif_ita = ImageFont.truetype(str(FONT_DIR / "InstrumentSerif-Italic.ttf"), 82)
    f_eyebrow = ImageFont.truetype(str(FONT_DIR / "Archivo.ttf"), 17)
    try:
        f_eyebrow.set_variation_by_axes([600, 112])
    except Exception:
        pass
    f_body = ImageFont.truetype(str(FONT_DIR / "Archivo.ttf"), 25)
    try:
        f_body.set_variation_by_axes([400, 100])
    except Exception:
        pass
    f_mono = ImageFont.truetype(str(FONT_DIR / "JetBrainsMono.ttf"), 15)
    try:
        f_mono.set_variation_by_axes([400])
    except Exception:
        pass
    return f_serif_reg, f_serif_ita, f_eyebrow, f_body, f_mono


def draw_tracked_text(draw: ImageDraw.ImageDraw, xy, text: str, font, fill, tracking: float = 2.4):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking


def draw_masked_line(canvas: Image.Image, x: int, y_top: int, line_h: int, parts, f_reg, f_ita, offset_y: float, alpha: float):
    if alpha <= 0.01:
        return
    strip = Image.new("RGBA", (620, line_h + 18), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    cx = 0.0
    baseline_y = 6 + offset_y
    a = int(max(0, min(255, round(alpha * 255))))
    for text, is_accent in parts:
        font = f_ita if is_accent else f_reg
        color = (*CHERRY, a) if is_accent else (*INK, a)
        sd.text((cx, baseline_y), text, font=font, fill=color)
        cx += sd.textlength(text, font=font)
    canvas.alpha_composite(strip, (x, y_top - 6))


def prepare_stage_feather_mask(stage_w: int, stage_h: int, feather_left: int = 160) -> Image.Image:
    xs = np.linspace(0.0, 1.0, stage_w, dtype=np.float32)
    alpha_x = np.ones(stage_w, dtype=np.float32)
    ramp = xs[:feather_left] / max(xs[feather_left - 1], 1e-6)
    alpha_x[:feather_left] = ramp * ramp * (3.0 - 2.0 * ramp)
    mask_arr = np.tile(alpha_x[None, :], (stage_h, 1))
    return Image.fromarray((mask_arr * 255).astype(np.uint8), mode="L")


def fit_3d_to_stage(src_rgb: Image.Image, stage_w: int = 1320, stage_h: int = 1080) -> Image.Image:
    # Fill 1320x1080 cleanly using high-quality bicubic scale + gentle center fit (4:3 -> 1.222, almost exact!)
    sw, sh = src_rgb.size
    scale = max(stage_w / sw, stage_h / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = src_rgb.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (nw - stage_w) // 2
    oy = (nh - stage_h) // 2
    return resized.crop((ox, oy, ox + stage_w, oy + stage_h))


def act_for_frame(f: int):
    for idx, act in enumerate(ACTS):
        if act[0] <= f <= act[1]:
            return idx, act
    return len(ACTS) - 1, ACTS[-1]


def main():
    OUT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    f_reg, f_ita, f_eyebrow, f_body, f_mono = load_fonts()

    stage_w, stage_h = 1320, 1080
    stage_x = W - stage_w  # 600 px
    feather_mask = prepare_stage_feather_mask(stage_w, stage_h, feather_left=150)

    sheet_picks = {28: None, 104: None, 200: None, 335: None}

    for f in range(1, TOTAL_FRAMES + 1):
        src = FRAMES_DIR / f"frame_{f:04d}.png"
        if not src.exists():
            raise FileNotFoundError(f"Missing frame: {src}")

        base = Image.new("RGBA", (W, H), (*PAPER_RGB, 255))
        raw3d = Image.open(src).convert("RGB")
        stage_img = fit_3d_to_stage(raw3d, stage_w=stage_w, stage_h=stage_h)
        base.paste(stage_img, (stage_x, 0), feather_mask)

        ax = 120
        act_idx, (f0, f1, eyebrow, line1, line2, body_lines) = act_for_frame(f)
        t_in = ease_out_quart((f - f0) / 14.0)
        t_out = 1.0 if act_idx == len(ACTS) - 1 else (1.0 - ease_in_out_cubic(max(0.0, (f - (f1 - 8)) / 8.0)))
        vis = min(t_in, t_out)

        draw = ImageDraw.Draw(base)
        draw_tracked_text(draw, (ax, 278 + (1.0 - t_in) * 10.0), eyebrow, f_eyebrow, (*MUTED, int(255 * vis)), tracking=2.6)

        rule_w = int(460 * ease_out_quart((f - f0) / 12.0) * t_out)
        if rule_w > 0:
            draw.line((ax, 322, ax + rule_w, 322), fill=(*INK, int(220 * t_out)), width=1)

        mask_offset = (1.0 - t_in) * 42.0 - (1.0 - t_out) * 18.0
        draw_masked_line(base, ax, 354, 96, line1, f_reg, f_ita, mask_offset, vis)
        draw_masked_line(base, ax, 442, 96, line2, f_reg, f_ita, mask_offset * 1.08, vis)

        b_in = ease_out_quart((f - f0 - 4) / 14.0)
        b_alpha = int(255 * max(0.0, min(1.0, b_in * t_out)))
        by = 574 + (1.0 - b_in) * 16.0
        for line in body_lines:
            draw.text((ax, by), line, font=f_body, fill=(*BODY, b_alpha))
            by += 39

        prog_y = H - 108
        prog_w = 460
        draw.line((ax, prog_y, ax + prog_w, prog_y), fill=(*RULE_TRACK, 255), width=1)
        draw.line((ax, prog_y, ax + int(prog_w * (f / float(TOTAL_FRAMES))), prog_y), fill=(*INK, 255), width=2)

        mono_left = f"{f / FPS:04.1f}s / {DURATION_S:04.1f}s"
        mono_right = f"PART {act_idx + 1} OF 4"
        draw.text((ax, prog_y + 18), mono_left, font=f_mono, fill=(*MUTED, 235))
        rw = draw.textlength(mono_right, font=f_mono)
        draw.text((ax + prog_w - rw, prog_y + 18), mono_right, font=f_mono, fill=(*MUTED, 235))

        out_rgb = base.convert("RGB")
        out_rgb.save(OUT_FRAMES_DIR / f"frame_{f:04d}.png")
        if f in sheet_picks:
            sheet_picks[f] = out_rgb.copy()

    # 2x2 QA Contact Sheet
    sheet = Image.new("RGB", (1920, 1080), PAPER_RGB)
    coords = [(0, 0), (960, 0), (0, 540), (960, 540)]
    for (fx, img), (px, py) in zip(sheet_picks.items(), coords):
        if img is not None:
            sheet.paste(img.resize((960, 540), Image.Resampling.LANCZOS), (px, py))
    sheet_path = RENDERS_DIR / "instructions_contact_sheet.png"
    sheet.save(sheet_path, optimize=True)
    print("Saved QA contact sheet:", sheet_path)

    # Encode SILENT (-an!) 1080p MP4
    mp4_out = RENDERS_DIR / "assembly_instructions.mp4"
    subprocess.run(
        [
            FFMPEG, "-y",
            "-framerate", str(FPS),
            "-i", str(OUT_FRAMES_DIR / "frame_%04d.png"),
            "-c:v", "libx264", "-crf", "17", "-preset", "slow",
            "-pix_fmt", "yuv420p",
            "-an",
            "-movflags", "+faststart",
            str(mp4_out),
        ],
        check=True,
    )

    # Encode compact crisp GitHub GIF (720x405, 10 fps, two-pass palette)
    gif_instr = RENDERS_DIR / "assembly_instructions.gif"
    gif_clip = RENDERS_DIR / "assembly_clip_together.gif"
    subprocess.run(
        [
            FFMPEG, "-y",
            "-framerate", str(FPS),
            "-i", str(OUT_FRAMES_DIR / "frame_%04d.png"),
            "-vf", "fps=10,scale=720:405:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
            str(gif_instr),
        ],
        check=True,
    )
    gif_clip.write_bytes(gif_instr.read_bytes())
    print("Encoded SILENT MP4:", mp4_out, f"({mp4_out.stat().st_size / 1e6:.2f} MB)")
    print("Encoded GIF:", gif_instr, f"({gif_instr.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
