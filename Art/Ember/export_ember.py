from pathlib import Path
from runpy import run_path

run_path(str(Path(__file__).resolve().parents[1] / 'Heir/export_meshy.py'))
