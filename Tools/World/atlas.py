"""Turns the atlas into plain rows for the map builder: python3 atlas.py out.txt"""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
text = (root/'Atlas/world.js').read_text()
world = json.loads(text[text.index('{'):text.rindex('}')+1])

# Places the vale's survey already covers.
inside = {'Briarwell','Bramble Kiln','Swallow Pit','Crock Meadow','The Buried Oven','Tallow Copse'}
# The atlas draws the vale smaller than it was built, so its neighbours stand further out. Metres from the well.
moved = {
    'Wickbarrow': (-70,-520), 'Pipfold': (430,30), 'Hollow Stile': (470,-300), 'Underorchard': (700,-560),
    'Hurdle Mill': (-190,500), 'Deepbell Mine': (640,330),
}
M,O,D,S,T,N,I,V,C,L,E,A,G,U,W,F,K,H,R = range(19)
realm = {0:M, 1:N, 2:S, 3:V, 4:C, 5:E, 6:G, 7:U, 8:W, 9:K, 10:H}
biome = {
    'Pipfold':O,'Hurdle Mill':D,'Deepbell Mine':D,'Hollow Stile':M,'Underorchard':O,'Wickbarrow':M,'Pearmouth':O,'Stag Turn':D,
    'Elder Ricks':D,'The Hook Stair':T,'House of Windfalls':V,'The Lost Acre':N,'Alder Ford':M,'Skein Fair':M,'Burr Hollow':S,
    'Spindle Lead':H,'Fold of Knots':H,'Isken':N,'Isvar Watch':I,'Court of Still Noon':I,'The White Census':I,'Ismel':T,
    'Red Fir Taiga':T,'Isren':N,'Blue Wick':I,'Milkstone Run':N,'Seven Desks':N,'Isdal':T,'Honey Amber':T,'The Listening Swarm':T,
    'Comb of the Missing':T,'Needle Yoke':H,'The Unmoored Fell':H,'Flood Ledger':M,'Sedgewick':M,'Counterweight Abbey':H,
    'Latch':V,'Salt Rookery':R,'Unwritten Isle':R,'Last Pin':V,'Ensu':C,'Enrai Steps':N,'Enso':L,'Cradle of Ink':L,
    'Nine Dry Bells':C,'Enri':C,'Ensai':L,'Painted Eyries':L,'Ochre Lung':L,'Court of Masks':L,'Ur Nahal':A,'Ur Pel':A,'Ur Sel':A,
    'Brass Measure':S,'Mizukai':G,'Tokai':G,'The Backfall':G,'Nekai':R,'Shukai':G,'Amat Oru':U,'Amat Te':A,'Amat Ilu':U,
    'Aunt Below':F,'Nai Vara':W,'Choir Gap':S,'The Index of Sleep':F,'The Unheard Mile':F,'Last Audience':F,'Nai Sen':W,
    'Nai Leth':N,'Inkstone Drift':N,'The Following Snow':N,'Afterstep Tomb':N,'Blank Leaf':R,'Twinwake Strand':R,'Sula Vel':K,
    'Chapel of Pumice':K,'Third Sister':R,'Sula Ni':G,'Sula Or':G,'Boiling Garden':G,'The Split Kiln':N,'The Long Break':K,
    'South of Sound':I,'Keld Eyr':H,'Keld Oth':N,'Dead Letter Seam':N,'Return to Sender':N,'Stamping Ground':N,
}
size = {'capital':140,'town':90,'port':105,'village':58,'fort':46,'guild':36,'quest':30,'shrine':30,'ruin':38,'pass':22,'mine':32,
        'dungeon':30,'monster':62,'secret':32,'boss':58,'wild':56,'home':0}
kinds = ['home','capital','town','port','village','fort','guild','quest','mine','dungeon','monster','boss','ruin','shrine','secret','pass','wild']

with open(sys.argv[1], 'w') as out:
    def row(*values):
        print(*values, file=out)

    def ring(kind, points):
        row(kind, *(round(v, 2) for p in points for v in p))

    for c in world['continents']:
        coast = c['coast']
        for r in [coast] if isinstance(coast[0][0], (int, float)) else coast:
            ring('land', r)
        for r in c['islands']:
            ring('land', r)
        for r in c['lakes']:
            ring('lake', r)
    for r in world['ridges']:
        ring('ridge', r)
    for r in world['rivers']:
        ring('river', r[::3]+[r[-1]])
    for p in world['places']:
        if p['name'] in inside:
            continue
        low, high = (int(v) for v in p['level'].split('–'))
        x, y = moved.get(p['name'], ((p['x']-295)*19, (261-p['y'])*19))
        row('site', kinds.index(p['kind']), p['f'], biome.get(p['name'], realm[p['f']]), low, high, round(x), round(y), size[p['kind']], p['name'])
    for r in world['routes']:
        if r['kind'] in ('sea','under'):
            row('link', r['kind'], '|'.join([r['name']]+r['stops']))
            continue
        row('route', r['kind'], '|'.join([r['name']]+r['stops']))
        ring('guide', r['points'][::4])

# What people say about each place, in the order the map keeps them.
if len(sys.argv) > 2:
    said = {}
    for line in (root/'Atlas/gazetteer.txt').read_text().splitlines():
        if line.count('|') < 2:
            continue
        head, name, note = line.split('|', 2)
        # The atlas also holds notes to its makers, which nobody in the world would say.
        kept = [t for t in re.split(r'(?<=[.!?]) ', note) if not re.search(r'preview|placement|[Pp]ropos|assembly|showcase|\bprop\b', t)]
        said[name] = ' '.join(kept) or 'Nobody here talks about the old days.'
    names = [line.split(maxsplit=12)[-1] for line in (root/'Content/World/places.txt').read_text().splitlines() if line.startswith('place ')]
    Path(sys.argv[2]).write_text(''.join(f'{name}|{said[name]}\n' for name in names))
