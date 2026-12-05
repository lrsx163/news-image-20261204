#!/usr/bin/env python3
"""Compose the 4 December 2026 world-news front page (1024x1024).

Reads assets/lead.png (the lead illustration) and writes entry.png beside
this file. Deterministic: same inputs always give the same bytes.
"""

import hashlib
import io
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MARGIN = 44
CONTENT_W = W - 2 * MARGIN

PAPER = (247, 242, 231)
INK = (25, 23, 19)
ACCENT = (140, 47, 27)
GRAY = (90, 85, 75)
RULE = (201, 192, 174)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

LEAD_CROP_Y = 0.47  # vertical centre of the lead crop, as a fraction


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def tracked_w(draw, s, fnt, tracking):
    return sum(text_w(draw, ch, fnt) for ch in s) + tracking * (len(s) - 1)


def draw_tracked(draw, x, y, s, fnt, fill, tracking=2.0):
    for ch in s:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += text_w(draw, ch, fnt) + tracking
    return x


def draw_centered(draw, y, s, fnt, fill):
    w = text_w(draw, s, fnt)
    draw.text(((W - w) / 2, y), s, font=fnt, fill=fill)


def draw_centered_tracked(draw, y, s, fnt, fill, tracking=2.0):
    w = tracked_w(draw, s, fnt, tracking)
    draw_tracked(draw, (W - w) / 2, y, s, fnt, fill, tracking)


def wrap(draw, s, fnt, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def lead_band(path, width, height):
    im = Image.open(path).convert("RGB")
    target = width / height
    crop_h = int(im.width / target)
    cy = int(im.height * LEAD_CROP_Y)
    top = max(0, min(im.height - crop_h, cy - crop_h // 2))
    band = im.crop((0, top, im.width, top + crop_h))
    return band.resize((width, height), Image.LANCZOS)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Frame
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=3)
    d.rectangle([24, 24, W - 25, H - 25], outline=INK, width=1)

    # Masthead
    draw_centered_tracked(d, 40, "WORLD NEWS · FRONT PAGE", font(SANS_BOLD, 19), ACCENT, 3.0)
    draw_centered(d, 60, "The World Today", font(SERIF_BOLD, 66), INK)
    dateline = "FRIDAY, DECEMBER 4, 2026"
    df = font(SANS_BOLD, 26)
    dw = tracked_w(d, dateline, df, 2.0)
    dx = (W - dw) / 2
    d.line([MARGIN, 162, dx - 18, 162], fill=INK, width=2)
    d.line([dx + dw + 18, 162, W - MARGIN, 162], fill=INK, width=2)
    draw_tracked(d, dx, 148, dateline, df, INK, 2.0)
    draw_centered(d, 180, "The day's most important stories, at a glance",
                  font(SERIF_ITALIC, 20), GRAY)
    d.line([MARGIN, 212, W - MARGIN, 212], fill=INK, width=2)

    # Lead story
    y = 226
    draw_tracked(d, MARGIN, y, "TECHNOLOGY & TRADE", font(SANS_BOLD, 19), ACCENT, 2.0)
    y += 26
    y = draw_lines(d, MARGIN, y,
                   ["Senators Grill Nvidia Chief Over", "China Chip Fears"],
                   font(SERIF_BOLD, 45), INK, 46)
    y += 8
    band_h = 212
    img.paste(lead_band(os.path.join(HERE, "assets", "lead.png"), CONTENT_W, band_h),
              (MARGIN, y))
    d.rectangle([MARGIN, y, MARGIN + CONTENT_W - 1, y + band_h - 1], outline=INK, width=1)
    y += band_h + 6
    draw_centered(d, y, "Nvidia's chief executive testifies before senators on AI chip exports to China.",
                  font(SERIF_ITALIC, 17), GRAY)
    y += 26
    dek = ("Lawmakers pressed Nvidia's chief on whether advanced AI chips sold to China "
           "could strengthen Beijing's military, in a hearing on export controls.")
    y = draw_lines(d, MARGIN, y, wrap(d, dek, font(SANS, 20), CONTENT_W),
                   font(SANS, 20), INK, 24)
    y += 2
    draw_tracked(d, MARGIN, y, "THE NEW YORK TIMES", font(SANS_BOLD, 15), GRAY, 2.0)
    y += 26
    d.line([MARGIN, y, W - MARGIN, y], fill=INK, width=2)

    # Secondary stories, 2 x 2; row heights from the wrapped text itself.
    stories = [
        ("MIDDLE EAST", "500 Peacekeepers for Gaza in 60 Days",
         "About 500 international peacekeepers could deploy to Gaza "
         "within 60 days, officials said.", "REUTERS"),
        ("LATIN AMERICA", "Exiled Leader González Returns Home",
         "The exiled opposition leader returned to large crowds, "
         "renewing calls for a transition.", "BBC"),
        ("EUROPE", "Grain Ships Trapped by Attacks in the Black Sea",
         "Attacks on shipping have stranded grain vessels, threatening "
         "exports from the region's ports.", "THE NEW YORK TIMES"),
        ("SCIENCE", "Gaia Maps 2 Billion Stars, 23 Hidden Black Holes",
         "Gaia charted some two billion stars and revealed 23 "
         "previously hidden black holes.", "ESA · BBC"),
    ]
    col_w = (CONTENT_W - 24) // 2
    kicker_f, head_f, dek_f, src_f = (font(SANS_BOLD, 16), font(SERIF_BOLD, 25),
                                      font(SANS, 18), font(SANS_BOLD, 13))

    def cell_height(head, dek):
        return (22 + 28 * len(wrap(d, head, head_f, col_w)) + 3
                + 21 * len(wrap(d, dek, dek_f, col_w)) + 17)

    row_tops = []
    grid_top = y + 14
    row_heights = [max(cell_height(stories[i][1], stories[i][2]),
                       cell_height(stories[i + 1][1], stories[i + 1][2])) + 6
                   for i in (0, 2)]
    cursor = grid_top
    for r in range(2):
        row_tops.append(cursor)
        cursor += row_heights[r]
        if r == 0:
            d.line([MARGIN, cursor - 4, W - MARGIN, cursor - 4], fill=RULE, width=1)
    d.line([W // 2, grid_top, W // 2, cursor - 10], fill=RULE, width=1)

    for i, (kicker, head, dek, source) in enumerate(stories):
        cx = MARGIN + (i % 2) * (col_w + 24)
        cy = row_tops[i // 2]
        draw_tracked(d, cx, cy, kicker, kicker_f, ACCENT, 2.0)
        hy = draw_lines(d, cx, cy + 22, wrap(d, head, head_f, col_w), head_f, INK, 28)
        dy = draw_lines(d, cx, hy + 3, wrap(d, dek, dek_f, col_w), dek_f, INK, 21)
        draw_tracked(d, cx, dy + 2, source, src_f, GRAY, 2.0)

    footer_y = cursor + 2
    d.line([MARGIN, footer_y, W - MARGIN, footer_y], fill=RULE, width=1)
    draw_centered(d, footer_y + 8,
                  "Compiled from the reporting of Reuters, the BBC, The New York Times and ESA",
                  font(SANS, 14), GRAY)

    out = os.path.join(HERE, "entry.png")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    if len(data) > 1048576:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        data = buf.getvalue()
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"entry.png: {len(data)} bytes, {img.width}x{img.height}, "
          f"sha256 {hashlib.sha256(data).hexdigest()}")
    print(f"footer_y={footer_y} (frame inner edge at {H - 25})")


if __name__ == "__main__":
    main()
