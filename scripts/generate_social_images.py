#!/usr/bin/env python3
"""Generate the site's Open Graph preview images from _data/social.yml."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import yaml


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "_data" / "social.yml"
WIDTH = 1200
HEIGHT = 630
BACKGROUND = (13, 17, 23)
SURFACE = (17, 24, 39)
TEXT = (230, 237, 243)
MUTED = (154, 164, 178)


def color(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = (
        Path("/usr/share/fonts/truetype/dejavu") / name,
        Path("/usr/share/fonts/truetype/liberation2") / name.replace("DejaVuSans", "LiberationSans"),
    )
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, selected_font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = f"{line} {word}".strip()
            if line and draw.textlength(candidate, font=selected_font) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
    return lines


def draw_gradient(image: Image.Image, start: tuple[int, int, int], end: tuple[int, int, int]) -> None:
    pixels = image.load()
    for x in range(WIDTH):
        amount = x / (WIDTH - 1)
        base = tuple(round(SURFACE[channel] * (1 - amount) + BACKGROUND[channel] * amount) for channel in range(3))
        for y in range(HEIGHT):
            glow_amount = max(0.0, 1 - (((x - 950) / 430) ** 2 + ((y - 300) / 410) ** 2) ** 0.5)
            accent = tuple(round(start[channel] * (1 - y / (HEIGHT - 1)) + end[channel] * (y / (HEIGHT - 1))) for channel in range(3))
            blend = glow_amount * 0.12
            pixels[x, y] = tuple(round(base[channel] * (1 - blend) + accent[channel] * blend) for channel in range(3))


def render_logo(logo_path: Path) -> Image.Image:
    rendered = subprocess.run(
        ["rsvg-convert", "-w", "420", str(logo_path)],
        check=True,
        capture_output=True,
    ).stdout
    with Image.open(BytesIO(rendered)) as logo:
        return logo.convert("RGBA")


def generate(page_key: str, config: dict, image_width: int, image_height: int) -> None:
    start = color(config["accent_start"])
    end = color(config["accent_end"])
    image = Image.new("RGB", (image_width, image_height))
    draw_gradient(image, start, end)

    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse((775, 72, 1195, 492), fill=(*end, 56))
    image = Image.alpha_composite(image.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(75)))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((94, 82, 166, 89), radius=3, fill=start)
    draw.text((94, 108), "ELBE CODE", font=font(22, bold=True), fill=TEXT)
    draw.text((94, 153), config["eyebrow"], font=font(17, bold=True), fill=start)

    title_font = font(58, bold=True)
    title_lines = wrap_lines(draw, config["headline"], title_font, 650)
    while len(title_lines) > 3 and title_font.size > 46:
        title_font = font(title_font.size - 2, bold=True)
        title_lines = wrap_lines(draw, config["headline"], title_font, 650)

    title_y = 212
    line_height = title_font.size + 12
    for line in title_lines:
        draw.text((94, title_y), line, font=title_font, fill=TEXT)
        title_y += line_height

    subtitle_font = font(20)
    subtitle_lines = wrap_lines(draw, config["subtitle"], subtitle_font, 630)
    subtitle_y = max(title_y + 12, 405)
    for line in subtitle_lines[:3]:
        draw.text((96, subtitle_y), line, font=subtitle_font, fill=MUTED)
        subtitle_y += 31

    draw.rounded_rectangle((94, 535, 155, 541), radius=3, fill=end)
    draw.text((94, 555), "WWW.ELBE-CO.DE", font=font(15, bold=True), fill=MUTED)

    logo = render_logo(ROOT / config["logo"].lstrip("/"))
    logo.thumbnail((340, 340), Image.Resampling.LANCZOS)
    logo_x = 920 - logo.width // 2
    logo_y = 315 - logo.height // 2
    image.alpha_composite(logo, (logo_x, logo_y))

    destination = ROOT / config["image"].lstrip("/")
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(destination, format="PNG", optimize=True)
    print(f"Generated {destination.relative_to(ROOT)} ({image_width}x{image_height})")


def main() -> None:
    with DATA_FILE.open(encoding="utf-8") as source:
        data = yaml.safe_load(source)

    width = data["image_width"]
    height = data["image_height"]
    for page_key, config in data["pages"].items():
        generate(page_key, config, width, height)


if __name__ == "__main__":
    main()