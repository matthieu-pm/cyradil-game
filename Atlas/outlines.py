from shapely.geometry import Polygon
from shapely import affinity


def points(s):
    it = iter(map(int, s.split()))
    return list(zip(it, it))


lands = [
    Polygon(points(s))
    for s in [
        "87 282 118 245 97 202 140 218 175 208 199 161 160 129 214 126 237 88 311 60 345 86 315 114 319 150 372 122 382 80 436 90 470 58 547 62 564 99 653 110 693 147 755 141 825 179 768 195 747 222 695 211 693 241 776 267 801 306 883 330 849 358 754 349 697 319 669 344 700 382 761 399 783 451 740 480 725 433 643 428 610 396 559 418 574 451 520 509 486 481 483 416 441 382 404 379 375 325 325 342 278 388 291 421 253 455 214 405 225 367 180 354 160 312 103 330 131 293",
        "973 263 1026 224 1060 171 1125 169 1186 116 1279 85 1247 136 1196 175 1190 211 1262 198 1316 226 1375 212 1448 248 1503 230 1473 284 1404 308 1378 342 1312 328 1280 376 1307 405 1388 382 1441 401 1436 451 1376 462 1352 506 1292 539 1278 625 1225 671 1205 621 1160 575 1170 505 1124 472 1079 501 1042 471 1055 425 997 381 1038 342 1021 305",
        "443 680 502 649 527 593 611 564 678 575 714 542 794 560 852 498 900 531 959 517 925 571 876 589 862 625 906 660 869 693 816 681 768 709 809 764 786 826 717 865 652 853 632 812 674 791 674 747 611 714 569 757 522 724 469 731",
        "69 506 101 477 137 521 212 529 282 502 345 528 311 581 250 596 211 641 240 699 307 744 342 810 299 792 240 763 158 719 149 664 110 632 134 584 85 561",
    ]
]
lands[1] = affinity.scale(lands[1], 0.895, 1)
lands[3] = affinity.scale(lands[3], 1.22, 1.05)
lake = Polygon(
    points(
        "430 208 476 177 529 196 572 175 614 206 584 223 593 252 542 246 512 272 492 238 454 241"
    )
)


def shares():
    a = [p.area - (0 if i else lake.area) for i, p in enumerate(lands)]
    print(a, [round(v * 100 / sum(a), 2) for v in a])


if __name__ == "__main__":
    from PIL import Image, ImageDraw, ImageFont

    shares()
    im = Image.new("RGB", (1800, 450), "#eddbb6")
    d = ImageDraw.Draw(im)
    for i, layout in enumerate(
        [
            [(465, 385, -52), (1200, 300, 65), (865, 805, 4), (1380, 725, 45)],
            [(460, 218, 3), (1145, 390, -36), (686, 751, -16), (220, 725, 95)],
            [
                (
                    p.bounds[0] + (p.bounds[2] - p.bounds[0]) / 2,
                    p.bounds[1] + (p.bounds[3] - p.bounds[1]) / 2,
                    0,
                )
                for p in lands
            ],
        ]
    ):
        for j, (x, y, a) in enumerate(layout):
            p = lands[j]
            cx, cy, ex, ey = p.bounds
            for obj in [p] + ([] if j else [lake]):
                t = affinity.rotate(obj, a, origin=((ex + cx) / 2, (ey + cy) / 2))
                coords = [
                    (
                        i * 600 + 24 + (u + x - (ex + cx) / 2) * 0.34,
                        53 + (v + y - (ey + cy) / 2) * 0.34,
                    )
                    for u, v in t.exterior.coords
                ]
                d.polygon(coords, "#455849" if obj == p else "#eddbb6", "#483b29")
        d.text(
            (300 + i * 600, 404),
            [
                "I    /    The Salt Ring",
                "II    /    Two Reaches",
                "III    /    The Bent Sound",
            ][i],
            font=ImageFont.truetype(
                "/System/Library/Fonts/Supplemental/Baskerville.ttc", 28
            ),
            anchor="mm",
            fill="#443829",
        )
    im.save("concepts.png")
