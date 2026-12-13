"""Paint the coastal railway. Coordinates are in the 800 × 480 virtual view."""

import random as rng
import numpy as np

from pixels import (W, X, Y, Art, cumulus, glow, lerp, meadow, mix, noise,
                    preview, ramp, rgb, stars, terrain, thicket, wisps)


SUN = (551, 211)


def sunset():
    sky = ramp([(0, "101743"), (48, "27357e"), (95, "4655b6"), (137, "966dc0"),
                (179, "fe82a1"), (209, "ff8577"), (239, "ff9b5a"), (274, "ffce7d")])
    sky += glow(*SUN, 260, 114)[..., None] * rgb("462c15")
    sky += glow(475, 160, 180, 84)[..., None] * rgb("441108")
    sky += noise(120, 5)[..., None]*1.3
    art = Art.pixels(sky)
    stars(art, 550, 172, ["ffe9cc", "fffacf", "a1adf4", "b7b6ff", "8d8dcc", "837dc2"])
    # High cirrus above the large banks. Keep the open sky asymmetrical.
    for x, y, w, h, c, angle in [
        (659, 44, 77, 6, "675298", -16), (680, 43, 82, 6, "9662a1", -17),
        (280, 95, 105, 5, "845baa", 9), (353, 111, 84, 5, "c476b5", 6),
        (605, 71, 61, 7, "b36cb0", -13), (476, 135, 65, 4, "f68ca6", -3),
        (38, 68, 165, 14, "504291", 23), (371, 132, 91, 5, "d47aaa", 7),
        (412, 143, 65, 4, "fc89a3", 4), (317, 126, 105, 7, "b564a2", 11),
    ]:
        wisps(art, x, y, w, h, c, angle)
    far = [(48, "553b92"), (115, "ba529e"), (178, "ee607f"), (220, "ff805d"), (254, "ffb35f")]
    rim = [(45, "be59bb"), (120, "ff6ea1"), (173, "ffae78"), (228, "ffeb92")]
    cumulus(art, [(488, 199, 38, 14), (501, 201, 25, 13), (453, 192, 16, 15),
                  (419, 182, 29, 20), (396, 174, 25, 21), (357, 163, 31, 32),
                  (326, 161, 37, 45), (256, 178, 192, 26), (614, 159, 26, 38),
                  (663, 163, 87, 64), (573, 183, 23, 8), (610, 144, 27, 12)],
            far, rim, 207, SUN, 1, .66)
    # Violet cloud towers climb the right of the frame.
    cumulus(art, [(805, 70, 82, 65), (743, 93, 36, 48), (718, 78, 23, 19),
                  (724, 140, 80, 67), (682, 111, 26, 32), (655, 147, 33, 32),
                  (628, 171, 65, 23), (612, 181, 64, 12), (777, 169, 87, 48)],
            [(45, "292864"), (92, "453284"), (126, "73399b"), (158, "bc4793"),
             (190, "f45f77"), (206, "c24f79")],
            [(38, "8555bc"), (78, "f45aab"), (128, "ff7d8d"),
             (179, "ffd087"), (200, "ffb268")], 197, (493, 246), 1, .87)
    cumulus(art, [(0, 127, 119, 70), (115, 121, 31, 27), (183, 160, 99, 36),
                  (232, 147, 48, 52), (278, 164, 35, 26), (318, 180, 47, 42),
                  (355, 187, 33, 28), (388, 204, 51, 37), (427, 214, 39, 23),
                  (464, 212, 21, 13), (232, 219, 172, 43), (57, 206, 112, 70)],
            [(47, "30296a"), (108, "45317c"), (167, "673889"), (207, "b24280"),
             (244, "ee7569")], rim, 225, (610, 238), 1, .84)
    # Low strewn clouds pick up the last light from below.
    for x, y, w, h, c, angle in [
        (14, 192, 315, 12, "754087", 5), (205, 191, 155, 6, "995196", 5),
        (365, 215, 126, 11, "f47388", 3), (393, 220, 131, 9, "ff936f", 2),
        (409, 223, 128, 6, "ffbc7d", 2), (328, 227, 167, 5, "ed7470", 2),
        (667, 196, 167, 6, "fc7884", -6), (613, 199, 123, 5, "ff9c79", -3),
        (649, 201, 92, 3, "ffe298", -3), (711, 210, 235, 11, "fb7b77", -5),
        (608, 118, 85, 8, "ee7b9c", -11), (443, 151, 54, 4, "ff96a3", 2),
        (493, 178, 70, 5, "ffaca0", 3), (502, 181, 53, 3, "ffcb9e", 3),
        (503, 206, 73, 5, "ffb777", -1), (734, 214, 198, 10, "ff9f60", -3),
    ]:
        wisps(art, x, y, w, h, c, angle)
    # Gently overexpose the rim of the sun; leave a clean, ivory disc.
    art.light(*SUN, 125, "ffac32", .21)
    art.light(*SUN, 71, "ffdb58", .64)
    art.light(*SUN, 51, "fff295", .66)
    disc = ramp([(172, "fffce2"), (226, "fff7b3"), (265, "ffdb72")])
    art.paste(Art.pixels(disc, np.hypot(X-SUN[0], Y-SUN[1]) < 43.5))
    for x, y, w, h, c in [
        (480, 215, 90, 3, "ffcf79"), (459, 218, 65, 2, "ffe387"),
        (612, 223, 56, 4, "ffd47a"), (635, 226, 110, 3, "ffb768"),
        (394, 238, 250, 7, "ff955f"), (467, 241, 151, 3, "ffc577"),
        (487, 243, 112, 2, "ffde80"), (628, 239, 133, 4, "ffbd68"),
        (599, 247, 134, 3, "ffce6c"), (535, 254, 123, 2, "ffcb65"),
    ]:
        wisps(art, x, y, w, h, c)
    return art.save("sunset/sky")


def houses(art, ridge, start, end, bottom, colors, lit, width):
    for y in range(min(ridge[start:end]), bottom, 3):
        for _ in range((end-start)//width):
            x = rng.randrange(start, end)
            if y < ridge[x]:
                continue
            w = rng.randint(2, width)
            h = rng.randint(2, width)
            top = max(ridge[x]-2, y-h+1)
            art.box(x, top, w, y-top+2, rng.choice(colors))
            art.box(x, top, w, 1, colors[0])
            if w >= 6 and rng.random() < .28:
                art.box(x+w-2, top-3, 1, 3, colors[1])
                art.box(x+w-3, top-3, 3, 1, colors[0])
            for u in range(x+1, x+w, 2):
                if rng.random() < .35:
                    art.box(u, top+1, rng.randint(1, 2), 1, rng.choice(lit))


def coast():
    art = Art()
    for pts, colors, bias in [
        ([(0, 218), (316, 222), (412, 246), (443, 239), (501, 256), (523, 261),
          (546, 276), (579, 264), (644, 240), (678, 227), (802, 203)],
         ("884375", "ef7471", "ffae58"), .38),
        ([(0, 178), (225, 218), (312, 210), (353, 222), (395, 247), (438, 250),
          (478, 264), (496, 264), (520, 277), (586, 274), (612, 265), (695, 244), (802, 227)],
         ("4c306b", "b94d71", "fb8254"), .42),
        ([(0, 197), (109, 189), (195, 237), (263, 223), (322, 238), (381, 261),
          (431, 260), (466, 273), (603, 277), (643, 260), (694, 255), (752, 233), (802, 214)],
         ("352962", "824071", "ef6757"), .64),
    ]:
        ridge = terrain(pts, bias)
        layer = mix(colors[0], colors[1], glow(516, 275, 265, 100))
        layer = mix(layer, colors[2], glow(550, 270, 86, 40))
        layer += np.round(noise(4, 1)*.7)[..., None]*3
        art.paste(Art.pixels(layer, (Y >= ridge) & (Y < 273)))
    # A tiny waterfront town on the headlands.
    town = terrain([(0, 201), (192, 239), (312, 245), (404, 264), (466, 270), (510, 276),
                    (615, 268), (686, 261), (777, 236)], .5)
    houses(art, town, 280, 451, 271, ["96527c", "643765", "784575", "593867"],
           ["ff965e", "ffcc76", "ff8192"], 6)
    houses(art, town, 642, W, 271, ["995372", "6a3a6e", "704173"],
           ["ffa964", "ffc66d", "f87473"], 5)
    # A needle-thin radio tower.
    for x, y, h in [(377, 252, 24), (695, 252, 29), (334, 249, 17)]:
        c = "824066"
        art.line([(x-2, y), (x, y-h), (x+2, y)], c)
        for k in (6, 10, 14, 18):
            art.box(x-2, y-k, 5, 1, c)
        art.dot(x, y-h, "ffdb85")
    # Water is a field of broken horizontal bands and warm reflected highlights.
    sea = ramp([(272, "f68676"), (280, "d46682"), (315, "9d497f"), (364, "613877"),
                (401, "383271"), (480, "1e1d4f")])
    wave = noise(5, 1.6)*.12 + noise(24, 1.1)*.26 + noise(90, 2.7)*.08
    t = Y-272
    refl = np.exp(-((X-551+wave*26)/(77+np.maximum(0, t)*.37))**2)
    sea = mix(sea, ramp([(271, "ffb655"), (358, "ff6755"), (465, "982461")]),
              (refl*(1.29+wave*1.3)).clip(0, 1))
    sea += np.round(wave*4)[..., None]*6
    sea = mix(sea, "fff3a1", (refl*(.85+wave) > 1.06) * (.95-t/340))
    art.paste(Art.pixels(sea, Y >= 272))
    for _ in range(1280):
        x, y = rng.randrange(W), rng.randrange(272, 421)
        color = lerp("ffb17c", "fc6d86", (y-270)/108)
        if abs(x-551) < rng.randrange(10, 71):
            color = lerp("fff5a9", "ff9863", (y-272)/155)
        w = rng.randrange(1, 9)
        art.box(x, y, w, 1, lerp(art.img.getpixel((x, y))[:3], color, rng.random()*.95))
    art.light(552, 273, 57, "ffbd4b", .36, 13)
    for pts, palette in [
        ([(0, 155), (134, 220), (184, 216), (282, 248), (322, 266), (395, 279), (445, 282)],
         ["564078", "382457", "452d69", "342658"]),
        ([(0, 211), (93, 218), (175, 242), (261, 273), (359, 300)],
         ["49326a", "251e4c", "302657", "28234f"]),
    ]:
        ridge = terrain(pts, .69)
        end, y = pts[-1]
        art.poly([*enumerate(ridge[:end]), (end, y), (0, y)], palette[1])
        houses(art, ridge, 0, end, y, palette, ["ffbd64", "ff9459", "db6279", "ffd585"], 9)
        art.box(0, y, end+7, 1, palette[0])
    return art.save("sunset/coast")


def passenger(art, x, y, ink):
    art.oval(x, y, 2, 2, ink)
    art.box(x-1, y+1, 3, 3, ink)
    art.oval(x-1, y+5, 3, 2, ink)


def train():
    a = Art(805, 80)
    dark = "171532"
    steel = "473055"
    for index in range(4):
        x = 4+index*200
        # Car couplings and running gear.
        a.box(x-3 if index else x+9, 57, 203 if index < 3 else 180, 11, dark)
        a.box(x+2, 33, 197, 25, "21183b")
        a.box(x+195, 37, 4, 20, "523451")
        a.box(x+196, 39, 2, 14, "302040")
        for i in [19, 35, 157, 173]:
            a.oval(x+i, 72, 5, 5, dark)
            a.oval(x+i, 72, 2, 2, steel)
            a.box(x+i-7, 68, 14, 3, steel)
            a.box(x+i-6, 69, 12, 1, dark)
        for i in range(0, 6):
            u = x+51+i*16
            a.box(u, 68, 15, rng.randint(4, 6), dark)
            a.box(u+1, 69, 13, 1, steel)
            a.box(u+1, 70, 1, 3, "62405a")
        # Rounded roof, vents and painted body, in reflected peach and plum.
        a.box(x+4, 24, 184, 3, dark)
        a.box(x+1, 26, 192, 40, dark)
        a.box(x, 30, 195, 34, dark)
        a.box(x+3, 27, 188, 35, "eb7961")
        a.box(x+3, 29, 189, 27, "f9b782")
        a.box(x+1, 32, 192, 25, "e29879")
        a.box(x+2, 34, 191, 2, "ffc890")
        a.box(x+1, 50, 192, 4, "ffc881")
        a.box(x+5, 25, 184, 1, "ffd88c")
        a.box(x+3, 27, 189, 1, "ffb071")
        a.box(x+1, 54, 192, 8, "c23944")
        a.box(x+1, 55, 192, 2, "f35436")
        a.box(x+2, 62, 191, 1, "ee765e")
        a.box(x+3, 64, 189, 1, "6f304c")
        for i in range(2):
            u = x+23+i*100
            a.box(u, 20, 42, 5, steel)
            a.box(u+3, 18, 35, 3, dark)
            a.box(u+2, 19, 37, 1, "f09371")
            a.box(u+1, 20, 40, 1, "ad5862")
            for j in range(u+4, u+38, 3):
                a.box(j, 22, 2, 2, dark)
        if index % 2 == 0:
            a.box(x+72, 23, 33, 2, steel)
            a.box(x+75, 21, 27, 2, dark)
            for u in [x+78, x+82, x+94, x+98]:
                a.box(u, 18, 2, 4, steel)
            a.line([(x+78, 18), (x+101, 10), (x+83, 2), (x+63, 10), (x+98, 18)], dark)
            a.line([(x+77, 18), (x+97, 10), (x+85, 3)], steel)
            a.box(x+71, 1, 24, 2, dark)
        # Windows: overhead lamps, grab straps, and seated silhouettes.
        u = x+6
        for j, width in enumerate([15, 16, 18, 18, 18, 16, 18, 18, 18, 15]):
            door = j in (1, 5, 9)
            if door:
                a.box(u-1, 31, width+2, 32, "6e3a51")
                a.box(u, 32, width, 30, "d27868")
                a.box(u, 54, width, 7, "af3140")
                a.box(u, 55, width, 2, "d34536")
                a.box(u+width//2, 32, 1, 30, "693655")
                a.box(u-1, 63, width+2, 1, "e37861")
                for dx in [1, width//2+1]:
                    a.box(u+dx, 35, 6, 15, dark)
                    a.box(u+dx+1, 36, 4, 13, "ffb543")
                    a.box(u+dx+1, 36, 4, 2, "ffe98b")
                    a.box(u+dx+1, 45, 4, 4, rng.choice(["cf6354", "ff893b"]))
            else:
                a.box(u-1, 34, width, 18, "91404e")
                a.box(u, 34, width-1, 17, dark)
                a.box(u+1, 35, width-3, 15, "ffb449")
                a.box(u+1, 36, width-3, 5, "ffdd74")
                a.box(u+1, 36, width-3, 1, "fff7b1")
                a.box(u+1, 42, width-3, 7, "ff9438")
                a.box(u+1, 45, width-3, 5, "d66340")
                a.box(u+1, 39, width-3, 1, "ab554b")
                if rng.random() < .8:
                    a.box(u+width//2, 35, 1, 15, "793b52")
                if rng.random() < .6:
                    passenger(a, u+width-6, rng.randrange(42, 47), "66314a")
                if rng.random() < .65:
                    passenger(a, u+4, rng.randrange(43, 48), "422040")
                a.box(u+1, 48, width-3, 2, "763448")
                a.box(u+4, 37, 1, 5, "e78043")
                a.box(u+3, 41, 3, 1, "e78043")
            u += width+2
        for u in [x+2, x+192]:
            a.box(u, 30, 1, 32, "8d464e")
        a.box(x+153, 52, 11, 1, "b7584f")
        a.box(x+142, 58, 5, 2, "ffe6a6")
        a.box(x+148, 58, 5, 1, "ffa969")
    # The rounded driver's cab and curved windscreen.
    a.poly([(0, 62), (0, 34), (4, 27), (9, 24), (37, 24), (42, 29),
            (42, 64), (36, 68), (5, 68)], dark)
    a.box(6, 27, 33, 25, "ffb571")
    a.box(3, 30, 37, 21, "ffc689")
    a.box(1, 34, 39, 20, "ffe2a2")
    a.box(5, 27, 32, 1, "fff0ac")
    a.box(11, 25, 22, 1, "f58058")
    a.box(6, 30, 31, 20, "39213b")
    a.box(4, 32, 34, 18, dark)
    a.box(3, 35, 35, 14, dark)
    for x in [5, 16, 27]:
        a.box(x, 35, 9, 13, "503258")
        a.box(x, 35, 9, 6, "864562")
        a.box(x, 36, 9, 2, "e77a56")
        a.line([(x, 42), (x+6, 36), (x+8, 36), (x, 44)], "fb9955")
        a.line([(x+2, 48), (x+7, 44)], dark)
    a.box(15, 30, 11, 4, "ffb538")
    for x in [16, 18, 19, 22, 24]:
        a.box(x, 31, 1, rng.randrange(1, 3), "fffda0")
    a.box(15, 49, 11, 17, "773551")
    a.box(16, 49, 9, 17, "eca66e")
    a.box(2, 54, 40, 10, "da4432")
    a.box(5, 64, 35, 1, "ff774b")
    a.box(3, 63, 38, 1, "872c3f")
    a.box(1, 54, 2, 7, "ff9e5a")
    a.box(15, 55, 1, 9, "892f42")
    a.box(25, 55, 1, 9, "892f42")
    a.box(17, 60, 7, 1, "ffe4a8")
    a.box(9, 68, 25, 6, "392645")
    a.box(15, 68, 11, 7, dark)
    a.box(17, 70, 7, 2, "604058")
    for x in (8, 33):
        a.box(x-3, 54, 7, 5, "932637")
        a.light(x, 56, 7, "ff841c", .68)
        a.oval(x, 56, 2, 2, "ffe459")
        a.box(x-1, 55, 3, 3, "ffffce")
    return a.save("sunset/train")


def bridge():
    a = Art(800, 146)
    ink = "181532"
    for x in range(-100, 800, 100):
        a.box(x+38, 27, 24, 119, "242049")
        a.box(x+38, 25, 6, 121, "4b2a55")
        a.box(x+44, 26, 10, 120, "211738")
        a.box(x+57, 25, 5, 121, "652d56")
        a.box(x+61, 30, 1, 116, "ba4d5b")
        a.box(x+33, 26, 34, 8, ink)
        a.box(x+34, 34, 33, 2, "382146")
        a.box(x+37, 36, 26, 4, ink)
        a.line([(x+15, 22), (x+41, 43)], ink, 3)
        a.line([(x+79, 22), (x+59, 43)], ink, 3)
        for k in range(7):
            a.box(x+38, 48+k*11, 24, 1, ink)
        a.box(x+45, 30, 1, 113, ink)
        a.box(x+53, 30, 1, 113, ink)
    a.box(0, 7, W, 21, ink)
    a.box(0, 8, W, 1, "d66050")
    a.box(0, 11, W, 1, "70415b")
    a.box(0, 15, W, 1, "3b2047")
    a.box(0, 17, W, 7, "2e224a")
    a.box(0, 27, W, 1, "693050")
    for x in range(0, W, 20):
        a.box(x, 2, 1, 10, "2b193a")
        a.box(x, 2, 1, 1, "ff916d")
        a.box(x+2, 12, 4, 2, "312040")
        a.box(x, 17, 2, 8, ink)
        a.line([(x+1, 17), (x+10, 24), (x+20, 17)], ink, 2)
        a.dot(x, 18, "995361")
    a.box(0, 3, W, 1, "472344")
    a.box(0, 5, W, 1, "4e284d")
    return a.save("sunset/bridge")


def catenary():
    a = Art()
    ink = "382140"
    for x in [23, 245, 467, 689]:
        a.box(x, 235, 3, 105, ink)
        a.box(x+2, 241, 1, 90, "a5494a")
        for h, w in [(238, 18), (243, 13), (255, 24)]:
            a.box(x-4, h, w, 2, ink)
            a.box(x+w-7, h-2, 2, 3, ink)
        a.line([(x, 246), (x+15, 255), (x, 264)], ink)
        a.box(x+13, 254, 1, 9, ink)
        a.arc(x+13, 237, x+235, 237, 14, "783549")
        a.arc(x+13, 255, x+235, 255, 5, "5b2944")
        a.box(x+13, 262, 222, 1, "612944")
        for j in range(5):
            dx = (j+1)*37
            u = dx/222
            a.box(x+13+dx, 255+round(u*(1-u)*20), 1, 8-round(u*(1-u)*20), "8a3c48")
    return a.save("sunset/line")


def power_pole():
    a = Art()
    c, edge = "191731", "713651"
    # Loose bundled cables travel across the top-right corner of the sky.
    for x, y, end, bend, ink in [
        (360, -16, 78, 50, "221942"), (394, -16, 81, 59, "271940"),
        (444, -18, 86, 63, "24173a"), (233, -34, 98, 52, "271b42"),
        (241, -34, 101, 53, "49305d"), (633, -40, 117, 34, "2b1c3f"),
    ]:
        a.arc(x, y, 738, end, bend, ink)
        a.arc(738, end, 948, end-28-int(bend*1.3), 18, c)
    for off, sag in [(0, 55), (6, 50), (23, 53)]:
        a.arc(590, 278+off, 740, 100+off, sag, "382044")
    a.line([(741, 64), (738, 414)], c, 7)
    a.line([(738, 72), (735, 407)], edge)
    a.line([(737, 130), (734, 405)], "2e2042")
    for y, w in [(81, 68), (100, 57), (128, 38), (152, 43), (207, 27)]:
        a.box(738-w//2, y, w, 3, c)
        a.box(738-w//2, y-1, w, 1, "54304f")
        for k in [-1, 1]:
            x = 738+k*(w//2-4)
            a.line([(x, y+1), (739, y+19)], c, 2)
            for dx in (0, -8):
                a.box(x+dx*k, y-7, 2, 8, c)
                for d in (2, 4, 6):
                    a.box(x+dx*k-1, y-d, 4, 1, c)
    a.box(725, 139, 12, 19, c)
    a.box(724, 140, 2, 18, edge)
    a.box(745, 111, 8, 15, c)
    a.box(745, 173, 6, 24, c)
    for i in range(15):
        a.box(733, rng.randrange(122, 319), 13, 3, c)
    for j in range(4):
        a.arc(721+2*j, 129, 733+3*j, 178+j*18, 31, c)
    return a.save("sunset/pole")


def bank():
    a = Art()
    for pts, palette in [
        ([(0, 222), (66, 260), (126, 294), (190, 303), (246, 370), (346, 423),
          (534, 465), (627, 375), (702, 355), (764, 312), (800, 275)],
         ["231b44", "322153", "4a2765", "874069"]),
        ([(0, 260), (139, 309), (207, 356), (284, 406), (410, 435), (600, 419),
          (674, 378), (737, 348), (800, 312)],
         ["181536", "1f1844", "322054", "65306b"]),
    ]:
        thicket(a, terrain(pts, 1.6), palette, 2)
    edge = terrain([(0, 291), (115, 344), (204, 375), (300, 414), (500, 461),
                    (590, 406), (674, 382), (758, 355), (800, 336)], 1.25)
    meadow(a, edge, ["13112b", "271748", "181532", "351a47"],
           [("a44986", "ffd678"), ("703369", "fe9184"), ("e57b63", "ffcb87")], 1450, 1.68)
    thicket(a, edge+14, ["101128", "11112b", "181639", "3f2353"], 2)
    meadow(a, edge+24, ["171232", "111029", "20173d"],
           [("67397c", "f7729c"), ("402059", "c55989")], 800, 1.7)
    # Some blades of pampas grass catching the last orange sunlight.
    for origin in [25, 86, 170, 247, 588, 713, 798]:
        for _ in range(rng.randint(4, 9)):
            x = origin+rng.randint(-20, 20)
            if not 0 <= x < W:
                continue
            y = edge[x]+rng.randint(0, 27)
            w = rng.choice([-1, 1])*rng.randrange(10, 32)
            h = rng.randint(22, 68)
            a.line([(x, y+10), (x+w*.16, y-h*.4), (x+w*.55, y-h*.85), (x+w, y-h)], "16102e")
            for n in range(14):
                t = n/14
                u = int(x+w*.55+w*.45*t)
                v = int(y-h*.84-h*.16*t)
                a.box(u-1, v-1, 4, 3, "33163d")
                a.dot(u, v-2, "af4465" if rng.random() < .45 else "562051")
    return a.save("sunset/grass")


def paint():
    rng.seed(613)
    np.random.seed(527)
    art = sunset().paste(coast()).paste(catenary()).paste(train(), 311, 260)
    art.paste(bridge(), 0, 330).paste(power_pole()).paste(bank())
    art.save("sunset/poster")
    preview("sunset", art, [(418, 153, 190), (285, 208, 162)])


if __name__ == "__main__":
    paint()
