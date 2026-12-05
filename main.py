#!/usr/bin/env python3
"""The World Today - Sunday 6 December 2026, in one image.

A deterministic, offline newspaper front page drawn with the Python
standard library only: a hand-written PNG encoder and a 5x7 pixel font.
Writes entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR or /output.
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (250, 247, 238)
INK = (24, 22, 20)
MUTED = (90, 84, 76)
ACCENT = (168, 28, 28)
GOLD = (176, 132, 32)
SKY = (120, 170, 205)
SAND = (222, 196, 150)
SEA = (46, 110, 150)

# ---------------------------------------------------------------- font
# 5x7 pixel font. Each glyph: 7 rows, 5 columns, '#' = ink.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".####", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#...", "####.", ".#...", ".#...", ".#...", ".#..."],
    "g": [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", ".#.#.", "#####", ".#.#."],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                row = yy * self.w
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        i = (row + xx) * 3
                        self.px[i:i + 3] = bytes(color)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, cx, y, s, scale, color):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        words, lines, cur = s.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, max_w, color, leading=None):
        leading = leading or (7 * scale + 4)
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += leading
        return y

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(raw), 9)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", idat) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- stories
DATE = "6 December 2026"

LEAD = {
    "kicker": "LEAD STORY - PAKISTAN",
    "headline": "MILITANTS SEIZE PAKISTAN MINE, HOLD FOREIGN HOSTAGES",
    "body": ("Separatist gunmen stormed Barrick's Reko Diq copper-gold camp "
             "in Balochistan before dawn, killing five people and seizing "
             "about 30 hostages, including Australians and South Africans. "
             "Security forces rescued 950 people and cleared most of the "
             "camp, but two dozen hostages were still held as the operation "
             "went on. The Balochistan Liberation Front claimed the attack."),
    "source": "Reuters / AP - " + DATE,
}

CARDS = [
    {
        "kicker": "TECHNOLOGY - UNITED STATES",
        "headline": "NVIDIA ADMITS CONTROL FAILURES",
        "body": ("Nvidia missed its Dec. 4 deadline to file results and "
                 "told the SEC it found 'material weaknesses' in its "
                 "financial controls. Shares fell 8% to $138.81 as a "
                 "board probe into CEO Jensen Huang widens."),
        "source": "SEC filing / Reuters - " + DATE,
    },
    {
        "kicker": "MIDDLE EAST - STRAIT OF HORMUZ",
        "headline": "US F-16 DOWN NEAR HORMUZ",
        "body": ("A US Air Force F-16 crashed near the Strait of Hormuz "
                 "and its pilot was rescued by an unmanned boat, US "
                 "Central Command and two US officials said."),
        "source": "CENTCOM / Reuters - " + DATE,
    },
    {
        "kicker": "CLIMATE - WORLD",
        "headline": "STRONGEST EL NINO ON RECORD",
        "body": ("The UN weather agency warned the strongest El Nino on "
                 "record will peak and persist into 2027, driving floods, "
                 "drought and heat. Ecuador and Peru declared emergencies."),
        "source": "UN / WMO - " + DATE,
    },
    {
        "kicker": "POLITICS - THE GAMBIA",
        "headline": "BARROW SEEKS THIRD TERM",
        "body": ("Voters in The Gambia cast ballots in a presidential "
                 "election as incumbent Adama Barrow seeks a third term. "
                 "Counting was under way after polls closed."),
        "source": "AP - " + DATE,
    },
]


def draw_lead_scene(c, x, y, w, h):
    """Desert mountains and a mining camp at dawn."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 52, y + 46, 26, (245, 205, 90))          # sun
    c.triangle(x, y + h, x + 90, y + 70, x + 190, y + h, (150, 120, 95))
    c.triangle(x + 120, y + h, x + 230, y + 95, x + w, y + h, (120, 95, 75))
    c.rect(x, y + h - 46, w, 46, SAND)                        # ground
    for i, (bx, bw) in enumerate([(30, 54), (100, 40), (230, 62)]):
        c.rect(x + bx, y + h - 46 - 26, bw, 26, (235, 230, 220))  # camp blocks
        c.rect(x + bx, y + h - 46 - 32, bw, 6, ACCENT)        # roofs
    c.rect(x + 168, y + h - 46 - 74, 6, 74, INK)              # headframe
    c.rect(x + 152, y + h - 46 - 74, 38, 6, INK)
    c.frame(x, y, w, h, INK, 3)


def draw_card_scene(c, idx, x, y, w, h):
    """Small flat scene strip for a story card (h ~ 48)."""
    if idx == 0:      # chip
        c.rect(x, y, w, h, (30, 34, 44))
        c.rect(x + 60, y + 8, w - 120, h - 16, (52, 130, 90))
        c.rect(x + 110, y + 16, w - 220, h - 32, (24, 60, 44))
        for i in range(6):
            px = x + 66 + i * (w - 132) // 5
            c.rect(px, y + 2, 5, 6, GOLD)
            c.rect(px, y + h - 8, 5, 6, GOLD)
    elif idx == 1:    # jet over sea
        c.rect(x, y, w, h, SKY)
        c.rect(x, y + h - 14, w, 14, SEA)
        c.triangle(x + 60, y + 26, x + 190, y + 12, x + 130, y + 34, (60, 66, 78))
        c.triangle(x + 130, y + 34, x + 190, y + 12, x + 168, y + 40, (60, 66, 78))
        c.circle(x + w - 34, y + 16, 10, (245, 205, 90))
    elif idx == 2:    # sun and waves
        c.rect(x, y, w, h, (250, 226, 170))
        c.circle(x + 70, y + 22, 15, (240, 150, 40))
        for r in range(2):
            for i in range(9):
                c.circle(x + 130 + i * 32, y + h - 12 - r * 14, 7, SEA)
    else:             # ballot box
        c.rect(x, y, w, h, (238, 234, 220))
        c.rect(x + 120, y + 18, w - 240, h - 18, (120, 60, 50))
        c.rect(x + 120, y + 18, w - 240, 6, (90, 44, 38))
        c.rect(x + w // 2 - 24, y + 2, 48, 22, (255, 255, 255))
        c.rect(x + w // 2 - 17, y + 8, 34, 4, INK)
        c.rect(x + w // 2 - 17, y + 15, 24, 4, INK)
    c.frame(x, y, w, h, INK, 2)


def main():
    c = Canvas(W, H, PAPER)
    M = 32                      # margin
    inner = W - 2 * M

    # masthead
    y = 22
    c.text_centered(W // 2, y, "THE WORLD TODAY", 8, INK)
    y += 8 * 7 + 10
    c.text_centered(W // 2, y, "SUNDAY 6 DECEMBER 2026", 4, ACCENT)
    y += 4 * 7 + 8
    c.rect(M, y, inner, 5, INK)
    c.rect(M, y + 8, inner, 2, INK)
    y += 20

    # lead story
    c.text(M, y, LEAD["kicker"], 3, ACCENT)
    y += 3 * 7 + 8
    y = c.paragraph(M, y, LEAD["headline"], 5, inner, INK,
                    leading=5 * 7 + 8)
    y += 4
    scene_w, scene_h = 330, 190
    body_w = inner - scene_w - 24
    y_body = c.paragraph(M, y, LEAD["body"], 2, body_w, INK,
                         leading=2 * 7 + 6)
    draw_lead_scene(c, M + body_w + 24, y, scene_w, scene_h)
    c.text(M, y_body + 4, LEAD["source"], 2, MUTED)
    y = max(y_body + 2 * 7 + 14, y + scene_h + 10)
    c.rect(M, y, inner, 3, INK)
    y += 14

    # 2x2 grid of smaller stories
    gap = 16
    card_w = (inner - gap) // 2
    card_h = (H - y - 30 - gap) // 2
    for idx, card in enumerate(CARDS):
        cx = M + (idx % 2) * (card_w + gap)
        cy = y + (idx // 2) * (card_h + gap)
        c.frame(cx, cy, card_w, card_h, INK, 2)
        c.rect(cx, cy, card_w, 6, ACCENT)
        pad = 14
        ty = cy + pad + 4
        c.text(cx + pad, ty, card["kicker"], 2, ACCENT)
        ty += 2 * 7 + 7
        ty = c.paragraph(cx + pad, ty, card["headline"], 4,
                         card_w - 2 * pad, INK, leading=4 * 7 + 2)
        ty += 3
        ty = c.paragraph(cx + pad, ty, card["body"], 2,
                         card_w - 2 * pad, INK, leading=2 * 7 + 3)
        ty += 3
        c.text(cx + pad, ty, card["source"], 2, MUTED)
        scene_y = ty + 2 * 7 + 4
        scene_h2 = cy + card_h - 8 - scene_y
        if scene_h2 >= 24:
            draw_card_scene(c, idx, cx + pad, scene_y,
                            card_w - 2 * pad, scene_h2)

    # footer
    c.text_centered(W // 2, H - 24,
                    "Every story names its source and the date 6 December 2026.",
                    2, MUTED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(c.to_png())
    print("wrote", path)


if __name__ == "__main__":
    main()
