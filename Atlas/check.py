from world import *
from PIL import Image

data = json.loads(Path("world.js").read_text()[14:-2])
assert len(data["continents"]) == 4
assert len(data["local"]["plots"]) == 120
assert data["local"]["water"][168] == 38
assert data["local"]["crossings"] == [-131, -54, 7, 67, 137]
for c, expected in zip(data["continents"], [42, 28, 19, 11]):
    assert abs(c["share"] - expected) < 1
    x, y, w, h = c["frame"]
    u, v, m, n = shape(c).bounds
    print(
        c["name"],
        c["share"],
        [round(q, 2) for q in (u - x, v - y, x + w - m, y + h - n)],
    )
    assert u >= x and v >= y and m <= x + w and n <= y + h
for p in data["places"]:
    assert shape(data["continents"][p["c"]]).covers(Point(p["x"], p["y"])), p
    low, high = map(int, p["level"].split("–"))
    assert 1 <= low <= high <= 100
assert len({p["name"] for p in data["places"]}) == len(data["places"])
for route in data["routes"]:
    path = LineString(route["points"])
    if route["kind"] == "sea":
        from shapely.ops import substring

        assert substring(path, 8, path.length - 8).disjoint(ground), route["name"]
    else:
        assert ground.covers(path), route["name"]
for i, course in enumerate(data["rivers"]):
    end = Point(course[-1])
    assert (
        min(
            [ground.boundary.distance(end)]
            + [LineString(r).distance(end) for r in data["rivers"][:i]]
        )
        < 0.02
    ), i
for name in ["Cyradil"] + names:
    with Image.open("plates/" + name + ".jpg") as im:
        print(name, im.size)
        assert max(im.size) >= 4600
        im.load()
print(
    len(data["places"]),
    "sites,",
    len(data["routes"]),
    "routes,",
    len(data["rivers"]),
    "rivers checked",
)
sites = {p["name"]: p for p in data["places"]}
quests = [p for p in sites.values() if p["kind"] == "quest"]
assert {p["c"] for p in quests} == set(range(4))
for quest in quests:
    trails = [r for r in data["routes"] if quest["name"] in r["stops"]]
    assert trails, quest
    for trail in trails:
        stops = [sites[s] for s in trail["stops"]]
        assert {"mine", "dungeon", "monster"} <= {p["kind"] for p in stops}, trail[
            "name"
        ]
        assert all([p["x"], p["y"]] in trail["points"] for p in stops)
        assert all(p["c"] == quest["c"] for p in stops)
print(
    len(quests), "quest locations with linked mines, dungeons and monster territories"
)
