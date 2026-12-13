"""Pine lake at midnight and a hillside windmill above a sea of clouds."""

from math import cos, sin, pi
import random as rng

import numpy as np
from PIL import Image

from pixels import (W, H, X, Y, Art, cumulus, glow, lerp, meadow, mix, noise,
                    pine, preview, ramp, rgb, stars, terrain, thicket, wisps)


def northern_sky():
    field = ramp([(0, "090927"), (75, "151245"), (146, "232e7a"), (208, "4561b1"),
                  (251, "7693dd"), (289, "efa1c5")])
    starscape = noise(27)*.6 + noise(8)*.38 + noise(2)*.32
    milky_way = np.exp(-((X + Y*1.6 - 622 - starscape*16)/102)**2)
    field += (milky_way*(starscape+.81).clip(.12, 1.9))[..., None] * rgb("251336")
    field += (noise(46, 18)*4)[..., None]
    for k, color in enumerate(["1354a2", "2bc8b9", "4997af"]):
        # Vertical, translucent curtains of light with a distinct brighter hem.
        u = X+Y*.25
        wave = np.sin(u*.015 + k*.65 + np.sin(u*.032+k)*.64)
        edge = 135+21*k-72*(u-300)/463 + wave*(28+k*8)+noise(70, 300)*8
        fade = np.clip((X-192)/340, 0, 1) * np.exp(-((X-540)/283)**2)
        shafts = .77+np.sin(u*1.37+k)*.05+np.sin(u*.36+k)*.09+np.cos(u*.035)*.23
        light = np.exp(np.minimum((Y-edge)/58, 0)) * np.exp(-np.maximum(Y-edge, 0)/5)
        field += (shafts*light*fade)[..., None] * rgb(color)
    sky = Art.pixels(field)
    stars(sky, 2488, 230, ["fdfee4", "aac2f4", "98c6e0", "7877bc", "64a4db", "b0f9ff"])
    for _ in range(1720):
        y = rng.randrange(212)
        x = int(rng.gauss(622-y*1.6, 52))
        sky.dot(x, y, rng.choice(["fdf8ff", "6673ad", "8c8ee6", "8f9cd6"]))
    sky.light(550, 162, 56, "6db0ff", .54)
    sky.light(550, 162, 26, "c8f8ff", .54)
    arc = (np.hypot(X-550, Y-162) < 20) & (np.hypot(X-557, Y-155) > 18)
    sky.paste(Art.pixels(ramp([(140, "fbffff"), (185, "fff5bb")]), arc))
    return sky.save("camp/sky")


def alpine_lake(sky):
    mountains = Art()
    for peaks, ink, light, snow, size in [
        ([(0, 170), (89, 144), (244, 237), (340, 191), (389, 216), (467, 186),
          (499, 211), (551, 233), (646, 176), (724, 220), (800, 180)],
         "414e9b", "6576c1", "bab5e9", 1.2),
        ([(0, 210), (156, 176), (266, 218), (318, 202), (399, 236), (435, 206),
          (507, 263), (552, 255), (631, 194), (692, 236), (715, 200), (800, 151)],
         "252e73", "48579f", "91aff2", .7)
    ]:
        ridge = terrain(peaks, size)
        shaded = np.interp(X+(Y-ridge)*.75, np.arange(W), ridge)
        rock = (Y-shaded)*.22+noise(12, 23)+noise(3, 4)*1.3
        mask = (Y >= ridge) & (Y <= 282)
        plane = mix(ink, light, ((Y-ridge > 0) & (rock < 2)) * .74)
        plane = mix(plane, snow, ((Y-ridge < 20) & (rock < -.55))*.9)
        mountains.paste(Art.pixels(plane, mask))
    for pts, color in [
        ([(0, 206), (176, 243), (268, 231), (383, 268), (559, 273), (733, 203)], "212355"),
        ([(0, 237), (156, 205), (349, 270), (478, 277), (579, 274), (770, 215)], "121940"),
    ]:
        ridge = terrain(pts, .43)
        mountains.poly([*enumerate(ridge), (800, 282), (0, 282)], color)
        for x in range(0, W, 3):
            pine(mountains, x, ridge[x]+2, rng.randint(4, 15), color)
    for _ in range(37):
        x, y = rng.randint(268, 630), rng.randint(272, 281)
        mountains.box(x, y, 2, 1, rng.choice(["7884ef", "ff9a73", "ffdc86"]))
        if rng.random() < .38:
            mountains.light(x, y, 3, "fa6693", .3)
    top = np.array(Art().paste(sky).paste(mountains).img)
    jitter = noise(15, 1.12)*6+noise(3, 1.2)*3
    u = np.clip(X+jitter, 0, W-1).astype(int)
    v = np.clip(564-Y+jitter*.4, 0, H-1).astype(int)
    reflection = mix(top[v, u, :3], ramp([(280, "4564a6"), (420, "0d243e")]),
                     .48+jitter*.016)
    reflection += (glow(550, 327, 50, 89)*(1.1+jitter*.08))[..., None]*rgb("2467aa")
    mountains.paste(Art.pixels(reflection, Y > 282))
    for _ in range(1372):
        x, y = rng.randrange(W), rng.randint(283, 400)
        c = "85d6fc" if abs(x-550) < rng.randint(3, 36) else "8ab1ef"
        mountains.box(x, y, rng.randint(1, 10), 1,
                      lerp(mountains.img.getpixel((x, y))[:3], c, rng.random()*.4))
    return mountains.save("camp/lake")


def campsite():
    art = Art()
    bank = terrain([(0, 289), (77, 301), (316, 410), (395, 432), (460, 374), (542, 336),
                    (617, 328), (722, 302), (800, 309)], .48)
    thicket(art, bank, ["090c21", "0c102c", "131840", "1d2651"], 2)
    for _ in range(68):
        x = rng.choice([rng.randrange(193), rng.randrange(649, 800)])
        h = rng.randint(18, 105)
        pine(art, x, bank[x]+12, h, "0d112e", "223563")
    for x, h in [(45, 324), (109, 216), (160, 167), (234, 117), (15, 178),
                 (640, 127), (676, 202), (690, 120), (743, 296), (774, 259), (785, 177)]:
        pine(art, x, bank[x]+11, h, "090b23", "18295a", rng.randrange(-11, 11))
    meadow(art, bank, ["10132e", "101029", "192454", "1e275a"], [], 1544, 1.4)
    art.oval(606, 351, 119, 23, "14152b")
    for _ in range(366):
        x, y = rng.randrange(472, 756), rng.randint(333, 376)
        c = lerp("12152e", "8f3951", max(0, 1-abs(x-563)/134)*rng.random())
        art.box(x, y, rng.randint(2, 13), 1, c)
    # Light radiating through the canvas of an A-frame tent.
    dark = "231131"
    art.light(611, 312, 51, "ff4d19", .34)
    art.poly([(552, 344), (588, 260), (611, 266), (654, 280), (684, 335),
              (623, 347)], dark)
    art.poly([(591, 265), (653, 281), (681, 335), (621, 342)], "c83735")
    art.poly([(591, 265), (637, 278), (668, 336), (623, 341)], "ed5430")
    art.poly([(590, 265), (625, 276), (650, 338), (619, 342)], "ff8b31")
    art.poly([(590, 265), (612, 278), (630, 340), (620, 342)], "ffb332")
    art.poly([(554, 342), (588, 260), (621, 344)], "ff9734")
    art.poly([(557, 340), (588, 266), (617, 341)], "ffda55")
    art.poly([(568, 340), (589, 278), (610, 341)], "f37b34")
    art.poly([(574, 340), (590, 289), (604, 341)], "832138")
    art.poly([(576, 340), (590, 293), (586, 338)], dark)
    art.line([(549, 343), (587, 261), (624, 345)], "ffc059", 2)
    art.line([(588, 261), (649, 278), (681, 336)], "fa8843", 2)
    art.line([(654, 277), (712, 356)], "89465a")
    art.line([(588, 260), (529, 350)], "de7755")
    for x, y in [(529, 346), (713, 352)]:
        art.box(x, y, 2, 7, "e05e47")
    art.light(588, 315, 38, "ff8c2a", .34)
    # A small string of lamps and a lantern on the ground.
    art.arc(589, 260, 718, 236, 23, "231638")
    for i in range(1, 10):
        t = i*.1
        x, y = 589+129*t, 260-24*t+4*t*(1-t)*23
        art.box(x, y, 1, 5, dark)
        art.light(x, y+4, 6, "ff7b21", .84)
        art.oval(x, y+4, 1, 2, "ffe594")
    art.box(653, 337, 9, 13, "291635")
    art.box(654, 338, 7, 8, "ffb658")
    art.light(657, 341, 9, "ff7c1e", .72)
    art.box(656, 339, 3, 6, "fff69b")
    # A ring of stones around the fire; flames are animated at run time.
    for i in range(16):
        x, y = 512+19*cos(i*pi/8), 355+5*sin(i*pi/8)
        art.oval(x, y, 4, 2, "382342")
        art.oval(x, y-1, 3, 1, "c35542")
    art.light(511, 351, 45, "ff4c1b", .54)
    art.line([(499, 353), (522, 344)], dark, 4)
    art.line([(525, 353), (503, 344)], dark, 4)
    meadow(art, bank+55, ["0e0d28", "101738", "1e1c3c"],
           [("162c51", "386291"), ("383362", "4e577f")], 2208, 1.64)
    return art.save("camp/tent")


def camp():
    rng.seed(1607)
    np.random.seed(1116)
    art = northern_sky()
    art.paste(alpine_lake(art)).paste(campsite())
    art.light(512, 343, 13, "ff8832", .94)
    art.poly([(504, 349), (506, 337), (510, 341), (512, 326), (519, 344), (518, 349)], "ffae28")
    art.oval(512, 345, 4, 5, "fff28a")
    preview("camp", art, [(476, 121, 248), (277, 23, 230)])


def summer_sky():
    field = ramp([(0, "155293"), (97, "2088bf"), (182, "48bddc"),
                  (254, "a8e3ed"), (336, "ffeeb5")])
    field += glow(535, 136, 188, 99)[..., None]*rgb("093034")
    sky = Art.pixels(field)
    for _ in range(17):
        x, y = rng.randint(0, 799), rng.randint(39, 211)
        wisps(sky, x, y, rng.randrange(25, 116), rng.randint(2, 16),
              lerp(sky.img.getpixel((x, y))[:3], "ffffff", .24), rng.randrange(-6, 3))
    white = [(0, "ffffff"), (260, "fffee3")]
    shade = [(49, "d1fbfe"), (128, "a9e0fb"), (160, "82c4ec"),
             (217, "64abcd"), (256, "c2d8e6")]
    cumulus(sky, [(32, 133, 118, 59), (153, 157, 43, 40), (209, 185, 47, 42),
                  (317, 182, 45, 46), (356, 158, 30, 40), (366, 192, 78, 52),
                  (401, 154, 28, 23), (449, 204, 26, 18), (504, 231, 87, 24),
                  (587, 194, 48, 32), (628, 150, 39, 45), (697, 126, 65, 50),
                  (719, 120, 39, 87), (773, 109, 95, 111), (700, 198, 93, 54)],
            shade, white, 249, (409, -153), 1.2, .78)
    cumulus(sky, [(69, 239, 120, 99), (202, 223, 67, 44), (297, 219, 133, 42),
                  (351, 225, 36, 34), (398, 227, 41, 21), (675, 209, 65, 36),
                  (762, 198, 109, 75), (709, 237, 87, 49), (531, 249, 121, 26)],
            [(120, "defbff"), (221, "a4d7f4"), (261, "fff7ae")], white,
            268, (470, 35), .95, .64)
    for _ in range(18):
        x, y = rng.randint(231, 798), rng.randint(191, 254)
        wisps(sky, x, y, rng.randrange(45, 205), rng.randint(3, 11),
              lerp(sky.img.getpixel((x, y))[:3], "ffffff", .42))
    return sky.save("meadow/sky")


def hills():
    art = Art()
    for points, ink, edge in [
        ([(0, 236), (145, 177), (230, 244), (315, 216), (351, 222),
          (446, 269), (620, 237), (800, 193)], "90c2d8", "a7d4dc"),
        ([(0, 203), (134, 236), (226, 225), (346, 255), (487, 281),
          (639, 238), (713, 239), (804, 230)], "629db8", "82b9c6"),
        ([(0, 225), (139, 240), (308, 261), (456, 302), (686, 266),
          (803, 211)], "417e9d", "649fac"),
    ]:
        ridge = terrain(points, .7)
        art.poly([*enumerate(ridge), (799, 480), (0, 480)], ink)
        for x in range(0, W, 3):
            art.line([(x, ridge[x]), (x-9, ridge[x]+rng.randrange(2, 16))], edge, 2)
    ridge = terrain([(0, 269), (273, 270), (448, 322), (677, 287), (800, 259)], .5)
    thicket(art, ridge, ["328376", "308783", "498f78", "80b987"])
    pasture = terrain([(0, 282), (223, 280), (369, 328), (542, 287), (690, 269), (800, 221)], .22)
    tones = ramp([(253, "d5df5d"), (282, "b1d850"), (324, "72be55"),
                  (351, "4ca754"), (430, "116957")])
    streaks = noise(32, 3)*5 + noise(5, 2)*3
    art.paste(Art.pixels(tones+streaks[..., None], Y >= pasture))
    for i in range(4000):
        x = rng.randrange(W)
        y = rng.randrange(pasture[x], 394)
        art.box(x, y, rng.randint(1, 4), 1, rng.choice(["64ab60", "aacc56", "b2dc5a"]))
        if i % 21 == 0:
            art.box(x, y, 2, 2, "fff1a6")
    for x, y in [(632, 286), (391, 331), (238, 305)]:
        art.box(x, y-22, 34, 21, "fff1ab")
        art.box(x+28, y-23, 15, 24, "bb7d54")
        art.poly([(x-4, y-20), (x+5, y-37), (x+40, y-37), (x+47, y-20)], "b24e34")
        art.box(x+8, y-12, 6, 12, "593841")
        art.box(x+21, y-14, 5, 6, "593841")
    return art.save("meadow/hills")


def mill():
    art = Art()
    art.poly([(526, 296), (544, 190), (595, 190), (613, 288)], "fdf1ce")
    art.poly([(588, 212), (595, 198), (613, 288), (575, 295)], "d99b76")
    art.poly([(543, 207), (582, 208), (598, 223), (584, 230), (545, 221)], "ffc985")
    for _ in range(81):
        x, y = rng.randint(542, 594), rng.randint(213, 287)
        art.box(x, y, rng.choice([4, 6, 7]), 2, rng.choice(["e59969", "ffd392"]))
    art.poly([(534, 205), (537, 192), (565, 161), (572, 161), (601, 194),
              (604, 205)], "8f3441")
    art.poly([(538, 199), (567, 161), (588, 200)], "de4c37")
    art.poly([(538, 197), (561, 167), (567, 162), (550, 196)], "ff8442")
    art.box(534, 204, 70, 5, "6e3941")
    art.box(533, 203, 72, 2, "df6039")
    art.box(568, 146, 2, 20, "67333f")
    art.poly([(569, 146), (593, 151), (569, 156)], "ec422d")
    art.box(552, 258, 16, 32, "7a4547")
    art.box(555, 262, 11, 30, "593943")
    for x, y in [(576, 225), (584, 261), (550, 221)]:
        art.box(x-2, y-2, 12, 14, "b86c4e")
        art.box(x, y, 8, 10, "503343")
        art.box(x+3, y, 1, 10, "ffd59d")
        art.box(x, y+4, 8, 1, "ffd59d")
    art.box(522, 246, 95, 6, "693647")
    art.box(522, 246, 95, 2, "b46342")
    art.box(522, 236, 94, 2, "7a3840")
    for x in range(523, 618, 6):
        art.box(x, 236, 2, 11, "6c4044")
    for x in [529, 600]:
        art.line([(x, 251), (x+6, 260)], "6d3944", 3)
    art.save("meadow/mill")
    # Paint each sail once. Rotation is quantized by the low-resolution canvas.
    rotor = Art(201, 201)
    arm = Art(201, 201)
    arm.poly([(92, 10), (103, 10), (103, 78), (84, 76)], "ffd98b")
    arm.poly([(92, 10), (100, 10), (100, 77), (86, 75)], "fffcd4")
    arm.line([(85, 76), (92, 9), (104, 9)], "ac6042", 2)
    for j in range(8):
        arm.box(92-j, 12+j*9, 11+j, 1, "cd7048")
    arm.box(98, 7, 5, 94, "673342")
    arm.box(98, 7, 2, 94, "c3673d")
    for a in range(4):
        rotor.paste(Art(image=arm.img.rotate(a*90)))
    rotor.oval(100, 100, 9, 9, "643640")
    rotor.oval(100, 100, 6, 6, "ffab54")
    rotor.oval(100, 100, 3, 3, "8e4436")
    rotor.save("meadow/sails")
    return art.paste(Art(image=rotor.img.rotate(-28, Image.Resampling.NEAREST)), 468, 98)


def flowerbed():
    art = Art()
    for x, y in [(286, 343), (495, 323), (684, 312)]:
        for _ in range(6):
            dx, dy = x+rng.randrange(-34, 51), y+rng.randrange(-9, 11)
            art.box(dx-4, dy+1, 2, 5, "523344")
            art.box(dx+3, dy+2, 2, 4, "523344")
            art.oval(dx, dy, 6, 4, "faefa6")
            art.oval(dx, dy-2, 5, 3, "ffffe2")
            art.oval(dx-6, dy, 2, 2, "543348")
    for x in range(0, W, 29):
        y = 355 + int(sin((x-195)*.01)*14)
        art.box(x, y-11, 6, 27, "734238")
        art.box(x, y-12, 6, 2, "df9850")
        art.line([(x, y), (x+32, 355+sin((x+32-195)*.01)*14)], "7a413a", 3)
    for bank, palette in [
        ([(0, 217), (143, 292), (274, 335), (469, 377), (594, 363), (729, 319), (800, 254)],
         ["194052", "1e6758", "25904c", "67ac42"]),
        ([(0, 253), (155, 347), (286, 374), (449, 409), (571, 395), (733, 348), (800, 309)],
         ["102435", "134047", "1d6a4b", "6caa53"]),
    ]:
        edge = terrain(bank, 1.17)
        thicket(art, edge, palette, 2)
        meadow(art, edge, palette, [("ffeab8", "ff9823"), ("ff9b19", "ffe68f"),
                                    ("ffdf32", "9f373d"), ("ff6863", "ffe593")], 2062, 2)
    return art.save("meadow/grass")


def summer():
    rng.seed(93)
    np.random.seed(805)
    art = summer_sky().paste(hills()).paste(mill()).paste(flowerbed())
    preview("meadow", art, [(429, 72, 269), (204, 136, 221)])


if __name__ == "__main__":
    camp()
    summer()
