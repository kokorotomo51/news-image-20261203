#!/usr/bin/env python3
"""Draw one image summing up the world news of Thursday 3 December 2026.

Standard library only. The program writes /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png outside the grader) as a deterministic
1024x1024 RGB PNG: no randomness, no clock, no network, so two runs
write byte-identical files.

Design: a one-page newspaper front page. A masthead names the day,
a hero panel carries the day's biggest story, and five smaller
panels cover the other consequential stories across regions and
fields. Every panel pairs a simple drawn picture with a short
headline and caption, so the day reads from the image alone.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
CARD = (255, 253, 247)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
NAVY_DK = (20, 38, 64)
RED = (179, 38, 30)
GOLD = (212, 160, 32)
GOLD_DK = (166, 118, 18)
SKY = (198, 214, 226)
SKY_DK = (150, 172, 190)
GREY = (118, 118, 114)
SMOKE = (150, 148, 144)
FLAME = (230, 110, 20)
FLAME_Y = (245, 190, 40)
TEAL = (46, 110, 130)
TEAL_DK = (30, 80, 96)
GREEN = (46, 125, 80)
WHITE = (255, 255, 255)
BROWN = (96, 74, 58)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. All-caps editorial face.
FONT = {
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
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (1 unit of spacing)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, color):
    """Draw text with its top-left at (x, y). Returns the end x."""
    for ch in text:
        glyph = FONT.get(ch.upper())
        if glyph is None:
            raise ValueError("no glyph for %r" % (ch,))
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    cv.rect(x + col * scale, y + row * scale, scale, scale, color)
        x += 6 * scale
    return x


def draw_text_centered(cv, cx, y, text, scale, color):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(color) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[i:i + (x1 - x0) * 3] = row

    def hline(self, x0, x1, y, color, thick=1):
        self.rect(min(x0, x1), y, abs(x1 - x0) + 1, thick, color)

    def vline(self, x, y0, y1, color, thick=1):
        self.rect(x, min(y0, y1), thick, abs(y1 - y0) + 1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line; thick lines draw discs at each step."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx - dy
        x, y = x0, y0
        r = max(1, thick // 2)
        while True:
            self.disc(x, y, r, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def poly(self, points, color):
        """Scanline fill for a simple polygon (even-odd rule)."""
        ys = [p[1] for p in points]
        for y in range(max(min(ys), 0), min(max(ys), self.h - 1) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]), y, color)


# ---------------------------------------------------------------------- PNG
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    for typ, data in ((b"IHDR", ihdr),
                      (b"IDAT", zlib.compress(bytes(raw), 9)),
                      (b"IEND", b"")):
        out += struct.pack(">I", len(data))
        out += typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return bytes(out)


# ------------------------------------------------------------------ pictures
def draw_building_on_fire(cv, x, y, w, h):
    """A city block with a broken roof, flames and smoke."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, (168, 166, 160))  # street
    bw, bh = 150, 150
    bx, by = x + (w - bw) // 2, y + h - 26 - bh
    cv.rect(bx, by, bw, bh, (74, 78, 84))  # block
    # jagged broken roof
    cv.poly([(bx, by), (bx + 38, by - 4), (bx + 62, by + 14),
             (bx + 92, by - 8), (bx + 118, by + 10), (bx + 150, by),
             (bx + 150, by + 22), (bx, by + 22)], (58, 62, 68))
    # windows
    for row in range(4):
        for col in range(4):
            wx, wy = bx + 16 + col * 34, by + 34 + row * 30
            cv.rect(wx, wy, 18, 16, SKY_DK if (row + col) % 3 else GOLD)
    # flames above the break
    for cx, cy, r, col in ((bx + 78, by - 8, 26, FLAME),
                           (bx + 96, by - 16, 18, FLAME_Y),
                           (bx + 62, by - 2, 14, FLAME_Y)):
        cv.disc(cx, cy, r, col)
    cv.poly([(bx + 66, by + 8), (bx + 82, by - 34), (bx + 98, by + 8)], FLAME)
    # smoke
    for cx, cy, r in ((bx + 118, by - 52, 14), (bx + 132, by - 74, 18),
                      (bx + 112, by - 96, 12)):
        cv.disc(cx, cy, r, SMOKE)


def draw_tanker(cv, x, y, w, h):
    """An oil tanker on the water with fire on deck; stays in bounds."""
    cv.rect(x, y, w, h, SKY)
    sea_y = y + h - 26
    cv.rect(x, sea_y, w, h - (sea_y - y), TEAL)
    # waves
    for wy in (sea_y + 10, sea_y + 20):
        for wx in range(x + 4, x + w - 8, 26):
            cv.line(wx, wy, wx + 12, wy - 5, WHITE, 2)
            cv.line(wx + 12, wy - 5, wx + 24, wy, WHITE, 2)
    # hull
    hx, hy, hw = x + 26, sea_y - 24, w - 52
    cv.poly([(hx, hy), (hx + hw - 22, hy), (hx + hw, hy + 20),
             (hx + 8, hy + 26)], (58, 48, 44))
    cv.rect(hx + 6, hy - 18, 44, 18, (196, 60, 48))  # deckhouse
    cv.rect(hx + 56, hy - 24, 13, 24, INK)  # funnel
    cv.rect(hx + hw - 40, hy - 12, 26, 12, BROWN)  # cargo block
    # fire amidships
    for cx, cy, r, col in ((hx + hw // 2, hy - 12, 12, FLAME),
                           (hx + hw // 2 + 9, hy - 19, 8, FLAME_Y),
                           (hx + hw // 2 - 10, hy - 8, 7, FLAME_Y)):
        cv.disc(cx, cy, r, col)
    cv.poly([(hx + hw // 2 - 12, hy - 4), (hx + hw // 2, hy - 26),
             (hx + hw // 2 + 12, hy - 4)], FLAME)


def draw_chip(cv, x, y, w, h):
    """A microchip: dark square, pins, glowing core; fits its box."""
    cv.rect(x, y, w, h, (232, 236, 240))
    pin = 8
    s = h - 2 * pin - 8
    sx, sy = x + (w - s) // 2, y + pin + 4
    for i in range(4):  # pins
        px = sx + 8 + i * ((s - 16) // 3)
        cv.rect(px, sy - pin, 6, pin, INK)
        cv.rect(px, sy + s, 6, pin, INK)
        py = sy + 8 + i * ((s - 16) // 3)
        cv.rect(sx - pin, py, pin, 6, INK)
        cv.rect(sx + s, py, pin, 6, INK)
    cv.rect(sx, sy, s, s, NAVY_DK)
    cv.rect(sx + 8, sy + 8, s - 16, s - 16, NAVY)
    cv.rect(sx + s // 2 - 9, sy + s // 2 - 9, 18, 18, GOLD)
    cv.rect(sx + s // 2 - 4, sy + s // 2 - 4, 8, 8, NAVY_DK)


def draw_coin_falling(cv, x, y, w, h):
    """A gold coin with a red falling arrow and chart line; fits its box."""
    cv.rect(x, y, w, h, (232, 236, 240))
    cx, cy, r = x + w // 2 - 24, y + h // 2 - 4, 26
    # falling chart line
    pts = [(x + 12, y + 12), (x + 48, y + 18), (x + 82, y + 16),
           (x + 118, y + 30), (x + 156, y + 46), (x + 196, y + 64)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    cv.disc(cx, cy, r, GOLD)
    cv.disc(cx, cy, r - 5, (232, 184, 64))
    draw_text(cv, cx - 10, cy - 14, "B", 4, GOLD_DK)
    # down arrow
    ax, ay = x + w - 46, y + h - 42
    cv.poly([(ax, ay), (ax + 26, ay), (ax + 26, ay + 16), (ax + 36, ay + 16),
             (ax + 13, ay + 38), (ax - 10, ay + 16), (ax, ay + 16)], RED)


def draw_parliament(cv, x, y, w, h):
    """A parliament house: pediment, columns, flag; fits a narrow box."""
    cv.rect(x, y, w, h, (232, 236, 240))
    bx, by, bw = x + 14, y + h - 34, w - 28
    cv.rect(bx, by, bw, 8, (150, 146, 138))
    for i in range(4):  # columns
        cx = bx + 8 + i * 24
        cv.rect(cx, by - 44, 15, 44, WHITE)
        cv.rect(cx - 3, by - 50, 21, 7, INK)
    cv.poly([(bx - 4, by - 50), (bx + bw // 2, by - 84),
             (bx + bw + 4, by - 50)], NAVY)
    # flag on the pediment
    fx, fy = bx + bw // 2, by - 84
    cv.vline(fx, fy - 26, fy, INK, 3)
    cv.rect(fx + 3, fy - 26, 26, 7, (255, 153, 51))
    cv.rect(fx + 3, fy - 19, 26, 7, WHITE)
    cv.rect(fx + 3, fy - 12, 26, 7, GREEN)
    cv.disc(fx + 16, fy - 16, 3, NAVY)


def draw_flags(cv, x, y, w, h):
    """The French tricolour and the Danish cross, small and side by side."""
    cv.rect(x, y, w, h, (232, 236, 240))
    fw, fh = 52, 40
    fy = y + 52
    # France
    fx1 = x + 10
    cv.rect(fx1, fy, 18, fh, NAVY)
    cv.rect(fx1 + 18, fy, 17, fh, WHITE)
    cv.rect(fx1 + 35, fy, 17, fh, RED)
    cv.vline(fx1 - 5, fy - 18, fy + fh + 6, INK, 3)
    # Denmark
    fx2 = fx1 + fw + 18
    cv.rect(fx2, fy, fw, fh, RED)
    cv.rect(fx2, fy + fh // 2 - 6, fw, 12, WHITE)
    cv.rect(fx2 + 15, fy, 12, fh, WHITE)
    cv.vline(fx2 - 5, fy - 18, fy + fh + 6, INK, 3)
    cv.hline(x + 8, x + w - 8, fy + fh + 14, INK, 2)


# ------------------------------------------------------------------ panels
def panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 2, INK)
    cv.rect(x, y, 2, h, INK)
    cv.rect(x + w - 2, y, 2, h, INK)
    cv.rect(x, y + h - 2, w, 2, INK)


def kicker(cv, x, y, text):
    draw_text(cv, x, y, text, 2, RED)
    return y + 20


def headline(cv, x, y, lines, scale, color=INK):
    for line in lines:
        draw_text(cv, x, y, line, scale, color)
        y += 7 * scale + 4
    return y


def caption(cv, x, y, text, scale, max_width):
    for line in wrap_text(text, scale, max_width):
        draw_text(cv, x, y, line, scale, INK)
        y += 7 * scale + 3
    return y


def build():
    cv = Canvas(W, H, PAPER)

    # ---------------------------------------------------------- masthead
    cv.rect(0, 0, W, 118, NAVY)
    cv.rect(0, 118, W, 6, RED)
    draw_text_centered(cv, W // 2, 16, "THE WORLD IN ONE DAY", 2, (200, 210, 226))
    draw_text_centered(cv, W // 2, 46, "THURSDAY 3 DECEMBER 2026", 6, WHITE)
    cv.hline(60, W - 60, 106, (200, 210, 226), 2)

    # ---------------------------------------------------------- hero: Kyiv
    hx, hy, hw, hh = 28, 132, 968, 336
    panel(cv, hx, hy, hw, hh)
    draw_building_on_fire(cv, hx + 16, hy + 16, 320, hh - 32)
    tx = hx + 352
    y = kicker(cv, tx, hy + 26, "UKRAINE - WAR IN EUROPE")
    y = headline(cv, tx, y + 6, ["STRIKE HITS KYIV", "SHOPPING CENTRE"], 5)
    y = caption(cv, tx, y + 10,
                "A Russian strike hits the roof of a shopping "
                "centre in Obolon, northern Kyiv, killing at least "
                "four and starting a fire, mayor Vitali Klitschko says.",
                2, hw - 352 - 24)
    cv.hline(tx, hx + hw - 24, y + 8, RED, 3)
    draw_text(cv, tx, y + 20, "DAY OF MOURNING DECLARED FOR FRIDAY",
              2, (90, 88, 84))

    # ---------------------------------------------------------- row of three
    row_y, row_h = 484, 256
    widths = [313, 313, 314]
    xs = [28, 28 + 313 + 14, 28 + 313 + 14 + 313 + 14]
    stories = [
        ("STRAIT OF HORMUZ", draw_tanker,
         ["TANKER HITS", "MINE IN HORMUZ"],
         "Iran says it exploded and caught fire "
         "leaving the strait."),
        ("WASHINGTON", draw_chip,
         ["HUANG ADMITS", "CHIP SMUGGLING", "TO CHINA"],
         "Nvidia chief tells Senate chips are "
         "smuggled to China."),
        ("MARKETS", draw_coin_falling,
         ["BITCOIN SINKS", "TO TWO-YEAR LOW"],
         "Fall follows a US warning on encryption, "
         "no breach of Bitcoin shown."),
    ]
    for (kick, draw, lines, cap), px, pw in zip(stories, xs, widths):
        panel(cv, px, row_y, pw, row_h)
        draw(cv, px + 14, row_y + 12, pw - 28, 76)
        y = kicker(cv, px + 14, row_y + 94, kick)
        y = headline(cv, px + 14, y + 4, lines, 3)
        caption(cv, px + 14, y + 4, cap, 2, pw - 28)

    # ---------------------------------------------------------- row of two
    row2_y, row2_h = 754, 186
    halves = [(28, 477), (28 + 477 + 14, 477)]
    # New Delhi
    px, pw = halves[0]
    panel(cv, px, row2_y, pw, row2_h)
    draw_parliament(cv, px + 12, row2_y + 12, 132, row2_h - 24)
    tx = px + 152
    y = kicker(cv, tx, row2_y + 18, "NEW DELHI")
    y = headline(cv, tx, y + 4, ["INDIA VOTES TO", "EXPAND PARLIAMENT"], 3)
    caption(cv, tx, y + 4,
            "Rajya Sabha passes delimitation bills 177-65, "
            "Lok Sabha ceiling rises to 850 seats.", 2, pw - 152 - 14)
    # Europe
    px, pw = halves[1]
    panel(cv, px, row2_y, pw, row2_h)
    draw_flags(cv, px + 12, row2_y + 12, 132, row2_h - 24)
    tx = px + 152
    y = kicker(cv, tx, row2_y + 18, "EUROPE - DEFENCE")
    y = headline(cv, tx, y + 4,
                 ["FRANCE, DENMARK", "SIGN DETERRENCE", "DECLARATION"], 3)
    caption(cv, tx, y + 4,
            "Leaders sign a declaration to cooperate "
            "on nuclear deterrence.", 2, pw - 152 - 14)

    # ---------------------------------------------------------- footer
    draw_text_centered(cv, W // 2, 952,
                       "ALL EVENTS FIRST REPORTED ON 3 DECEMBER 2026", 2, INK)
    draw_text_centered(cv, W // 2, 976,
                       "AS REPORTED ON THE DAY BY REUTERS AND AFP", 2,
                       (90, 88, 84))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
