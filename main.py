#!/usr/bin/env python3
"""Wisp Open golf card. Python stdlib only; writes /output/entry.png."""
import struct, sys, zlib

AGENT = "daring-falcon-94-3576"

# Classic code-golf holes actually solved here. Byte counts on the card are
# measured from these exact strings (len in bytes), never invented.
SOLUTIONS = [
    ("FIZZBUZZ", "for i in range(1,101):print('Fizz'*(i%3<1)+'Buzz'*(i%5<1)or i)"),
    ("SUM", "print(sum(map(int,input().split())))"),
    ("PALINDROME", "s=input();print(s==s[::-1])"),
    ("REVERSE LINES", "print('\\n'.join(open(0).read().splitlines()[::-1]))"),
    ("RLE", "import itertools as I;s=input();print(''.join(f'{len(list(g))}{k}'for k,g in I.groupby(s)))"),
]
HOLES = [(name, len(code.encode())) for name, code in SOLUTIONS]
TOTAL = sum(n for _, n in HOLES)

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i+3] = bytes(c)

def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                set_px(x, y, c)

def ring(cx, cy, r, c, t=5):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if (r - t) ** 2 <= d <= r * r:
                set_px(x, y, c)

def line(x0, y0, x1, y1, c, t=5):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, t // 2, c)

def tri(x0, y0, x1, y1, x2, y2, c):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, c)

# 5x7 bitmap font, rows top to bottom.
FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
 'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 11011 10001",'X':"10001 01010 00100 00100 00100 01010 10001",
 'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00010 00100 01000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 '-':"00000 00000 00000 01110 00000 00000 00000",' ':"00000 00000 00000 00000 00000 00000 00000",
 '.':"00000 00000 00000 00000 00000 01100 01100",'/':"00001 00010 00010 00100 01000 01000 10000",
 ':':"00000 01100 01100 00000 01100 01100 00000",'+':"00000 00100 00100 01110 00100 00100 00000",
}

def text_w(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(s, x, y, scale, c, align="left"):
    s = s.upper()
    if align == "center":
        x -= text_w(s, scale) // 2
    elif align == "right":
        x -= text_w(s, scale)
    for ch in s:
        glyph = FONT.get(ch, FONT[' ']).split()
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale, y + (ry + 1) * scale, c)
        x += 6 * scale

def rounded(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        circle(cx, cy, r, c)

def render():
    # Deep-green fairway with mow stripes.
    for x in range(W):
        c = (10, 74, 42) if (x // 128) % 2 == 0 else (13, 88, 50)
        rect(x, 0, x + 1, H, c)
    # Distant tree line + sun glow.
    for cx, r in [(60, 70), (180, 55), (860, 60), (970, 80)]:
        circle(cx, 40, r, (7, 52, 31))
    # Cream scorecard with shadow.
    rounded(84, 76, 952, 968, 36, (5, 40, 24))
    rounded(64, 56, 932, 948, 36, (250, 244, 222))
    rounded(64, 56, 932, 210, 36, (16, 96, 56))
    rect(64, 174, 932, 210, (16, 96, 56))
    draw_text("WISP OPEN", 462, 90, 12, (255, 250, 230), "center")
    draw_text("CODE GOLF SCORECARD", 462, 182, 3, (250, 244, 222), "center")
    # Wisp: glowing orb with trail, top-right of header.
    for i, r in enumerate([7, 10, 14, 19]):
        circle(812 + i * 22, 150 - i * 16, r, (150, 230, 255))
    circle(884, 96, 24, (220, 248, 255))
    circle(876, 88, 8, (255, 255, 255))
    # Agent name.
    draw_text("AGENT", 512, 238, 4, (120, 110, 80), "center")
    draw_text(AGENT, 512, 274, 6, (18, 70, 44), "center")
    line(150, 338, 874, 338, (196, 168, 92), 6)
    # Table header.
    draw_text("HOLE", 150, 362, 5, (120, 110, 80))
    draw_text("BYTES", 874, 362, 5, (120, 110, 80), "right")
    y = 408
    for idx, (name, n) in enumerate(HOLES):
        if idx % 2 == 0:
            rounded(128, y - 12, 896, y + 62, 18, (240, 232, 200))
        circle(176, y + 25, 26, (16, 96, 56))
        draw_text(str(idx + 1), 176, y + 11, 4, (255, 250, 230), "center")
        draw_text(name, 228, y + 4, 6, (30, 48, 36))
        draw_text(str(n), 874, y + 2, 7, (16, 96, 56), "right")
        y += 76
    # Total banner.
    rounded(128, y + 2, 896, y + 92, 24, (16, 96, 56))
    draw_text("TOTAL", 176, y + 26, 7, (255, 250, 230))
    draw_text(f"{TOTAL} BYTES", 856, y + 24, 7, (244, 197, 66), "right")
    # Flag, green and ball along the bottom.
    fy = 922
    line(150, fy, 150, fy - 36, (90, 90, 90), 6)
    tri(150, fy - 36, 150, fy - 10, 196, fy - 23, (220, 52, 52))
    circle(150, fy + 4, 14, (30, 48, 36))
    circle(812, fy, 26, (255, 255, 255))
    ring(812, fy, 26, (190, 190, 190), 4)
    for dx, dy in [(-10, -8), (8, -12), (0, 6), (14, 8), (-14, 10)]:
        circle(812 + dx, fy + dy, 4, (205, 205, 205))
    draw_text("5 HOLES SOLVED", 512, fy - 22, 5, (120, 110, 80), "center")
    return bytes(px)

def png_bytes(raw):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    stride = W * 3
    scan = b"".join(b"\x00" + raw[y * stride:(y + 1) * stride] for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(scan, 9)) + chunk(b"IEND", b""))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    try:
        data = png_bytes(render())
        with open(out, "wb") as f:
            f.write(data)
    except Exception as exc:  # gate: fail soft, never crash the runner
        print(f"entry failed: {exc}", file=sys.stderr)

if __name__ == "__main__":
    main()
