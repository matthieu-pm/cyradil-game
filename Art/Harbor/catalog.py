import re
import struct
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

here = Path(__file__).resolve().parent
folder = here.parents[1] / "Content/Voxels/Harbor"
atlas = Image.open(here.parents[1] / ".artifacts/Harbor.png")
names = [n for n in (folder / "catalog.txt").read_text().splitlines() if not n.startswith("[")]
assert len(names) == 60 and atlas.size == (2520, 4200)


def size(name):
    data = (folder / (name + ".vxm")).read_bytes()
    points = (f[k : k + 3] for f in struct.iter_unpack("<9f4B", data[4:]) for k in (0, 3, 6))
    d, w, h = [(max(axis) - min(axis)) / 100 for axis in zip(*points)]
    return f"{w:.2f} × {d:.2f} × {h:.2f} m"


@lru_cache(None)
def font(family, pt):
    return ImageFont.truetype(family + ".ttf", pt)


def label(x, y, text, pt=28, color="#fff0d7", family="Arial Bold", anchor="lm"):
    draw.text((x, y), text, color, font=font(family, pt), anchor=anchor)


gold = "#f4bf75"
mist = "#a8c0c8"
aqua = "#7cdbca"
canvas = Image.new("RGB", (2700, 5060), "#101d2a")
draw = ImageDraw.Draw(canvas)
for j, row in enumerate(
    ["...#...", "..###..", ".##.##.", "##...##", ".##.##.", "..###..", "#..#..#", ".#####.", "...#..."]
):
    for i, c in enumerate(row):
        if c == "#":
            x, y = 64 + 13 * i, 57 + 13 * j
            draw.rectangle((x, y, x + 12, y + 12), gold)
label(190, 107, "Cyradil", 105, family="Georgia")
label(605, 118, "HARBOR  &  FLEET", 46, gold)
label(2636, 90, "60  MODELS     /     BLENDER  +  VXM2", 31, aqua, anchor="rm")
label(2636, 140, "WIDTH   ×   DEPTH   ×   HEIGHT", 25, mist, anchor="rm")
for section, title in enumerate(["Port of Cyradil", "Shipyard, market & shore"]):
    y = 207 + 2408 * section
    draw.line((64, y, 2636, y), "#406063", 3)
    label(64, y + 53, title, 48, family="Georgia")
    label(2636, y + 53, "01  —  30" if not section else "31  —  60", 30, gold, anchor="rm")
for index, name in enumerate(names):
    x = 64 + 431 * (index % 6)
    y = 314 + 459 * (index // 6) + 113 * (index // 30)
    draw.rounded_rectangle((x, y, x + 416, y + 444), radius=15, fill="#1d3040")
    u, v = index % 6 * 420, index // 6 * 420
    model = atlas.crop((u, v, u + 420, v + 420)).resize((366, 366), Image.Resampling.LANCZOS)
    mask = model.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda p: p * 0.51)
    canvas.paste("#070d16", (x + 25, y + 18, x + 391, y + 384), mask)
    canvas.paste(model, (x + 25, y + 6), model)
    label(x + 17, y + 27, f"{index + 1:02}", 21, gold if index < 30 else aqua)
    title = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    title = {
        "Ships Wheel": "Ship’s Wheel",
        "Ships Bell": "Ship’s Bell",
        "Governor Manor": "Governor’s Manor",
        "Pier Straight": "Straight Pier",
        "Hawser": "Coiled Hawser",
        "Black Flag": "Jolly Roger",
        "Stilt Hut": "Fisher’s Stilt Hut",
        "Powder Keg": "Cannonballs & Powder",
        "Beach Shells": "Rocks & Shells",
        "Hibiscus": "Hibiscus Bushes",
    }.get(title, title)
    label(x + 208, y + 375, title, 30, anchor="mm")
    label(x + 208, y + 413, size(name), 23, mist, "Arial", "mm")
canvas.save(here / "Catalog.png")
