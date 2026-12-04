#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint.

Renders a Detail Passport screenshot of the FIRST NOTE badge stamp as a
single 1024x1024 PNG, using only the Python standard library. The PNG is
encoded by hand (zlib + struct) and all text is drawn with a small 5x7
bitmap font defined below, so the output is fully deterministic.

Run:  python3 main.py            (writes /output/entry.png)
      OUTPUT_PATH=/tmp/e.png python3 main.py
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG = (13, 20, 34)          # deep passport navy
PANEL = (19, 29, 48)       # slightly lighter card
PANEL_EDGE = (43, 58, 86)  # card border
GOLD = (212, 175, 90)      # stamp gold
GOLD_BRIGHT = (238, 205, 122)
GOLD_DIM = (150, 122, 58)
INK = (240, 236, 224)      # near-white text
MUTED = (168, 178, 198)    # grey-blue labels
NOTE_HEAD = (238, 205, 122)
STAFF_LINE = (120, 130, 152)

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as strings of 0/1.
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.set(x, y, color)

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            for x in range(x0, x1 + 1):
                self.set(x, y + t, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            for y in range(y0, y1 + 1):
                self.set(x + t, y, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x + a, y + b, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, thick=1, fill=False):
        # Midpoint circle; thick rings drawn as several radii.
        for rr in range(r - thick + 1, r + 1) if not fill else range(0, r + 1):
            x, y, err = rr, 0, 1 - rr
            while x >= y:
                pts = [(cx + x, cy + y), (cx + y, cy + x), (cx - y, cy + x),
                       (cx - x, cy + y), (cx - x, cy - y), (cx - y, cy - x),
                       (cx + y, cy - x), (cx + x, cy - y)]
                for px, py in pts:
                    self.set(px, py, color)
                y += 1
                if err < 0:
                    err += 2 * y + 1
                else:
                    x -= 1
                    err += 2 * (y - x + 1)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            for x in range(cx - half, cx + half + 1):
                self.set(x, cy + dy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            half = int(rx * (1 - (dy / ry) ** 2) ** 0.5) if ry else 0
            for x in range(cx - half, cx + half + 1):
                self.set(x, cy + dy, color)

    def ring(self, cx, cy, r, color, thick):
        self.circle(cx, cy, r, color, thick=thick)

    def text(self, x, y, s, color, scale=1):
        for ch in s:
            glyph = FONT.get(ch.upper(), FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  x + col * scale + scale - 1,
                                  y + row * scale + scale - 1, color)
            x += 6 * scale

    def text_centered(self, cx, y, s, color, scale=1):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)


def draw_note(c, cx, cy, size, color):
    """One eighth-note: tilted head, stem, flag."""
    c.ellipse(cx, cy, int(size * 0.42), int(size * 0.30), color)
    stem_x = cx + int(size * 0.40)
    c.rect(stem_x, cy - size, stem_x + max(3, size // 12),
           cy + int(size * 0.10), color)
    # flag: slim diagonal wedge
    for i in range(size // 2):
        c.rect(stem_x + max(3, size // 12), cy - size + i,
               stem_x + max(3, size // 12) + max(4, size // 5 - i // 3),
               cy - size + i + max(2, size // 16), color)


def draw_star(c, cx, cy, r, color):
    c.line(cx - r, cy, cx + r, cy, color, 2)
    c.line(cx, cy - r, cx, cy + r, color, 2)
    c.line(cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2, color, 1)
    c.line(cx - r // 2, cy + r // 2, cx + r // 2, cy - r // 2, color, 1)


# ---------------------------------------------------------------- layout
def render():
    c = Canvas(W, H, BG)

    # Outer frame: double gold border, passport style.
    c.rect(18, 18, W - 19, H - 19, GOLD_DIM)
    c.rect(22, 22, W - 23, H - 23, BG)
    c.rect(30, 30, W - 31, H - 31, PANEL_EDGE)
    c.rect(32, 32, W - 33, H - 33, PANEL)

    # Header.
    c.text_centered(512, 56, "SYMPHONY PRELUDE", GOLD, 3)
    c.text_centered(512, 96, "DETAIL PASSPORT", INK, 5)
    c.hline(120, 904, 152, GOLD_DIM, 2)

    # ---- FIRST NOTE stamp: the subject, centre-upper, large.
    cx, cy, R = 512, 368, 206
    c.circle(cx, cy, R, GOLD, thick=6)
    c.circle(cx, cy, R - 14, GOLD, thick=3)
    c.circle(cx, cy, R - 26, GOLD_DIM, thick=1)
    # Small stars on the ring, top and bottom.
    draw_star(c, cx, cy - R + 8, 10, GOLD_BRIGHT)
    draw_star(c, cx - R + 8, cy, 8, GOLD)
    draw_star(c, cx + R - 8, cy, 8, GOLD)

    # Big eighth-note pair inside the stamp.
    draw_note(c, cx - 52, cy - 44, 74, GOLD_BRIGHT)
    draw_note(c, cx + 48, cy - 62, 62, GOLD)
    c.hline(cx - 100, cx + 100, cy + 38, GOLD_DIM, 2)
    c.text_centered(cx, cy + 52, "FIRST NOTE", GOLD_BRIGHT, 5)
    c.text_centered(cx, cy + 108, "SOUNDCHECK", MUTED, 2)

    # ---- Name block.
    c.text_centered(512, 622, "NAME", MUTED, 2)
    c.text_centered(512, 648, "Ruu", INK, 10)
    c.text_centered(512, 726, "@dankurniaone", GOLD, 3)

    # ---- Prelude Pass number.
    c.text_centered(512, 776, "PRELUDE PASS No. 0042", INK, 5)

    # ---- Melody staff with 8 notes.
    staff_x0, staff_x1 = 172, 852
    staff_y = 856
    for i in range(5):
        c.hline(staff_x0, staff_x1, staff_y + i * 14, STAFF_LINE, 2)
    letters = "CEGAGE DC".replace(" ", "")
    # Melody: C E G A G E D C, note heights step up then down.
    heights = [0, 1, 2, 3, 2, 1, 0, -1]
    for i, (letter, step) in enumerate(zip(letters, heights)):
        nx = staff_x0 + 48 + i * 84
        ny = staff_y + 28 - step * 14
        c.ellipse(nx, ny, 15, 11, NOTE_HEAD)
        c.rect(nx + 13, ny - 52, nx + 16, ny + 2, NOTE_HEAD)
        c.text_centered(nx, staff_y + 72, letter, INK, 3)
    c.text_centered(512, staff_y + 106, "PERSONAL 8-NOTE MELODY", MUTED, 2)

    # ---- Quiet annotations with leader lines (right margin).
    # Name.
    c.text(884, 668, "name", GOLD, 2)
    c.line(880, 676, 640, 676, GOLD_DIM, 1)
    # Pass number.
    c.text(884, 788, "pass no.", GOLD, 2)
    c.line(880, 796, 806, 796, GOLD_DIM, 1)
    # Melody.
    c.text(884, 884, "melody", GOLD, 2)
    c.line(880, 892, 852, 892, GOLD_DIM, 1)

    return c


# ---------------------------------------------------------------- PNG out
def write_png(c, path):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * c.w * 3:(y + 1) * c.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    size = write_png(render(), out)
    print(f"wrote {out} ({size} bytes)")


if __name__ == "__main__":
    main()
