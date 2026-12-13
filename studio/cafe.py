"""An after-hours coffee shop; the wet street reflects the painted windows."""

import random as rng

import numpy as np
from pixels import W, H, X, Y, Art, glow, mix, noise, preview, ramp, rgb, terrain, thicket


INK = "100f28"


def skyline():
    sky = ramp([(0, "0c1134"), (96, "222468"), (211, "434698"), (318, "7882d9")])
    sky += glow(560, 162, 165, 120)[..., None]*rgb("00265e")
    sky += (noise(67, 18)*7 + noise(13, 5)*2)[..., None]
    art = Art.pixels(sky)
    for stage, (base, shadow, edge, windows) in enumerate([
        (154, "363e86", "4452a6", ["7582db", "9677c9", "8aa0f2"]),
        (187, "292c69", "303585", ["ec89cf", "586ed9", "66bceb"]),
        (231, "1e1f4e", "24265a", ["bd568c", "5556b0", "6363b5", "008abb"]),
        (278, "131533", "171940", ["ab446b", "3b4899", "006698"]),
    ]):
        x = rng.randrange(-31, 0)
        while x < W:
            w = rng.randrange(14, 53)
            y = base+rng.randrange(-40, 47)
            art.box(x, y, w, H-y, shadow)
            art.box(x, y, w//3, H-y, edge)
            art.box(x+3, y-4, w//2, 4, shadow)
            if rng.random() < .4:
                art.box(x+6, y-10, 1, 9, shadow)
                art.dot(x+6, y-11, "fa6794")
            for j in range(y+3, 331, 6):
                c = rng.choice(windows)
                for i in range(x+2, x+w-3, 5):
                    if rng.random() < .32:
                        art.box(i, j, rng.choice([2, 3, 4]), 2, c)
            if rng.random() < .26:
                art.box(x+1, y, w-2, 1, rng.choice(windows))
            x += w+rng.randrange(-3, 8)
        if stage == 0:
            x = 390
            for sign in [-1, 1]:
                stroke = [(x+sign*2, 98), (x+sign*6, 138), (x+sign*10, 169),
                          (x+sign*27, 232)]
                art.line(stroke, "273278", 3)
                art.line(stroke, "ff75b0")
            for y in range(104, 230, 9):
                w = int(3+((y-97)/133)**2*24)
                art.line([(x-w, y), (x+w, y+8)], "794994", 2)
                art.line([(x+w, y), (x-w, y+8)], "db65aa")
            for y, w in [(119, 11), (151, 19), (160, 19)]:
                art.box(x-w, y, w*2+1, 5, "272657")
                art.box(x-w+2, y+1, w*2-3, 1, "ffb4aa")
                art.box(x-w, y+4, w*2+1, 1, "ff5495")
            art.box(x-1, 65, 3, 34, "ed5794")
            for j in range(6):
                art.box(x-1, 67+j*6, 3, 2, "ffc3b9")
            art.light(x, 65, 6, "ff2179", .82)
            art.light(x, 149, 42, "f9188a", .2)
    art.light(377, 241, 100, "456fff", .23)
    ridge = terrain([(0, 191), (255, 262), (340, 296), (596, 286), (800, 179)], 1.34)
    thicket(art, ridge, ["101234", "161439", "242152", "284285"], 2)
    for x in range(0, W, 35):
        art.box(x, 301, 2, 40, INK)
        art.box(x, 302, 35, 3, INK)
        art.box(x, 303, 35, 1, "35326c")
        art.box(x, 315, 35, 1, INK)
    for y in [79, 82, 97, 142, 182]:
        art.arc(-20, y-101, 313, y+53, 68, INK)
        art.arc(313, y+53, 765, y-70, 44, INK)
    art.box(312, 121, 6, 228, INK)
    for i in range(3):
        art.box(302, 130+11*i, 28, 2, INK)
        art.box(304, 126+11*i, 2, 6, INK)
        art.box(326, 126+11*i, 2, 6, INK)
    art.box(321, 181, 13, 24, INK)
    return art.save("cafe/city")


def plant(art, x, y, w):
    for _ in range(w*4):
        h = rng.uniform(.3, 1.5)*w
        lean = rng.gauss(0, w*.5)
        c = rng.choice(["182039", "123643", "225564", "47725b", "193242"])
        art.line([(x, y-w*.5), (x+lean*.56, y-w*.5-h*.86),
                  (x+lean, y-w*.5-h)], c, 2)
        art.box(x+lean, y-w*.5-h, 2, 3, "668663")
    art.poly([(x-w//2, y-w*.72), (x+w//2, y-w*.72), (x+w*.34, y), (x-w*.34, y)], "733248")
    art.box(x-w//2, y-w*.72, w+1, 3, "d65858")
    art.box(x-w//3, y-w*.72, 3, w*.72, "a94749")


def coffee():
    a = Art()
    # Shopfront with lit interior visible through tall windows.
    a.box(442, 127, 368, 220, INK)
    a.box(457, 153, 305, 168, "281936")
    a.box(457, 212, 302, 112, "ff9a54")
    for y, c in [(213, "fc7350"), (231, "ffb254"), (268, "ffbe62"), (296, "c03948")]:
        a.box(459, y, 300, 29, c)
    for x in [476, 540, 602, 675, 732]:
        a.box(x, 214, 1, 22, "672039")
        a.light(x, 237, 21, "fff28e", .9)
        a.oval(x, 237, 7, 3, "7f3040")
        a.oval(x, 239, 6, 2, "fff59b")
    for y in [258, 274, 289]:
        for x in range(468, 753, 5):
            h = rng.randint(5, 11)
            c = rng.choice(["953443", "b74e39", "f58639", "943142"])
            a.box(x, y-h, 3, h, c)
            a.box(x+1, y-h-2, 1, 3, c)
            a.box(x, y-h+3, 2, 2, "ffc366")
        a.box(460, y, 289, 3, "7b2940")
    a.box(460, 282, 295, 42, "69233c")
    a.box(460, 284, 295, 15, "de5542")
    for x in range(467, 752, 10):
        a.box(x, 284, 1, 16, "9a3237")
    for x in [478, 537, 651, 685, 731]:
        # Stools and a small number of late customers.
        a.box(x-2, 308, 4, 18, "371731")
        a.box(x-10, 304, 21, 6, "471632")
        if x in [537, 651]:
            a.oval(x, 271, 6, 7, "401835")
            a.box(x-3, 275, 6, 10, "491831")
            a.oval(x-1, 291, 9, 13, "481934")
            a.line([(x-2, 287), (x+10, 291), (x+16, 278)], "441737", 4)
    for x in range(455, 757, 51):
        a.box(x, 211, 5, 117, "23132d")
        a.box(x+4, 213, 1, 112, "b34147")
        a.box(x, 244, 52, 3, "53183a")
        a.box(x, 249, 52, 1, "ffbd61")
    a.box(557, 220, 56, 121, "4e203f")
    a.box(560, 222, 49, 111, "9a3843")
    a.box(564, 226, 41, 78, "ef7547")
    a.box(566, 228, 37, 74, "91333b")
    a.box(568, 230, 33, 69, "ffaf59")
    a.box(570, 241, 29, 56, "e16144")
    a.box(572, 246, 25, 37, "ff974f")
    a.box(571, 255, 26, 12, "522044")
    for i in range(4):
        a.box(575+i*5, 258, 3, 6, "ffb980")
    a.box(569, 312, 31, 16, "76293e")
    a.box(563, 276, 3, 15, "ffe677")
    a.box(450, 178, 314, 24, "28234b")
    a.box(455, 199, 304, 15, INK)
    for i in range(19):
        x = 451+i*16
        a.poly([(x+4, 188), (x+19, 188), (x+15, 208), (x, 208)],
               "5f2e66" if i % 2 else "34468c")
        a.oval(x+7, 209, 8, 6, "913267" if i % 2 else "31598b")
        a.box(x+3, 211, 9, 2, "ce5281" if i % 2 else "3381b9")
    a.box(446, 184, 327, 3, "895190")
    a.box(446, 183, 327, 1, "f27b91")
    # Neon letters hand-set on a tiled fascia.
    a.box(424, 111, 354, 15, INK)
    for j in range(9):
        a.box(434, 122+j*7, 344, 6, "24204b")
    a.box(424, 111, 354, 2, "3073a8")
    a.box(443, 128, 2, 49, "3f7ace")
    a.box(462, 131, 2, 50, "c23a91")
    a.box(501, 130, 237, 1, "212b5f")
    a.light(594, 159, 104, "ff167e", .52, 29)
    a.light(620, 221, 151, "fd497e", .27, 18)
    glyphs = {
        "N": ["10001", "11001", "10101", "10011", "10001"],
        "E": ["11111", "10000", "11110", "10000", "11111"],
        "K": ["10001", "10010", "11100", "10010", "10001"],
        "O": ["01110", "10001", "10001", "10001", "01110"],
    }
    for i, char in enumerate("NEKO"):
        for y, row in enumerate(glyphs[char]):
            for x, on in enumerate(row):
                if on == "1":
                    dx, dy = 547+35*i+x*5, 144+y*5
                    a.box(dx, dy, 5, 5, "ff508a")
                    a.box(dx+1, dy+1, 4, 4, "ffe5c4")
    for x in [508, 703]:
        a.light(x, 155, 26, "00a7ff", .51)
        a.line([(x-11, 150), (x-8, 162), (x+6, 162), (x+10, 150), (x-11, 150)],
               "82fcff", 2)
        a.line([(x+11, 151), (x+14, 151), (x+14, 156), (x+9, 157)], "82fcff", 2)
        a.box(x-11, 166, 23, 2, "82fcff")
        for k in range(2):
            a.line([(x+k*6-4, 147), (x+k*6-6, 143), (x+k*6-3, 140)], "82fcff", 2)
    # A luminous vending machine on the pavement.
    a.box(419, 251, 47, 91, INK)
    a.box(419, 249, 45, 91, "bf3752")
    a.box(420, 250, 42, 89, "ed4b5e")
    a.box(420, 250, 42, 2, "ffa065")
    a.box(422, 254, 38, 45, "fff2b9")
    for y in [257, 272, 286]:
        for x in range(424, 460, 6):
            c = rng.choice(["e55f56", "4fa1b4", "ffa741", "8b6573"])
            a.box(x, y, 4, 8, c)
            a.box(x, y+3, 4, 2, "ffecbc")
        a.box(422, y+9, 38, 2, "ab5552")
    a.box(443, 303, 16, 12, "6f2941")
    a.box(446, 305, 10, 3, "84eebf")
    a.box(427, 323, 25, 9, "4c1c3a")
    a.light(442, 277, 34, "ff9e69", .24)
    for x in [480, 545, 628, 718]:
        plant(a, x, 340, rng.randrange(14, 24))
    # Street lamp, cables and a bench under it.
    a.box(378, 209, 4, 135, "151433")
    a.box(378, 209, 1, 122, "51467c")
    a.line([(380, 225), (385, 199), (410, 199)], INK, 3)
    a.box(398, 200, 16, 3, "fff8c2")
    a.light(406, 203, 32, "ff7ea4", .62)
    a.light(406, 203, 9, "ffe9b5", .9)
    for i in range(3):
        a.box(330, 320+i*4, 49, 3, "39224d")
        a.box(330, 320+i*4, 49, 1, "87526a")
    a.box(327, 333, 55, 4, INK)
    for x in [331, 373]:
        a.box(x, 337, 4, 6, INK)
    for x in [739, 762, 787]:
        a.box(x, 48, 10, 297, INK)
    a.box(740, 45, 60, 287, "11152e")
    for j in range(9):
        a.box(750, 84+j*32, 1, 20, "334783")
    a.box(744, 259, 56, 40, "112a59")
    a.box(750, 259, 48, 2, "07549d")
    a.box(742, 320, 59, 22, INK)
    a.box(405, 340, 395, 9, INK)
    a.box(404, 341, 395, 2, "5d3563")
    a.box(435, 342, 295, 1, "f06763")
    for x in range(417, 790, 19):
        a.box(x, 341, 1, 3, INK)
    a.light(573, 274, 139, "ff5a2c", .19, 87)
    return a.save("cafe/shop")


def street(scene):
    # Ripple the reflection, stretching blocks of shop light vertically.
    w = noise(42, 1.3) + noise(8, 1.4) + noise(3, 1)
    u = np.clip(X + w * (Y-337)*.052, 0, W-1).astype(int)
    v = np.clip(344 - (Y-347)*1.36 + w*7, 0, H-1).astype(int)
    reflection = np.asarray(scene.img)[v, u, :3]
    tint = ramp([(349, "212459"), (393, "18234c"), (473, "14102c")])
    tint += glow(295, 381, 170, 38)[..., None] * rgb("0a1661")
    road = mix(tint, reflection, .44 + noise(15, 3)*.16 + noise(1)*.072)
    road += glow(565, 369, 192, 52)[..., None]*rgb("3c102a")
    art = Art.pixels(road, Y >= 349)
    for _ in range(515):
        x = rng.randint(0, W)
        y = rng.randint(349, H)
        c = rng.choice(["161634", "272351", "211842", "2c2652", "514b99"])
        if 420 < x < 739 and rng.random() < .6:
            c = rng.choice(["b44a76", "ea6980", "722b56"])
        art.box(x, y, rng.randint(2, 17), 1, c)
    for x in range(36, 367, 76):
        art.poly([(x, 388), (x+38, 388), (x+12, 404), (x-31, 404)], "444791")
        for i in range(6):
            art.box(x+rng.randint(-7, 15), rng.randint(389, 402), rng.randint(3, 15), 1, "393e87")
    art.box(0, 349, 928, 2, "2f2047")
    art.box(390, 350, 410, 1, "ba4275")
    art.light(407, 389, 14, "fb8494", .22, 32)
    return art.save("cafe/street")


def framing():
    art = Art()
    ridge = terrain([(0, 221), (100, 303), (196, 324), (298, 407), (460, 488),
                     (638, 463), (717, 416), (800, 337)], 1.5)
    thicket(art, ridge, ["0c0f26", "0e1131", "1b1f49", "342764"], 2)
    for x in [54, 249, 753]:
        y = 354 if x == 753 else 376
        art.box(x, y, 8, 62, INK)
        art.box(x, y, 8, 2, "67416b")
        art.box(x, y+6, 8, 3, "a4466b")
    for x in [20, 62, 103, 701, 765, 781, 795]:
        for _ in range(17):
            u = x+rng.gauss(0, 15)
            y = rng.randint(-40, 42)
            art.oval(u, y, 23, 27, "10122c")
    ridge = terrain([(0, 78), (118, 54), (189, 9), (251, -26), (527, -40),
                     (678, 16), (768, 62), (800, 87)], 1.36)
    for x, y in enumerate(ridge):
        art.box(x, 0, 1, y, "0e1029")
        for _ in range(3):
            art.oval(x, y+rng.randint(-5, 6), 4, 3, rng.choice(["101332", "131535", "1b204c"]))
    return art.save("cafe/trees")


def paint():
    rng.seed(51)
    np.random.seed(53)
    poster = skyline().paste(coffee())
    poster.paste(street(poster)).paste(framing())
    preview("cafe", poster, [(394, 98, 268), (291, 31, 212)])


if __name__ == "__main__":
    paint()
