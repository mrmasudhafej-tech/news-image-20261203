#!/usr/bin/env python3
"""Newspaper front page for Thursday 3 December 2026.

Draws the whole image from code with the Python standard library only:
a small RGB canvas, a hand-defined 5x7 bitmap alphabet, simple shapes
(rectangles, circles, lines), and a minimal PNG encoder. No network,
no fonts, no image files are read. The output is deterministic: the
same bytes are produced on every run.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (163, 31, 31)
BLUE = (31, 58, 95)
GOLD = (196, 154, 52)
GREY = (96, 92, 84)
LIGHT = (233, 226, 210)
WHITE = (255, 255, 255)
SKY = (168, 196, 214)
SEA = (94, 138, 168)

# 5x7 bitmap glyphs, one string per row, "#" = filled pixel.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}


class Canvas:
    """A plain RGB canvas backed by a bytearray."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            index = (y * self.width + x) * 3
            self.pixels[index:index + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        for row in range(max(y, 0), min(y + h, self.height)):
            start = (row * self.width + max(x, 0)) * 3
            span = min(x + w, self.width) - max(x, 0)
            if span > 0:
                self.pixels[start:start + span * 3] = bytes(colour) * span

    def rect_outline(self, x, y, w, h, colour, thickness=2):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for ox in range(thickness):
                for oy in range(thickness):
                    self.set_pixel(x + ox, y + oy, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, radius, colour, filled=True):
        for y in range(cy - radius, cy + radius + 1):
            for x in range(cx - radius, cx + radius + 1):
                dist = (x - cx) ** 2 + (y - cy) ** 2
                if filled:
                    if dist <= radius * radius:
                        self.set_pixel(x, y, colour)
                else:
                    if abs(dist - radius * radius) <= radius * 2:
                        self.set_pixel(x, y, colour)

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, scale, colour):
        cursor = x
        for char in text.upper():
            glyph = GLYPHS.get(char, GLYPHS[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(
                            cursor + col * scale, y + row * scale,
                            scale, scale, colour)
            cursor += 6 * scale
        return cursor

    def draw_centred(self, cx, y, text, scale, colour):
        x = cx - self.text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, colour)
        return x

    def wrap(self, text, scale, max_width):
        """Greedy word wrap returning a list of lines that fit max_width."""
        words = text.split(" ")
        lines = []
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if self.text_width(trial, scale) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def draw_wrapped(self, x, y, text, scale, colour, max_width,
                     line_gap=6):
        lines = self.wrap(text, scale, max_width)
        for i, line_text in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + line_gap), line_text,
                           scale, colour)
        return len(lines)


def write_png(canvas, path):
    """Encode the canvas as an 8-bit RGB PNG (filter type 0 per row)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    compressed = zlib.compress(bytes(raw), level=9)

    def chunk(kind, data):
        piece = kind + data
        return (struct.pack(">I", len(data)) + piece +
                struct.pack(">I", zlib.crc32(piece) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
           chunk(b"IDAT", compressed) + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)
    return png


def draw_globe(canvas, cx, cy, radius):
    """A simple globe: blue disc, meridian lines, and land blobs."""
    canvas.circle(cx, cy, radius, SEA, filled=True)
    canvas.circle(cx, cy, radius, INK, filled=False)
    # Meridians and parallels, clipped roughly by the disc.
    for offset in (-radius // 2, 0, radius // 2):
        canvas.line(cx + offset, cy - radius + 6, cx + offset,
                    cy + radius - 6, WHITE, thickness=2)
    for offset in (-radius // 2, radius // 2):
        canvas.line(cx - radius + 6, cy + offset, cx + radius - 6,
                    cy + offset, WHITE, thickness=2)
    # Land blobs: rough continent shapes made of small discs.
    land = [(cx - 34, cy - 26), (cx - 18, cy - 34), (cx + 30, cy + 8),
            (cx + 44, cy - 14), (cx - 6, cy + 34), (cx + 12, cy + 40)]
    for lx, ly in land:
        canvas.circle(lx, ly, 13, (74, 122, 74), filled=True)
    canvas.circle(cx, cy, radius, INK, filled=False)


def draw_icon(canvas, kind, x, y, size, colour):
    """Tiny pictogram in a story box: gavel, burst, ballot, cloud."""
    if kind == "gavel":
        canvas.fill_rect(x + size // 2 - 4, y + 6, 8, size - 26, colour)
        canvas.fill_rect(x + 8, y + size - 22, size - 16, 7, colour)
        canvas.fill_rect(x + size // 2 - 16, y + 2, 32, 12, colour)
    elif kind == "burst":
        cx, cy = x + size // 2, y + size // 2 - 6
        for dx, dy in ((0, -22), (16, -16), (22, 0), (16, 16),
                       (0, 22), (-16, 16), (-22, 0), (-16, -16)):
            canvas.line(cx, cy, cx + dx, cy + dy, colour, thickness=4)
        canvas.circle(cx, cy, 8, colour, filled=True)
    elif kind == "ballot":
        canvas.fill_rect(x + 10, y + 16, size - 20, size - 30, colour)
        canvas.fill_rect(x + 16, y + 8, size - 32, 10, WHITE)
        canvas.line(x + 14, y + 34, x + size // 2, y + size - 18,
                    WHITE, thickness=4)
        canvas.line(x + size // 2, y + size - 18, x + size - 14,
                    y + 22, WHITE, thickness=4)
    elif kind == "cloud":
        canvas.circle(x + 22, y + 26, 14, colour, filled=True)
        canvas.circle(x + 42, y + 20, 18, colour, filled=True)
        canvas.circle(x + 58, y + 30, 12, colour, filled=True)
        canvas.fill_rect(x + 12, y + 30, 56, 12, colour)
        for drop_x in (x + 20, x + 40, x + 58):
            canvas.line(drop_x, y + 50, drop_x, y + 62, colour,
                        thickness=4)


def story_box(canvas, x, y, w, h, kicker, headline, deck, icon):
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.rect_outline(x, y, w, h, INK, thickness=2)
    canvas.fill_rect(x, y, w, 30, RED)
    canvas.draw_text(x + 12, y + 7, kicker, 2, WHITE)
    draw_icon(canvas, icon, x + w - 66, y + 40, 54, BLUE)
    text_w = w - 88
    lines = canvas.wrap(headline, 3, text_w)
    yy = y + 42
    for line_text in lines[:3]:
        canvas.draw_text(x + 12, yy, line_text, 3, INK)
        yy += 7 * 3 + 5
    deck_lines = canvas.wrap(deck, 2, w - 24)[:2]
    for i, deck_line in enumerate(deck_lines):
        canvas.draw_text(x + 12, yy + 4 + i * (7 * 2 + 4), deck_line,
                         2, GREY)


def build_image():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    margin = 36
    inner = WIDTH - 2 * margin

    # Masthead.
    canvas.fill_rect(margin, 26, inner, 6, INK)
    canvas.draw_centred(WIDTH // 2, 44, "THE WORLD TODAY", 8, INK)
    canvas.fill_rect(margin, 118, inner, 3, INK)
    canvas.draw_centred(WIDTH // 2, 132, "THURSDAY 3 DECEMBER 2026",
                        3, RED)
    canvas.draw_centred(WIDTH // 2, 162, "ONE DAY, TOLD IN ONE PAGE",
                        2, GREY)

    # Lead story panel.
    lead_y, lead_h = 192, 330
    canvas.fill_rect(margin, lead_y, inner, lead_h, WHITE)
    canvas.rect_outline(margin, lead_y, inner, lead_h, INK, thickness=3)
    canvas.fill_rect(margin, lead_y, inner, 34, BLUE)
    canvas.draw_text(margin + 14, lead_y + 8, "LEAD STORY  *  ASIA",
                     2, WHITE)
    canvas.draw_wrapped(margin + 16, lead_y + 48,
                        "XI AND KIM AGREE TO DEEPEN TIES", 5, INK,
                        560, line_gap=8)
    canvas.draw_wrapped(
        margin + 16, lead_y + 48 + 2 * (7 * 5 + 8) + 10,
        "NORTH KOREA'S KIM MAKES FIRST STATE VISIT TO CHINA. "
        "LEADERS IN BEIJING PLEDGE CLOSER COOPERATION.",
        2, GREY, 540, line_gap=5)
    canvas.fill_rect(margin + 16, lead_y + lead_h - 52, 300, 4, GOLD)
    canvas.draw_text(margin + 16, lead_y + lead_h - 38,
                     "CHINA - NORTH KOREA", 2, RED)
    # Globe illustration on the right of the lead panel.
    globe_cx = margin + inner - 150
    globe_cy = lead_y + 190
    draw_globe(canvas, globe_cx, globe_cy, 96)
    canvas.circle(globe_cx - 52, globe_cy - 58, 7, RED, filled=True)
    canvas.circle(globe_cx + 56, globe_cy + 44, 7, GOLD, filled=True)
    canvas.draw_text(globe_cx - 96, lead_y + lead_h - 38, "BEIJING",
                     2, INK)
    canvas.draw_text(globe_cx + 22, lead_y + lead_h - 38, "PYONGYANG",
                     2, INK)

    # Four secondary stories, two by two.
    gap = 20
    box_w = (inner - gap) // 2
    box_h = 168
    grid_y = 542
    story_box(canvas, margin, grid_y, box_w, box_h,
              "UNITED STATES", "SENATE SENDS EPSTEIN FILES BILL TO TRUMP",
              "BILL LETS STATES AND VICTIMS SUE FOR THE FILES.",
              "gavel")
    story_box(canvas, margin + box_w + gap, grid_y, box_w, box_h,
              "UKRAINE", "RUSSIAN STRIKES KILL AT LEAST 21",
              "GERMAN EMBASSY DAMAGED IN THE ATTACKS, REPORTS SAY.",
              "burst")
    story_box(canvas, margin, grid_y + box_h + gap, box_w, box_h,
              "INDIA", "INDIA VOTES TO EXPAND PARLIAMENT",
              "LOK SABHA BACKS 850 SEATS AND 33% WOMEN'S QUOTA.",
              "ballot")
    story_box(canvas, margin + box_w + gap, grid_y + box_h + gap,
              box_w, box_h, "UNITED STATES",
              "TOP COURT SPLIT ON ASSAULT WEAPON BANS",
              "JUSTICES WEIGH STATE BANS ON ASSAULT-STYLE RIFLES.",
              "gavel")

    # Bottom strip: two briefs, then the footer line.
    strip_y = 898
    canvas.fill_rect(margin, strip_y, inner, 62, LIGHT)
    canvas.rect_outline(margin, strip_y, inner, 62, INK, thickness=2)
    canvas.draw_text(margin + 12, strip_y + 10,
                     "CALIFORNIA: EXTREME RAIN BRINGS FLOODS AND MUDSLIDES",
                     2, INK)
    canvas.draw_text(margin + 12, strip_y + 34,
                     "SPORT: INDIA-NEW ZEALAND TEST ENDS IN A DRAW",
                     2, INK)
    canvas.draw_centred(WIDTH // 2, 978,
                        "ALL STORIES REPORTED ON 3 DECEMBER 2026", 2,
                        GREY)
    return canvas


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    canvas = build_image()
    write_png(canvas, out_path)


if __name__ == "__main__":
    main()
