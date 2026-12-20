from pathlib import Path
from runpy import run_path

for name in ('EmberWayfarer', 'EmberCelestial', 'EmberSwimwear', 'EmberAdventurer',
             'AshBasic', 'AshApprentice', 'AshDivine', 'AshArcane'):
    run_path(str(Path(__file__).resolve().parent / 'import_meshy.py'), init_globals={'character': name})
