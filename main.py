import math
import os
import struct
import zlib

W = H = 1024
pixels = bytearray(bytes((250, 238, 214)) * W * H)

CREAM = (250, 238, 214)
FLOOR = (233, 206, 162)
SUN = (250, 214, 110)
GINGER = (233, 158, 82)
DARK = (205, 120, 50)
BELLY = (248, 224, 178)
PINK = (240, 150, 150)
DARKBROWN = (90, 60, 45)
WHITE = (255, 255, 255)
YARN = (90, 140, 200)


def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        a = (j * W + max(0, x)) * 3
        n = max(0, min(W, x + w) - max(0, x))
        pixels[a:a + n * 3] = bytes(c) * n


def span(x0, x1, y, c):
    x0 = max(0, x0)
    x1 = min(W, x1)
    if x1 <= x0 or y < 0 or y >= H:
        return
    a = (y * W + x0) * 3
    pixels[a:a + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def disc(cx, cy, r, c):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        span(cx - dx, cx + dx + 1, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        span(cx - dx, cx + dx + 1, y, c)


def triangle(ax, ay, bx, by, cx, cy, c):
    # Fill a triangle by scanning rows between its edges.
    pts = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
    (x0, y0), (x1, y1), (x2, y2) = pts
    for y in range(max(0, y0), min(H, y2 + 1)):
        if y < y1:
            t = (y - y0) / max(1, y1 - y0)
            xa = x0 + (x1 - x0) * t
            xb = x0 + (x2 - x0) * ((y - y0) / max(1, y2 - y0))
        else:
            t = (y - y1) / max(1, y2 - y1)
            xa = x1 + (x2 - x1) * t
            xb = x0 + (x2 - x0) * ((y - y0) / max(1, y2 - y0))
        span(int(min(xa, xb)), int(max(xa, xb)) + 1, y, c)


def line(x0, y0, x1, y1, c, w=2):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        t = i / n
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        disc(x, y, w, c)


def arc(cx, cy, r, a0, a1, c, w=3):
    steps = max(8, int(r * (a1 - a0)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w, c)


# --- scene: floor, sun, clouds ---
rect(0, 830, W, H - 830, FLOOR)
disc(140, 140, 72, SUN)
ellipse(820, 120, 110, 34, WHITE)
ellipse(880, 100, 80, 28, WHITE)
ellipse(220, 240, 90, 26, WHITE)
ellipse(270, 225, 70, 22, WHITE)

# --- tail (behind body, curving up on the right) ---
for i in range(26):
    t = i / 25
    x = int(700 + 130 * t)
    y = int(760 - 260 * t * t - 40 * t)
    disc(x, y, int(52 - 18 * t), GINGER)
# Striped tail tip: dark band across the tail near its end, not a solid ball.
disc(838, 460, 34, GINGER)
line(806, 452, 868, 430, DARK, 10)
line(812, 478, 872, 458, DARK, 10)

# --- body, belly, head ---
ellipse(512, 700, 235, 195, GINGER)
ellipse(512, 730, 150, 140, BELLY)
disc(512, 380, 192, GINGER)

# --- ears with pink inner ears ---
triangle(348, 300, 392, 178, 478, 286, GINGER)
triangle(546, 286, 632, 178, 676, 300, GINGER)
triangle(378, 282, 402, 214, 452, 272, PINK)
triangle(572, 272, 622, 214, 646, 282, PINK)

# --- forehead stripes ---
rect(468, 218, 20, 52, DARK)
rect(502, 208, 20, 56, DARK)
rect(536, 218, 20, 52, DARK)

# --- eyes: big white rounds, dark pupils, highlights ---
disc(438, 356, 44, WHITE)
disc(586, 356, 44, WHITE)
disc(442, 360, 21, DARKBROWN)
disc(582, 360, 21, DARKBROWN)
disc(450, 350, 8, WHITE)
disc(590, 350, 8, WHITE)

# --- nose, mouth, whiskers ---
triangle(492, 428, 532, 428, 512, 452, PINK)
arc(492, 452, 22, 0.15, 1.45, DARKBROWN)
arc(532, 452, 22, 1.7, 3.0, DARKBROWN)
line(360, 420, 250, 400, DARKBROWN)
line(360, 440, 248, 442, DARKBROWN)
line(362, 460, 256, 484, DARKBROWN)
line(664, 420, 774, 400, DARKBROWN)
line(664, 440, 776, 442, DARKBROWN)
line(662, 460, 768, 484, DARKBROWN)

# --- front paws with toe lines ---
ellipse(420, 852, 74, 48, BELLY)
ellipse(604, 852, 74, 48, BELLY)
line(408, 828, 408, 872, DARKBROWN)
line(432, 828, 432, 872, DARKBROWN)
line(592, 828, 592, 872, DARKBROWN)
line(616, 828, 616, 872, DARKBROWN)

# --- daisy and ball of yarn on the floor ---
for k in range(6):
    a = k * math.pi / 3
    disc(int(724 + 26 * math.cos(a)), int(884 + 26 * math.sin(a)), 13, WHITE)
disc(724, 884, 12, (250, 200, 60))
disc(300, 890, 52, YARN)
arc(300, 890, 36, 0.2, 2.2, WHITE, 3)
arc(300, 890, 22, 2.6, 5.0, WHITE, 3)
arc(300, 890, 44, 3.4, 5.6, WHITE, 3)


def save():
    def chunk(k, v):
        return struct.pack("!I", len(v)) + k + v + struct.pack(
            "!I", zlib.crc32(k + v) & 0xFFFFFFFF
        )

    raw = b"".join(b"\0" + pixels[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack("!2I5B", W, H, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    save()
