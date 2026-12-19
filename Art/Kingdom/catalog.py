from pathlib import Path
import math
import re
import struct
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

here = Path(__file__).resolve().parent
folder = here.parents[1] / 'Content/Voxels/Kingdom'
atlas = Image.open(here.parents[1] / '.artifacts/Kingdom.png')
assert atlas.size == (3600, 4560)
groups = {}
for row in (folder / 'catalog.txt').read_text().splitlines():
    if row.startswith('['):
        items = groups[row[1:-1]] = []
    else:
        items.append(row)


def dimensions(name):
    info = folder / (name + '.txt')
    parts = [(name, (0, 0, 0, 0, 0, 0, 1, 1, 1, 1))]
    if info.exists():
        names = info.read_text().splitlines()[1:]
        data = (folder / (name + '.poses')).read_bytes()
        parts = zip(names, struct.iter_unpack('<10f', data))
    points = []
    for part, pose in parts:
        a, b, c, i, j, k, w, sx, sy, sz = pose
        raw = (folder / (part + '.vxm')).read_bytes()
        for tri in struct.iter_unpack('<9f4B', raw[4:]):
            for offset in (0, 3, 6):
                x, y, z = tri[offset] * sx, tri[offset + 1] * sy, tri[offset + 2] * sz
                u, v, t = 2 * (j * z - k * y), 2 * (k * x - i * z), 2 * (i * y - j * x)
                points.append(
                    (
                        x + a + w * u + j * t - k * v,
                        y + b + w * v + k * u - i * t,
                        z + c + w * t + i * v - j * u,
                    )
                )
    d, b, h = [(max(axis) - min(axis)) / 100 for axis in zip(*points)]
    return f'{b:.2f} × {h:.2f} × {d:.2f} m'


@lru_cache(None)
def font(size, family='Arial'):
    return ImageFont.truetype(family + '.ttf', size)


gold, ivory, mist, green = '#edbb76', '#f6efdb', '#9eb0bd', '#6bccbd'
width, height = 224, 248
span = 12 * width + 72
sections = [list(groups.items())[a:b] for a, b in [(0, 3), (3, 9), (9, 15)]]
head = 194
canvas = Image.new(
    'RGB',
    (
        3 * span,
        head + max(sum(76 + math.ceil(len(g) / 12) * height for _, g in col) for col in sections) + 42,
    ),
    '#101923',
)
draw = ImageDraw.Draw(canvas)


def text(x, y, value, size, color=ivory, family='Arial', anchor='lm'):
    draw.text((x, y), value, font=font(size, family), fill=color, anchor=anchor)


def sigil(x, y):
    for j, row in enumerate(
        ['...#...', '..###..', '.##.##.', '##...##', '.##.##.', '..###..', '#..#..#', '.#####.', '...#...']
    ):
        for i, c in enumerate(row):
            if c == '#':
                draw.rectangle((x + 12 * i, y + 12 * j, x + 12 * i + 11, y + 12 * j + 11), gold)


sigil(48, 46)
text(173, 98, 'Cyradil', 94, ivory, 'Georgia')
text(538, 105, 'KINGDOM  &  SIEGE', 43, gold, 'Arial Bold')
text(span - 44, 107, '283  EXHIBITS     /     15  COLLECTIONS', 28, mist, 'Arial Bold', 'rm')
text(span + 40, 102, 'Briarwell   /   Field catalog', 54, ivory, 'Georgia')
text(2 * span - 41, 107, 'EDITABLE  BLENDER  SCENE     +     VXM2', 28, mist, 'Arial Bold', 'rm')
text(2 * span + 40, 102, '14 characters    ·    70 clips', 48, green, 'Georgia')
text(
    3 * span - 41,
    107,
    'WIDTH    ×    HEIGHT    ×    DEPTH     /     FIRST POSE',
    27,
    mist,
    'Arial Bold',
    'rm',
)
index = 0
section = 0
for column, collection in enumerate(sections):
    x = column * span + 36
    y = head
    for category, items in collection:
        section += 1
        draw.line((x, y + 3, x + 12 * width - 9, y + 3), '#40515a', 2)
        text(x + 2, y + 41, f'{section:02}', 23, gold, 'Arial Bold')
        text(x + 58, y + 40, category, 35, ivory, 'Georgia')
        text(x + 12 * width - 13, y + 41, str(len(items)), 23, gold, 'Arial Bold', 'rm')
        y += 76
        for i, item in enumerate(items):
            px = x + i % 12 * width
            py = y + i // 12 * height
            a, b = index % 15 * 240, index // 15 * 240
            model = atlas.crop((a, b, a + 240, b + 240)).resize((184, 184), Image.Resampling.LANCZOS)
            draw.rounded_rectangle((px, py, px + width - 10, py + height - 10), radius=9, fill='#1d2a37')
            mask = model.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda p: p * 0.45)
            canvas.paste('#060c13', (px + 15, py + 11, px + 199, py + 195), mask)
            canvas.paste(model, (px + 15, py + 3), model)
            index += 1
            text(px + 10, py + 15, f'{index:03}', 12, green if (folder / (item + '.txt')).exists() else mist)
            label = re.sub(r'(?<!^)([A-Z])', r' \1', item).replace('Npc ', 'NPC ')
            size = 16
            while font(size, 'Arial Bold').getlength(label) > 198:
                size -= 1
            text(px + 107, py + 198, label, size, ivory, 'Arial Bold', 'mm')
            text(px + 107, py + 220, dimensions(item), 14, mist, 'Arial', 'mm')
        y += math.ceil(len(items) / 12) * height
assert index == 283
canvas.save(here / 'Catalog.png')
