# The people of the wide world

[create.py](create.py) builds the villagers and holds `person()`. [realms.py](realms.py) dresses thirteen people for each of the eleven realms with the clothes, hats and hair in [wardrobe.py](wardrobe.py).

```sh
blender -b --factory-startup --python-exit-code 1 -P Art/Folk/realms.py                       # all 143, models only
blender -b --factory-startup --python-exit-code 1 -P Art/Folk/realms.py -- Kai Nai --sheets   # two realms and their sheets
blender -b --factory-startup --python-exit-code 1 -P Art/Folk/realms.py -- Kai --poses        # walking, sitting, working, in Saved/Folk
python3 Tests/folk.py
```

Models go to `Content/Voxels/Folk/<Realm><Post>.<Part>.vxm`. Set `UHeirSave::Folk` to `<Realm><Post>`, for example `KaiRuler`, and call `AHeir::Dress`. Posts are `Folk0` to `Folk6` (townspeople), `Folk7` (a child), `Keeper`, `Host`, `Master`, `Ruler` and `Envoy`.

`people.txt` beside the models has a row per person: `person <Name> <actor scale> <trade>`. The joints are fixed, so a child is only small once the actor is scaled, as Tess and Dot are.

| Realm | Reference | What we took |
|---|---|---|
| [Vale](Vale.png) | English wool towns | Kirtles, linen coifs, wimples and aprons, hoods, a chaperon; madder, weld and woad |
| [Rime](Rime.png) | Iceland | Tail caps with tassels, dark jackets and striped aprons, sheepskin, layered shawls |
| [Osric](Osric.png) | Bukhara, Khiva | Striped quilted chapans, ikat, turbans, embroidered caps, shaggy sheepskin hats |
| [Toll](Toll.png) | Konavle and the Dalmatian ports | Red caps with gold braid, starched winged scarves, broad sashes, buttoned vests, sailors' stripes |
| [Enshu](Enshu.png) | Japan's snow country and old court dress | Stitched indigo work coats, straw capes, hoods and boots, tall lacquered caps |
| [Ur](Ur.png) | Yazd | Pale linen dusted with brick, wound heads, loose scarves, striped trousers, felt caps |
| [Kai](Kai.png) | Japan's canal towns | Kimono and wide sashes, livery coats with a crest, reed hats, pleated trousers |
| [Amat](Amat.png) | Mali, Burkina Faso, northern Ghana | Mud-dyed and strip-woven cotton in ochre, black and white, high head ties, a herder's hat |
| [Nai](Nai.png) | Toraja and Batak weaving | Ikat sarongs, shoulder cloths, bound heads, strings of glass beads |
| [Sula](Sula.png) | The Cyclades, the Piran salt pans | White shirts, blue sashes, full trousers, bleached straw hats |
| [Keld](Keld.png) | Faroese and Shetland knitting | Banded jumpers and caps, shawls, leather, bronze brooches |

Crests, guild colours on people and all rulers' regalia are our own. The guild colours match the diplomacy screens.

## Making clothes that move

Every part is rigid and the left limb is the right one mirrored. Cloth that covers a limb is drawn on that limb: skirts, aprons and coat tails on the thigh, sleeves and shawl ends on the arm. Only short things hang from the hips. Capes fall behind the legs and stay narrower than the arms' swing. Prints are pixel art laid on as single faces, so a printed robe costs little.

## Sources

- Vale: [Clothes in medieval England](https://worldhistory.org/article/1248/clothes-in-medieval-england/)
- Rime: [Icelandic national costume](https://en.wikipedia.org/wiki/Icelandic_national_costume), [Icelandic tail-cap](https://en.wikipedia.org/wiki/Icelandic_tail-cap)
- Osric: [Clothes of Khorezm](https://dsr.nii.ac.jp/khiva/en/04life.html), [Bukhara robe](https://risdmuseum.org/art-design/collection/chapan-mans-robe-2011455)
- Toll: [Costume of Konavle](https://folkcostume.blogspot.com/2011/10/costume-of-dubrovnik-county-konavlje.html), [Folk tradition of the Dubrovnik region](https://www.inyourpocket.com/croatia/dubrovnik/articles/the-folk-tradition-of-dubrovnik-region)
- Enshu: [Straw capes](https://en.wikipedia.org/wiki/Mino_(straw_cape)), [Eboshi](https://japanese-wiki-corpus.github.io/culture/Eboshi%20(Japanese%20traditional%20formal%20headwear).html)
- Ur: [Dress of central Iran](https://trc-leiden.nl/trc-digital-exhibition/index.php/beyond-the-chador-regional-dress-from-iran/item/256-4-central-iran), [Zoroastrian dress](https://trc-leiden.nl/trc-digital-exhibition/index.php/from-kaftan-to-kippa/item/61-10-the-zoroastrians)
- Kai: [Haori](https://en.wikipedia.org/wiki/Haori), [Livery coats](https://japanese-wiki-corpus.github.io/culture/Happi%20coat%20(livery%20coat).html)
- Amat: [Bògòlanfini](https://www.metmuseum.org/art/collection/search/642873), [Hunter's tunic](https://www.metmuseum.org/art/collection/search/760060), [Northern Ghana's smock](https://en.wikipedia.org/wiki/Ghanaian_smock)
- Nai: [Torajan textiles](https://australian.museum/learn/cultures/international-collection/indonesia/torajan-ceremonial-textiles/), [Batak cloth](https://australian.museum/learn/cultures/international-collection/indonesia/social-fabrics-of-the-batak-people/)
- Sula: [Greek dress](https://www.wikipedia.org/wiki/Greek_dress), [Salt making at Sečovlje](https://www.kpss.si/en/salt-pans-and-salt-farming/traditional-salt-production)
- Keld: [Faroese national dress](https://www.faroeislands.fo/the-big-picture/national-symbols/national-dress), [Shetland knitwear](https://www.shetland.org/blog/shetland-knitwear)
