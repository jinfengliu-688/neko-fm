"""Paint the moving horizon for sunset.py. Run with python -B studio/daycycle.py.

The seven plates use the SAME cloud edges, waves, roofs and ridges. Changing
the light must not cross-fade two silhouettes. Coordinates in the paintings
are still world coordinates, including the 76 extra rows above the sky.
"""

import random as rng

import numpy as np
from PIL import Image

from pixels import W, X, Y, Art, cumulus, glow, lerp, mix, noise, ramp, rgb, stars, terrain, wisps
from sunset import houses


# Zenith to sea level, then two pools of scattered light (low and high).
SKIES = {
    "day":    ("113680 1858b6 207dde 36a9f4 66d5ff 97e6fc bceefa e0f5ed fff3d3", "273017", "17220f"),
    "gold":   ("142663 1c408e 3466be 678ee0 b3b4e1 ffae85 ffb66b ffcb69 fff1a7", "442410", "422009"),
    "sunset": ("090e2c 101743 27357e 4655b6 966dc0 fe82a1 ff8577 ff9b5a ffce7d", "462c15", "441108"),
    "coral":  ("060921 0b1136 1a225e 392e86 753693 d94081 fc505c ff603a ffa844", "3f1d04", "26081a"),
    "blue":   ("03061e 090e32 111949 202a6c 413784 724384 af4b76 f9665b ffa766", "381607", "130832"),
    "night":  ("02051d 060b29 0e1742 1a2663 283a8b 404cac 6056a7 98629e d68494", "131e44", "0c1743"),
    "dawn":   ("152563 1c438b 3276b6 5aabd5 a5d4e0 ffbdc0 ff9895 ffad7e ffeaa3", "44361c", "381218"),
}

# Shade on the distant, right and left cloud banks, and two edge palettes.
VAPOR = {
    "day": ("75bced a5dafa ccebf7 ffeadb fff4e3", "5987cf 659ce1 82b8eb add3f0 c8e4f2 a0c4ec",
            "3c65b2 557ccb 6e9cda 91b7e4 bad4eb", "f0ffff fffff6 fff7e9 ffe4cf", "c8f6ff f5ffff fffef0 fff5de ffdad1"),
    "gold": ("5865a3 bf89ae ffa17e ffb671 ffe999", "43448e 7057a2 96619e d57786 f59a7b d67772",
             "343271 51438d 7e5088 a86282 f49576", "ffb7a8 ffe0a1 fff4b3 fffcc8", "f0a7d5 ffbf8d ffe09c fff5b0 ffb669"),
    "sunset": ("553b92 ba529e ee607f ff805d ffb35f", "292864 453284 73399b bc4793 f45f77 c24f79",
               "30296a 45317c 673889 b24280 ee7569", "be59bb ff6ea1 ffae78 ffeb92", "8555bc f45aab ff7d8d ffd087 ffb268"),
    "coral": ("31255e 6b327a b23c6f ee4a50 ff8243", "161847 281e58 422067 692765 ac395b 822552",
              "171844 271d54 3d205e 752452 be3950", "6d469d ae4497 ff6063 ffaf4b", "483789 873588 d94379 ff8156 ff7342"),
    "blue": ("211949 402660 593073 ab3e6b e55c51", "0e1033 161746 261e51 422363 502456 452057",
             "101333 181744 211b4a 3f214f 7c2d5c", "494d98 6c4a9c bf4776 ff7553", "314583 463884 743e8b b24384 e5565e"),
    "night": ("152151 1e2e71 353c92 53387e 8a5088", "0b1136 131849 192568 243078 332771 291f5a",
              "0d1036 131942 1f2259 26235d 3f245b", "3a579c 669bfb 6889ed ab6ac5", "295197 3961b3 558ded 767bed 976be3"),
    "dawn": ("575b9a 9978b1 d880a1 ff9482 ffe698", "2f4280 505198 755caf ad73a6 e98e9c ce759c",
             "253972 454681 76509b a25c93 f88886", "e795cd ffb7a6 ffd997 fff3b1", "9885da f29ace ffb49d ffd7a4 ffa693"),
}

# Keep the contours and the order of the noise fields registered to sunset.py.
BANKS = [
    [(488, 199, 38, 14), (501, 201, 25, 13), (453, 192, 16, 15),
     (419, 182, 29, 20), (396, 174, 25, 21), (357, 163, 31, 32),
     (326, 161, 37, 45), (256, 178, 192, 26), (614, 159, 26, 38),
     (663, 163, 87, 64), (573, 183, 23, 8), (610, 144, 27, 12)],
    [(805, 70, 82, 65), (743, 93, 36, 48), (718, 78, 23, 19),
     (724, 140, 80, 67), (682, 111, 26, 32), (655, 147, 33, 32),
     (628, 171, 65, 23), (612, 181, 64, 12), (777, 169, 87, 48)],
    [(0, 127, 119, 70), (115, 121, 31, 27), (183, 160, 99, 36),
     (232, 147, 48, 52), (278, 164, 35, 26), (318, 180, 47, 42),
     (355, 187, 33, 28), (388, 204, 51, 37), (427, 214, 39, 23),
     (464, 212, 21, 13), (232, 219, 172, 43), (57, 206, 112, 70)],
]


def stops(levels, colors):
    return list(zip(levels, colors.split(), strict=True))


def sky(key):
    colors, low, high = SKIES[key]
    y = Y-76
    air = ramp(stops([-76, 0, 48, 95, 137, 179, 209, 239, 274], colors), y)
    altitude = {"day": 113, "gold": 165, "sunset": 211, "coral": 263,
                "blue": 296, "night": 146, "dawn": 238}[key]
    air += glow(551, altitude+76, 260, 114)[..., None]*rgb(low)
    air += glow(475, altitude+25, 180, 84)[..., None]*rgb(high)
    if key == "night":
        air += glow(568, 231, 112, 89)[..., None]*rgb("0b3072")
        air += glow(396, 292, 115, 44)[..., None]*rgb("45135a")
    grain = noise(120, 5)
    air += np.pad(grain, ((76, 0), (0, 0)), mode="reflect")[:len(y), :, None]*1.3
    backdrop = Art.pixels(air)
    pinpoints = Art()
    stars(pinpoints, 550, 172, ["ffe9cc", "fffacf", "a1adf4", "b7b6ff", "8d8dcc", "837dc2"])
    clouds, gauze = Art(), Art()
    distant, right, left, edge, silver = VAPOR[key]
    edge = stops([45, 120, 173, 228], edge)
    far = stops([48, 115, 178, 220, 254], distant)

    def threads(art, strokes):
        for x, v, w, h, color, tilt in strokes:
            if key != "sunset":
                light = rgb(color)
                tint = ramp(far, v) if v > 160 else air[v+76, x]
                color = lerp(tint, ramp(edge, v), (light[1]-43)/270 + (.17 if key == "day" else 0))
            wisps(art, x, v, w, h, color, tilt)

    threads(clouds, [
        (659, 44, 77, 6, "675298", -16), (680, 43, 82, 6, "9662a1", -17),
        (280, 95, 105, 5, "845baa", 9), (353, 111, 84, 5, "c476b5", 6),
        (605, 71, 61, 7, "b36cb0", -13), (476, 135, 65, 4, "f68ca6", -3),
        (38, 68, 165, 14, "504291", 23), (371, 132, 91, 5, "d47aaa", 7),
        (412, 143, 65, 4, "fc89a3", 4), (317, 126, 105, 7, "b564a2", 11),
    ])
    # Daylight hits the tops; the last light comes from *below* the clouds.
    sun = {"day": 9, "gold": 91, "night": 123}.get(key, altitude)
    cumulus(clouds, BANKS[0], far, edge, 207, (551, sun), 1, .66)
    cumulus(clouds, BANKS[1], stops([45, 92, 126, 158, 190, 206], right),
            stops([38, 78, 128, 179, 200], silver), 197, (493, sun+35), 1, .87)
    cumulus(clouds, BANKS[2], stops([47, 108, 167, 207, 244], left),
            edge, 225, (610, sun+27), 1, .84)
    threads(clouds, [
        (14, 192, 315, 12, "754087", 5), (205, 191, 155, 6, "995196", 5),
        (365, 215, 126, 11, "f47388", 3), (393, 220, 131, 9, "ff936f", 2),
        (409, 223, 128, 6, "ffbc7d", 2), (328, 227, 167, 5, "ed7470", 2),
        (667, 196, 167, 6, "fc7884", -6), (613, 199, 123, 5, "ff9c79", -3),
        (649, 201, 92, 3, "ffe298", -3), (711, 210, 235, 11, "fb7b77", -5),
        (608, 118, 85, 8, "ee7b9c", -11), (443, 151, 54, 4, "ff96a3", 2),
        (493, 178, 70, 5, "ffaca0", 3), (502, 181, 53, 3, "ffcb9e", 3),
        (503, 206, 73, 5, "ffb777", -1), (734, 214, 198, 10, "ff9f60", -3),
    ])
    threads(gauze, [
        (480, 215, 90, 3, "ffcf79", 0), (459, 218, 65, 2, "ffe387", 0),
        (612, 223, 56, 4, "ffd47a", 0), (635, 226, 110, 3, "ffb768", 0),
        (394, 238, 250, 7, "ff955f", 0), (467, 241, 151, 3, "ffc577", 0),
        (487, 243, 112, 2, "ffde80", 0), (628, 239, 133, 4, "ffbd68", 0),
        (599, 247, 134, 3, "ffce6c", 0), (535, 254, 123, 2, "ffcb65", 0),
    ])
    backdrop.paste(clouds, 0, 76)
    return backdrop, gauze, clouds, pinpoints


# Open water, its column of reflected light, and the tips of breaking waves.
WATER = {
    "day": ("94efff 6dd7f8 3299df 3069bb 31498d 222e70", "d7ffff 8cf5ff 2c72ce", "fffff5", "c8fcff 60cdf7", 505, 56),
    "gold": ("fca876 ef8474 c46288 805092 4e4088 242466", "ffe998 ffab59 d8495b", "ffffc2", "ffd890 ff91a4", 539, 69),
    "sunset": ("f68676 d46682 9d497f 613877 383271 1e1d4f", "ffb655 ff6755 982461", "fff3a1", "ffb17c fc6d86", 551, 77),
    "coral": ("e96057 b74361 7c335f 4d285d 322559 1b1646", "ff8837 ff4248 931956", "ffcb70", "ff8367 ff5d89", 554, 60),
    "blue": ("993d68 793b74 533478 382863 242355 17133e", "fc774d a4376d 54204f", "ffab73", "ff766d d065ad", 555, 43),
    "night": ("474795 2b3891 1b2a6b 161f57 141946 0c1031", "85bbf5 477ce3 263078", "defdff", "75eaff 777bfe", 537, 35),
    "dawn": ("ffada1 f092a0 b777a4 62519a 3d3b81 272462", "ffebaa ff9a7c b34a7e", "ffffcf", "ffdaa5 ff9ca8", 529, 64),
}


def sea(key):
    water, column, foam, crests, center, width = WATER[key]
    sea = ramp(stops([272, 280, 315, 364, 401, 480], water))
    wave = noise(5, 1.6)*.12 + noise(24, 1.1)*.26 + noise(90, 2.7)*.08
    depth = Y-272
    refl = np.exp(-((X-center+wave*26)/(width+np.maximum(0, depth)*.37))**2)
    strength = {"day": .7, "blue": .68, "night": .85}.get(key, 1)
    sea = mix(sea, ramp(stops([271, 358, 465], column)), refl*(1.29+wave*1.3)*strength)
    sea += np.round(wave*4)[..., None]*(4 if key == "night" else 6)
    sea = mix(sea, foam, (refl*(.85+wave) > 1.06)*(.95-depth/340)*strength)
    sea = Art.pixels(sea)
    for _ in range(1280):
        x, y = rng.randrange(W), rng.randrange(272, 421)
        color = lerp(*crests.split(), (y-270)/108)
        if abs(x-center) < rng.randrange(10, 71):
            warm = ("fff5a9", "ff9863") if key == "sunset" else (foam, column.split()[1])
            color = lerp(*warm, (y-272)/155)
        w = rng.randrange(1, 9)
        sea.box(x, y, w, 1, lerp(sea.img.getpixel((x, y))[:3], color, rng.random()*.95*strength))
    sea.light(center+1, 273, 57, "ffbd4b" if key == "sunset" else foam, .36*strength, 13)
    return sea


# Shadow, reflected sky and backlit edge of each of the three headlands.
ROCK = {
    "day":    ["658ccb 88c0e6 fdeaba", "385a9b 569cce 8fd3dc", "303e79 3c6ba6 66afc6"],
    "gold":   ["9d5987 f58b72 ffd075", "514287 bc5a77 ff9668", "3e336b 8d4778 f97b63"],
    "sunset": ["884375 ef7471 ffae58", "4c306b b94d71 fb8254", "352962 824071 ef6757"],
    "coral":  ["62235a c23b59 ff7532", "351c54 82305c fc4c37", "241b52 542055 d53347"],
    "blue":   ["38215a 843560 cb4750", "231944 4a2351 a5344f", "19163e 34204a 80335a"],
    "night":  ["25245b 493a81 89509d", "161843 282463 5c3b89", "101335 201c4c 323071"],
    "dawn":   ["735997 df84a0 ffbd73", "514987 91679b f69176", "363b70 764b82 e67570"],
}

# Sunlit parapets and the two progressively nearer shades of house.
TOWN = {
    "day":    ("83b8dc", "375985", "6692c0", "2a3c69", "556891", "252755"),
    "gold":   ("bb7083", "754378", "734272", "492960", "603568", "2c2050"),
    "sunset": ("96527c", "643765", "564078", "382457", "49326a", "251e4c"),
    "coral":  ("803659", "511f54", "472757", "241743", "331d49", "181336"),
    "blue":   ("532856", "361d49", "322054", "19163c", "271b48", "121031"),
    "night":  ("363577", "1b1c46", "282761", "12123a", "211946", "0c0e29"),
    "dawn":   ("af7698", "684276", "75518b", "3e2b67", "5b427c", "241e51"),
}

SHORES = [
    ([(0, 218), (316, 222), (412, 246), (443, 239), (501, 256), (523, 261),
      (546, 276), (579, 264), (644, 240), (678, 227), (802, 203)], .38),
    ([(0, 178), (225, 218), (312, 210), (353, 222), (395, 247), (438, 250),
      (478, 264), (496, 264), (520, 277), (586, 274), (612, 265), (695, 244), (802, 227)], .42),
    ([(0, 197), (109, 189), (195, 237), (263, 223), (322, 238), (381, 261),
      (431, 260), (466, 273), (603, 277), (643, 260), (694, 255), (752, 233), (802, 214)], .64),
]


def coast(key):
    land = Art()
    for (points, detail), colors in zip(SHORES, ROCK[key]):
        ridge = terrain(points, detail)
        dark, middle, edge = colors.split()
        layer = mix(dark, middle, glow(516, 275, 265, 100))
        layer = mix(layer, edge, glow(550, 270, 86, 40))
        layer += np.round(noise(4, 1)*.7)[..., None]*3
        land.paste(Art.pixels(layer, (Y >= ridge) & (Y < 272)))

    # Mark panes as we build the town. Extract them *after* the nearer rows
    # of roofs are in place, so no lights shine through neighbouring houses.
    panes = ["010000", "020000", "030000", "040000"]
    top, wall, roof1, body1, roof2, body2 = TOWN[key]
    town = terrain([(0, 201), (192, 239), (312, 245), (404, 264), (466, 270), (510, 276),
                    (615, 268), (686, 261), (777, 236)], .5)
    houses(land, town, 280, 451, 271, [top, wall, lerp(wall, top, .4), lerp(wall, body1, .28)], panes[:3], 6)
    houses(land, town, 642, W, 271, [top, wall, lerp(wall, top, .3)], panes[:3], 5)
    for x, y, h in [(377, 252, 24), (695, 252, 29), (334, 249, 17)]:
        ink = lerp(wall, top, .48)
        land.line([(x-2, y), (x, y-h), (x+2, y)], ink)
        for k in (6, 10, 14, 18):
            land.box(x-2, y-k, 5, 1, ink)
        land.dot(x, y-h, panes[3])
    water = sea(key)
    for points, trim, shade in [
        ([(0, 155), (134, 220), (184, 216), (282, 248), (322, 266), (395, 279), (445, 282)], roof1, body1),
        ([(0, 211), (93, 218), (175, 242), (261, 273), (359, 300)], roof2, body2),
    ]:
        ridge = terrain(points, .69)
        end, y = points[-1]
        palette = [trim, shade, lerp(shade, trim, .4), lerp(shade, trim, .09)]
        land.poly([*enumerate(ridge[:end]), (end, y), (0, y)], shade)
        houses(land, ridge, 0, end, y, palette, panes, 9)
        land.box(0, y, end+7, 1, trim)
    pixels = np.array(land.img)
    tags = pixels[..., 0]
    lit = (tags > 0) & (tags <= 4)
    lamps = np.zeros_like(pixels)
    colors = [rgb(c) for c in ("000000", "ffbd64", "ff9459", "ff7d86", "ffe097")]
    lamps[lit, :3] = np.asarray(colors)[tags[lit]]
    lamps[lit, 3] = 255
    pixels[lit, :3] = rgb(body1)
    return Art(image=Image.fromarray(pixels)), water, Art(image=Image.fromarray(lamps))


def milky_way():
    """A broken ribbon of star dust, with a fork and a dark molecular lane."""
    y = Y-76
    grain = noise(43, 29)*.61 + noise(15, 7)*.45 + noise(5, 3)*.38 + noise(2)*.2
    v = (X+1.88*y-628+grain*19+noise(41, 39)*13)/83
    veil = np.exp(-((v+.31)/1.22)**2)*.5
    core = np.exp(-((v-.5)/.48)**2)*.92 + np.exp(-((v+.55)/.37)**2)*.57
    strength = (veil+core)*(.61+grain*.34).clip(.05, 1)
    strength *= np.clip((225-y)/97, 0, 1)*np.clip(np.minimum(X, W-X)/75, 0, 1)
    tint = mix("375fdb", "a575e6", (.48+grain*.33+v*.15))
    tint = mix(tint, "ffc7c7", strength**2*.65)
    a = Art.pixels(tint, (strength*.78).clip(0, .93))
    for _ in range(3900):
        j = rng.randrange(294)
        i = round(rng.gauss(622-1.88*(j-76), rng.choice([39, 73, 102])))
        if 0 < i < W and strength[j, i] > .14:
            color = rng.choice(["f3daff", "bdeaff", "ffffff", "9daeff", "efb4dd"])
            a.dot(i, j, (*bytes.fromhex(color), rng.randrange(47, 203)))
    return a.crop(0, 0, W, 352)


def orbit():
    """A cool sun, the 18:00 disc, the copper horizon sun and a pearl moon."""
    size, c = 384, 192
    sheet = Art(2*size, 2*size)
    y, x = np.indices((size, size), dtype="f")
    x, y = x-c, y-c
    radius = np.hypot(x, y)
    for i, (palette, bloom) in enumerate([
        ("ffffff fffed5 fff6b0", [(123, "dcfcff", .18), (76, "fffdc3", .33), (50, "fffbaf", .59)]),
        ("fffce2 fff7b3 ffdb72", [(125, "ffac32", .21), (71, "ffdb58", .64), (51, "fff295", .66)]),
        ("fff79b ffa436 ff5931", [(124, "ff4b27", .18), (70, "ff7d1b", .56), (51, "ffb630", .65)]),
        ("fffced e0f7ff a4c6ff", [(117, "5979ff", .25), (68, "74b9ff", .53), (39, "cdfaff", .82)]),
    ]):
        a = Art(size, size)
        for r, color, power in bloom:
            a.light(c, c, r, color, power)
        disc = ramp(stops([-39, 15, 54], palette), y)
        limit = 43.5
        if i == 3:
            limit = 32.5
            # Broken lunar seas, specks of ejecta and crater rims.
            grit = noise(4, 3, x.shape)*1.6 + noise(1.2, shape=x.shape)*.74
            for u, v, r in [(-21, -9, 9), (-10, -15, 9), (3, -11, 5), (11, -6, 7),
                            (17, 3, 6), (-13, 4, 6), (-23, 8, 7), (6, 21, 5)]:
                dist = np.hypot(x-u, y-v)+grit
                disc = mix(disc, "83b2f4", ((dist < r)*.21 + (dist < r*.68)*.1))
            disc = mix(disc, "f8ffff", (radius > 30)*.8)
            for u, v, r in [(-13, 12, 3), (18, -12, 4), (22, 7, 2), (10, 15, 3),
                            (-22, -7, 2), (0, 4, 2), (-6, -24, 2), (-6, 16, 1)]:
                dist = np.hypot(x-u, y-v)
                disc = mix(disc, "8eb7ee", (dist < r+.6)*.4)
                disc = mix(disc, "faffff", (np.hypot(x-u+1, y-v+1) < r)*.88)
        a.paste(Art.pixels(disc, radius < limit))
        values = np.asarray(a.img).copy()
        values[..., 3] = values[..., 3]*np.clip((c-radius)/35, 0, 1)
        sheet.paste(Art(image=Image.fromarray(values)), i % 2 * size, i//2 * size)
    sheet.save("sunset/cycle-orbit")


def whale():
    """A small breaching humpback: arched back, ribbed chin, paired flukes."""
    sheet = Art(64*9, 40)
    for frame in range(9):
        bend = (frame-4)/4

        def shape(points):
            return [(x, round(y + bend*8*max(0, (32-x)/32)**1.45)) for x, y in points]

        a = Art(64, 40)
        ink = "121536"
        a.poly([(46, 21), (50, 23), (46, 30), (42, 32), (43, 25)], ink)
        back = shape([(8, 21), (14, 20), (21, 16), (19, 13), (23, 13), (26, 14),
                      (33, 11), (43, 10), (51, 11), (57, 13), (60, 16)])
        a.poly(back+shape([(60, 18), (56, 22), (50, 25), (43, 26), (32, 25),
                          (20, 22), (10, 24), (4, 28), (1, 28), (5, 22),
                          (8, 21), (6, 17), (4, 13), (9, 15), (11, 20)]), ink)
        a.poly(shape([(11, 21), (21, 18), (33, 13), (41, 11), (51, 12), (57, 14),
                      (44, 14), (36, 16), (29, 19), (21, 20)]), "34448b")
        a.poly(shape([(58, 18), (55, 22), (46, 25), (39, 25), (32, 23), (44, 22)]), "9ac9e6")
        a.line([(34, 23), (45, 23), (53, 21), (59, 17)], "fff1cf")
        a.line([(40, 25), (49, 24), (56, 21)], "678ac6")
        a.poly([(43, 20), (39, 26), (32, 31), (27, 32), (31, 28), (35, 22)], ink)
        a.line([(28, 31), (32, 28), (36, 22)], "7ba9ea")
        a.line(back, "ffcbb0")
        a.line(shape([(4, 13), (8, 15), (11, 20)]), "82ccec")
        a.line(shape([(2, 27), (6, 22), (9, 22)]), "6585cb")
        a.line([(31, 14), (38, 12), (42, 12)], "83cdfd")
        a.dot(52, 18, "f9f4c7")
        for x, y in [(41, 15), (45, 13), (35, 16), (37, 15), (48, 15), (50, 14), (25, 18)]:
            a.dot(x, y, "83ace7")
        sheet.paste(a, frame*64, 0)
    sheet.save("sunset/cycle-whale")


def paint():
    for key in SKIES:
        rng.seed(613)
        np.random.seed(527)
        backdrop, low, clouds, pinpoints = sky(key)
        land, water, lights = coast(key)
        plate = Art(W, 768)
        plate.paste(backdrop.crop(0, 0, W, 352))
        plate.paste(water.crop(0, 272, W, 208), 0, 352)
        plate.paste(land.crop(0, 144, W, 160), 0, 560)
        plate.paste(low.crop(0, 210, W, 48), 0, 720)
        plate.save(f"sunset/cycle-{key}")
        if key == "sunset":
            # Shared masks let the client redraw the night sky and reveal
            # individual windows without ever sampling the browser canvas.
            details = Art(W, 916)
            silhouette = Image.new("RGBA", clouds.img.size)
            silhouette.putalpha(clouds.img.getchannel("A"))
            details.paste(milky_way())
            details.paste(Art(image=silhouette).crop(0, 0, W, 228), 0, 352)
            details.paste(lights.crop(0, 144, W, 160), 0, 580)
            details.paste(pinpoints.crop(0, 0, W, 176), 0, 740)
            details.save("sunset/cycle-stars")
    orbit()
    whale()


if __name__ == "__main__":
    paint()
