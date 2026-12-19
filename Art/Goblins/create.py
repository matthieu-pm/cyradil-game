import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from lineup import lineup

lineup(here, ['Knuckle', 'Shard', 'Bog', 'Kettle', 'Thorn'], 73, studio=True)
