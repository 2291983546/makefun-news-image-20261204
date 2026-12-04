#!/usr/bin/env python3
"""Draw a 1024x1024 newspaper front page for 4 December 2026.

Deterministic: no randomness, no timestamps. Writes entry.png into
$MAKEFUN_OUTPUT_DIR (default: the current directory).
"""

import os
from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 40
PAPER = (247, 243, 232)      # #f7f3e8
INK = (0, 0, 0)
RED = (185, 28, 28)          # #b91c1c
WHITE = (255, 255, 255)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load_font(preferred, size):
    """Load a font, falling back through the DejaVu family."""
    for path in preferred:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def headline_font(size):
    return load_font([SERIF_BOLD, SANS_BOLD], size)


def body_font(size):
    return load_font([SERIF, SANS], size)


def bold_font(size):
    return load_font([SANS_BOLD, SERIF_BOLD], size)


def wrap_text(draw, text, font, max_width):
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


def fit_font(draw, text, font_maker, size, max_width):
    """Shrink a font until the text fits max_width."""
    font = font_maker(size)
    while draw.textlength(text, font=font) > max_width and size > 20:
        size -= 1
        font = font_maker(size)
    return font


def draw_centered(draw, y, text, font, fill, width=PAGE):
    """Draw one centered line; returns the y just below it."""
    x = (width - draw.textlength(text, font=font)) / 2
    draw.text((x, y), text, font=font, fill=fill)
    return y + font.size + 4


def draw_block(draw, x, y, max_width, text, font, fill, line_gap=6):
    """Draw wrapped text starting at (x, y); returns y below the block."""
    for line in wrap_text(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + line_gap
    return y


def draw_column_story(draw, x, y, width, headline, summary):
    """One story inside a column; returns y below it."""
    y = draw_block(draw, x, y, width, headline, bold_font(32), INK, line_gap=4)
    y += 6
    y = draw_block(draw, x, y, width, summary, body_font(22), INK, line_gap=6)
    return y


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)

    canvas = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(canvas)

    # Outer border.
    draw.rectangle([2, 2, PAGE - 3, PAGE - 3], outline=INK, width=4)

    content_w = PAGE - 2 * MARGIN
    y = 34

    # --- Masthead -------------------------------------------------------
    masthead_font = fit_font(draw, "THE WORLD IN ONE IMAGE",
                             headline_font, 60, content_w)
    y = draw_centered(draw, y, "THE WORLD IN ONE IMAGE",
                      masthead_font, INK)
    y += 2
    y = draw_centered(draw, y, "FRIDAY, DECEMBER 4, 2026",
                      body_font(22), INK)
    y += 12
    draw.rectangle([MARGIN, y, PAGE - MARGIN, y + 6], fill=INK)
    y += 6
    draw.rectangle([MARGIN, y + 4, PAGE - MARGIN, y + 6], fill=RED)
    y += 24

    # --- Lead story -----------------------------------------------------
    y = draw_block(draw, MARGIN, y, content_w,
                   "KYIV MALL HIT, FOUR KILLED",
                   headline_font(58), INK, line_gap=4)
    y += 10
    y = draw_block(draw, MARGIN, y, content_w,
                   "Russia's third straight day of aerial attacks on the "
                   "Ukrainian capital. A shopping mall was struck and the "
                   "German embassy was also hit.",
                   body_font(26), INK, line_gap=8)
    y += 18
    draw.line([MARGIN, y, PAGE - MARGIN, y], fill=INK, width=2)
    y += 26

    # --- Two-column rows ------------------------------------------------
    gutter = 20
    col_w = (content_w - gutter) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + gutter

    row1_left = ("NVIDIA CHIPS DIVERTED TO CHINA",
                 "Chief executive Huang told the US Senate that some AI "
                 "chips reached China.")
    row1_right = ("INDIA PASSES WOMEN'S SEATS BILL",
                  "The Rajya Sabha voted 177-65 for 850 seats, a third of "
                  "them reserved for women.")
    row2_left = ("BOLTON FACES FIVE YEARS",
                 "Prosecutors are seeking a five-year sentence; sentencing "
                 "is today.")
    row2_right = ("NOBEL CHIEF OUSTED",
                  "Frydnes was denied a second term; Trump calls the prize "
                  "politically controlled.")

    # Row 1
    end_left = draw_column_story(draw, left_x, y, col_w, *row1_left)
    end_right = draw_column_story(draw, right_x, y, col_w, *row1_right)
    y = max(end_left, end_right) + 24
    draw.line([MARGIN, y, PAGE - MARGIN, y], fill=INK, width=2)
    y += 26

    # Row 2
    end_left = draw_column_story(draw, left_x, y, col_w, *row2_left)
    end_right = draw_column_story(draw, right_x, y, col_w, *row2_right)
    y = max(end_left, end_right)

    # --- Footer strip ---------------------------------------------------
    footer_text = ("El Nino into 2027 (WMO) | Mexico arrests 13 officials | "
                   "Gold $3,756/oz | Harry loses security case")
    bar_top = PAGE - MARGIN - 52
    draw.rectangle([MARGIN, bar_top, PAGE - MARGIN, bar_top + 52], fill=INK)
    footer_font = body_font(17)
    while (draw.textlength(footer_text, font=footer_font) > content_w - 16
           and footer_font.size > 13):
        footer_font = body_font(footer_font.size - 1)
    text_y = bar_top + (52 - footer_font.size) // 2 - 2
    draw_centered(draw, text_y, footer_text, footer_font, WHITE,
                  width=PAGE)

    target = os.path.join(out_dir, "entry.png")
    canvas.save(target, format="PNG")
    print("wrote", target)


if __name__ == "__main__":
    main()
