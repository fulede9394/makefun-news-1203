# main.py — news-image-20261203 entry
# Draws a 1024x1024 newspaper front page summing up Thursday 3 December 2026.
# Python 3 stdlib + Pillow only. No network, no randomness, no timestamps:
# the same input always produces the same bytes.

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- config
CONFIG = {
    "width": 1024,
    "height": 1024,
    "margin": 36,
    "paper": (247, 243, 232),
    "ink": (18, 18, 18),
    "muted": (90, 86, 76),
    "accent": (140, 28, 28),
    "rule": (60, 58, 52),
    "panel_fill": (252, 250, 244),
    "ticker_fill": (18, 18, 18),
    "ticker_text": (247, 243, 232),
    "font_dir": "/usr/share/fonts/truetype/dejavu",
    "masthead": "THE WORLD",
    "dateline": "THURSDAY 3 DECEMBER 2026",
    "lead_kicker": "LEAD  —  ASIA",
    "lead_headline": "Kim ends first state visit to China and heads home",
    "lead_body": (
        "North Korea's leader wraps up three days of talks in Beijing, his first "
        "state visit to China, and travels home on Thursday as the two neighbours "
        "pledge closer ties."
    ),
    "panels": [
        {
            "kicker": "EUROPE  —  UKRAINE",
            "headline": "Germany vows to stand by Ukraine",
            "body": "Berlin pledges continued support after a drone strike near "
                    "its embassy in Kyiv.",
        },
        {
            "kicker": "MIDDLE EAST  —  GAZA",
            "headline": "Strike kills two MSF staff at Gaza clinic",
            "body": "An Israeli strike kills two Doctors Without Borders staff "
                    "at a clinic in Gaza.",
        },
        {
            "kicker": "AFRICA  —  MAURITANIA",
            "headline": "Migrant boat sinks; 224 dead",
            "body": "A boat carrying migrants sinks off Mauritania, leaving "
                    "224 people dead.",
        },
        {
            "kicker": "MEDIA  —  LONDON",
            "headline": "BBC opens review of its Israel-Palestine coverage",
            "body": "The BBC launches an independent review of how it has "
                    "covered Israel and Palestine.",
        },
        {
            "kicker": "CLIMATE",
            "headline": "November passes 2\u00b0C above pre-industrial",
            "body": "November 2026 was the first month more than 2\u00b0C above "
                    "pre-industrial temperatures.",
        },
        {
            "kicker": "ENVIRONMENT  —  CALIFORNIA",
            "headline": "World's largest wildlife crossing opens",
            "body": "The world's largest wildlife crossing, an ecoduct, opens "
                    "in California.",
        },
    ],
    "ticker": (
        "ALSO TODAY:  UN report says Israel committed war crimes in Lebanon  \u2022  "
        "Washington Post: Iran used Starlink in attacks on US forces  \u2022  "
        "Pantone names \u2018Aqua Splash\u2019 its 2027 Colour of the Year  \u2022  "
        "Bus crash in Myanmar kills at least 24"
    ),
}

# ---------------------------------------------------------------- fonts
def load_fonts():
    d = CONFIG["font_dir"]
    return {
        "masthead": ImageFont.truetype(os.path.join(d, "DejaVuSerif-Bold.ttf"), 88),
        "date": ImageFont.truetype(os.path.join(d, "DejaVuSans-Bold.ttf"), 32),
        "kicker": ImageFont.truetype(os.path.join(d, "DejaVuSans-Bold.ttf"), 18),
        "lead_head": ImageFont.truetype(os.path.join(d, "DejaVuSerif-Bold.ttf"), 40),
        "lead_body": ImageFont.truetype(os.path.join(d, "DejaVuSerif.ttf"), 21),
        "panel_head": ImageFont.truetype(os.path.join(d, "DejaVuSerif-Bold.ttf"), 26),
        "panel_body": ImageFont.truetype(os.path.join(d, "DejaVuSans.ttf"), 19),
        "ticker": ImageFont.truetype(os.path.join(d, "DejaVuSans-Bold.ttf"), 18),
    }

# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_centered(draw, y, text, font, fill, width):
    w = draw.textlength(text, font=font)
    draw.text(((width - w) / 2, y), text, font=font, fill=fill)


def draw_rule(draw, y, x0, x1, width=2):
    draw.line([(x0, y), (x1, y)], fill=CONFIG["rule"], width=width)


def draw_globe(draw, box):
    """Simple line-art globe: circle with meridians and parallels."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    r = min(x1 - x0, y1 - y0) // 2 - 6
    ink = CONFIG["ink"]
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=3)
    draw.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=ink, width=2)
    draw.line([(cx - r, cy), (cx + r, cy)], fill=ink, width=2)
    for dy in (-r // 2, r // 2):
        half = int((r * r - dy * dy) ** 0.5)
        draw.line([(cx - half, cy + dy), (cx + half, cy + dy)], fill=ink, width=2)
    draw.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340, fill=ink, width=2)


def draw_panel(draw, fonts, x, y, w, h, panel):
    draw.rectangle([x, y, x + w, y + h], fill=CONFIG["panel_fill"],
                   outline=CONFIG["rule"], width=1)
    pad = 16
    inner = w - 2 * pad
    cy = y + 12
    draw.text((x + pad, cy), panel["kicker"], font=fonts["kicker"],
              fill=CONFIG["accent"])
    cy += 26
    for line in wrap(draw, panel["headline"], fonts["panel_head"], inner):
        draw.text((x + pad, cy), line, font=fonts["panel_head"], fill=CONFIG["ink"])
        cy += 32
    cy += 4
    for line in wrap(draw, panel["body"], fonts["panel_body"], inner):
        draw.text((x + pad, cy), line, font=fonts["panel_body"], fill=CONFIG["ink"])
        cy += 24


def render():
    cfg = CONFIG
    W, H = cfg["width"], cfg["height"]
    img = Image.new("RGB", (W, H), cfg["paper"])
    draw = ImageDraw.Draw(img)
    fonts = load_fonts()
    m = cfg["margin"]
    left, right = m, W - m
    content_w = right - left

    # Masthead
    y = 22
    draw_centered(draw, y, cfg["masthead"], fonts["masthead"], cfg["ink"], W)
    y += 108
    draw_rule(draw, y, left, right, 3)
    y += 10
    draw_centered(draw, y, cfg["dateline"], fonts["date"], cfg["accent"], W)
    y += 44
    draw_rule(draw, y, left, right, 3)
    draw_rule(draw, y + 6, left, right, 1)
    y += 20

    # Lead story: text left, globe art right
    lead_top = y
    globe_w = 210
    text_w = content_w - globe_w - 24
    draw.text((left, lead_top), cfg["lead_kicker"], font=fonts["kicker"],
              fill=cfg["accent"])
    cy = lead_top + 26
    for line in wrap(draw, cfg["lead_headline"], fonts["lead_head"], text_w):
        draw.text((left, cy), line, font=fonts["lead_head"], fill=cfg["ink"])
        cy += 46
    cy += 6
    for line in wrap(draw, cfg["lead_body"], fonts["lead_body"], text_w):
        draw.text((left, cy), line, font=fonts["lead_body"], fill=cfg["ink"])
        cy += 27
    globe_box = (right - globe_w, lead_top + 6,
                 right, lead_top + 6 + 168)
    draw.rectangle(globe_box, outline=cfg["rule"], width=2)
    draw_globe(draw, globe_box)
    lead_bottom = max(cy, lead_top + 6 + 168) + 8
    draw_rule(draw, lead_bottom, left, right, 2)
    y = lead_bottom + 14

    # Six story panels: 2 columns x 3 rows
    gap = 12
    panel_w = (content_w - gap) // 2
    panel_h = 152
    for i, panel in enumerate(cfg["panels"]):
        px = left + (i % 2) * (panel_w + gap)
        py = y + (i // 2) * (panel_h + gap)
        draw_panel(draw, fonts, px, py, panel_w, panel_h, panel)
    y += 3 * panel_h + 2 * gap + 12

    # Ticker strip with the remaining four stories
    ticker_h = 82
    draw.rectangle([left, y, right, y + ticker_h], fill=cfg["ticker_fill"])
    ticker_lines = wrap(draw, cfg["ticker"], fonts["ticker"], content_w - 28)
    ty = y + 10
    for line in ticker_lines:
        draw.text((left + 14, ty), line, font=fonts["ticker"],
                  fill=cfg["ticker_text"])
        ty += 24
    return img

# ---------------------------------------------------------------- validate
def validate(path):
    """Check the written output meets the competition gates."""
    with open(path, "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    assert data[-12:] == b"\x00\x00\x00\x00IEND\xaeB`\x82", "PNG missing IEND trailer"
    assert len(data) <= 1048576, "file exceeds 1 MiB: %d bytes" % len(data)
    img = Image.open(path)
    assert img.size == (CONFIG["width"], CONFIG["height"]), \
        "wrong size: %r" % (img.size,)
    assert img.mode == "RGB", "unexpected mode: %s" % img.mode
    return len(data)

# ---------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img = render()
    img.save(path, format="PNG")
    size = validate(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size,
          CONFIG["width"], CONFIG["height"]))


if __name__ == "__main__":
    main()
