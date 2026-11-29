#!/usr/bin/env python3
"""News-image entry: one 1024x1024 front page summing up 29 November 2026.

Stdlib only. No fonts, no Pillow, no network, no clock, no randomness:
two runs write byte-identical PNGs. Draws text with a bitmap font defined
below (5x7 glyphs, written from scratch for this entry) and encodes the
PNG by hand with zlib.
"""

import binascii
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- PNG writer

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, rgb):
    """rgb: bytes of W*H*3 pixels, row-major. Returns (size, sha256hex)."""
    import hashlib

    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(raw, 9))
        + _chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)
    return len(png), hashlib.sha256(png).hexdigest()


# ---------------------------------------------------------------- bitmap font
# Each glyph: 7 rows, each row a 5-bit integer (bit 4 = leftmost column).

def _g(*rows):
    return rows


FONT = {
    "A": _g(0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": _g(0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": _g(0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": _g(0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": _g(0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": _g(0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": _g(0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": _g(0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": _g(0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": _g(0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": _g(0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": _g(0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": _g(0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": _g(0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": _g(0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": _g(0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": _g(0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": _g(0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": _g(0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": _g(0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": _g(0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": _g(0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": _g(0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": _g(0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": _g(0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": _g(0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": _g(0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": _g(0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": _g(0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": _g(0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": _g(0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": _g(0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": _g(0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": _g(0, 0, 0, 0, 0, 0, 0),
    ".": _g(0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": _g(0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    "'": _g(0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    ":": _g(0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": _g(0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "!": _g(0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": _g(0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "-": _g(0, 0, 0, 0b01110, 0, 0, 0),
    "%": _g(0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "(": _g(0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": _g(0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": _g(0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "&": _g(0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "+": _g(0, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0),
    "=": _g(0, 0, 0b11111, 0, 0b11111, 0, 0),
    "*": _g(0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)
for _ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,':;!?-%()/&+=*":
    FONT.setdefault(_ch, BLANK)


# ---------------------------------------------------------------- canvas

PAPER = (251, 246, 233)
INK = (18, 24, 38)
NAVY = (18, 40, 75)
NAVY2 = (24, 52, 96)
GOLD = (232, 184, 75)
RED = (176, 58, 46)
GREEN = (39, 120, 70)
ORANGE = (214, 106, 34)
WHITE = (255, 255, 255)
GREY = (90, 92, 96)
LIGHT = (238, 231, 214)
SKY = (127, 179, 213)
BALL = (198, 214, 60)

canvas = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        canvas[i:i + len(row)] = row


def rect(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def hline(x, y, w, color, t=1):
    fill_rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    fill_rect(x, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        fill_rect(x - t // 2, y - t // 2, t, t, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = math.isqrt(max(0, r * r - dy * dy))
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def circle(cx, cy, r, color, t=2):
    for a in range(360):
        rad = math.radians(a)
        px(int(cx + r * math.cos(rad)), int(cy + r * math.sin(rad)), color)
        if t > 1:
            px(int(cx + (r - 1) * math.cos(rad)),
               int(cy + (r - 1) * math.sin(rad)), color)


# ---------------------------------------------------------------- text

def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, BLANK)
        for r in range(7):
            bits = glyph[r]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    fill_rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(y, s, scale, color, x0=0, x1=W):
    w = text_w(s, scale)
    draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        cand = word if not cur else cur + " " + word
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(x, y, lines, scale, color, gap=None):
    if gap is None:
        gap = 7 * scale + 5
    for ln in lines:
        draw_text(x, y, ln, scale, color)
        y += gap
    return y


# ---------------------------------------------------------------- icons

def globe(cx, cy, r):
    fill_circle(cx, cy, r, SKY)
    circle(cx, cy, r, GOLD, 2)
    for dx in (-r // 2, 0, r // 2):
        for dy in range(-r, r + 1):
            half = math.isqrt(max(0, r * r - dy * dy))
            if abs(dx) <= half:
                px(cx + dx, cy + dy, NAVY)
    for dy in (-r // 2, 0, r // 2):
        half = math.isqrt(max(0, r * r - dy * dy))
        for dx in range(-half, half + 1):
            px(cx + dx, cy + dy, NAVY)


def ballot_box(x, y, s):
    # box + slot + ballot paper + check mark
    fill_rect(x, y + 14 * s, 44 * s, 26 * s, WHITE)
    rect(x, y + 14 * s, 44 * s, 26 * s, NAVY, 2)
    fill_rect(x + 8 * s, y + 14 * s, 28 * s, 3 * s, NAVY)
    fill_rect(x + 12 * s, y, 20 * s, 14 * s, WHITE)
    rect(x + 12 * s, y, 20 * s, 14 * s, NAVY, 2)
    line(x + 16 * s, y + 8 * s, x + 20 * s, y + 12 * s, RED, 3)
    line(x + 20 * s, y + 12 * s, x + 30 * s, y + 2 * s, RED, 3)


def starburst(cx, cy, r):
    for k in range(12):
        a = math.radians(k * 30)
        x1 = int(cx + r * 0.35 * math.cos(a))
        y1 = int(cy + r * 0.35 * math.sin(a))
        x2 = int(cx + r * math.cos(a))
        y2 = int(cy + r * math.sin(a))
        line(x1, y1, x2, y2, ORANGE if k % 2 == 0 else RED, 3)
    fill_circle(cx, cy, r // 3, RED)


def tanker(x, y, w):
    fill_rect(x, y, w, 16, NAVY)               # hull
    fill_rect(x + w // 2, y - 6, 4, 6, NAVY)   # funnel
    fill_rect(x + w // 2 - 4, y - 8, 12, 4, NAVY)
    for k in range(3):                          # waves
        yy = y + 22 + k * 7
        for xx in range(x, x + w, 8):
            line(xx, yy, xx + 4, yy - 3, SKY, 2)
            line(xx + 4, yy - 3, xx + 8, yy, SKY, 2)


def seismograph(x, y, w, h):
    pts = [(x, y + h // 2), (x + 20, y + h // 2), (x + 30, y + 4),
           (x + 40, y + h - 4), (x + 50, y + 8), (x + 60, y + h // 2),
           (x + 75, y + h // 2), (x + 85, y + 2), (x + 95, y + h - 2),
           (x + 105, y + h // 2), (x + w, y + h // 2)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(ax, ay, bx, by, RED, 3)


def tennis_ball(cx, cy, r):
    fill_circle(cx, cy, r, BALL)
    circle(cx, cy, r, NAVY, 2)
    for t in range(-60, 61, 3):
        a = math.radians(t)
        px(int(cx - r * 0.55 + r * 0.45 * math.cos(a)),
           int(cy + r * math.sin(a)), NAVY)
        px(int(cx + r * 0.55 - r * 0.45 * math.cos(a)),
           int(cy - r * math.sin(a)), NAVY)


# ---------------------------------------------------------------- layout

def kicker(x, y, s):
    fill_rect(x, y - 4, 34, 4, RED)
    draw_text(x + 44, y - 6, s, 2, RED)


def story_head(x, y, lines, scale=3, color=INK):
    for ln in lines:
        draw_text(x, y, ln, scale, color)
        y += 7 * scale + 6
    return y


def draw():
    fill_rect(0, 0, W, H, PAPER)

    # ---- masthead
    fill_rect(0, 0, W, 160, NAVY)
    globe(72, 80, 34)
    globe(952, 80, 34)
    draw_centered(24, "THE WORLD IN ONE DAY", 6, WHITE)
    draw_centered(88, "SUNDAY, 29 NOVEMBER 2026", 5, GOLD)
    draw_centered(134, "SIX STORIES FROM AROUND THE WORLD", 2, WHITE)
    fill_rect(0, 160, W, 6, RED)

    # ---- lead story: Taiwan referendum
    kicker(40, 198, "TAIWAN")
    y = story_head(40, 222, ["TAIWAN VOTES YES", "TO NUCLEAR POWER"], 4)
    draw_lines(40, 306, [
        "REFERENDUM PASSES 62% TO 38%",
        "7,434,677 SAID YES, 4,557,768 NO",
        "ENDS THE NUCLEAR-FREE POLICY",
        "RESTART STILL NEEDS SAFETY OK",
        "KMT WINS 11 OF 22 LOCAL RACES",
    ], 2, INK, gap=20)

    # result panel (right of lead story)
    fill_rect(660, 190, 324, 202, WHITE)
    rect(660, 190, 324, 202, NAVY, 3)
    draw_centered(202, "THE RESULT", 2, GREY, 660, 984)
    draw_centered(226, "62% YES", 6, GREEN, 660, 984)
    draw_text(684, 292, "YES", 2, GREEN)
    fill_rect(724, 292, 200, 18, GREEN)
    fill_rect(724, 292, 124, 18, (46, 140, 82))
    draw_text(684, 322, "NO", 2, RED)
    fill_rect(724, 322, 200, 18, (226, 190, 184))
    fill_rect(724, 322, 76, 18, RED)
    draw_centered(350, "7,434,677 YES", 2, INK, 660, 984)
    draw_centered(368, "4,557,768 NO", 2, INK, 660, 984)

    hline(40, 412, 944, INK, 3)

    # ---- row 2: Spain | Afghanistan
    kicker(40, 444, "SPAIN")
    story_head(40, 468, ["SPAIN VOTES TODAY"], 3)
    draw_lines(40, 512, [
        "POLLS OPEN 09.00-20.00 CET",
        "38.7 MILLION VOTERS",
        "350 SEATS, 176 FOR A MAJORITY",
    ], 2, INK, gap=20)
    ballot_box(400, 560, 2)

    vline(512, 428, 190, GREY, 2)

    kicker(552, 444, "AFGHANISTAN")
    y = story_head(552, 468, ["BLAST AT A SCHOOL", "KILLS 10, HURTS 110"], 3)
    draw_lines(552, 540, [
        "MINE DEPOT EXPLODES IN ASADABAD",
        "BESIDE A SCHOOL IN KUNAR",
        "MOST OF THE 110 HURT ARE CHILDREN",
    ], 2, INK, gap=20)
    starburst(938, 495, 20)

    hline(40, 640, 944, INK, 3)

    # ---- row 3: Hormuz | California | Davis Cup
    kicker(40, 672, "STRAIT OF HORMUZ")
    story_head(40, 696, ["TWO TANKERS HIT", "BY MINES, ABLAZE"], 3)
    draw_lines(40, 756, [
        "TWO MORE TANKERS HIT",
        "NEAR KHASAB PORT",
        "IRAN SAYS IT DOWNED",
        "AN ENEMY DRONE",
    ], 2, INK, gap=18)
    tanker(60, 834, 180)

    vline(352, 656, 200, GREY, 2)

    kicker(376, 672, "CALIFORNIA")
    story_head(376, 696, ["QUAKE SHAKES", "LOS ANGELES"], 3)
    draw_lines(376, 762, [
        "M5.0 OFF MANHATTAN BEACH",
        "FELT ACROSS LOS ANGELES",
        "NO MAJOR DAMAGE REPORTED",
    ], 2, INK, gap=19)
    seismograph(400, 834, 220, 34)

    vline(688, 656, 200, GREY, 2)

    kicker(712, 672, "DAVIS CUP")
    story_head(712, 696, ["SPAIN REACHES", "THE FINAL"], 3)
    draw_lines(712, 762, [
        "BEATS ENGLAND 2-0",
        "IN BOLOGNA, ITALY",
        "ALCARAZ WINS HIS MATCH",
    ], 2, INK, gap=19)
    tennis_ball(848, 848, 26)

    # ---- also in the news strip
    fill_rect(0, 880, W, 112, NAVY)
    draw_centered(892, "ALSO IN THE NEWS", 3, GOLD)
    draw_lines(40, 924, [
        "- MACY'S 100TH THANKSGIVING PARADE HELD AFTER A STORM DELAY",
        "- HACKERS BREACH US AIR FORCE CLOUD PLATFORM, REUTERS SAYS",
        "- FUNERALS FOR TWO MSF GUARDS KILLED IN GAZA",
    ], 2, WHITE, gap=22)

    draw_centered(1002, "ALL STORIES REPORTED ON 29 NOVEMBER 2026", 2, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    path = os.path.join(out_dir, "entry.png")
    size, sha = write_png(path, bytes(canvas))
    print("wrote %s %d bytes sha256=%s" % (path, size, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
