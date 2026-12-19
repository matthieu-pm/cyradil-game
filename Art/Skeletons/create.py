import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from lineup import lineup
from bestiary import geometry, packed, viewer

styles = {
    'Rattle': 'Shortsword',
    'Skitter': 'Sabre',
    'Bastion': 'Greatsword',
    'Veil': 'Rapier',
    'Regent': 'Royal blade',
}
models = lineup(here, styles, 112, width=1060)
viewer(here, [
    dict(name=name, weapon=styles[name], meshes=[geometry(obj) for obj in parts],
         motions=[packed(clip) for clip in motions])
    for name, (parts, motions) in models.items()
], center=99)
