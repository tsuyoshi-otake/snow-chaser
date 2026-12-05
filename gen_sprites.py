#!/usr/bin/env python3
"""Regenerate all sprites/*.png (ids 1-89) as original pixel-art drawn from scratch.
Same filenames & canvas sizes, so index.html needs no changes.
Run gen_sheets.py afterwards to rebuild sheets/ from these sprites."""
from PIL import Image, ImageDraw
import math, os

OUT = os.path.join(os.path.dirname(__file__), 'sprites')

# palette
WHITE = (255, 255, 255)
SKIN = (255, 200, 160)
BLUE = (60, 60, 220)
NAVY = (30, 30, 120)
RED = (220, 40, 40)
DKRED = (140, 20, 20)
GREEN = (30, 160, 60)
DGREEN = (0, 110, 30)
BROWN = (120, 80, 30)
GRAY = (160, 160, 170)
DGRAY = (100, 100, 110)
BLACK = (0, 0, 0)
YELLOW = (240, 220, 60)
CYAN = (80, 200, 230)
ORANGE = (230, 140, 40)

def canvas(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def outline(im, c=(140, 140, 160, 255)):
    """1px outline around the opaque shape, so pale sprites read on white snow."""
    w, h = im.size
    src = im.copy()
    px, sp = im.load(), src.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and sp[nx, ny][3]:
                    px[x, y] = c
                    break
    return im

def save(im, n):
    im.save(os.path.join(OUT, f'{n}.png'))

def ellipse(d, x0, y0, x1, y1, c):
    d.ellipse([x0, y0, x1, y1], fill=c)

def rect(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c)

def line(d, pts, c, w=1):
    d.line(pts, fill=c, width=w)

def tri(d, cx, top, hw, base, c):
    d.polygon([(cx, top), (cx - hw, base), (cx + hw, base)], fill=c)

# ---------------- skier ----------------
def skier(w, h, ang, jacket=BLUE, pants=NAVY, pose='ski'):
    """ang: radians, 0=facing viewer(down-slope). pos dir via ski line rotation."""
    im, d = canvas(w, h)
    cx = w // 2
    # skis: two thin lines rotated by ang around bottom center
    by = h - 3
    sl = w // 2 - 1
    dx = math.sin(ang) * sl
    dy = math.cos(ang) * sl * 0.5
    if pose == 'crash':
        # lying down: body horizontal, skis askew
        line(d, [(cx - 8, h - 5), (cx + 2, h - 8)], GRAY, 2)
        line(d, [(cx - 6, h - 3), (cx + 5, h - 6)], GRAY, 2)
        ellipse(d, cx - 6, h - 12, cx + 5, h - 5, jacket)   # body lying
        ellipse(d, cx + 4, h - 12, cx + 9, h - 7, SKIN)      # head
        line(d, [(cx - 6, h - 9), (cx - 10, h - 12)], pants, 2)  # arm out
        return im
    if pose == 'sit':
        ellipse(d, cx - 4, h - 14, cx + 4, h - 6, jacket)
        ellipse(d, cx - 3, h - 18, cx + 3, h - 12, SKIN)
        rect(d, cx - 5, h - 5, cx + 5, h - 3, pants)
        return im
    # skis
    line(d, [(cx - dx - 2, by - dy), (cx + dx - 2, by + dy)], DGRAY, 2)
    line(d, [(cx - dx + 2, by - dy), (cx + dx + 2, by + dy)], DGRAY, 2)
    # legs
    ly = by - 8
    rect(d, cx - 4, ly, cx + 3, by - 2, pants)
    # body
    ellipse(d, cx - 5, ly - 10, cx + 5, ly + 1, jacket)
    # arms angled toward travel dir
    ax = math.sin(ang) * 7
    line(d, [(cx - 4, ly - 6), (cx - 4 - ax, ly - 1)], jacket, 2)
    line(d, [(cx + 4, ly - 6), (cx + 4 + ax, ly - 1)], jacket, 2)
    # poles
    line(d, [(cx - 4 - ax, ly - 1), (cx - 4 - ax - math.sin(ang) * 3, by)], BLACK, 1)
    line(d, [(cx + 4 + ax, ly - 1), (cx + 4 + ax + math.sin(ang) * 3, by)], BLACK, 1)
    # head
    ellipse(d, cx - 3, ly - 15, cx + 3, ly - 9, SKIN)
    rect(d, cx - 3, ly - 15, cx + 3, ly - 13, jacket)  # hat
    return im

def skier_air(w, h, jacket=BLUE, variant=0):
    im, d = canvas(w, h)
    cx = w // 2
    cy = h // 2
    # skis horizontal spread
    line(d, [(cx - 8, cy + 8), (cx + 8, cy + 8)], DGRAY, 2)
    line(d, [(cx - 6, cy + 10), (cx + 6, cy + 10)], DGRAY, 2)
    ellipse(d, cx - 5, cy - 4, cx + 5, cy + 7, jacket)
    if variant % 2:
        line(d, [(cx - 5, cy), (cx - 10, cy - 8)], jacket, 2)   # arms up
        line(d, [(cx + 5, cy), (cx + 10, cy - 8)], jacket, 2)
    else:
        line(d, [(cx - 5, cy), (cx - 9, cy + 5)], jacket, 2)
        line(d, [(cx + 5, cy), (cx + 9, cy + 5)], jacket, 2)
    ellipse(d, cx - 3, cy - 9, cx + 3, cy - 3, SKIN)
    rect(d, cx - 3, cy - 9, cx + 3, cy - 7, jacket)
    return im

# player sprites 1-22
save(skier(16, 32, 0), 1)                       # f0 straight down
save(skier(16, 32, -0.35), 2)                   # f1 slight L
save(skier(24, 28, -0.9), 3)                    # f2 diag L
save(skier(24, 28, -1.5, pose='ski'), 4)        # f3 traverse L
save(skier(16, 32, 0.35), 5)                    # f4 slight R
save(skier(24, 28, 0.9), 6)                     # f5 diag R
save(skier(24, 28, 1.5), 7)                     # f6 traverse R
save(skier(24, 28, -1.2, jacket=BLUE), 8)       # f7 brake L
save(skier(24, 28, 1.2), 9)                     # f8 brake R
save(skier(24, 28, 0.0, pose='sit'), 10)        # f9 stopped L
save(skier(24, 28, 0.0, pose='sit'), 11)        # f10 stopped R
save(skier(24, 28, 0, pose='crash'), 12)        # f11 crash
save(skier(32, 24, 0, pose='sit'), 13)          # f12 sitting
save(skier_air(32, 32, variant=0), 14)
save(skier_air(28, 31, variant=1), 15)
save(skier_air(28, 31, variant=0), 16)
save(skier_air(28, 34, variant=1), 17)
# frame 17 (sprite 18) is the tumble after hitting something in the air
save(skier_air(32, 26, variant=0).rotate(150, resample=Image.Resampling.NEAREST), 18)
save(skier_air(32, 32, variant=1), 19)
save(skier_air(31, 24, variant=0), 20)
save(skier_air(25, 31, variant=1), 21)
save(skier_air(25, 31, variant=0), 22)

# ---------------- flags / gates ----------------
def flag(w, h, color, mark=None):
    im, d = canvas(w, h)
    rect(d, w // 2 - 1, 2, w // 2, h - 2, BLACK)      # pole
    d.polygon([(w // 2, 3), (w // 2 - 10 if color == BLUE else w // 2 + 10, 8),
               (w // 2, 13)], fill=color)             # triangular pennant
    if mark == 'ok':
        line(d, [(2, 12), (5, 16)], GREEN, 2)
        line(d, [(5, 16), (10, 6)], GREEN, 2)
    elif mark == 'miss':
        line(d, [(3, 6), (9, 12)], RED, 2)
        line(d, [(3, 12), (9, 6)], RED, 2)
    return im
save(flag(12, 24, RED), 23)
save(flag(12, 24, BLUE), 24)
def gate_mark(w, h, mark):
    """Check / cross drawn on top of a flag once its gate is judged.
    Mark only (no pennant), below the pennant so it reads on red and blue flags."""
    im, d = canvas(w, h)
    if mark == 'ok':
        line(d, [(2, 17), (5, 21)], GREEN, 2)
        line(d, [(5, 21), (10, 13)], GREEN, 2)
    else:
        line(d, [(3, 14), (9, 20)], RED, 2)
        line(d, [(3, 20), (9, 14)], RED, 2)
    return im
save(gate_mark(12, 24, 'ok'), 25)
save(gate_mark(12, 24, 'miss'), 26)

# mogul strip 27 (64x32): rows of white bumps
im, d = canvas(64, 32)
for ry in range(0, 32, 10):
    for rx in range((ry // 10) % 2 * 8, 64, 16):
        ellipse(d, rx, ry, rx + 9, ry + 5, (235, 235, 245))
        ellipse(d, rx + 1, ry + 1, rx + 8, ry + 4, WHITE)
save(im, 27)

# ---------------- beginner NPC 28-32 ----------------
save(skier(24, 30, 0, jacket=RED, pants=DKRED), 28)
save(skier(22, 29, -0.6, jacket=RED, pants=DKRED), 29)
save(skier(21, 29, 0.6, jacket=RED, pants=DKRED), 30)
# frames 25/26 (sprites 31/32): knocked over by the player (on the ground / from the air)
save(skier(24, 24, 0, jacket=RED, pants=DKRED, pose='crash'), 31)
save(skier(24, 24, 0, jacket=RED, pants=DKRED, pose='crash').transpose(Image.Transpose.FLIP_LEFT_RIGHT), 32)

# ---------------- dog 33-36 ----------------
def dog(w, h, face=-1, leg=0):
    im, d = canvas(w, h)
    by = h - 4
    ellipse(d, 3, by - 6, w - 5, by, (210, 170, 110))          # body
    hx = 1 if face < 0 else w - 6
    ellipse(d, hx, by - 9, hx + 5, by - 3, (210, 170, 110))    # head
    rect(d, hx + (0 if face < 0 else 3), by - 10, hx + (2 if face < 0 else 5), by - 7, (180, 140, 90))  # ear
    tx = w - 3 if face < 0 else 1
    line(d, [(tx, by - 6), (tx + face * -3, by - 10)], (210, 170, 110), 2)  # tail
    # legs
    line(d, [(5, by), (4 + leg, h - 1)], (180, 140, 90), 1)
    line(d, [(w - 8, by), (w - 7 - leg, h - 1)], (180, 140, 90), 1)
    return im
save(dog(21, 15, -1, 0), 33)
save(dog(21, 15, -1, 2), 34)
save(dog(19, 19, 1, 0), 35)
save(dog(19, 19, 1, 2), 36)

# ---------------- snowboarder 37-44 ----------------
def boarder(w, h, lean=0):
    im, d = canvas(w, h)
    cx = w // 2
    by = h - 3
    line(d, [(cx - 9, by), (cx + 9, by - lean)], BLACK, 3)      # board
    rect(d, cx - 3, by - 14, cx + 3, by - 3, NAVY)              # legs sideways
    ellipse(d, cx - 5 + lean, by - 24, cx + 5 + lean, by - 13, YELLOW)  # jacket
    line(d, [(cx - 4 + lean, by - 20), (cx - 8 + lean * 2, by - 14)], YELLOW, 2)
    line(d, [(cx + 4 + lean, by - 20), (cx + 8 + lean * 2, by - 14)], YELLOW, 2)
    ellipse(d, cx - 3 + lean, by - 29, cx + 3 + lean, by - 23, SKIN)
    rect(d, cx - 3 + lean, by - 29, cx + 3 + lean, by - 27, ORANGE)
    return im
save(boarder(26, 30, 0), 37)
save(boarder(20, 30, 1), 38)
save(boarder(25, 31, -1), 39)
# sprite 40: snowboarder knocked over
def boarder_down(w, h):
    im, d = canvas(w, h)
    by = h - 4
    line(d, [(2, by - 6), (w - 6, by)], BLACK, 3)                  # board askew
    ellipse(d, 6, by - 12, 20, by - 4, YELLOW)                     # body lying
    rect(d, 14, by - 9, 22, by - 5, NAVY)                          # legs
    ellipse(d, 2, by - 13, 8, by - 7, SKIN)                        # head
    rect(d, 2, by - 13, 8, by - 11, ORANGE)                        # cap
    line(d, [(12, by - 11), (16, by - 17)], YELLOW, 2)             # arm up
    return im
save(boarder_down(30, 29), 40)
save(boarder(32, 32, -2), 41)
save(boarder(32, 32, 0), 42)
save(boarder(25, 29, 1), 43)
save(boarder(29, 25, -1), 44)

# ---------------- rocks 45/46, bumps 47/48 ----------------
im, d = canvas(23, 11)
d.polygon([(2, 10), (5, 3), (12, 1), (19, 4), (21, 10)], fill=GRAY)
d.polygon([(6, 9), (9, 4), (14, 3), (17, 9)], fill=DGRAY)
save(im, 45)
im, d = canvas(16, 11)
d.polygon([(1, 10), (4, 4), (9, 2), (14, 5), (15, 10)], fill=GRAY)
d.polygon([(5, 9), (7, 5), (11, 4), (12, 9)], fill=DGRAY)
save(im, 46)
im, d = canvas(16, 4)
ellipse(d, 0, 0, 15, 3, (230, 230, 240))
save(im, 47)
im, d = canvas(24, 8)
ellipse(d, 0, 2, 23, 7, (230, 230, 240))
ellipse(d, 3, 0, 20, 5, WHITE)
save(im, 48)

# ---------------- trees ----------------
def pine(w, h, layers=3, trunkc=BROWN, leaf=GREEN, legs=False):
    im, d = canvas(w, h)
    cx = w // 2
    top = 1
    base = h - 8 if legs else h - 6
    n = layers
    for i in range(n):
        y0 = top + (base - top) * i // n
        y1 = top + (base - top) * (i + 1) // n + 3
        hw = (w // 2 - 2) * (i + 1) // n + 3
        tri(d, cx, y0, hw, min(y1, base), leaf if i % 2 == 0 else DGREEN)
    rect(d, cx - 2, base - 2, cx + 1, h - 4 if legs else h - 1, trunkc)
    if legs:
        line(d, [(cx - 1, h - 4), (cx - 4, h - 1)], trunkc, 2)
        line(d, [(cx + 1, h - 4), (cx + 4, h - 1)], trunkc, 2)
    return im
save(pine(28, 32, 3), 49)          # pine_s
save(pine(32, 64, 5), 51)          # big pine
save(pine(28, 32, 3, legs=True), 87)
save(pine(28, 32, 3, legs=True), 88)
save(pine(28, 32, 3, legs=True), 89)

def dead(w, h):
    im, d = canvas(w, h)
    cx = w // 2
    rect(d, cx - 1, 6, cx + 1, h - 2, BROWN)
    line(d, [(cx, 10), (cx - 6, 4)], BROWN, 1)
    line(d, [(cx, 14), (cx + 7, 8)], BROWN, 1)
    line(d, [(cx, 18), (cx - 8, 14)], BROWN, 1)
    line(d, [(cx, 22), (cx + 6, 18)], BROWN, 1)
    line(d, [(cx, 7), (cx + 3, 1)], BROWN, 1)
    return im
save(dead(22, 27), 50)

# ---------------- jump ramp 52 (32x8 rainbow) ----------------
im, d = canvas(32, 8)
cols = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE]
for i, c in enumerate(cols):
    rect(d, 0, 7 - i, 31, 7 - i, c)
d.polygon([(0, 7), (31, 7), (31, 3), (0, 7)], outline=BLACK)
save(im, 52)

# ---------------- logo 53 (93x57), version 54 (52x10) ----------------
FONT5 = {
    'S': [".####", "#....", ".###.", "....#", "####."],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", ".###."],
    'W': ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    'C': [".####", "#....", "#....", "#....", ".####"],
    'H': ["#...#", "#...#", "#####", "#...#", "#...#"],
    'A': [".###.", "#...#", "#####", "#...#", "#...#"],
    'E': ["#####", "#....", "####.", "#....", "#####"],
    'R': ["####.", "#...#", "####.", "#..#.", "#...#"],
}

def pixel_text(d, x, y, text, scale, color, shadow=None, gap=None):
    """draw text in the 5x5 pixel font; returns the width drawn"""
    gap = scale if gap is None else gap
    cx = x
    for ch in text:
        rows = FONT5[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '#':
                    px, py = cx + rx * scale, y + ry * scale
                    if shadow:
                        rect(d, px + 1, py + 1, px + scale, py + scale, shadow)
                    rect(d, px, py, px + scale - 1, py + scale - 1, color)
        cx += 5 * scale + gap
    return cx - gap - x

def text_width(text, scale, gap=None):
    gap = scale if gap is None else gap
    return len(text) * (5 * scale + gap) - gap

# ---------------- logo 53 (93x57): "SNOW / CHASER" ----------------
im, d = canvas(93, 57)
pixel_text(d, (93 - text_width('SNOW', 3)) // 2, 1, 'SNOW', 3, BLUE, shadow=NAVY)
pixel_text(d, (93 - text_width('CHASER', 2)) // 2, 19, 'CHASER', 2, RED, shadow=DKRED)
line(d, [(4, 45), (88, 56)], (200, 205, 220), 2)                 # slope
for sx, sy in [(30, 47), (35, 49), (26, 46), (39, 49)]:
    ellipse(d, sx, sy, sx + 2, sy + 2, (215, 220, 235))           # snow spray
line(d, [(45, 48), (61, 51)], DGRAY, 2)                           # skis
line(d, [(47, 50), (63, 53)], DGRAY, 2)
rect(d, 52, 42, 56, 48, NAVY)                                     # legs
ellipse(d, 50, 35, 58, 43, BLUE)                                  # body
ellipse(d, 52, 31, 57, 36, SKIN)                                  # head
rect(d, 52, 31, 57, 32, RED)                                      # hat
line(d, [(50, 38), (44, 44)], BLUE, 2)                            # arm + pole
line(d, [(44, 44), (41, 51)], BLACK, 1)
save(im, 53)
im, d = canvas(52, 10)
# "Version 1.04" tiny text as pixels
d.text((2, 0), 'ver 1.0', fill=(60, 60, 60))
save(im, 54)

# ---------------- help boards 55 (92x30), 56 (63x32) ----------------
im, d = canvas(92, 30)
rect(d, 0, 0, 91, 29, YELLOW)
rect(d, 1, 1, 90, 28, (255, 250, 180))
rect(d, 0, 0, 91, 29, BLACK); rect(d, 1, 1, 90, 28, (255, 250, 180))
for i, t in enumerate(['NumPad 1-9', 'better control']):
    d.text((6, 5 + i * 11), t, fill=BLACK)
rect(d, 3, 28, 6, 31, BLACK); rect(d, 85, 28, 88, 31, BLACK)
save(im, 55)
im, d = canvas(63, 32)
rect(d, 0, 0, 62, 31, YELLOW)
rect(d, 1, 1, 61, 30, (255, 250, 180))
for i, t in enumerate(['F2 Restart', 'F3 Pause', 'M  Sound']):
    d.text((7, i * 10), t, fill=BLACK)
rect(d, 3, 30, 6, 33, BLACK); rect(d, 56, 30, 59, 33, BLACK)
save(im, 56)

# ---------------- start/finish arrows 57-60 ----------------
def arrow(w, h, txt, point=-1, color=GREEN):
    im, d = canvas(w, h)
    rect(d, 0, 4, w - 1, h - 8, color)
    if point < 0:
        d.polygon([(0, 4), (10, h // 2), (0, h - 8)], fill=(255, 255, 255))
    else:
        d.polygon([(w - 1, 4), (w - 11, h // 2), (w - 1, h - 8)], fill=(255, 255, 255))
    # centre the label in the part of the banner not taken by the notch
    x0, x1 = (11, w - 2) if point < 0 else (1, w - 12)
    d.text((x0 + (x1 - x0 - int(d.textlength(txt))) // 2, h // 2 - 5), txt,
           fill=WHITE if color == DKRED else BLACK)   # light text on the dark finish banner
    rect(d, 2, h - 6, 4, h - 1, BLACK)
    rect(d, w - 5, h - 6, w - 3, h - 1, BLACK)
    return im
save(arrow(42, 27, 'Start', -1), 57)
save(arrow(42, 27, 'Start', 1), 58)
save(arrow(50, 29, 'Finish', -1, DKRED), 59)
save(arrow(50, 29, 'Finish', 1, DKRED), 60)

# ---------------- course signs 61-63 ----------------
def course_sign(w, h, txt, arr):
    im, d = canvas(w, h)
    rect(d, 0, 0, w - 1, h - 10, GREEN)
    rect(d, 1, 1, w - 2, h - 11, (200, 255, 200))
    d.text((4, 3), txt, fill=BLACK)
    d.text((w // 2 - 4, h - 22), arr, fill=BLACK)
    rect(d, 2, h - 10, 4, h - 1, BLACK)
    rect(d, w - 5, h - 10, w - 3, h - 1, BLACK)
    return im
# each sign stands right above its lane, so every arrow points down the hill
save(course_sign(40, 36, 'Slalom', 'v'), 61)   # slalom (left lane)
save(course_sign(44, 36, 'Tree', 'v'), 62)     # tree slalom (right lane)
save(course_sign(40, 35, 'Free', 'v'), 63)     # free style (centre lane)

# ---------------- lift tower 64 (24x64), gondolas 65-67 ----------------
im, d = canvas(24, 64)
rect(d, 10, 8, 13, 63, BLACK)                    # pole
rect(d, 2, 6, 21, 9, BLACK)                      # crossarm
rect(d, 0, 4, 3, 11, DGRAY); rect(d, 20, 4, 23, 11, DGRAY)  # sheave wheels
rect(d, 8, 63, 15, 64, BROWN)                    # base
save(im, 64)
def gondola(w, h, flip=False):
    im, d = canvas(w, h)
    cx = w // 2
    line(d, [(cx, 0), (cx, 6)], BLACK, 2)                    # hanger
    rect(d, cx - 9, 6, cx + 9, 6 + 14, RED if not flip else BLUE)  # cabin
    rect(d, cx - 7, 8, cx + 7, 8 + 8, (140, 190, 220))       # window
    rect(d, cx - 9, 20, cx + 9, 22, BLACK)                   # bottom bar
    return im
save(gondola(26, 32), 65)
save(gondola(26, 32, True), 66)
save(gondola(26, 32, True), 67)

# ---------------- yeti 68, eating 76-81 ----------------
def yeti(w, h, arms='up', mouth=0, step=0):
    im, d = canvas(w, h)
    cx = w // 2
    ellipse(d, cx - 10, 8, cx + 10, h - 10, (235, 235, 240))   # body fur
    ellipse(d, cx - 7, 2, cx + 7, 14, (235, 235, 240))          # head
    rect(d, cx - 4, 7, cx - 2, 9, BLACK)                        # eyes
    rect(d, cx + 2, 7, cx + 4, 9, BLACK)
    rect(d, cx - 3, 10, cx + 3, 10 + mouth * 2 + 1, RED)        # mouth grows
    if arms == 'up':
        line(d, [(cx - 9, 16), (cx - 14, 6)], (235, 235, 240), 3)
        line(d, [(cx + 9, 16), (cx + 14, 6)], (235, 235, 240), 3)
    else:
        line(d, [(cx - 9, 16), (cx - 13, 24)], (235, 235, 240), 3)
        line(d, [(cx + 9, 16), (cx + 13, 24)], (235, 235, 240), 3)
    rect(d, cx - 9, h - 10 - step, cx - 4, h - 2 - step, (235, 235, 240))  # feet
    rect(d, cx + 4, h - 10 + step, cx + 9, h - 2 + step, (235, 235, 240))
    return outline(im)
save(yeti(32, 48, 'up'), 68)
for i, n in enumerate(range(76, 82)):
    save(yeti(32, 48, 'grab' if i > 2 else 'up', mouth=i), n)

# ---------------- pole 86 (8x11) ----------------
im, d = canvas(8, 11)
rect(d, 3, 0, 4, 10, BLACK)
save(im, 86)

# ---------------- yeti extra frames 69-75 (32x48): stride / arm variants ----------------
for n, (arms, mouth, step) in zip(range(69, 76), [
        ('grab', 0, 1), ('up', 0, -1), ('grab', 0, -1), ('up', 1, 1),
        ('grab', 1, 1), ('up', 2, -1), ('grab', 2, -1)]):
    save(yeti(32, 48, arms, mouth, step), n)

# ---------------- yellow snow 82 (16x8): left behind by a dog ----------------
im, d = canvas(16, 8)
ellipse(d, 1, 2, 14, 7, (236, 222, 120))
ellipse(d, 4, 3, 11, 6, (246, 236, 160))
save(im, 82)

# ---------------- burning dead tree 83-85 (22x27), 3 flicker frames ----------------
def burning(w, h, phase):
    im = dead(w, h)
    d = ImageDraw.Draw(im)
    cx = w // 2
    flames = [ORANGE, YELLOW, RED]
    for i, (fx, fy) in enumerate([(cx - 5, 4), (cx + 5, 7), (cx - 6, 13), (cx + 5, 16), (cx, 2)]):
        r = 2 + (i + phase) % 2
        ellipse(d, fx - r, fy - r, fx + r, fy + r, flames[(i + phase) % 3])
    return im
for k, n in enumerate(range(83, 86)):
    save(burning(22, 27, k), n)

# 12/13/19 already regenerated above (12=f11 crash, 13=f12 sit, 19 trick)
print('done')
