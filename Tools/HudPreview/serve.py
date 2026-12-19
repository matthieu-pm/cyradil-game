"""Run python3 Tools/HudPreview/serve.py to preview Guildkeeper with the local game meshes."""
import json
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
VOXELS = PROJECT / 'Content/Voxels'
SOURCE = PROJECT / 'Source/Cyradil'


def gear_names():
    data = (SOURCE / 'Training.h').read_text()
    result = {}
    for slot, filename in [('Head', 'Head'), ('Cape', 'Cloak'), ('Torso', 'Torso'), ('Hands', 'Hands'), ('Feet', 'Feet')]:
        starter = data.split(f'FItem {slot}[] =', 1)[1].split('#include', 1)[0]
        gear = (SOURCE / 'Gear' / (filename + '.inl')).read_text()
        result[slot] = re.findall(r'\{\s*"([^"]+)"', starter + gear)
    result['variants'] = []
    for kind in ['Staff', 'Longsword', 'Scepter', 'Dirk', 'Bow']:
        gear = (SOURCE / 'Gear' / (kind + '.inl')).read_text()
        result['variants'].append(re.findall(r'\{\s*"([^"]+)"', gear))
    return json.dumps(result).encode()


def gear_stats():
    tiers = ['Common', 'Uncommon', 'Rare', 'Epic']
    data = (SOURCE / 'Training.h').read_text()
    result = {}
    for slot, filename in [('Head', 'Head'), ('Cape', 'Cloak'), ('Torso', 'Torso'), ('Hands', 'Hands'), ('Feet', 'Feet'), ('Weapon', None)]:
        items = data.split(f' {slot}[] =', 1)[1].split('#include', 1)[0]
        for kind in ([filename] if filename else ['Staff', 'Longsword', 'Scepter', 'Dirk', 'Bow']):
            items += (SOURCE / 'Gear' / (kind + '.inl')).read_text()
        rows = []
        for record in re.findall(r'\{\s*"[^"]+"\s*,([^}]+)\}', items):
            fields = [v.strip() for v in record.split(',')]
            tier = fields[3] if len(fields) > 3 else 'Common'
            rows.append([*map(int, fields[:3]), tiers.index(tier) if tier in tiers else int(tier)])
        result['Held' if slot == 'Weapon' else slot] = rows
    return json.dumps(result).encode()


class Preview(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def translate_path(self, path):
        match = re.fullmatch(r'/models/([A-Za-z0-9]+\.vxm)', urlsplit(path).path)
        if match:
            return str(VOXELS / match[1])
        return super().translate_path(path)

    def do_GET(self):
        if self.path not in ('/gear.json', '/stats.json'):
            return super().do_GET()
        body = gear_names() if self.path == '/gear.json' else gear_stats()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 5187), Preview).serve_forever()
