from pathlib import Path
from runpy import run_path

for character in ('ElfMale', 'ElfFemale'):
    run_path(
        str(Path(__file__).resolve().parents[1] / 'Heir/import_meshy.py'),
        init_globals={'character': character},
    )
