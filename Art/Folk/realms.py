"""Dress the people of the wide world: blender -b --factory-startup -P Art/Folk/realms.py [-- [realm ...] [--sheets] [--poses]]

Thirteen people per realm, built by person() in create.py out of the clothes in wardrobe.py. The references are in README.md.
--sheets renders Art/Folk/<Realm>.png. --poses renders them walking, sitting and working into Saved/Folk.
"""
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
import create
from blocks import scene, box, mesh
from create import folder, person, pivots, shade, skins
from wardrobe import *

# The guild colours the diplomacy screens use.
colours = {'Vale': '8fb35a', 'Rime': '9fd3e6', 'Osric': 'c9743c', 'Toll': '5f7fc0', 'Enshu': 'c45a6a', 'Ur': 'd9b14a',
           'Kai': '59b39a', 'Amat': 'b5532e', 'Nai': '9a7fd0', 'Sula': '3f8fa8', 'Keld': '7c8794'}
posts = [f'Folk{i}' for i in range(8)]+['Keeper', 'Host', 'Master', 'Ruler', 'Envoy']
people = {realm: [] for realm in colours}


def one(realm, trade, skin, tone, style, top, legs, *wear, kind='plain', **s):
    """The next person of a realm, in the order of posts."""
    if 'eyes' not in s:
        light = realm in ('Vale', 'Rime', 'Toll', 'Sula', 'Keld') and skin in ('fair', 'rosy', 'pale')
        s['eyes'] = (('5b7a4b', '4f7ab0', '7a6238') if light else ('5a3a24', '3f2a20', '6b4a28'))[len(people[realm]) % 3]
    people[realm].append((trade, (skin, tone, style, top, legs), dict(kind=kind, wear=wear, buckle=False, **s)))


def bare(skin):
    """Bare shins and feet."""
    return dict(boots=skins[skin][0], shoes=skins[skin][0], hose=skins[skin][0], sole=skins[skin][1])


def trousers(color, shoes='4a3527'):
    """Trousers to the ankle over low shoes."""
    return dict(boots=color, cuff=shade(color, .9), shoes=shoes)


def low(shoes, hose):
    """Stockings and shoes under a skirt."""
    return dict(boots=shoes, hose=hose)


# Vale Moot: English wool towns. Madder, weld and woad on wool, white linen coifs, hoods and aprons.
v = 'Vale'
one(v, 'shepherd', 'tan', 'brown', 'swept', '8a6a42', '6a5c49', cape('6f7f45', '55632f', 84), wraps('cbb893', '8f7a55'), kind='tunic', hat='hood',
    hat_color='6f7f45', beard='full', boots='5a3d29', belt='4a3425')
one(v, 'spinner', 'fair', 'auburn', 'long', 'b0483a', '5b4b3c', pinny(white, 'e0d4ba'), neck(cream), beads(['e3bd62', 'c9764a']), kind='dress',
    hat=coif(), trim='7d2f27', **low('5a3d29', 'c9b48e'))
one(v, 'miller', 'rosy', 'blond', 'crop', 'd8c7a0', '8a7a62', bib(white, 'd8ccb2'), pinny(white, 'd8ccb2'), kind='tunic',
    hat=felt_cap('efe6d2', 'cdbf9f'), beard='moustache', wide=1.16, sleeve='efe6d2')
one(v, 'dyer', 'brown', 'black', 'bun', '41658c', '5b4b3c', pinny('d9cdb0', '9d8f70', art=flecks, inks=['b0483a', '41658c']), neck(cream),
    kind='dress', hat='kerchief', hat_color='d8a53e', trim='2c4765', bare=True, **low('5a3d29', '8d3b3a'))
one(v, 'carter', 'deep', 'black', 'crop', 'd0a03c', '5d4a38', strap('6d4a30', 6), kind='tunic', beard='full', hat=chaperon('8d3b2e', 'd0a03c'),
    pouch=True, trim='8a6420', wide=1.06)
one(v, 'fuller', 'pale', 'grey', 'bun', '6f7f58', '5f5342', shawl('b98a5a', '7d5535', pin=bronze), pinny('e6dac0', 'cbbd9c'), kind='dress',
    hat=wimple(), old=True, trim='4e5c3b', **low('4a3527', 'cbbd9c'))
one(v, 'cloth cutter', 'olive', 'brown', 'swept', '3f6a72', '6b5a45', vest('a8673f', '7a4527', gold),
    stole('e6c55c', 'e6c55c', '1. ..', ['7d5535']), hat=coif(linen), sleeve='efe6d2', **trousers('6b5a45'))
one(v, 'child', 'fair', 'red', 'pigtails', 'd29a3f', '5b4b3c', childlike(), pinny('efe2c4', 'c9764a'), neck(cream), kind='dress', hat='flowers',
    trim='96682a', wide=.94, eyes='4f7ab0', **low('6d4a30', 'f1e6cf'))
one(v, 'draper', 'honey', 'black', 'swept', '7a3e52', '463c40', fur('8a6a4a'), skirts('7a3e52', '55293a', open='d9c9a2'), chain(gold, '4f8a72'),
    kind='coat', hat=beret('5d3142', gold), under='d9c9a2', beard='moustache', **trousers('463c40', '2f2a2c'))
one(v, 'innkeeper', 'rosy', 'blond', crowned, 'c0673a', '5b4b3c', pinny('fff4df', 'c0673a', art=gingham, inks=['e3b08a']), bib('fff4df', 'c0673a'),
    neck(cream), kind='dress', trim='8b4526', sleeve='f6efe0', bare=False, wide=1.16, **low('5a3d29', 'efe2c4'))
one(v, 'guildmaster', 'tan', 'auburn', 'braid', 'efe2c4', '5a4632', tabard(colours[v], gold), crest(v, 'c4512d', 'f7d774'),
    cape('5d7a36', gold, 72, gold), sash('6d4a30', False), kind='robe', trim=gold, hem=colours[v], gloves='6d4a30', **low('4a3527', '5a4632'))
one(v, 'ruler', 'pale', 'white', 'long', '8d2f3a', '3a3038', fur('f0e6d4', 120), printed(diamonds, ['a84450', 'd8a53e'], ('Thigh', 'Arm')),
    chain(gold, '8fb35a'), stole('3f5a34', gold), sash('3f5a34', False, stripes, [gold]), kind='robe', hat=chaperon('8d2f3a', gold), trim=gold,
    old=True, glasses=True, wide=1.08, **low('3a2a28', '3a3038'))
one(v, 'envoy', 'umber', 'brown', 'tail', '6b7f8c', '54483d', cape('3f5a34', 'd8a53e', 82), strap(colours[v], seal='b0483a'), satchel(),
    kind='tunic', hat='wide', hat_color='3f5a34', trim='46565f', boots='4a3527', gloves='6d4a30')

# Rime Crown: Icelandic wool and felt, sheepskin, tail caps and layered shawls. Undyed fleece against ice blue and navy.
v = 'Rime'
fleece, navy = 'efe6d4', '34456b'
one(v, 'ice cutter', 'rosy', 'blond', 'crop', navy, '4c4a50', vest('b99a72', fleece), fur(fleece), furred(fleece, True),
    sash('7d5535', False, high=106), hat=fur_hat('7d5535', fleece), beard='full', gloves='5b4636', boots='6d5138', wide=1.1)
one(v, 'net mender', 'fair', 'brown', 'braid', '2f3340', '2f3340', pinny('8fb0cc', '5b7ea6', art=wide_stripes, inks=['5b7ea6', 'dfe8ee']),
    lapels('e9e4da', None, 2), brooch(silver, '9fd3e6', z=134), kind='robe', trim='46506b', hat=tail_cap('2f3340', 'b5343a', silver),
    eyes='4f86a8', **low('4a3f3c', 'c9ccd2'))
one(v, 'map copyist', 'pale', 'ash', 'bob', '7f95ab', '54586a', skirts('7f95ab', fleece, 71, open=fleece), fur(fleece),
    printed(knit, [fleece, navy], ('Arm',)), sash(navy, False), hat=tail_cap('a8b8c6', navy, fleece), glasses=True, **trousers('54586a', '5b4636'))
one(v, 'oil seller', 'honey', 'grey', 'bun', '8a8078', '5f5a58', shawl('b3543f', '7e3427', bands, ['e8d9bd', '7e3427'], silver),
    pinny('d9d2c4', '9b948a'), kind='robe', hat=scarf('5f7896', fleece, crosses, [fleece, 'b3543f']), old=True, trim='6b635d',
    **low('5b4636', 'd9d2c4'))
one(v, 'herder', 'olive', 'black', 'long', 'a58560', '6d5a48', skirts('a58560', fleece), fur(fleece, 120), furred(fleece, True),
    sash('b5343a', True, zigzag, ['f3d27a']), hat=fur_hat('486a94', fleece), sleeve='a58560', gloves='5b4636', **dict(boots='7d5f43'))
one(v, 'elder', 'pale', 'white', 'crop', '6b7180', '4c4a50', shawl('d8d0c2', '8a8f9c', stitch, ['b3b1ae'], bronze), skirts('6b7180', '4c5160', 71),
    hat=knit_cap('8d3b3a', stars, [fleece, navy], fleece), beard='long', old=True, **trousers('4c4a50', '5b4636'))
one(v, 'sled driver', 'deep', 'black', 'crop', '4f7f94', '5a5048', skirts('4f7f94', fleece, 71, art=hem, inks=['f3d27a', 'b5343a']), fur(fleece),
    furred(fleece, True), sash('d8a53e', False), hat=leather_cap('6d5138', fleece, True), gloves='6d5138', boots='6d5138')
one(v, 'child', 'rosy', 'blond', 'pigtails', 'c4574a', '5f7896', childlike(), skirts('c4574a', fleece, 71), fur(fleece), furred(fleece, True),
    hat=knit_cap(fleece, stars, ['b5343a', navy], 'b5343a'), gloves='5f7896', boots='7d5f43', wide=.98, eyes='4f86a8')
one(v, 'furrier', 'tan', 'black', 'braid', 'ccc4b6', '5a5048', vest('6d5138', fleece, silver),
    pinny(navy, silver, art=crosses, inks=['9fd3e6', fleece]), fur('8b6f52'), kind='robe', hat=fur_hat(navy, '8b6f52', False), trim='9d9484',
    **low('5b4636', '5a5048'))
one(v, 'innkeeper', 'rosy', 'red', 'crop', 'e6dcc8', '54586a', vest('41658c', 'b5343a', silver, knit, [fleece, 'b5343a']),
    pinny('8a8078', '5f5a58'), hat=tail_cap('b5343a', fleece, navy), beard='full', wide=1.18, **trousers('54586a', '5b4636'))
one(v, 'guildmaster', 'fair', 'grey', 'swept', fleece, '4a5670', skirts(colours[v], fleece, art=hem, inks=[navy, navy], open=navy),
    vest(colours[v], fleece), crest(v, navy, white, 'b'), fur('ffffff'), sash(navy, True, zigzag, [silver]), brooch(silver, navy, size=11),
    hat=fur_hat(colours[v], 'ffffff', False), beard='full', sleeve=colours[v], gloves=navy, boots='46506b')
one(v, 'ruler', 'pale', 'white', flowing, '5d86b4', 'dfe8ee', fur('ffffff', 120), printed(diamonds, ['9fd3e6', 'f3d27a'], ('Thigh', 'Shin')),
    stole('f3d27a', 'c98a35', lozenge, ['e8973f', 'c4512d']), cape('34507e', 'ffffff', 58, silver), brooch(gold, 'f7a13e', z=130, size=13),
    sleeves('dfe8ee', gold), kind='robe', trim='ffffff', hat=crown('dff0f6', 'f7a13e', 7, 22), eyes='3f8fb0', **low('dfe8ee', 'dfe8ee'))
one(v, 'envoy', 'brown', 'black', 'tail', '4a5670', '54586a', skirts('4a5670', fleece, 71), cape('7f95ab', fleece, 80),
    strap(colours[v], seal=silver), satchel('6d5138'), furred(fleece), hat=tail_cap('9fd3e6', 'b5343a', fleece), boots='6d5138', gloves='6d5138')

# Osric March: Bukhara and Khiva. Striped and ikat coats quilted for the steppe, turbans, embroidered caps, shaggy sheepskin hats.
v = 'Osric'
one(v, 'ore trader', 'olive', 'black', 'crop', 'a83a58', 'e6dcc8', printed('1123..', ['e8b64c', '2f6f78', 'f3e6cc'], ('Torso', 'Arm', 'Forearm')),
    skirts('a83a58', 'e8b64c', art='1123..', inks=['e8b64c', '2f6f78', 'f3e6cc'], open='f3e6cc'), lapels('2f6f78', 'f3e6cc'), sash('2f6f78', True),
    hat=turban(white), beard='full', boots='5a3527')
one(v, 'silk weaver', 'honey', 'black', 'braid', 'e6dcc8', 'a83a58',
    printed(ikat, ['a83a58', '2f7f6e', 'e8b64c'], ('Torso', 'Arm', 'Thigh', 'Shin')), beads(['c5443c', gold]), kind='robe',
    hat=skullcap('7a2f5a', gold), trim='a83a58', **low('7a2f3a', 'c98a35'))
one(v, 'well keeper', 'tan', 'grey', 'crop', '35538a', 'd9cdb4', printed(pin, ['8fc0cf'], ('Torso', 'Arm', 'Forearm')),
    skirts('35538a', '8fc0cf', art=pin, inks=['8fc0cf'], open=cream), lapels('8fc0cf', cream), sash('c9743c', True),
    hat=skullcap('23262e', white, petals, [white, white]), beard='moustache', **trousers('d9cdb4', '5a3527'))
one(v, 'baker', 'sand', 'brown', 'braid', '2f8a78', 'c4512d', printed(ikat, ['f3e6cc', 'c4512d', '1f5a5a'], ('Arm', 'Thigh', 'Shin')),
    pinny('f3e6cc', 'c4512d'), bib('f3e6cc', 'c4512d'), kind='robe', hat=scarf('e8b64c', 'c4512d', petals, ['c4512d', '2f8a78'], 160, False),
    trim='1f5a5a', wide=1.08, **low('7a3527', 'c4512d'))
one(v, 'groom', 'brown', 'black', 'crop', '7d4a33', '4a4038', printed('1...2...', ['c98a4a', 'c98a4a'], ('Torso', 'Arm', 'Forearm', 'Hips')),
    lapels('3a2a24', 'd9cdb4'), sash('c4512d', True), kind='tunic', hat=fleece_hat('3b322e'), beard='moustache', boots='3f2c24', trim='3a2a24')
one(v, 'elder', 'pale', 'white', 'crop', '4c7a50', 'e6dcc8', printed('112..2', ['a9c08a', 'e8d9a8'], ('Torso', 'Arm', 'Forearm')),
    skirts('4c7a50', 'e8d9a8', art='112..2', inks=['a9c08a', 'e8d9a8'], open=white), sash('e8d9a8', True), hat=turban('fbf7ee', big=3),
    beard='long', old=True, **trousers('e6dcc8', '5a3527'))
one(v, 'coppersmith', 'umber', 'black', 'crop', 'd9cdb4', '5a4a52', lapels('c9743c', None, 3), bib('6d4430', '4a2f22'), pinny('6d4430', '4a2f22'),
    hat=skullcap('5a2f4a', 'e8b64c', teeth), beard='full', bare=True, wide=1.12, **trousers('5a4a52', '3f2c24'))
one(v, 'child', 'honey', 'black', rows, 'e8973f', 'a83a58', childlike(), printed(ikat, ['a83a58', 'f3e6cc', '2f7f6e'], ('Torso', 'Arm', 'Thigh')),
    kind='robe', hat=skullcap('2f6f78', 'f3e6cc'), trim='a83a58', wide=.94, **low('7a2f3a', '2f7f6e'))
one(v, 'carpet seller', 'olive', 'brown', 'crop', '6a3568', 'd9cdb4', printed('13.2', ['e8b64c', 'c9743c', 'b78ac0'], ('Torso', 'Arm', 'Forearm')),
    skirts('6a3568', 'e8b64c', art='13.2', inks=['e8b64c', 'c9743c', 'b78ac0'], open=white), lapels('e8b64c', white),
    sash('c4512d', True, teeth, ['f3d27a', 'f3d27a']), hat=turban('e8973f', 'c4512d', '6a3568'), beard='full', wide=1.14, boots='5a3527')
one(v, 'caravan host', 'tan', 'black', 'bun', 'b5402f', '2f6f78', vest('2f4f78', gold, gold, petals, ['e8b64c', white]),
    printed(ikat, ['f3d27a', '2f6f78', white], ('Thigh', 'Shin')), pinny('f3e6cc', '2f6f78'), kind='robe',
    hat=scarf('fbf7ee', '2f6f78', low=150, tied=False), trim='2f6f78', wide=1.1, **low('7a2f3a', '2f6f78'))
one(v, 'guildmaster', 'brown', 'black', 'crop', colours[v], '4a4038',
    skirts(colours[v], gold, art='1..2..', inks=['e09a5c', '8f4a22'], open='3a3230'),
    printed('1..2..', ['e09a5c', '8f4a22'], ('Torso', 'Arm', 'Forearm')), lapels(gold, '3a3230'), crest(v, 'fff0c8', white, 'b', px=3.6),
    brooch('e09a5c', '2f8a78', size=12), sash('3a3230', True, zigzag, [gold]), epaulettes('e09a5c'),
    hat=turban('f3e6cc', colours[v], 'e09a5c', 1, '2f8a78'), beard='moustache', sleeve=colours[v], boots='4a2f22')
one(v, 'ruler', 'olive', 'black', 'crop', '1f5a63', 'e6dcc8', printed(diamonds, [gold, 'c4512d'], ('Torso', 'Thigh', 'Shin', 'Arm')),
    stole('b5283c', gold, lozenge, [gold, white]), sash('b5283c', True, teeth, [gold, gold], 96, 112),
    sleeves('1f5a63', gold, diamonds, [gold, 'c4512d']), cape('8f1f35', gold, 62, gold, flame, ['e8b64c', 'f3e6cc', '2f8a78']), kind='robe',
    trim=gold, hat=turban('fffaf0', 'f0e2c0', gold, 6, 'b5283c'), beard='full', wide=1.1, **low('5a2f22', 'e6dcc8'))
one(v, 'envoy', 'sand', 'auburn', 'crop', 'c98a35', 'd9cdb4', printed(stripes+'2.', ['7a3a28', '2f6f78'], ('Torso', 'Arm', 'Forearm')),
    skirts('c98a35', '7a3a28', 71, art=stripes+'2.', inks=['7a3a28', '2f6f78'], open=cream), sash('2f6f78'), strap(colours[v], seal=bronze),
    satchel(), hat=turban('d9e4e0', '8fb8b4'), beard='moustache', boots='5a3527', gloves='6d4430')

# Toll Freeholds: Konavle and the Dalmatian ports. White linen, navy wool, red caps edged in gold, broad sashes, ropeyard stripes.
v = 'Toll'
clay, sea = 'b5432f', '2c4468'
one(v, 'ropemaker', 'tan', 'brown', 'swept', white, sea, sash(clay, True, wide_stripes, ['8d2f22', 'e8b64c']), neck(cream), baggy(sea),
    hat=pillbox(clay, '7d2a1e', True), beard='full', wide=1.1, boots=white, cuff=sea, shoes='4a3527')
one(v, 'fishwife', 'fair', 'black', 'bun', white, sea, vest('2a2d38', gold, gold), pinny('e6dac0', clay, art=hem, inks=[clay, clay]),
    sash(clay, False, stripes, ['e8b64c']), beads([gold, clay]), kind='robe', skirt=sea, trim='1f3049', hat=pillbox(clay, gold), hem=clay,
    **low(clay, white))
one(v, 'pilot', 'rosy', 'red', 'crop', sea, '4c5260', printed('111111 ...... ...... ......', [white], ('Torso', 'Arm', 'Forearm')),
    hat=knit_cap(clay, '1111 .... .... ....', ['8d2f22']), beard='full', scarf='d9c9a2', **trousers('4c5260', '2f2a2c'))
one(v, 'net washer', 'olive', 'brown', 'long', white, '2f7f7c', printed(petals, [clay, 'e8b64c'], ('Arm',)),
    pinny('f1e6cf', clay, art=crosses, inks=[clay, sea]), sash('e8b64c', False), neck(clay), kind='robe', skirt='2f7f7c', trim='215b5a',
    hat=winged(), **low(clay, white))
one(v, 'salvage diver', 'deep', 'black', 'crop', white, '54606b', printed('1 .', ['2f7f7c'], ('Torso', 'Arm')), sash(clay, True), neck(),
    earrings(gold), hat='kerchief', hat_color=clay, bare=True, wide=1.06, **trousers('54606b', skins['deep'][0]))
one(v, 'light keeper', 'pale', 'white', 'crop', 'd8a53e', '4c5260', skirts('d8a53e', 'a87a28', 71, open='a87a28'), lapels('a87a28', sea, 2),
    hat=beret(sea, '1f3049'), beard='full', old=True, boots='2f3a48', wide=1.06)
one(v, 'shipwright', 'umber', 'black', rows, white, '6b5a45', vest('2f7f7c', '215b5a', gold), sash('e8b64c', True), bare=True, pouch=True,
    **trousers('6b5a45', '4a3527'))
one(v, 'child', 'tan', 'brown', 'crop', white, clay, childlike(), printed('111111 ......', [sea], ('Torso', 'Arm', 'Forearm')),
    sash('e8b64c', True), hat=pillbox(clay, gold), wide=.94, **trousers('4a6a8c', '6d4a30'))
one(v, 'chandler', 'honey', 'grey', 'crop', white, sea, vest(clay, gold, gold), pinny('3d4c5c', '2a3644'), hat=beret('2f7f7c', gold),
    beard='moustache', glasses=True, wide=1.12, **trousers(sea, '2f2a2c'))
one(v, 'tavern host', 'olive', 'black', crowned, white, clay, vest('2f4f6e', gold, gold), pinny('fff4df', sea, art=waves, inks=['8fb0cc']),
    sash('e8b64c', False), beads([gold], [clay, white]), kind='robe', skirt=clay, trim='7d2a1e', wide=1.14, **low('4a3527', white))
one(v, 'guildmaster', 'brown', 'grey', 'swept', colours[v], sea, skirts(colours[v], gold, 71, open=white), lapels(sea, white, 3),
    crest(v, white, gold, 'b', px=3.6), epaulettes(gold), sash(clay, True, stripes, ['e8b64c']), hat=beret(sea, gold), beard='full',
    sleeve=colours[v], boots='2f2a2c', gloves=white)
one(v, 'ruler', 'rosy', 'grey', 'bob', '9c2a2e', '2a262b', fur(white), chain(gold, colours[v]), stole('2a2d38', gold, zigzag, [gold]),
    sleeves('9c2a2e', gold, hem, [gold, gold]), printed(hem, [gold, gold], ('Shin',)), sash('2a2d38', False, stripes, [gold]),
    cape('2c4468', gold, 60), kind='robe', trim=gold, hat=beret('9c2a2e', gold), old=True, wide=1.12, **low('2a262b', white))
one(v, 'envoy', 'sand', 'blond', 'tail', white, '54606b', vest(sea, clay, gold), cape(clay, gold, 84), strap(colours[v], seal=gold), satchel(),
    sash(clay), hat=beret(sea, clay), boots='4a3527', gloves='6d4a30')

# Enshu Courts: snow country and old court dress. Indigo stitched in white, straw against the snow, silk and lacquered caps.
v = 'Enshu'
indigo, pale = '35507c', 'a9bed2'
snow = dict(boots='d9b866', shoes='c9a552', cuff='b58f42')
one(v, 'field hand', 'honey', 'black', 'crop', indigo, '2c3c5c', straw_cape(), printed(stitch, [pale], ('Forearm', 'Thigh')),
    hat=cone('dcb865', 'c9a552', 42, 20), **snow)
one(v, 'indigo dyer', 'fair', 'black', 'bun', indigo, '4a5f86', lapels('22365a', white), printed(stitch, [pale], ('Torso', 'Arm', 'Hips')),
    printed(petals, [white, pale], ('Thigh',), 5), sash('b5432f', False, high=106), pinny('22365a', white, 70), kind='tunic', trim='22365a',
    hat=tenugui(white, '4f78a8'), **trousers('4a5f86', '6d4a30'))
one(v, 'carpenter', 'tan', 'black', topknot, '2f4468', '6f7684', lapels(white, '8a8f9c'), crest(v, white, white, 'b', px=3.6),
    sash('8a8f9c', False), kind='tunic', trim=white, hat=headband(white, knot=-1), beard='moustache', wide=1.08,
    **trousers('6f7684', '2f3340'))
one(v, 'papermaker', 'sand', 'grey', 'bun', '8aa0b4', '4a5f86', lapels(white, white), printed(pin, ['6b839a'], ('Torso', 'Arm', 'Thigh', 'Shin')),
    pinny('35507c', '22365a', art=stitch, inks=[pale]), sash('22365a', False), kind='robe', trim='6b839a', hat=tenugui(indigo, white), old=True,
    **low('6d4a30', white))
one(v, 'lacquer tapper', 'olive', 'black', 'long', '5a3a3a', '3a3a48', lapels('b5432f', white),
    printed(stitch, ['a87868'], ('Torso', 'Arm', 'Hips')), sash('b5432f', False), kind='tunic', trim='3a2626', hat=snow_hood(), gloves='3a3a48',
    **snow)
one(v, 'elder', 'pale', 'white', 'bald', '4a5568', '39455a', vest('7a4a5a', '55303c', None, stitch, ['b58a98']), lapels(pale, white, 3),
    skirts('4a5568', '39455a', 71), beard='long', old=True, hat=tenugui('8d97a6', white, False, pin), **snow)
one(v, 'court clerk', 'fair', 'black', topknot, 'a9c4a4', '6a5a86', sleeves('a9c4a4', white, petals, ['dcead6', 'dcead6']),
    printed(petals, ['dcead6', 'dcead6'], ('Torso',)), lapels(white, 'b5432f', 1), sash('6a5a86', True), kind='robe', skirt='6a5a86',
    trim='54466c', hat=eboshi(), **low(black, white))
one(v, 'child', 'sand', 'black', bowl, 'c4473f', '35507c', childlike(), printed(petals, ['f3d27a', white], ('Torso', 'Arm', 'Hips')),
    lapels(white, white, 2), sash('f3d27a', True), kind='tunic', trim=white, wide=1.0, scarf=white, **snow)
one(v, 'stationer', 'honey', 'black', dressed, '6a5a86', '4a4058', lapels('f3e6cc', white),
    printed(lozenge, ['8d7ca8', 'c4b4d4'], ('Thigh', 'Shin', 'Arm')), sleeves('6a5a86', 'f3e6cc'),
    sash('dcb14c', False, diamonds, ['b5432f', white], 96, 114), kind='robe', trim='4a3f64', **low('2a262b', white))
one(v, 'innkeeper', 'tan', 'black', 'crop', '7a4a34', '3a3a48', lapels(indigo, white), vest(indigo, white), crest(v, white, white, 'b'),
    pinny('35507c', white, art=waves, inks=[pale]), sash('22365a', False), hat=tenugui(white, 'b5432f'), wide=1.16, **trousers('3a3a48', '6d4a30'))
one(v, 'guildmaster', 'fair', 'black', flowing, colours[v], '2c2f44', lapels(white, '2c2f44'),
    printed(waves, ['e08a96', 'e08a96'], ('Torso', 'Arm')), sleeves(colours[v], '2c2f44', waves, ['f0c0c4', 'f0c0c4']),
    crest(v, '2c2f44', white, 'b', px=3.6), printed(waves, ['4a5070'], ('Shin',)), sash('2c2f44', True, stitch, [silver]), kind='robe',
    skirt='2c2f44', trim=silver, hat=headband('2c2f44', diamonds, [silver, white]), eyes='3a3050', **low('2a262b', white))
one(v, 'ruler', 'pale', 'black', topknot, '5b3a7a', white, lapels('f3e6cc', 'c4473f'), printed(diamonds, ['8a63ac', gold], ('Torso', 'Arm')),
    sleeves('5b3a7a', 'f3e6cc', diamonds, ['8a63ac', gold], 30), printed(lozenge, ['dcd2e6', gold], ('Thigh', 'Shin')),
    stole('c4473f', gold, zigzag, [gold]), cape('fbf5ea', 'c4473f', 60, None, petals, ['8a63ac', gold]),
    sash(gold, False, stripes, ['c98a35'], 96, 112), kind='robe', skirt='f3ecf4', trim=gold, hat=eboshi(black, 44, gold), **low(black, white))
one(v, 'envoy', 'brown', 'black', 'tail', '4f6a80', '39455a', lapels(white, white), cape('d9b866', 'b99445', 88), strap(colours[v], seal='f3e6cc'),
    satchel('5a3a3a'), sash('39455a'), kind='tunic', trim='39455a', hat=cone('3a3038', '4a3f48', 42, 18, 'b5432f'), gloves='39455a', **snow)

# Ur Empire: Yazd and the desert edge. Pale linen, wound heads, brick dust at the hems, saffron and turquoise, striped trousers.
v = 'Ur'
sand, dust, turq = 'eadcc0', 'b8704a', '3f9aa0'
dusty = '...... 1...2. ..1... 2..1.. .1.2.1 1.21.2'
one(v, 'brick maker', 'olive', 'black', 'crop', sand, 'd9c4a0', neck(), skirts(sand, dust, 58, art=dusty, inks=[dust, 'cf9470']),
    printed(dusty, [dust, 'cf9470'], ('Forearm', 'Shin')), sash(dust, True), hat=headcloth('f6f1e6', dust), beard='full', wide=1.06,
    **trousers('d9c4a0', '7d5535'))
one(v, 'water carrier', 'tan', 'black', 'long', 'f3ead6', 'b5432f', printed(hem, [turq, turq], ('Thigh',)), neck(turq),
    printed('12.', ['2f7f5a', 'e8b64c'], ('Shin',), 3.4), skirts('f3ead6', turq, 58, petals, [turq, 'c4512d']),
    hat=loose_scarf('e39a35', turq, petals, ['c4512d', white]), boots='b5432f', cuff=turq, shoes='7d5535')
one(v, 'dyer', 'honey', 'brown', 'braid', 'c98a3f', '3a5a86', neck(cream), skirts('c98a3f', 'b5432f', 58, art=flecks, inks=['7a2f3a', '3a5a86']),
    sash('7a2f3a', True), hat=loose_scarf('8d3350', 'e8b64c', stitch, ['e8b64c']), bare=True, boots='3a5a86', cuff='e8b64c', shoes='7d5535')
one(v, 'wind tower mason', 'brown', 'black', 'crop', 'd3a27c', '8a7258', vest('8a4a32', '5f3020'), neck(), sash('f0e2c4', True),
    printed(dusty, ['f0e2c4', 'f0e2c4'], ('Thigh',)), hat=felt_cap('cdb48a', '8a4a32'), beard='moustache', bare=True, wide=1.12,
    **trousers('8a7258', '6d4a30'))
one(v, 'cistern diver', 'umber', 'black', cropped, turq, sand, neck(), sash('f0e2c4', True, stripes, [turq]), drape('f3ead6', dust, stitch, ['d9c4a0']),
    beads([turq, white]), bare=True, hat=headband('f3ead6', knot=1), **trousers(sand, skins['umber'][0]))
one(v, 'elder', 'pale', 'white', 'crop', 'd8cbb0', 'eadcc0', skirts('8a6a4a', '6a4c32', 58, open='f3ead6'), lapels('8a6a4a', 'f3ead6'),
    sash('f3ead6', True), sleeve='8a6a4a', hat=turban('f3ead6', 'e0d0aa'), beard='long', old=True, **trousers('eadcc0', '6d4a30'))
one(v, 'date seller', 'deep', 'black', 'bun', '7f8f4a', 'e8b64c', neck(cream), printed(crosses, ['e8b64c', 'f3ead6'], ('Thigh', 'Shin', 'Arm')),
    shawl('f3ead6', dust, stitch, ['d9c4a0']), kind='robe', hat=headcloth('e8b64c', '7a2f3a', False), trim='5f6c34', **low('7d5535', 'e8b64c'))
one(v, 'child', 'olive', 'brown', 'curls', 'f3ead6', turq, childlike(), neck(), skirts('f3ead6', turq, 71), sash('e39a35', True),
    hat=skullcap('b5432f', 'e8b64c', stitch, ['e8b64c'], 9), wide=.94, boots=turq, cuff='e39a35', shoes='7d5535')
one(v, 'cloth merchant', 'tan', 'black', 'swept', '2f5f7a', sand, printed(petals, ['e8b64c', 'c4512d'], ('Torso', 'Arm')),
    skirts('2f5f7a', 'e8b64c', 58, petals, ['e8b64c', 'c4512d'], 'f3ead6'), lapels('e8b64c', 'f3ead6'),
    sash('c4512d', True, teeth, ['e8b64c', 'e8b64c']), hat=turban('f3ead6', 'e39a35'), beard='full', wide=1.1, **trousers(sand, '6d4a30'))
one(v, 'cool-house host', 'brown', 'black', 'long', 'c4603a', '2f7f5a', neck(cream), printed('1.2.', ['e8b64c', '2f7f5a'], ('Shin',)),
    printed(hem, ['e8b64c', 'e8b64c'], ('Thigh',)), pinny('f3ead6', turq, art=lozenge, inks=['8fc4c4', turq]), beads([gold, turq], [gold]),
    kind='robe', hat=loose_scarf('f3ead6', turq, hem, [turq, turq]), trim='8a3a20', wide=1.12, **low('7d5535', '2f7f5a'))
one(v, 'guildmaster', 'umber', 'black', 'crop', 'f3ead6', '5a3a2a', skirts(colours[v], '8a4a1f', 58, lozenge, ['f3dc92', 'b8862a'], 'f3ead6'),
    vest(colours[v], '8a4a1f', None, lozenge, ['f3dc92', 'b8862a']), crest(v, '6a2f1a', white, 'b', px=3.6),
    sash('8a4a1f', True, zigzag, ['f3dc92']), brooch(gold, turq, size=11), epaulettes('b0793f'),
    hat=turban('f3ead6', colours[v], '8a4a1f', 1, turq), beard='full', boots='5a3a2a', gloves='6d4a30')
one(v, 'ruler', 'olive', 'black', 'long', 'fbf5e6', 'e8d9b4', printed(diamonds, [gold, turq], ('Thigh', 'Shin')),
    sleeves('fbf5e6', gold, diamonds, [gold, turq]), stole(turq, gold, lozenge, [gold, white]),
    beads([gold, turq], [gold, 'c4512d'], [gold, turq]), sash('c4512d', False, diamonds, [gold, white], 95, 112),
    cape('b0502f', gold, 54, gold, diamonds, ['e8b64c', turq]), kind='robe', trim=gold, hat=tall_cap('b0502f', gold, turq), beard='full',
    **low('8a4a1f', 'fbf5e6'))
one(v, 'envoy', 'sand', 'brown', 'swept', 'd9c4a0', 'b89a72', neck(), skirts('d9c4a0', dust, 71), cape('8a4a32', 'e8b64c', 82),
    strap(colours[v], seal='c4512d'), satchel(), sash(turq), hat=headcloth('f3ead6', turq), beard='moustache', boots='6d4a30', gloves='6d4a30')

# Kai Confederacy: canal towns of old Japan. Kimono and short livery coats in water colours, reed hats, pleated trousers.
v = 'Kai'
teal, ink_blue, persimmon = '2f8f8a', '2f4660', 'df7a45'
one(v, 'boat poler', 'tan', 'black', 'crop', teal, white, lapels(white, skins['tan'][1]), crest(v, white, white, 'b', px=3.6),
    printed(hem, [white, white], ('Hips',), 3), sash(ink_blue, False), kind='tunic', trim=white, hat=cone('dcb865', 'cfa954', 47, 25), bare=True,
    wide=1.05, boots=skins['tan'][0], shoes='dcb865', cuff=white)
one(v, 'tea seller', 'fair', 'black', dressed, persimmon, white, lapels('f3e6cc', white), sleeves(persimmon, 'f3e6cc', petals, ['f7d9a8', white]),
    printed(petals, ['f7d9a8', white], ('Thigh', 'Shin', 'Arm')), sash('2f6f70', False, waves, ['a9dcd0'], 95, 114), kind='robe', trim='b5552c',
    **low('5a3a30', white))
one(v, 'fishmonger', 'honey', 'black', cropped, ink_blue, 'c9d6d8', lapels('8fd0c4', skins['honey'][1]),
    printed(waves, ['8fd0c4'], ('Torso', 'Arm', 'Hips')), sash(white, False), kind='tunic', trim='8fd0c4', hat=headband(white, knot=-1),
    bare=True, **trousers('c9d6d8', '4a3527'))
one(v, 'rice broker', 'sand', 'grey', topknot, '6b7a86', '4a5560', vest('2b343e', '1f262e'), lapels(white, white),
    crest(v, white, white, 'b', px=2.4), printed(stripes, ['3c4650'], ('Thigh', 'Shin')), kind='robe', skirt='5c6873', trim='2b343e',
    sleeve='2b343e', glasses=True, **low('2a262b', white))
one(v, 'umbrella maker', 'olive', 'brown', 'tail', '7fa86a', white, lapels(white, white),
    printed('1.2.', ['a8c890', '5f8a50'], ('Torso', 'Arm', 'Thigh', 'Shin')), strap(white, 4), pinny(ink_blue, white, 60), sash(persimmon, True),
    kind='robe', trim='55784a', hat=tenugui(white, teal), **low('5a3a30', white))
one(v, 'elder', 'pale', 'white', 'bald', '9a8a70', '6a6050', vest('5a4a5e', '40344a'), lapels('e6dcc8', white),
    printed(gingham, ['b8a88c'], ('Thigh', 'Shin')), sash('40344a', False), kind='robe', beard='long', old=True, trim='75674f',
    hat=cone('cfa954', 'b8923f', 40, 16), **low('5a3a30', white))
one(v, 'student', 'umber', 'black', topknot, white, '3a4a7a', lapels(teal, white), sleeves(white, teal),
    printed(pin, ['27335a'], ('Thigh', 'Shin')), sash('27335a', True), kind='robe', skirt='3a4a7a', trim='27335a', **low('5a3a30', white))
one(v, 'child', 'fair', 'black', buns, 'f3ecdc', persimmon, childlike(), lapels(persimmon, white, 3),
    printed(crosses, ['e0563c', '8fd0c4'], ('Torso', 'Arm', 'Thigh')), sash('e0563c', True), kind='robe', trim=persimmon, wide=.94,
    **low('dcb865', skins['fair'][0]))
one(v, 'storehouse keeper', 'honey', 'black', 'crop', '3f5a66', '5c6873', lapels('dcb14c', white),
    printed(gingham, ['6b8894'], ('Torso', 'Arm', 'Thigh', 'Shin')), pinny('22333f', '8fd0c4', art='...... ...11. ..1..1 ...11.', inks=['8fd0c4']),
    sash('dcb14c', False), kind='robe', trim='22333f', hat=skullcap('22333f', 'dcb14c', '.', ['dcb14c'], 9), beard='moustache', wide=1.1,
    **low('5a3a30', white))
one(v, 'canal host', 'sand', 'auburn', dressed, teal, white, lapels(persimmon, white), sleeves(teal, persimmon, waves, ['a9dcd0']),
    printed(waves, ['a9dcd0'], ('Thigh', 'Shin')), sash('f3d27a', False, petals, [persimmon, white], 95, 114), pinny(white, persimmon, 62),
    kind='robe', trim='1f6663', wide=1.1, **low('5a3a30', white))
one(v, 'guildmaster', 'brown', 'white', 'tail', colours[v], '23303a', lapels(white, '23303a'), sleeves(colours[v], '23303a', waves, ['bfe6d8']),
    crest(v, white, 'f3d27a', 'b', px=3.8), vest('2c5f58', '23303a'), printed(pin, ['3c4d5a'], ('Thigh', 'Shin')), sash('f3d27a', True),
    kind='robe', skirt='23303a', trim='f3d27a', hat=cone('2c3a40', '3c4d54', 45, 24, colours[v], 'f3d27a'), **low('2a262b', white))
one(v, 'ruler', 'tan', 'grey', topknot, '1f2630', white, lapels('f3e6cc', 'c4473f'), sleeves('1f2630', gold, waves, [gold, gold], 30),
    vest('2f8f8a', gold, None, waves, ['f3d27a']), printed(waves, ['cfd8d6'], ('Shin',)), printed(stripes, ['d3dcd8'], ('Thigh',)),
    stole('c4473f', gold, lozenge, [gold, gold]), cape('1f2630', gold, 56, None, waves, [gold]), sash(gold, True, None, (), 95, 112),
    epaulettes(gold), kind='robe', skirt='eef2ee', trim=gold, hat=eboshi('1f2630', 26, gold), beard='full', wide=1.08, **low(black, white))
one(v, 'envoy', 'olive', 'black', 'tail', '4f86a0', '3c4650', lapels(white, white), cape('5b6a4a', '3f4b32', 84),
    strap(colours[v], seal=persimmon), satchel('6d4a30'), sash('3c4650'), kind='tunic', trim='35607a', hat=cone('cfa954', 'b8923f', 44, 18, teal),
    boots='c9d6d8', shoes='dcb865', cuff='3c4650', gloves='3c4650')

# Amat Houses: Mali, Burkina Faso and northern Ghana. Mud-dyed and strip-woven cotton in ochre, black and white, high head ties.
v = 'Amat'
ochre, soot, chalk = 'cf8a35', '33251f', 'f3e8d2'
one(v, 'house painter', 'deep', 'black', afro, ochre, soot, printed(teeth, [soot, chalk], ('Thigh', 'Shin')),
    printed(teeth, [soot, chalk], ('Torso',)), drape(chalk, soot, zigzag, [soot]), beads([chalk, 'c4512d']), earrings(gold), kind='robe', trim=soot, bare=True,
    sleeve=skins['deep'][0], **bare('deep'))
one(v, 'granary keeper', 'ebony', 'black', cropped, chalk, ochre, printed(mud, [soot], ('Thigh', 'Shin')),
    printed(hem, [soot, soot], ('Arm', 'Torso')), neck(), sash(ochre, True), earrings(gold), hat=gele(ochre, 'a8532a'), kind='robe', trim=soot,
    wide=1.08, **low('6d4430', skins['ebony'][0]))
one(v, 'weaver', 'umber', 'black', 'crop', chalk, '6a4a34', printed('112.', [soot, ochre], ('Torso', 'Arm', 'Forearm')),
    skirts(chalk, soot, 71, '112.', [soot, ochre]), neck(soot), hat=skullcap(soot, ochre, zigzag, [ochre], 11), beard='full', wide=1.06,
    **trousers('6a4a34', '4a3222'))
one(v, 'drummer', 'deep', 'black', locs, '4a3326', 'cbb893', printed(mud, [chalk], ('Torso', 'Arm')), skirts('4a3326', chalk, 71, mud, [chalk]),
    neck(), beads([ochre, chalk]), sash(ochre, False), bare=True, **trousers('cbb893', '4a3222'))
one(v, 'cattle herder', 'brown', 'black', rows, '8f5a34', '6a4a34', printed(stripes, ['b57a48'], ('Torso', 'Arm', 'Hips')),
    drape('4a5f86', chalk, stitch, [chalk]), wraps('cbb893', '6a4a34'), sash('6a4a34', False), kind='tunic', trim=soot,
    hat=cone('d9b866', 'a8743c', 42, 24, '6d3a24', '6d3a24'), boots='6a4a34', shoes='6d4430')
one(v, 'elder', 'ebony', 'white', cropped, chalk, chalk, printed(hem, [ochre, ochre], ('Torso',), 4), stole('e0cfa8', ochre, zigzag, [ochre]),
    sleeves(chalk, ochre, deep=30), kind='robe', trim=ochre, hat=skullcap(chalk, ochre, diamonds, [ochre, soot]), beard='full', old=True,
    **low('6d4430', chalk))
one(v, 'potter', 'umber', 'black', 'bun', 'a8532a', soot, printed(bold_zigzag, [chalk, soot], ('Thigh', 'Shin', 'Arm')), neck(),
    pinny('6a4a34', soot, 60), beads([chalk]), kind='robe', trim=soot, hat=headband(chalk, zigzag, [soot], knot=1), bare=True, sleeve='a8532a',
    **bare('umber'))
one(v, 'child', 'deep', 'black', rows, 'e0a545', soot, childlike(), printed(diamonds, [soot, chalk], ('Torso', 'Thigh')), neck(),
    beads([chalk, 'c4512d']), kind='robe', trim='a8532a', bare=True, wide=.94, **bare('deep'))
one(v, 'cloth seller', 'deep', 'black', cropped, '2f3f5f', chalk, printed(crosses, [chalk, ochre], ('Torso', 'Arm', 'Thigh', 'Shin')),
    shawl(ochre, soot, zigzag, [soot]), earrings(gold), hat=gele(chalk, ochre, 1, zigzag, [soot]), kind='robe', trim=ochre, wide=1.12,
    **low('6d4430', skins['deep'][0]))
one(v, 'compound host', 'brown', 'black', 'crop', 'a8532a', chalk, printed('11.2', [chalk, soot], ('Torso', 'Arm', 'Forearm')),
    skirts('a8532a', soot, 58, '11.2', [chalk, soot]), neck(chalk), pinny(chalk, soot, art=hem, inks=[soot, soot]),
    hat=skullcap(ochre, soot, teeth), beard='moustache', wide=1.18, **trousers(chalk, '4a3222'))
one(v, 'guildmaster', 'ebony', 'black', rows, colours[v], soot, tabard(colours[v], ochre), crest(v, chalk, chalk, px=3.6),
    sleeves(colours[v], ochre, bold_zigzag, [chalk, soot]), printed(bold_zigzag, [chalk, soot], ('Shin', 'Arm')),
    beads([gold, chalk], [gold, soot]), sash(soot, False, zigzag, [ochre]), earrings(gold), kind='robe', trim=ochre, skirt=soot,
    hat=headband(soot, diamonds, [gold, chalk]), **low('6d4430', soot))
one(v, 'ruler', 'deep', 'grey', cropped, chalk, soot, printed(diamonds, [soot, ochre], ('Thigh', 'Shin')),
    sleeves('cf8a35', gold, teeth, [soot, chalk], 30), shawl('8a2f22', gold, teeth, [gold, chalk]),
    beads([gold], [gold, 'c4512d'], [gold], [gold, soot]), sash(gold, False, zigzag, [soot], 95, 112), cape(ochre, soot, 56, None, mud, [soot]),
    earrings(gold), hat=gele('8a2f22', gold, 6, zigzag, [gold]), kind='robe', trim=gold, old=True, wide=1.1, **low('6d4430', soot))
one(v, 'envoy', 'umber', 'black', 'crop', 'd9b98a', '4a3326', printed(stripes, [soot], ('Torso', 'Arm', 'Hips')),
    cape('33251f', ochre, 82, None, hem, [ochre, ochre]), strap(colours[v], seal=chalk), satchel('6d4430'), sash(ochre), kind='tunic', trim=soot,
    hat=turban(chalk, ochre), beard='full', **trousers('4a3326', '6d4430'))

# Nai Commons: Toraja and Batak weaving. Ikat sarongs and shoulder cloths in madder, black and gold, bound heads, strings of glass.
v = 'Nai'
madder, night, glass, honeyed = '8a2f2c', '2b2530', '7fd3d6', 'e0b45a'
one(v, 'reed cutter', 'tan', 'black', 'swept', night, madder, printed(ikat, [honeyed, chalk, '4a1a1c'], ('Thigh', 'Shin')), neck(),
    sash(honeyed, True, stitch, [madder]), beads([glass, honeyed]), kind='robe', skirt=madder, trim=honeyed,
    hat=headband(madder, diamonds, [honeyed, chalk], knot=1), bare=True, **bare('tan'))
one(v, 'weaver', 'honey', 'black', 'long', 'd98a4a', '5a2f4a', printed(ikat, ['f3d9a8', glass, '3a1f34'], ('Thigh', 'Shin')),
    drape('5a2f4a', honeyed, ikat, [honeyed, chalk, glass]), beads([glass, white], [honeyed, glass]), kind='robe', skirt='5a2f4a', trim=honeyed,
    hat=headband(honeyed, zigzag, [madder]), **low('6d4430', skins['honey'][0]))
one(v, 'glassblower', 'brown', 'black', topknot, 'cfe6e0', '3f5a6a', neck(), vest('3f5a6a', glass), pinny('6d4430', '4a2f22'), beads([glass]),
    bare=True, wide=1.08, hat=headband('3f5a6a', stripes, [glass], knot=1), **trousers('3f5a6a', '6d4430'))
one(v, 'gallery builder', 'umber', 'black', 'crop', 'b5653a', night, vest(night, honeyed, None, diamonds, [honeyed, madder]),
    sash(madder, True, stitch, [honeyed]), printed(hem, [honeyed, honeyed], ('Thigh',)), bare=True, sleeve=skins['umber'][0],
    hat=tenugui(madder, honeyed, True, diamonds), **trousers(night, skins['umber'][0]))
one(v, 'listener', 'fair', 'ash', 'bob', '9fc4b4', '4a3a5a', shawl('6a4a86', glass, lozenge, [glass, 'c4b4e0'], glass),
    printed(lozenge, ['7a5f9a', glass], ('Thigh', 'Shin')), kind='robe', skirt='4a3a5a', trim=glass,
    hat=headband('6a4a86', stitch, [glass], danglers=[glass, white, 'c4b4e0']), glasses=True, **low('6d4430', 'd9c4a0'))
one(v, 'elder', 'olive', 'white', 'bun', night, '3a2f3a', printed(ikat, ['c98a4a', chalk, madder], ('Thigh', 'Shin')),
    drape(madder, honeyed, ikat, [honeyed, chalk, night]), beads([honeyed, madder], [glass, honeyed]), kind='robe', skirt='3a2f3a', trim=madder,
    hat=headband(madder, zigzag, [honeyed]), old=True, **low('6d4430', 'c98a4a'))
one(v, 'orchard keeper', 'deep', 'black', 'curls', '5f8a5a', '7a5230', neck(), printed(bands, [honeyed, night], ('Shin', 'Thigh')),
    sash(madder, False), pouch=True, kind='robe', skirt='7a5230', trim=night, hat=cone('cfa954', '9a7234', 45, 14, madder), bare=True,
    **bare('deep'))
one(v, 'child', 'tan', 'black', buns, 'e0b45a', madder, childlike(), printed(ikat, [honeyed, chalk, night], ('Thigh', 'Shin')),
    beads([glass, madder]), neck(), kind='robe', skirt=madder, trim=honeyed, bare=True, wide=.94, **bare('tan'))
one(v, 'bead seller', 'umber', 'black', 'braid', '3f7f86', madder, printed(ikat, [honeyed, glass, chalk], ('Thigh', 'Shin')),
    shawl(night, honeyed, diamonds, [honeyed, glass]), beads([glass, white], [honeyed], [glass, madder]), kind='robe', skirt=madder, trim=honeyed,
    hat=headband(night, diamonds, [glass, honeyed], danglers=[glass, honeyed]), wide=1.08, **low('6d4430', skins['umber'][0]))
one(v, 'long-house host', 'honey', 'grey', 'crop', chalk, night, vest(madder, honeyed, gold, stitch, [honeyed]),
    printed(ikat, [honeyed, chalk, madder], ('Thigh', 'Shin')), sash(honeyed, True), pinny('d9c4a0', madder, 66), kind='robe', skirt=night,
    trim=madder, hat=tenugui(madder, honeyed, False, diamonds), beard='moustache', wide=1.14, **low('6d4430', night))
one(v, 'guildmaster', 'sand', 'brown', 'long', colours[v], '3a2f5a', drape('f3ecff', glass, lozenge, [colours[v], glass]),
    crest(v, '3a2f5a', glass, 'b', px=3.6), printed(lozenge, [glass, 'c4b4f0'], ('Thigh', 'Shin')), sleeves(colours[v], glass),
    beads([glass, white], [glass, colours[v]]), sash('3a2f5a', True, diamonds, [glass, white]), kind='robe', skirt='3a2f5a', trim=glass,
    hat=headband('3a2f5a', diamonds, [glass, white], danglers=[glass, white, colours[v]]), **low('6d4430', '3a2f5a'))
one(v, 'ruler', 'brown', 'black', flowing, madder, night, shawl(night, gold, diamonds, [gold, glass]),
    printed(ikat, [gold, glass, 'd2553f'], ('Thigh', 'Shin')), sleeves(madder, gold, diamonds, [gold, glass]),
    beads([gold, glass], [glass, white], [gold], [glass, gold]), sash(gold, True, zigzag, [madder], 95, 112),
    cape('3f6f86', glass, 56, None, lozenge, [glass, white]), earrings(gold), kind='robe', skirt='571c22', trim=gold,
    hat=crescent(gold, glass, madder), **low('6d4430', night))
one(v, 'envoy', 'olive', 'black', 'tail', '4f6a5a', '5a3a2a', neck(), printed(ikat, [honeyed, chalk, madder], ('Hips', 'Arm')),
    cape(madder, honeyed, 82, None, ikat, [honeyed, chalk, night]), strap(colours[v], seal=glass), satchel('6d4430'), sash(night), kind='tunic',
    trim=honeyed, hat=headband(madder, diamonds, [honeyed, glass], knot=1), **trousers('5a3a2a', '6d4430'))

# Sula Admiralty: the Cyclades and the Piran salt pans. White linen, blue sashes, full trousers and straw bleached by salt.
v = 'Sula'
blue, sky, bleached = '2f62a8', '8fbce0', 'f0e6c8'
one(v, 'salt raker', 'olive', 'black', 'crop', white, 'e6dcc8', neck(), sash(blue, True), hat=straw_hat(bleached, blue, 46), beard='full',
    bare=True, boots=skins['olive'][0], shoes='8a6a48', cuff='e6dcc8')
one(v, 'salt washer', 'tan', 'brown', 'braid', white, blue, pinny(blue, white, art=waves, inks=[sky]), sash(sky, False), neck(blue), kind='robe',
    trim=blue, hat=scarf(white, blue, low=160), bare=True, **low('8a6a48', white))
one(v, 'deckhand', 'honey', 'black', 'swept', white, blue, vest('24446e', gold, gold), sash('c4473f', True), baggy(blue),
    hat=pillbox('c4473f', '24446e', True), beard='moustache', boots=white, cuff=blue, shoes='2f2a2c')
one(v, 'sponge diver', 'deep', 'black', cropped, sky, '24446e', printed('111111 ......', [white], ('Torso', 'Arm')), sash(white, True),
    earrings(gold), bare=True, wide=1.08, hat=headband(blue, knot=1), **trousers('24446e', skins['deep'][0]))
one(v, 'spice seller', 'umber', 'black', 'bun', 'f3ead6', 'c98a3f', vest(blue, gold, None, petals, [sky, white]),
    pinny('e8b64c', blue, art=stitch, inks=['c4742f']), beads([white, blue]), kind='robe', trim=blue,
    hat=scarf(sky, white, waves, [white], 160, False), **low('8a6a48', white))
one(v, 'old fisher', 'rosy', 'white', 'crop', 'eef0ea', '5b7894', printed(pin, [sky], ('Torso', 'Arm', 'Forearm')), sash('24446e', True),
    hat='cap', hat_color='24446e', beard='full', old=True, **trousers('5b7894', '8a6a48'))
one(v, 'boat painter', 'fair', 'red', 'curls', white, '4f86a8', printed(flecks, [blue, 'e8b64c'], ('Torso', 'Thigh', 'Arm')),
    bib('4f86a8', '35627e'), hat=straw_hat(bleached, 'e8b64c', 40, 11), bare=True, **trousers('4f86a8', '8a6a48'))
one(v, 'child', 'tan', 'black', 'curls', white, blue, childlike(), printed('111111 ......', [blue], ('Torso', 'Arm')), sash('e8b64c', True),
    hat=straw_hat(bleached, blue, 38, 10), bare=True, wide=.94, boots=skins['tan'][0], shoes='8a6a48', cuff=blue)
one(v, 'chart seller', 'brown', 'grey', 'crop', white, '3a4a66', vest('5b7894', white, white), sash(blue, True, stripes, [sky]),
    lapels(blue, None, 1), hat=straw_hat(bleached, '24446e', 42), beard='full', glasses=True, wide=1.1, **trousers('3a4a66', '2f2a2c'))
one(v, 'harbour host', 'olive', 'brown', crowned, white, blue, vest(blue, white, gold), pinny(white, blue, art='1. .1', inks=['b8d4ec']),
    sash('e8b64c', False), beads([white, 'c4473f']), kind='robe', skirt='4f86c4', trim=blue, wide=1.14, **low('8a6a48', white))
one(v, 'guildmaster', 'tan', 'white', 'bob', white, colours[v], tabard(colours[v], white), crest(v, white, 'cfe9f2', px=3.6),
    cape('245f72', white, 66, white), beads([white, sky], [white]), sash('245f72', True, waves, [white]), printed(waves, ['cfe3ea'], ('Shin',)),
    kind='robe', trim=colours[v], hat=headband(colours[v], diamonds, [white, sky]), gloves='8a6a48', old=True, **low('8a6a48', white))
one(v, 'ruler', 'umber', 'grey', 'tail', '1f3a6a', white, skirts('1f3a6a', gold, 58, hem, [gold, gold], white), lapels(gold, white, 3),
    epaulettes(gold), strap(sky, 11, gold), sash(white, True, stripes, [gold]), cape('2f62a8', gold, 54, gold, waves, [sky]),
    brooch(gold, white, x=12, z=127, size=7), hat=bicorne('1f3a6a', gold, white), sleeve='1f3a6a', gloves=white, boots='2a262b', cuff=gold)
one(v, 'envoy', 'sand', 'auburn', 'bob', white, '3a4a66', cape(blue, white, 82), strap(colours[v], seal='e8b64c'), satchel('8a6a48'),
    sash('24446e'), neck(blue), hat=straw_hat(bleached, colours[v], 42), boots='5b4636', gloves='8a6a48')

# Keld Cantons: Faroese and Shetland knitting, Bronze Age pins. Peat browns, slate and cream, soot-proof leather.
v = 'Keld'
slate, peat, wool, rust = '4c5662', '54402f', 'e8dcc0', 'a8502f'
one(v, 'pipe fitter', 'rosy', 'brown', 'crop', slate, '3f3a3a', printed(knit, [wool, rust], ('Torso', 'Arm', 'Forearm')), pinny('6d4a30', bronze),
    hat=leather_cap('5a3f2c', bronze, True), beard='full', gloves='4a3425', wide=1.08, boots='3a2c24')
one(v, 'silk gatherer', 'fair', 'blond', 'braid', '7a3a34', '4a4038', shawl(wool, slate, knit, [slate, rust], bronze),
    printed(stars, [wool, 'c98a4a'], ('Thigh', 'Shin')), kind='robe', trim=slate, hat=headband(slate, knit, [wool, rust]), eyes='4f86a8',
    **low('4a3425', slate))
one(v, 'peat cutter', 'tan', 'black', 'swept', 'c9b892', peat, printed(stars, [peat, rust], ('Torso', 'Arm', 'Forearm')),
    sash(peat, False, high=106), wraps('8a7a62', peat), hat=knit_cap(peat, stars, [wool, rust]), beard='full', boots='3a2c24')
one(v, 'knitter', 'pale', 'grey', crowned, '5f7a6a', slate, printed(knit, [wool, 'd8a53e'], ('Torso', 'Arm', 'Forearm')),
    pinny('d3c7ac', '5f7a6a', art=hem, inks=[rust, rust]), brooch(bronze, 'd8a53e', z=139, size=7), kind='robe', skirt=slate, trim=wool, old=True,
    glasses=True, **low('4a3425', wool))
one(v, 'smith', 'deep', 'black', cropped, '6a5a4a', '3f3a3a', printed(bands, [bronze, wool], ('Arm',)), bib('4a3425', bronze),
    pinny('4a3425', bronze), beard='full', bare=True, gloves='3a2c24', wide=1.18, boots='3a2c24')
one(v, 'elder', 'rosy', 'white', 'swept', '46505c', '54483d', printed(stars, ['c9c4b8', bronze], ('Torso', 'Arm', 'Forearm')),
    cape('6a5a4a', bronze, 84), brooch(bronze, 'd8a53e', z=139, size=11), hat=knit_cap(rust, knit, [wool, slate]), beard='long', old=True,
    boots='3a2c24')
one(v, 'kiln runner', 'umber', 'black', locs, rust, '3f3a3a', vest('5a3f2c', bronze, bronze), printed(zigzag, [wool], ('Arm', 'Forearm')),
    sash('3a2c24', False), scarf='d8a53e', gloves='5a3f2c', pouch=True, boots='3a2c24')
one(v, 'child', 'fair', 'red', 'bob', 'd8a53e', slate, childlike(), printed(knit, [rust, wool], ('Torso', 'Arm', 'Forearm')),
    hat=knit_cap(slate, stars, [wool, 'd8a53e'], wool, slate), gloves=rust, wide=1, boots='5a3f2c')
one(v, 'iron seller', 'brown', 'black', 'crop', wool, '3f3a3a', printed(knit, [slate, rust], ('Torso', 'Arm', 'Forearm')),
    vest('4a3425', bronze, bronze), sash(rust, False), hat=beret('4c5662', bronze), beard='moustache', wide=1.12, boots='3a2c24')
one(v, 'warm-house host', 'rosy', 'auburn', 'bun', rust, peat, printed(knit, [wool, 'd8a53e'], ('Torso', 'Arm', 'Forearm')),
    pinny(wool, slate, art=stars, inks=[slate, rust]), brooch(bronze, wool, z=139, size=8), kind='robe', skirt=peat, trim=bronze, wide=1.16,
    hat=headband(wool, zigzag, [slate]), **low('4a3425', slate))
one(v, 'guildmaster', 'sand', 'black', 'braid', colours[v], '33383f', tabard('5f6a76', bronze), crest(v, 'f0a35a', 'f7d774', px=3.6),
    cape('33383f', bronze, 72), brooch(bronze, 'f0a35a', z=143, size=9), printed(knit, [wool, 'f0a35a'], ('Arm', 'Forearm')),
    sash('4a3425', False, zigzag, [bronze]), kind='tunic', trim=bronze, hat=leather_cap('4a3425', bronze, True), scarf='c4512d', gloves='4a3425',
    boots='33383f')
one(v, 'ruler', 'fair', 'grey', 'long', '3a4450', '33383f', fur('8f8578', 120), printed(stars, [bronze, wool], ('Thigh', 'Shin')),
    printed(stars, [bronze, wool], ('Arm', 'Forearm')), stole('7a3a2a', bronze, lozenge, ['e0a35a', wool]),
    cape('54402f', bronze, 54, bronze, knit, [wool, 'c98a4a']), brooch('d99a55', 'f7c15a', z=128, size=15),
    sash('4a3425', False, zigzag, ['e0a35a'], 95, 112), kind='robe', trim=bronze, hat=crown('c98a45', 'f7c15a', 5, 14), beard='full', old=True,
    wide=1.12, **low('3a2c24', '33383f'))
one(v, 'envoy', 'olive', 'brown', 'tail', slate, '54483d', printed(knit, [wool, 'd8a53e'], ('Torso', 'Arm', 'Forearm')),
    cape(rust, wool, 82, bronze), strap(colours[v], seal=bronze), satchel('5a3f2c'), sash('4a3425'),
    hat=knit_cap(wool, knit, [slate, rust], slate), gloves='5a3f2c', boots='3a2c24')


motion = Path(create.folder).parent/'Heir/motion.bin'
limbs = ['Hips', 'Torso', 'Head', 'Arm0', 'Forearm0', 'Hand0', 'Arm1', 'Forearm1', 'Hand1', 'Thigh0', 'Shin0', 'Foot0', 'Thigh1', 'Shin1', 'Foot1']


def clips():
    """The game's baked clips, turned into Blender's axes: name -> frames of (limb -> rotation, hip shift)."""
    raw = motion.read_bytes()
    count = struct.unpack_from('<i', raw, 4)[0]
    at, out = 32, {}
    for _ in range(count):
        name, frames = struct.unpack_from('<32si', raw, at)
        at += 48
        poses = []
        for _ in range(frames):
            v = struct.unpack_from('<63f', raw, at)
            at += 252
            poses.append(({limb: Quaternion((v[i*4+3], -v[i*4+1], -v[i*4], -v[i*4+2])) for i, limb in enumerate(limbs)}, Vector((v[61], v[60], v[62]))))
        out[name.rstrip(b'\0').decode()] = poses
    return out


def seated():
    """The game has no sitting clip yet, so this one stands in for the check."""
    turn = {limb: Quaternion() for limb in limbs}
    for k in '01':
        turn['Thigh'+k] = Quaternion((1, 0, 0), math.radians(-86))
        turn['Shin'+k] = Quaternion((1, 0, 0), math.radians(84))
        turn['Arm'+k] = Quaternion((1, 0, 0), math.radians(-24))
        turn['Forearm'+k] = Quaternion((1, 0, 0), math.radians(-38))
    return turn, Vector((0, 0, -46))


def skeleton(pose=None):
    """Where each part goes, as AHeir::Animate places it."""
    turn, shift = pose or ({limb: Quaternion() for limb in limbs}, Vector())
    go = Matrix.Translation

    def bone(limb):
        return turn[limb].to_matrix().to_4x4()
    hips = go(Vector((0, 0, 101))+shift) @ bone('Hips')
    torso = hips @ bone('Torso')
    out = [('Hips', hips), ('Torso', torso), ('Head', torso @ go((0, 0, 43)) @ bone('Head'))]
    for k, flip in (('0', -1), ('1', 1)):
        side = Matrix.Diagonal((flip, 1, 1, 1))
        arm = torso @ go((flip*17, 0, 39)) @ bone('Arm'+k) @ side
        thigh = hips @ go((flip*11, 0, 0)) @ bone('Thigh'+k) @ side
        shin = thigh @ go((0, 0, -48)) @ bone('Shin'+k)
        out += [('Arm', arm), ('Forearm', arm @ go((5, -2, -29)) @ bone('Forearm'+k)), ('Thigh', thigh), ('Shin', shin),
                ('Foot', shin @ go((0, 0, -42)) @ bone('Foot'+k))]
    return out


def stand(parts, at, pose=None, facing=0, scale=1):
    base = Matrix.Translation(at) @ Matrix.Rotation(math.radians(facing), 4, 'Z') @ Matrix.Scale(scale, 4)
    for which, place in skeleton(pose):
        copy = bpy.data.objects.new(which, parts[which])
        scene.collection.objects.link(copy)
        copy.matrix_world = base @ place


def studio(ground):
    world = bpy.data.worlds.new('Sky')
    world.color = (.5, .54, .6)
    scene.world = world
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.2
    sun.data.color = (1, .95, .86)
    sun.data.angle = .06
    sun.rotation_euler = (.75, -.4, -.3)
    scene.collection.objects.link(sun)
    if ground:
        box(0, 9000, -5, 12000, 24000, 10, ground)
        mesh('Ground')
    view = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(view)
    view.data.clip_end = 20000
    scene.camera = view
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 16
    scene.view_settings.view_transform = 'Standard'
    return view


def shoot(view, aim, pitch, distance, size, path, fov=None, ortho=None):
    a = math.radians(pitch)
    view.location = Vector(aim)+Vector((0, -math.cos(a), math.sin(a)))*distance
    view.rotation_euler = (math.radians(90)-a, 0, 0)
    view.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        view.data.ortho_scale = ortho
    else:
        view.data.angle = math.radians(fov)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def clear():
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj)


def join(paths, out):
    """Stack pictures of one width."""
    import numpy
    pictures = [bpy.data.images.load(str(p)) for p in reversed(paths)]
    pixels = numpy.concatenate([numpy.array(p.pixels[:], dtype='f') for p in pictures])
    sheet = bpy.data.images.new('Sheet', pictures[0].size[0], sum(p.size[1] for p in pictures))
    sheet.pixels.foreach_set(pixels)
    sheet.filepath_raw, sheet.file_format = str(out), 'PNG'
    sheet.save()
    for p in paths:
        p.unlink()


def sheet(realm, cast):
    """The game's camera above, a closer look below."""
    clear()
    view = studio('a9a48c')
    for i, (parts, scale) in enumerate(cast):
        stand(parts, ((i-6)*84, 0, 0), facing=(i % 3-1)*14, scale=scale)
        stand(parts, ((i-3)*124 if i < 7 else (i-9.5)*124, 3000-(i > 6)*620, 0), facing=-16, scale=scale)
    far, near = here/f'{realm}.far.png', here/f'{realm}.near.png'
    shoot(view, (0, 0, 142), 49, 1420, (1800, 350), far, fov=47)
    shoot(view, (0, 2690, 109), 20, 3000, (1800, 1000), near, ortho=880)
    join([far, near], here/f'{realm}.png')


def poses(realm, cast, library, out):
    clear()
    view = studio('a9a48c')
    walk = library['Walk']
    rows_ = [(walk[4], -35), (walk[24], 145), (seated(), -30), (library['Kneel'][70], -35), (library['Hammer'][12], -25), (library['Talk'][30], 20)]
    for j, (pose, facing) in enumerate(rows_):
        for i, (parts, scale) in enumerate(cast):
            stand(parts, ((i-6)*130, -j*330, 0), pose, facing, scale)
    shoot(view, (0, -780, 60), 30, 4000, (2000, 1250), out/f'{realm}.png', ortho=1720)


def triangles(parts):
    """What the game draws for one person, with both arms and both legs."""
    return sum(sum(len(f.vertices)-2 for f in data.polygons)*(1 if which in ('Hips', 'Torso', 'Head') else 2) for which, data in parts.items())


def build(realm):
    cast = []
    for post, (trade, look, more) in zip(posts, people[realm], strict=True):
        person(realm+post, *look, **more)
        parts = {which: obj.data for which, obj in create.cast.pop()[1].items()}
        cast.append((parts, height(post)))
        heavy.append((triangles(parts), realm+post))
    return cast


def height(post):
    return .76 if post == 'Folk7' else 1+((posts.index(post)*5) % 7-3)*.014


args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
chosen = [a for a in args if a in colours] or list(colours)
heavy = []
assert all(len(them) == len(posts) for them in people.values())
with (folder/'people.txt').open('w') as stream:
    for realm, them in people.items():
        for post, (trade, _, _) in zip(posts, them):
            print('person', realm+post, f'{height(post):.3f}', trade, file=stream)
library = clips() if '--poses' in args else None
for realm in chosen:
    cast = build(realm)
    if '--sheets' in args:
        sheet(realm, cast)
    if library:
        out = here.parents[1]/'Saved/Folk'
        out.mkdir(parents=True, exist_ok=True)
        poses(realm, cast, library, out)
    clear()
heavy.sort()
print(f'{len(heavy)} people, {sum(n for n, _ in heavy)//len(heavy)} triangles on average, most {heavy[-4:]}')
