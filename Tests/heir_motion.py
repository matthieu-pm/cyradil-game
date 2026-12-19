from pathlib import Path
import math
import struct

raw = (Path(__file__).resolve().parents[1] / 'Content/Voxels/Heir/motion.bin').read_bytes()
magic, count, parts, fps = struct.unpack_from('<4s3i', raw)
assert magic == b'HMO1' and parts == 15 and fps == 30
grip = struct.unpack_from('<4f', raw, 16)
assert abs(math.hypot(*grip) - 1) < 1e-4
offset = 32
clips = {}
for _ in range(count):
    name, frames, speed, contact, loop = struct.unpack_from('<32si2fi', raw, offset)
    offset += 48
    name = name.rstrip(b'\0').decode()
    size = parts * 4 + 3
    values = struct.unpack_from(f'<{frames * size}f', raw, offset)
    offset += frames * size * 4
    assert all(math.isfinite(v) for v in values), name
    for f in range(frames):
        row = values[f * size:(f + 1) * size]
        for p in range(parts):
            assert abs(math.hypot(*row[p * 4:p * 4 + 4]) - 1) < 1e-3, (name, f, p)
        assert all(abs(v) < 150 for v in row[-3:]), (name, f, row[-3:])
    clips[name] = (frames, speed, contact, loop, values)
assert offset == len(raw)

# Every clip the heir and villagers ask for by name.
used = {'Idle', 'Walk', 'Jog', 'Sprint', 'Talk', 'Listen', 'Nod', 'SwordReady', 'SpellReady',
        'HitChest', 'HitHead', 'Death', 'Draw', 'Water', 'Plant', 'Harvest', 'Hammer', 'Kneel'}
used |= {f'{kind}{i}' for kind in ('Sword', 'Dirk', 'Spell') for i in range(5)}
assert used <= clips.keys(), used - clips.keys()

walk, jog, sprint = (clips[n][1] for n in ('Walk', 'Jog', 'Sprint'))
assert 60 < walk < jog < sprint < 600, (walk, jog, sprint)
for name in ('Idle', 'Walk', 'Jog', 'Sprint', 'Talk', 'SwordReady', 'SpellReady'):
    frames, speed, contact, loop, values = clips[name]
    size = parts * 4 + 3
    first, last = values[:size], values[-size:]
    assert loop and max(abs(a - b) for a, b in zip(first, last)) < .05, name
for name in used:
    frames, speed, contact, loop, values = clips[name]
    duration = (frames - 1) / fps
    if name[-1].isdigit():
        assert 0 < contact < duration and not loop, (name, contact, duration)
    else:
        assert contact < 0, name
print(f'Validated {len(clips)} heir clips, walk {walk:.0f} / jog {jog:.0f} / sprint {sprint:.0f} cm/s')
