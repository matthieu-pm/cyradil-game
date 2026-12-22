"""Writes Source/Cyradil/RealmsAtlas.h from the atlas: every place, what it is worth holding, and which holdings border which."""
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOLDINGS = {1, 2, 3, 4, 5, 6, 7, 8, 15}
# Hidden islands whose people the atlas says two powers want to count.
FREE = {'Third Sister', 'Unwritten Isle'}
HOME = 139

rows = [line.split(None, 6) for line in (ROOT/'Content/World/sites.txt').read_text().splitlines() if line.strip()]
at = {m[3]: (int(m[1]), int(m[2])) for m in re.finditer(r'^\d+ (\d+) (\d+) \w+ .*?\|(.*?)\|', (ROOT/'Atlas/gazetteer.txt').read_text(), re.M)}
names = {row[6].strip(): int(row[0]) for row in rows}
assert len(rows) == HOME and all(name in at for name in names)
held = {int(r[0]) for r in rows if int(r[1]) in HOLDINGS or r[6].strip() in FREE} | {HOME}
names['Briarwell'] = HOME
where = {i: at[n] for n, i in names.items()}

links = {}
for line in (ROOT/'Atlas/passages.txt').read_text().splitlines():
    if '|' not in line:
        continue
    kind, _, stops, _ = line.split('|', 3)
    last = None
    for stop in stops.split('>'):
        here = names.get(stop.strip())
        if here not in held:
            continue
        if last is not None and last != here:
            key = min(last, here), max(last, here)
            links[key] = min(links.get(key, 1), int(kind == 'sea'))
        last = here


def groups():
    left, found = set(held), []
    while left:
        todo, group = [left.pop()], set()
        while todo:
            v = todo.pop()
            group.add(v)
            for a, b in links:
                w = b if a == v else a if b == v else None
                if w in left:
                    left.discard(w)
                    todo.append(w)
        found.append(group)
    return sorted(found, key=len)


# Trails that only meet at a wild place leave gaps; the shortest hop closes each one.
while len(found := groups()) > 1:
    small, rest = found[0], held-found[0]
    a, b = min(((a, b) for a in small for b in rest), key=lambda p: math.dist(where[p[0]], where[p[1]]))
    links[min(a, b), max(a, b)] = int(min(a, b) in {names[n] for n in FREE} or max(a, b) in {names[n] for n in FREE})

out = ['// Written by Tools/realms.py from the atlas. Edit that, not this.', '#pragma once', '', 'namespace Realms', '{',
       'struct FSite { int Kind, Realm, Biome, Low, High; double X, Y; bool Held; const char* Name; };',
       f'constexpr int Places = {HOME};', '/** Rows match Content/World/sites.txt. X runs east and Y south, on the atlas grid. */',
       'inline constexpr FSite Sites[Places] = {']
for r in rows:
    i, name = int(r[0]), r[6].strip()
    x, y = where[i]
    out.append(f'    {{{r[1]},{r[2]},{r[3]},{r[4]},{r[5]},{x},{y},{str(i in held).lower()},"{name}"}},')
out += ['};', 'struct FLink { int A, B; bool Sea; };', '/** Which holdings border which. 139 is Briarwell. */', 'inline constexpr FLink Links[] = {']
row = '   '
for (a, b), sea in sorted(links.items()):
    cell = f' {{{a},{b},{sea}}},'
    if len(row)+len(cell) > 120:
        out.append(row)
        row = '   '
    row += cell
out += [row, '};', '}', '']
(ROOT/'Source/Cyradil/RealmsAtlas.h').write_text('\n'.join(out))
print(len(held)-1, 'holdings,', len(links), 'links')
