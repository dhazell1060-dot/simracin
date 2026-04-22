#!/usr/bin/env python3
"""Generate a cinematic YouTube thumbnail for East London series."""

from __future__ import annotations

from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


WIDTH = 1280
HEIGHT = 720


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def lerp_color(start: tuple[int, int, int], end: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(s + (e - s) * t) for s, e in zip(start, end))


def create_background() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (12, 17, 24))
    px = img.load()
    top = (20, 34, 51)
    bottom = (8, 10, 16)

    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        row = lerp_color(top, bottom, t)
        for x in range(WIDTH):
            # Slight horizontal variation for atmospheric depth.
            drift = int(20 * (x / WIDTH) ** 2)
            px[x, y] = (max(0, row[0] - drift), max(0, row[1] - drift), max(0, row[2] - drift))
    return img


def add_city_shapes(layer: Image.Image, draw: ImageDraw.ImageDraw) -> None:
    skyline = [
        (740, 300, 830, 640),
        (810, 260, 920, 640),
        (900, 280, 1020, 640),
        (1000, 250, 1130, 640),
        (1110, 290, 1245, 640),
    ]
    for box in skyline:
        draw.rectangle(box, fill=(18, 23, 31))

    # Dimly lit windows.
    random.seed(8)
    for _ in range(85):
        x = random.randint(760, 1230)
        y = random.randint(270, 620)
        w = random.randint(4, 11)
        h = random.randint(2, 5)
        glow = random.randint(85, 125)
        draw.rectangle((x, y, x + w, y + h), fill=(glow, glow, int(glow * 0.9)))

    # Street haze.
    haze = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    haze_draw = ImageDraw.Draw(haze)
    haze_draw.ellipse((600, 260, 1300, 760), fill=(90, 110, 130, 40))
    haze_draw.ellipse((520, 300, 1180, 760), fill=(75, 95, 120, 25))
    layer.alpha_composite(haze)


def add_street_and_car(draw: ImageDraw.ImageDraw) -> None:
    # Street plane angled toward right.
    draw.polygon(
        [(420, 520), (1280, 470), (1280, 720), (350, 720)],
        fill=(16, 18, 24),
    )
    draw.polygon(
        [(540, 570), (1280, 530), (1280, 720), (520, 720)],
        fill=(22, 25, 34),
    )

    # Parked car silhouette.
    draw.rounded_rectangle((790, 430, 1210, 620), radius=38, fill=(9, 10, 14))
    draw.polygon([(820, 430), (1000, 360), (1140, 360), (1200, 430)], fill=(11, 12, 17))
    draw.ellipse((840, 590, 930, 670), fill=(7, 7, 9))
    draw.ellipse((1080, 585, 1175, 670), fill=(7, 7, 9))
    draw.rectangle((815, 470, 1188, 500), fill=(15, 18, 24))
    draw.rectangle((805, 490, 1203, 500), fill=(48, 10, 10))

    # Headlight/rim accents.
    draw.ellipse((1185, 500, 1250, 550), fill=(150, 190, 210))
    draw.ellipse((785, 515, 825, 550), fill=(45, 80, 105))


def add_character(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float, older: bool = False) -> None:
    # Simple film-poster silhouette with edge highlights.
    shoulder_w = int(120 * scale)
    torso_h = int(210 * scale)
    head_r = int(34 * scale)
    coat = (8, 9, 12)

    draw.rounded_rectangle((x - shoulder_w // 2, y - torso_h, x + shoulder_w // 2, y), radius=int(22 * scale), fill=coat)
    draw.rectangle((x - int(18 * scale), y - torso_h, x + int(18 * scale), y - int(95 * scale)), fill=coat)
    draw.ellipse((x - head_r, y - torso_h - head_r * 2 + 6, x + head_r, y - torso_h + 6), fill=(20, 23, 30))

    # Facial/light planes.
    draw.polygon(
        [
            (x - int(10 * scale), y - torso_h - int(42 * scale)),
            (x + int(17 * scale), y - torso_h - int(36 * scale)),
            (x + int(4 * scale), y - torso_h - int(18 * scale)),
            (x - int(14 * scale), y - torso_h - int(22 * scale)),
        ],
        fill=(98, 118, 138),
    )

    if older:
        # Grey hair highlight and thicker frame for older man.
        draw.ellipse(
            (x - head_r - 4, y - torso_h - head_r * 2 + 2, x + head_r + 4, y - torso_h + 10),
            outline=(195, 205, 212),
            width=max(2, int(3 * scale)),
        )
        draw.line(
            [(x - shoulder_w // 2, y - int(125 * scale)), (x + shoulder_w // 2, y - int(118 * scale))],
            fill=(150, 165, 175),
            width=max(2, int(3 * scale)),
        )
    else:
        draw.line(
            [(x - shoulder_w // 2, y - int(148 * scale)), (x + shoulder_w // 2, y - int(145 * scale))],
            fill=(112, 126, 140),
            width=max(2, int(2 * scale)),
        )


def add_lighting_and_grain(base: Image.Image) -> Image.Image:
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Cold spotlight framing the confrontation.
    od.ellipse((560, 180, 1240, 760), fill=(120, 150, 180, 40))
    od.ellipse((620, 260, 1180, 760), fill=(70, 95, 120, 34))
    od.rectangle((0, 0, 630, HEIGHT), fill=(0, 0, 0, 95))

    merged = base.convert("RGBA")
    merged.alpha_composite(overlay)

    # Vignette for cinematic depth.
    vignette = Image.new("L", (WIDTH, HEIGHT), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse((-220, -150, WIDTH + 220, HEIGHT + 220), fill=220)
    vignette = vignette.filter(ImageFilter.GaussianBlur(90))
    dark = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 180))
    merged = Image.composite(merged, dark, ImageOps_invert(vignette))

    # Film grain.
    grain = Image.effect_noise((WIDTH, HEIGHT), 10).convert("L")
    grain = ImageEnhance.Contrast(grain).enhance(1.3)
    grain_rgb = Image.merge("RGB", (grain, grain, grain))
    blended = Image.blend(merged.convert("RGB"), grain_rgb, 0.09)
    return blended


def ImageOps_invert(mask: Image.Image) -> Image.Image:
    # Lightweight inversion helper without importing ImageOps.
    lut = [255 - i for i in range(256)]
    return mask.point(lut)


def add_title(base: Image.Image) -> Image.Image:
    text_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(text_layer)
    font = load_font(90)
    stroke = 3

    title = "THE BOY\nFROM EAST\nLONDON"
    x, y = 70, 60

    # Subtle panel behind title to mimic reference block readability.
    draw.rounded_rectangle((36, 35, 620, 400), radius=16, fill=(10, 12, 17, 155))
    draw.multiline_text(
        (x, y),
        title,
        font=font,
        fill=(240, 240, 238),
        stroke_width=stroke,
        stroke_fill=(20, 22, 30),
        spacing=4,
    )
    return Image.alpha_composite(base.convert("RGBA"), text_layer).convert("RGB")


def build_thumbnail(output_path: Path) -> None:
    base = create_background().convert("RGBA")
    draw = ImageDraw.Draw(base)
    add_city_shapes(base, draw)
    add_street_and_car(draw)
    add_character(draw, x=900, y=605, scale=1.08, older=False)   # Teen
    add_character(draw, x=1060, y=618, scale=1.28, older=True)   # Older man
    lit = add_lighting_and_grain(base.convert("RGB"))
    final = add_title(lit)
    final.save(output_path, quality=95)


def main() -> None:
    output_dir = Path("assets/thumbnails")
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "the-boy-from-east-london-part-5-weekend-man.png"
    build_thumbnail(output)
    print(f"Generated thumbnail: {output.resolve()}")


if __name__ == "__main__":
    main()
