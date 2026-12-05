#!/usr/bin/env python3
"""Generate sprite-stacking slice sheets for snow-chaser.

Every sheet = ONE ROW of `count` slices (w x h each), ground slice leftmost,
top slice rightmost. All slices are cut from the bitmaps in sprites/ (original
art drawn by gen_sprites.py): slice z = the bitmap's bottom-up row z, centered
in the slice, so rotation 0 renders the untouched sprite and turning gives the
stacked pseudo-3D.
Objects face +y (down) inside each slice. Emits sheets/*.png + manifest.json.
"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sheets")
SRC = os.path.join(HERE, "sprites")
os.makedirs(OUT, exist_ok=True)
manifest = {}

def sheet(name, slices):
    w, h = slices[0].size
    im = Image.new("RGBA", (w * len(slices), h), (0, 0, 0, 0))
    for i, s in enumerate(slices):
        im.paste(s, (i * w, 0))
    im.save(f"{OUT}/{name}.png")
    manifest[name] = {"w": w, "h": h, "count": len(slices)}
    print(name, len(slices), f"{w}x{h}")

def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def pix_sheet(name, src_id, depth=None):
    """Slice z = exact row (bh-1-z) of the source bitmap, centered at mid-height
    of the slice. Slice height = max(bitmap width, ~6) so the strip can rotate
    without clipping; width = bitmap width."""
    bmp = Image.open(f"{SRC}/{src_id}.png").convert("RGBA")
    bw, bh = bmp.size
    w = bw
    h = max(6, bw) if depth is None else depth
    slices = []
    for z in range(bh):
        row = bmp.crop((0, bh - 1 - z, bw, bh - z))
        s = new(w, h)
        s.paste(row, (0, h // 2))
        slices.append(s)
    sheet(name, slices)

# ---------------- actors ----------------
pix_sheet("skier",   1)     # player, facing down
pix_sheet("npc",     28)    # beginner skier
pix_sheet("boarder", 38)    # snowboarder
pix_sheet("dog",     33)    # dog frame
pix_sheet("yeti",    69)    # yeti walk frame
pix_sheet("yeti_eat",78)    # yeti eating frame

# ---------------- trees / rocks / mounds ----------------
pix_sheet("pine_s",  49)
pix_sheet("pine_b",  51)
pix_sheet("pine_m",  87)
pix_sheet("pine_m2", 88)
pix_sheet("pine_m3", 89)
pix_sheet("dead",    50)
pix_sheet("rock",    45)
pix_sheet("rock2",   46)
pix_sheet("mound",   47)
pix_sheet("bump",    48)
pix_sheet("mogul",   27)

# ---------------- poles / lift / ramp ----------------
pix_sheet("flag_r",  23)
pix_sheet("flag_b",  24)
pix_sheet("tower",   64)     # ski lift pole
pix_sheet("gondola", 65)
pix_sheet("gondola2",66)
pix_sheet("sled",    67)
pix_sheet("ramp",    52)     # rainbow jump ramp

# ---------------- signs / arrows ----------------
for name, src in [
    ("sign_slalom", 61), ("sign_treeslalom", 62), ("sign_freestyle", 63),
    ("start_r", 57), ("start_l", 58),
    ("finish_r", 59), ("finish_l", 60),
    ("help", 55), ("help2", 56),
    ("pole", 86),
]:
    pix_sheet(name, src)

json.dump(manifest, open(f"{OUT}/manifest.json", "w"), indent=1)
print("manifest:", len(manifest), "sheets")
