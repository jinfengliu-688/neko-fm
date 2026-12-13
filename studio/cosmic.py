"""The pelagic post office and the last corner shop on the Moon.

Run with `python -B studio/cosmic.py`. Everything, including the mapping of
the rotating globe and all the little moving cutouts, is drawn here.
"""

from math import cos, pi, sin
import random as rng

import numpy as np
from PIL import Image

from pixels import (OUT, W, H, X, Y, Art, glow, lerp, mix, noise, preview, ramp,
                    rgb, spark, stars, terrain)


def curve(start, *segments):
    """Cubic pen strokes, snapped to the nearest pixel before rasterizing."""
    points = [start]
    for seg in segments:
        if len(seg) == 2:
            points.append(seg)
            continue
        x, y = points[-1]
        a, b, c, d, u, v = seg
        n = max(abs(u-x), abs(v-y), abs(a-x), abs(b-y), abs(c-x), abs(d-y), 5)*2
        t = np.linspace(0, 1, int(n))
        s = 1-t
        dx = s**3*x + 3*t*s**2*a + 3*t*t*s*c + t**3*u
        dy = s**3*y + 3*t*s**2*b + 3*t*t*s*d + t**3*v
        points.extend(zip(dx.round().astype(int), dy.round().astype(int)))
    return points


def tone(art, x, y, c, amount):
    return lerp(art.img.getpixel((x, y))[:3], c, amount)


def rays():
    # Refract a one-dimensional profile of broken sunlight into a fan. The
    # bright source is off-centre; the shafts diverge into the deep water.
    water = ramp([(0, "033d66"), (52, "033570"), (126, "03275e"),
                  (203, "071f54"), (321, "0a1341"), (474, "110f34")])
    water += glow(565, 68, 215, 164)[..., None]*rgb("007873")
    water += glow(448, 205, 153, 103)[..., None]*rgb("123565")
    water += glow(144, 60, 131, 184)[..., None]*rgb("012638")
    water += (noise(59, 33)*2 + noise(32, 7)*.8)[..., None]
    u = (X-600+Y*.29)/(1+Y*.0037)
    shafts = np.zeros_like(X)
    for x, width, power in [
        (-431, 18, .34), (-265, 20, .18), (-216, 4, .31), (-192, 25, .29),
        (-149, 12, .38), (-105, 18, .7), (-85, 3, .45), (-77, 1, .3),
        (-65, 6, .54), (-29, 14, .81), (-8, 2, .47), (14, 7, .43),
        (42, 21, .93), (69, 4, .4), (103, 11, .32), (125, 3, .24),
    ]:
        shafts += np.exp(-((u-x)/width)**2)*power
    beam = (shafts * np.exp(-Y/154) * (.9+.1*noise(30, 75))).clip(0, 1)
    water += beam[..., None]*rgb("52b7a0")
    water += glow(569, 15, 100, 69)[..., None]*rgb("71945e")
    water += glow(579, 1, 66, 37)[..., None]*rgb("b26a3e")
    # The underside of waves: small pools of sky alternating with dark ridges.
    grain = noise(27, 3) + noise(10, 1.6)*.69 + noise(4, 1.2)*.35
    surface = ((57-Y + noise(26, 7)*6)/38).clip(0, 1)
    water = mix(water, "025896", surface * (grain < -.32)*.41)
    water = mix(water, "68ffff", surface * (grain > .25)*.28)
    water = mix(water, "effff0", surface * (grain > 1.31)*(.21 + .72*glow(557, 8, 204, 30)))
    a = Art.pixels(water)
    for _ in range(565):
        x, y = rng.randrange(W), int(58*rng.random()**1.78)
        a.box(x, y, rng.randint(1, 21), 1,
              tone(a, x, y, "dafffb", rng.random()*(1-y/60)*.68))
    # Plankton and tiny schools high in the light.
    for _ in range(2350):
        x, y = rng.randrange(W), rng.randrange(340)
        a.dot(x, y, tone(a, x, y, "a9fff4", rng.random()**2*.75))
    for x, y, width, count in [(77, 121, 73, 23), (344, 61, 74, 18), (730, 92, 51, 27),
                                (316, 258, 123, 43), (596, 196, 82, 17)]:
        for _ in range(count):
            dx = rng.uniform(-1, 1)
            u = int(x + width*dx)
            v = int(y + rng.gauss(0, 8)*(1-dx*.6)-dx*8)
            c = tone(a, u, v, "12275a", rng.uniform(.25, .66))
            w = rng.choice([1, 2, 2, 3])
            a.oval(u, v, w, w//2, c)
            a.poly([(u-w, v), (u-w-2, v-1), (u-w-2, v+1)], c)
    return a


def whale():
    """An arched rorqual. The flukes and the pleated throat taper separately."""
    a = Art()
    back = curve((399, 115),
                 (414, 131, 441, 129, 463, 122),
                 (460, 117, 455, 115, 449, 114),
                 (462, 109, 473, 115, 481, 116),
                 (520, 102, 543, 97, 580, 101),
                 (614, 104, 650, 116, 659, 129),
                 (663, 134, 660, 141, 657, 144))
    belly = curve((657, 144),
                  (645, 166, 604, 184, 557, 183),
                  (510, 183, 492, 173, 456, 155),
                  (433, 144, 414, 136, 396, 122))
    flukes = curve((396, 122), (381, 134, 363, 140, 342, 138),
                   (361, 131, 360, 114, 384, 113), (388, 112),
                   (372, 99, 380, 84, 362, 67),
                   (388, 72, 403, 94, 402, 114), (406, 120))
    a.poly(back + belly + flukes, "18296b")
    mask = np.asarray(a.img)[:, :, 3] > 0
    top = np.argmax(mask, axis=0)
    bottom = H-1-np.argmax(mask[::-1], axis=0)
    v = (Y-top)/np.maximum(bottom-top, 1)
    v += noise(14, 7)*.032 + noise(3, 2)*.024
    # Bands of sapphire and turquoise sit below scattered, broken caustics.
    body = ramp([(0, "82fffc"), (.06, "38caeb"), (.16, "238cd9"), (.33, "2154ac"),
                 (.51, "153782"), (.71, "101f60"), (.96, "112669")],
                (v*15).round()/15)
    ripples = noise(8, 5) + noise(3, 2)*.48
    caustic = np.exp(-((v-.12)/.34)**2)
    body = mix(body, "54eafa", (ripples > .68)*caustic*.57)
    body = mix(body, "b2ffff", (ripples > 1.62)*caustic*.58)
    body = mix(body, "0a2e7e", (ripples < -.86)*.34)
    a.paste(Art.pixels(body, mask))
    a.line(back, "97faff")
    a.line(belly, "13245a")
    # Far pectoral fin, glimpsed through the scattering blue water.
    a.poly(curve((597, 166), (604, 184, 593, 197, 573, 203),
                 (578, 193, 569, 191, 571, 178)), "123e78")
    a.line(curve((573, 203), (590, 198, 599, 187, 599, 173)), "50a7d7", 2)
    # Flukes shown in three-quarter view with bright leading edges.
    a.poly(curve((417, 133), (390, 115, 389, 95, 367, 71),
                 (371, 81, 376, 108, 386, 112),
                 (360, 116, 364, 130, 343, 137),
                 (373, 135, 382, 117, 395, 119)), "142d75")
    a.poly(curve((369, 72), (392, 85, 396, 96, 394, 113),
                 (384, 97, 383, 87, 369, 72)), "2877c9")
    a.line(curve((366, 69), (389, 76, 403, 98, 402, 115)), "67e7ee", 2)
    a.line(curve((343, 138), (362, 138, 383, 128, 394, 121)), "66b4d5")
    a.line(curve((366, 126), (378, 116, 384, 116, 389, 116)), "298fd6")
    a.line(curve((408, 127), (435, 144, 466, 145, 504, 164)), "2559a0")
    jaw = curve((657, 141), (646, 146, 632, 142, 617, 148),
                (602, 156, 589, 152, 573, 160),
                (538, 173, 488, 162, 466, 158))
    underside = curve((466, 158), (511, 183, 545, 186, 582, 181),
                      (622, 176, 650, 158, 657, 141))
    a.poly(jaw + underside, "87cce8")
    a.poly(curve((655, 144), (637, 173, 568, 185, 522, 174),
                 (576, 190, 637, 176, 655, 144)), "5692d7")
    for i in range(6):
        a.line(curve((650-i*7, 144+i*2),
                     (627-i*7, 174-i*3, 571-i*6, 184-i*3, 511-i*3, 174-i*2)),
               "3466ad" if i % 2 else "4a81c1")
    a.line(jaw, "14255d", 2)
    a.line(underside, "b2f5ff")
    a.line(curve((621, 149), (635, 144, 647, 147, 654, 143)), "dcfff6", 2)
    a.line(curve((511, 160), (553, 168, 583, 139, 605, 144)), "295caa")
    # Brighter near flipper, tapering well beyond the belly.
    blade = curve((561, 155), (553, 163, 550, 177, 525, 189),
                  (511, 197, 483, 207, 468, 207),
                  (497, 192, 505, 167, 535, 154),
                  (542, 151, 548, 151, 557, 153))
    a.poly(blade, "102366")
    a.poly(curve((557, 155), (533, 163, 538, 178, 479, 204),
                 (497, 191, 511, 164, 535, 154), (551, 152)), "2556ab")
    a.poly(curve((541, 155), (520, 168, 511, 184, 488, 197),
                 (495, 193, 516, 161, 541, 155)), "2d8fca")
    a.line(curve((470, 207), (514, 200, 549, 180, 555, 168)), "8bdbf1")
    a.line(curve((470, 206), (500, 188, 508, 163, 535, 154)), "48bef2")
    for _ in range(860):
        x, y = rng.randrange(365, 655), rng.randrange(79, 199)
        if not a.img.getpixel((x, y))[3] or x > 575 and y > 139:
            continue
        r = rng.random()
        c = tone(a, x, y, rng.choice(["62ecff", "97e9fa", "52bde8"]), rng.uniform(.18, .78))
        if r < .11:
            a.oval(x, y, rng.choice([1, 2]), 1, c)
        else:
            a.box(x, y, 2 if r < .25 else 1, 1, c)
    for x, y in [(388, 94), (437, 136), (491, 131), (519, 117), (541, 139),
                 (571, 120), (589, 130), (624, 117), (517, 179)]:
        a.light(x, y, 5, "55efff", .44)
        spark(a, x, y, "ddffff", 1)
    a.line(curve((599, 145), (605, 141, 611, 139, 615, 140)), "488aca")
    a.oval(607, 144, 5, 4, "0b2052")
    a.oval(608, 144, 3, 3, "68cdec")
    a.oval(608, 143, 3, 3, "081637")
    a.box(609, 141, 2, 2, "fffcea")
    a.dot(606, 144, "99e3f2")
    a.line(curve((596, 148), (600, 151, 607, 151, 611, 149)), "476ab6")
    return a.crop(338, 62, 328, 151).save("ocean/whale")


def kelp(a, x, y, h, palette, drift=0):
    """Tapered leaves unfurl on alternate sides of a wandering stipe."""
    ink, blade, rim = palette
    sway = rng.uniform(0, 6)

    def stem(t):
        return (x + t*drift + h*.067*sin(7*t+sway), y-t*h)

    a.line([stem(i/32) for i in range(33)], ink, max(1, int(h*.015)))
    n = int(min(24, h/7))+2
    for i in range(n):
        t = i/n
        u, v = stem(t)
        d = (1 if i % 2 else -1)*rng.uniform(.06, .18)*h*(1-.48*t)
        length = rng.uniform(.08, .18)*h
        shape = curve((u, v), (u+d*.73, v-length*.4, u+d, v-length*.46, u+d, v-length),
                      (u+d*.87, v-length*.79, u+d*.16, v-length*.91, u, v))
        a.poly(shape, blade if rng.random() < .65 else ink)
        if rng.random() < .54:
            a.line(shape[:len(shape)//2], rim)
        if h > 120:
            a.line([(u, v), (u+d*.68, v-length*.62)], ink)


def coral(a, x, y, h, palette, levels=4):
    """Forked sea fans: branch thickness drops at each successive node."""
    ink, core, tip = palette

    def branch(u, v, length, angle, rank):
        w = max(1, round(length*.23))
        sign = rng.choice([-1, 1])
        b = u+length*.54*sin(angle+sign*.17), v-length*.54*cos(angle+sign*.17)
        p, q = u+length*sin(angle), v-length*cos(angle)
        a.line([(u, v), b, (p, q)], ink, w+1)
        a.line([(u, v), b, (p, q)], core, w)
        if rank > 0:
            for off in [rng.uniform(-.72, -.25), rng.uniform(.21, .65)]:
                branch(p, q, length*rng.uniform(.6, .88), angle*.65+off, rank-1)
            if rng.random() < .61:
                branch(*b, length*.56, angle*.4-sign*1.03, rank-1)
        else:
            a.line([b, (p, q)], tip, max(1, w-1))
            a.oval(p, q, 1, 1, tip if rng.random() < .72 else core)

    for i in [-1, 0, 1]:
        branch(x, y, h*rng.uniform(.27, .35), i*.87, levels)


def sponge(a, x, y, size, palette):
    for i in range(8):
        u = x + rng.randint(-size, size)
        h = int(size*rng.uniform(.55, 1.8))
        r = int(size*rng.uniform(.18, .35))
        slope = int((u-x)*.5)
        c, mid, light, lip = palette
        a.line([(u, y), (u+slope, y-h)], c, r*2+2)
        a.line([(u-1, y), (u+slope-1, y-h)], mid, r*2-1)
        a.line([(u-r//2, y), (u+slope-r//2, y-h)], light, max(1, r//2))
        a.oval(u+slope, y-h, r+1, r//2+1, lip)
        a.oval(u+slope, y-h, r-1, r//2, c)


def reef(a):
    # Silhouettes become less blue and more articulated closer to the viewer.
    for points, shadow, mid, edge, scale in [
        ([(0, 150), (148, 213), (209, 189), (340, 255), (431, 227), (477, 256),
          (597, 293), (709, 197), (739, 227), (799, 180)], "093570", "084e88", "0b6093", .88),
        ([(0, 185), (86, 239), (246, 273), (319, 259), (363, 298), (411, 317),
          (493, 286), (587, 323), (711, 259), (794, 228)], "0d245b", "0c366a", "0a4576", .93),
        ([(0, 228), (122, 283), (217, 336), (294, 325), (449, 355), (587, 354),
          (685, 289), (726, 292), (799, 232)], "101449", "142461", "163776", 1.4),
    ]:
        top = terrain(points, scale)
        for _ in range(97):
            x = rng.randrange(W)
            h = rng.randint(7, 36)+int(39*(abs(x-450)/444)**2)
            kelp(a, x, top[x]+6, h, (mid, mid, mid), rng.randint(-15, 15))
        for _ in range(37):
            x = rng.randrange(W)
            coral(a, x, top[x]+3, rng.randint(15, 34), (mid, mid, mid), 2)
        rock = mix(shadow, mid, np.exp(-np.maximum(0, Y-top)/18))
        rock = mix(rock, edge, ((Y-top<9) & (noise(5, 9) > .45))*.54)
        a.paste(Art.pixels(rock, Y >= top))
    # A shallow pool of lamplight and stepping stones on the rippled sand.
    sand = terrain([(0, 390), (230, 366), (383, 339), (519, 320),
                    (631, 324), (701, 339), (800, 374)], .42)
    grit = noise(18, 1.4)*.71 + noise(3, 1)*.35 + noise(31, 4)*.4
    layer = ramp([(309, "152365"), (350, "224779"), (390, "1d3471"), (466, "0f1240")])
    layer += np.rint(grit*1.1)[..., None]*5
    lit = glow(555, 339, 108, 26) + glow(525, 372, 87, 50)*.58
    layer = mix(layer, "fe8c68", lit*(.55+grit*.15))
    layer = mix(layer, "fcd69a", lit*(grit>1.44)*.84)
    a.paste(Art.pixels(layer, Y >= sand))
    for i in range(40):
        x = rng.randint(466, 594)
        y = rng.randint(341, 421)
        w = rng.randrange(5, 18)
        if abs(x - (555-.57*(y-340))) > (6+(y-322)*.66):
            continue
        a.oval(x, y+2, w, 3, "372855")
        a.oval(x, y, w, 2, tone(a, x-w, y, "ffab7b", .45))
        a.box(x-w//2, y-2, w, 1, "e79077")
    for _ in range(330):
        x, y = rng.randrange(200, 718), rng.randrange(331, 422)
        if y < sand[x]:
            continue
        a.box(x, y, rng.randint(1, 3), 1, rng.choice(["58baca", "243469", "423675", "8272ba"]))
    return a


GLYPHS = {
    "A": [14, 17, 17, 31, 17, 17, 17],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 25, 21, 19, 19, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "4": [18, 18, 18, 31, 2, 2, 2],
}


def lettering(a, x, y, word, c, size=1, bold=0, spacing=1):
    for letter in word:
        for j, row in enumerate(GLYPHS.get(letter, [])):
            for i in range(5):
                if row & (16 >> i):
                    a.box(x+i*size, y+j*size, size+bold, size, c)
        x += 5*size + spacing + bold


def envelope(a, x, y, w, h, ink, paper):
    a.box(x-w-1, y-h-1, 2*w+3, 2*h+3, ink)
    a.box(x-w, y-h, w*2+1, h*2+1, paper)
    a.line([(x-w, y+h), (x, y), (x+w, y+h)], "f5a167")
    a.line([(x-w, y-h), (x, y+2), (x+w, y-h)], ink, 2 if w > 9 else 1)
    a.box(x-1, y+1, 3, 3, "df3748")


def mail():
    # Both frames have the same lower corners, so the flap opens in place.
    a = Art(48, 24)
    envelope(a, 12, 15, 9, 6, "9a4355", "fff3bc")
    a.line([(2, 9), (2, 21), (22, 21)], "eca17b")
    a.poly([(26, 9), (36, 1), (46, 9), (46, 21), (26, 21)], "913e59")
    a.box(29, 3, 15, 14, "fff5ca")
    for y, w in [(6, 11), (8, 8), (10, 10)]:
        a.box(31, y, w, 1, "cc7662")
    a.poly([(26, 9), (36, 15), (46, 9), (46, 21), (26, 21)], "ffcb86")
    a.poly([(26, 21), (36, 13), (46, 21)], "ffefb8")
    a.line([(26, 9), (26, 21), (46, 21), (46, 9)], "ec905f")
    a.box(35, 14, 3, 3, "f5464b")
    return a.save("ocean/mail")


def jellyfish():
    # Two palettes in a single strip. Keep the veil translucent enough to
    # show the caustics behind it, and reserve white for the scalloped hem.
    strip = Art(176, 104)
    for i, (ink, glow_color, edge, light) in enumerate([
            ("712db8", "e45aff", "ffaadf", "ffebfd"),
            ("2164c3", "31e3ff", "60f6ff", "ddfff6")]):
        a = Art(88, 104)
        a.light(44, 30, 23, glow_color, .48)
        a.light(44, 45, 13, edge, .27, 26)
        for j in range(11):
            x = 44+(j-5)*3
            n = rng.randint(23, 58)
            for y in range(n):
                u = x + int(sin(y*.19+j*2.4)*(1.6+y*.06) + sin(.081*y)*y*.11)
                c = rng.choice([light, edge]) if j % 2 else glow_color
                a.box(u, 36+y, 2 if j in (3, 6, 7) and y < n*.68 else 1, 1,
                      (*bytes.fromhex(c), int((1-y/n*.86)*rng.uniform(142, 248))))
        a.oval(44, 35, 19, 6, (*bytes.fromhex(ink), 206))
        for j in range(6):
            a.oval(29+j*6, 38, 3, 3, (*bytes.fromhex(edge), 170))
        for j in range(23):
            width = round(20*(1-((22-j)/22)**2)**.5)
            for u in range(-width, width+1):
                t = abs(u)/max(1, width)
                c = lerp(ink, edge, .23+.7*t**3+.63*(1-j/22)**2)
                a.dot(44+u, 14+j, (*c, 126+int(90*t)))
        for k in [-20, -14, -8, 1, 8, 15, 20]:
            a.line(curve((44, 14), (44+k*.59, 15, 44+k, 19, 44+k, 36)),
                   (*bytes.fromhex(edge), 203))
        a.light(44, 30, 7, light, .7, 9)
        for j in range(6):
            x = 24+7*j
            a.arc(x, 35, x+6, 35, 3, light)
            a.dot(x+3, 34, light)
        for _ in range(38):
            x, y = rng.randrange(-16, 17), rng.randint(17, 33)
            if x*x+(y-34)**2 < 313:
                a.dot(44+x, y, light)
        a.line(curve((25, 28), (30, 14, 39, 10, 53, 16)), light)
        a.line(curve((34, 19), (37, 16, 41, 16, 44, 16)), light, 2)
        strip.paste(a, i*88, 0)
    return strip.save("ocean/jelly")


def lamp(a, x, y):
    a.light(x, y, 18, "fb7229", .48)
    a.box(x-4, y-6, 9, 13, "512441")
    a.box(x-3, y-5, 7, 10, "ff8533")
    a.box(x-2, y-4, 5, 8, "ffefa1")
    a.box(x-5, y-7, 11, 2, "994046")
    a.box(x-4, y-7, 8, 1, "f79149")
    a.light(x, y, 5, "ffcc48", .67)
    a.box(x-1, y-3, 3, 6, "fffdd0")


def post_office():
    a = Art()
    ink = "27163b"
    teal = "173252"
    gold = "ffca6d"
    # The post office is cradled in a thicket of deeper, cooler coral.
    for x, h in [(334, 65), (390, 44), (412, 56), (439, 44), (651, 60), (699, 66), (717, 88)]:
        kelp(a, x, 329, h, ("0d225d", "16478b", "1475ab"), rng.randint(-14, 14))
    coral(a, 442, 324, 72, ("322477", "623fa5", "a054c6"))
    coral(a, 695, 322, 73, ("292379", "78357d", "f0629c"))
    a.light(549, 291, 107, "ef5253", .23, 81)
    a.light(501, 310, 50, "ff8244", .28)
    a.light(622, 298, 47, "fe6b38", .37)
    # Copper vent stack and striped pressure cap. Bubbles leave its tip.
    a.box(608, 206, 16, 47, ink)
    a.box(610, 208, 12, 38, "bc3942")
    for y in (211, 222):
        a.box(610, y, 12, 5, "ffda9c")
        a.box(618, y, 4, 5, "c57067")
    a.box(610, 207, 2, 25, "ff8861")
    a.box(606, 204, 20, 6, ink)
    a.box(606, 204, 20, 2, "55bdcc")
    a.box(607, 207, 17, 1, "bd676b")
    # Receding right wall of the mailroom, its two tall lit windows.
    a.poly([(598, 266), (646, 251), (646, 326), (598, 337)], ink)
    a.poly([(601, 271), (642, 261), (642, 324), (601, 333)], "803248")
    for y in range(273, 335, 5):
        a.line([(601, y), (641, y-9)], "a34a4f")
    for x, y in [(614, 296), (631, 292)]:
        a.box(x-7, y-15, 14, 34, ink)
        a.box(x-6, y-13, 12, 30, "e0643d")
        a.box(x-5, y-10, 10, 24, "ffc452")
        a.box(x-4, y-10, 7, 15, "ffea82")
        a.box(x, y-11, 1, 26, "a23536")
        a.box(x-6, y-4, 12, 2, "9d373a")
        a.box(x-8, y+15, 16, 3, teal)
        a.light(x, y, 14, "ff9536", .33)
    a.line([(602, 333), (645, 324)], "d26450", 2)
    # Warm brick facade, with carved ribs and brass corner posts.
    a.poly([(498, 269), (549, 217), (604, 267), (604, 337), (498, 337)], ink)
    a.poly([(502, 267), (549, 224), (600, 265), (600, 333), (502, 333)], "b84b3c")
    a.box(508, 269, 87, 56, "eb7345")
    for y in range(270, 332, 5):
        for x in range(503+(y % 2)*3, 591, 8):
            a.box(x, y, 7, 4, rng.choice(["d2593c", "c4483f", "db6c39", "e88049"]))
    for x in (501, 594):
        a.box(x, 269, 6, 63, "75223c")
        a.box(x, 269, 2, 63, "ffc673")
    a.box(498, 326, 104, 10, ink)
    a.box(497, 326, 107, 2, "dc6b41")
    # Rows of glazed, fish-scale roof tiles.
    a.poly([(547, 216), (601, 212), (661, 261), (606, 274), (548, 227)], ink)
    for i in range(8):
        for j in range(6):
            x, y = 552+7*i+8*j+(i % 2)*3, 218+6*i-j
            c = rng.choice(["b22f4d", "9d2d4f", "c7384c", "9c3051"])
            a.poly([(x-4, y), (x+4, y-1), (x+12, y+6), (x+5, y+7)], c)
            a.line([(x, y+3), (x+5, y+7), (x+11, y+6)], rng.choice(["ee6450", "c94a53"]))
            a.box(x, y, 4, 1, "eb7164")
    a.line([(549, 218), (600, 213), (656, 258)], "6a2846", 4)
    a.line([(549, 216), (600, 211), (656, 256)], "fd8f67", 2)
    a.line([(550, 215), (600, 210), (614, 222)], "97ebda")
    a.line([(603, 272), (657, 261)], ink, 8)
    a.line([(603, 271), (657, 260)], "e76a4f", 2)
    # A gable like a folded envelope, with a lit emblem set in enamel.
    a.poly([(487, 269), (548, 214), (612, 269), (609, 277),
            (550, 231), (492, 278)], ink)
    a.line([(489, 270), (548, 216), (610, 270)], "a33150", 6)
    a.line([(488, 267), (548, 214), (611, 267)], "ff8557", 3)
    a.line([(488, 266), (548, 212), (611, 265)], "8ce8e6")
    a.line([(501, 272), (549, 232), (597, 272)], "ffbc59", 2)
    a.poly([(507, 268), (549, 234), (592, 268)], "763047")
    for y in range(238, 266, 4):
        r = (y-234)*1.21
        a.box(549-r, y, r*2, 2, "9f3840")
    a.light(550, 253, 23, "ff9f2f", .7, 16)
    a.box(533, 243, 34, 22, "cb7139")
    a.box(534, 244, 32, 20, "ffcb5a")
    envelope(a, 550, 254, 13, 8, "bc3944", "ffffbd")
    a.box(498, 267, 105, 14, ink)
    a.box(499, 268, 103, 10, "15435d")
    a.box(499, 267, 104, 1, gold)
    a.box(499, 279, 104, 2, "feaa53")
    for x in (506, 587):
        a.box(x, 273, 9, 1, "e7aa62")
        spark(a, x+4, 273, "fff3a0", 1)
    lettering(a, 534, 270, "POST", "fff1a2", 1, 1, 2)
    # The little arched windows hold books, bottles and parcel silhouettes.
    for x in (518, 582):
        for w, c in [(13, ink), (11, "af4437"), (10, "ffb43d"), (8, "ffec81")]:
            a.oval(x, 296, w, w, c)
            a.box(x-w, 296, 2*w+1, w+13, c)
        a.box(x-10, 305, 21, 13, "ffb433")
        for u in range(x-9, x+8, 4):
            a.box(u, 317-rng.randint(5, 9), 3, 9, rng.choice(["bd5634", "ce6834", "8f3736"]))
        a.box(x-1, 286, 2, 34, "812136")
        a.box(x-9, 296, 19, 2, "993033")
        a.box(x-9, 305, 19, 2, "9f2c38")
        a.box(x-13, 319, 27, 4, teal)
        a.box(x-13, 319, 27, 1, gold)
        a.light(x, 302, 21, "ff9c29", .34)
        a.light(x, 296, 8, "fff480", .47, 14)
    # Door frame and round cabin glass.
    for w, c in [(17, ink), (15, "ffd053"), (13, "883242"), (11, teal)]:
        a.oval(550, 299, w, w, c)
        a.box(550-w, 299, 2*w+1, 34, c)
    for x in range(540, 562, 4):
        a.box(x, 296, 2, 36, "20556b")
    for r, c in [(10, ink), (9, "ffd562"), (8, "ae3f38"), (7, "ffb233"), (5, "fff19d")]:
        a.oval(550, 299, r, r, c)
    a.box(549, 292, 2, 15, "91353d")
    a.box(543, 298, 15, 2, "91353d")
    a.box(544, 312, 13, 4, "ce6a3e")
    a.box(545, 313, 11, 1, "64253d")
    a.oval(559, 317, 1, 1, gold)
    a.light(550, 301, 12, "ffb03e", .38)
    for i in range(3):
        a.box(529-i*4, 333+3*i, 43+i*8, 4, ink)
        a.box(529-i*4, 333+3*i, 43+i*8, 1, "f89e5c")
        a.box(530-i*4, 334+3*i, 41+i*8, 1, "b45547")
    for x in (532, 568):
        lamp(a, x, 294)
    # A string of old deck bulbs reaches out to a mooring lamp.
    a.box(448, 269, 4, 72, teal)
    a.box(449, 270, 1, 68, "864463")
    a.arc(450, 272, 495, 269, 9, ink)
    for i in range(1, 6):
        t = i/6
        x, y = round(450+45*t), round(272-3*t+36*t*(1-t))
        a.box(x-1, y, 3, 4, "ab4949")
        a.light(x, y+3, 6, "ff7d2f", .67)
        a.box(x, y+2, 2, 3, "fff8a0")
    lamp(a, 450, 264)
    # A scarlet pillar box with a wide slot and a white enamel badge.
    a.light(486, 310, 22, "ff7439", .49)
    a.oval(486, 341, 16, 3, "442245")
    a.box(478, 312, 17, 27, ink)
    a.box(480, 315, 12, 24, "a12b46")
    a.box(481, 316, 5, 22, "e73a38")
    a.oval(486, 303, 13, 12, ink)
    a.oval(486, 303, 11, 10, "ff4934")
    a.box(473, 301, 27, 25, ink)
    a.box(475, 300, 23, 24, "c52141")
    a.box(476, 298, 16, 24, "f5372f")
    a.box(478, 296, 5, 24, "ff6c37")
    a.box(472, 299, 29, 3, "982039")
    a.box(473, 299, 26, 1, gold)
    a.box(478, 304, 17, 5, gold)
    a.box(479, 305, 15, 3, ink)
    envelope(a, 486, 316, 6, 4, "bd2b3a", "ffefae")
    a.box(475, 322, 22, 1, "ff9a57")
    a.box(475, 337, 23, 4, "5d2648")
    a.box(476, 337, 21, 1, "f9873c")
    for x, y in [(612, 328), (627, 327), (620, 319)]:
        a.box(x-1, y-1, 15, 11, ink)
        a.box(x, y, 13, 9, "c6714e")
        a.box(x+5, y, 2, 9, "874144")
        a.box(x, y, 13, 1, gold)
        a.box(x+9, y+2, 3, 2, "ffdf90")
    a.light(549, 294, 79, "fe7d22", .17, 52)
    return a.save("ocean/post")


def starfish(a, x, y, size):
    for i in range(5):
        angle = 2*pi*i/5+.6
        c, s = cos(angle), sin(angle)*.8
        a.poly([(x-size*.3*s, y+size*.3*c), (x+size*c, y+size*s),
                (x+size*.3*s, y-size*.3*c), (x, y)], "fb584f")
        for j in [.3, .59]:
            a.dot(x+c*j*size, y+s*j*size, "ffd37d")
    a.oval(x, y, 1, 1, "ffb34e")


def framing_reef():
    a = Art()
    dark = "090e32"
    seaweed = ("0a1844", "0a3c68", "088091")
    night = ("090d2b", "0a133e", "172961")
    lilac = ("341858", "7435a6", "b355ec")
    rose = ("5e1f64", "bb3278", "ff7296")
    red = ("8a2851", "e3475f", "ffac7e")
    mint = ("112e5b", "0d879b", "4be7d1")
    for x, h, drift in [(28, 246, 38), (93, 135, 50), (178, 91, -20),
                        (287, 83, 22), (376, 75, -26), (431, 50, -7),
                        (688, 112, 1), (735, 151, 25), (793, 279, -35)]:
        kelp(a, x, 365, h, seaweed, drift)
    edge = terrain([(0, 225), (86, 310), (142, 330), (270, 364), (328, 342),
                    (402, 349), (455, 339), (487, 370), (519, 417), (575, 390),
                    (661, 340), (734, 313), (799, 219)], .67)
    a.poly([*enumerate(edge), (800, 480), (0, 480)], "102051")
    for _ in range(390):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(0, 29)
        w = rng.randint(3, 22)
        a.oval(x, y, w, max(3, w//2), rng.choice(["132561", "142562", "0c1b4a"]))
        for i in range(6):
            a.oval(x+rng.randint(-w, w), y-w//2+rng.randint(-3, 4),
                   rng.randint(1, 5), 2, rng.choice(["244388", "237ca1", "324f96", "172e68"]))
    # Stacked shelf corals, backed by fans and clusters of vase sponges.
    for x, y, h, palette in [
        (24, 260, 101, lilac), (111, 331, 61, rose), (194, 361, 64, lilac),
        (243, 352, 27, mint), (309, 352, 81, lilac), (365, 368, 49, rose),
        (405, 359, 75, red), (459, 357, 32, mint), (615, 374, 33, lilac),
        (679, 353, 74, red), (713, 336, 45, lilac), (755, 299, 93, rose),
    ]:
        coral(a, x, y, h, palette, 3 if h < 55 else 4)
    for x, y, size in [(43, 286, 31), (180, 361, 21), (343, 364, 29),
                       (434, 354, 20), (685, 347, 30), (735, 336, 22)]:
        for _ in range(13):
            w = rng.randint(4, size)
            u, v = x+rng.randrange(-size, size), y+rng.randrange(-size, size//2)
            a.oval(u, v, w, w//3+2, "0b2453")
            a.oval(u, v-2, w, w//4+1, "157ea2")
            a.oval(u, v-3, w-3, max(1, w//5), "0d4c83")
            a.arc(u-w+1, v-2, u+w-1, v-2, -w*.26, "3fc7c0")
    for x, y, s, colors in [
        (107, 353, 21, ("43225e", "7a368d", "b949af", "fb729e")),
        (307, 370, 17, ("53245a", "cf3677", "fb686b", "ffb35c")),
        (448, 369, 17, ("301c63", "7939ae", "b257de", "ff8aca")),
        (632, 367, 16, ("271d57", "0b778e", "29bbad", "53e5c5")),
        (714, 346, 18, ("531857", "ba3168", "fb6255", "ffb669")),
    ]:
        sponge(a, x, y, s, colors)
    for x, y in [(354, 368), (410, 344), (466, 361), (609, 370),
                 (651, 347), (690, 303), (729, 319)]:
        starfish(a, x, y, rng.randint(6, 11))
    # Dark close kelp frames the open water like the edges of a grotto.
    edge = terrain([(0, 271), (104, 332), (144, 369), (317, 388), (398, 363),
                    (436, 389), (494, 410), (526, 439), (565, 404), (688, 357),
                    (734, 350), (799, 271)], .86)
    a.poly([*enumerate(edge), (800, H), (0, H)], dark)
    for _ in range(395):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(0, 39)
        r = rng.randint(6, 25)
        a.oval(x, y, r, r//2, rng.choice(["0f1240", "111645", dark]))
        for _ in range(6):
            u, v = x+rng.randint(-r, r), y+rng.randint(-7, 5)
            a.box(u, v, rng.randint(2, 7), rng.randint(1, 3), rng.choice(["182461", "21184f"]))
    for _ in range(124):
        x = rng.randrange(W)
        kelp(a, x, edge[x]+23, rng.randint(16, 62), night, rng.randint(-20, 20))
    for x, y, h, drift in [(16, 313, 299, 0), (45, 340, 168, 16),
                           (771, 319, 174, -29), (794, 293, 242, -9)]:
        kelp(a, x, y, h, night, drift)
    for _ in range(65):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(52, 104)
        coral(a, x, y, rng.randint(19, 65), ("0a1033", "131542", "1c2150"), 2)
    for _ in range(1800):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(-10, 93)
        u = rng.randrange(3, 7)
        a.line([(x, y), (x+u, y-2)], rng.choice(["151945", "111438", "0a0d2b"]), 2)
    for _ in range(88):
        x = rng.randrange(W)
        y = edge[x]-rng.randint(-8, 29)
        c = rng.choice(["4cece2", "ff9ca8", "ffb777", "ab9bff"])
        a.light(x, y, 6, c, .38)
        a.oval(x, y, 1, 1, c)
        a.dot(x, y-1, "fff0cf")
    return a.save("ocean/reef")


def ocean():
    rng.seed(829)
    np.random.seed(269)
    a = reef(rays()).save("ocean/sky")
    a.paste(whale(), 338, 56)
    a.paste(post_office())
    jelly = jellyfish()
    for x, y, size, color in [(389, 214, 1.1, 0), (346, 176, .55, 1), (316, 211, .38, 0),
                              (647, 197, .53, 0), (696, 174, .91, 1), (108, 143, .78, 1),
                              (257, 294, .57, 1), (140, 114, .41, 0)]:
        im = jelly.crop(88*color, 0, 88, 104).img.resize(
            (round(size*88), round(size*104)), Image.Resampling.NEAREST)
        a.paste(Art(image=im), x-44*size, y-28*size)
    letter = mail().crop(0, 0, 24, 24).img
    for x, y, angle in [(465, 230, 14), (332, 260, -24), (688, 234, -12)]:
        a.light(x, y, 9, "ffc26b", .42)
        a.paste(Art(image=letter.rotate(angle, Image.Resampling.NEAREST)), x-12, y-15)
    for x, y, h in [(417, 282, 131), (526, 213, 36), (619, 203, 36), (717, 254, 65)]:
        for _ in range(13):
            u, v = x+rng.randint(-10, 11), y-rng.randint(0, h)
            r = rng.choice([1, 1, 2, 3])
            a.pen.ellipse((u-r, v-r, u+r, v+r), outline=tone(a, u, v, "92faff", .56))
            a.dot(u-1, v-r, "dbffff")
    a.paste(framing_reef())
    preview("ocean", a, [(447, 188, 194), (463, 2, 206)])
    return a


EARTH = (548, 136)
TILE = 120


def deep_space():
    # The Milky Way runs diagonally behind the Earth. Negative dark lanes
    # between its bands keep even the brightest star clouds transparent.
    field = ramp([(0, "03051e"), (96, "080a25"), (184, "131441"),
                  (223, "292461"), (260, "7067b0"), (290, "9488c3")])
    dust = noise(45)*.5 + noise(20, 10)*.52 + noise(6, 4)*.32 + noise(2)*.22
    spine = (X + Y*2.13 - 604 + dust*24)/97
    thick = np.exp(-spine**2)
    band = np.exp(-((spine-.62)/.32)**2)
    field += (thick*(.77+dust*.63).clip(.17, 1.4))[..., None]*rgb("24275c")
    field += (band*(.73+dust*.51).clip(.1, 1.4))[..., None]*rgb("352c52")
    field += (glow(425, 96, 200, 102)*(1+dust*.24))[..., None]*rgb("12043c")
    field += glow(398, 253, 166, 49)[..., None]*rgb("734574")
    field += glow(419, 254, 66, 20)[..., None]*rgb("ee9754")
    field += glow(703, 129, 174, 113)[..., None]*rgb("100747")
    field += (noise(19, 13)*.92)[..., None]
    a = Art.pixels(field)
    stars(a, 2580, 218, ["8b90d8", "626ab0", "5769b5", "e9ddff", "91bce4", "f1bbef"])
    for _ in range(4012):
        y = rng.randrange(262)
        x = round(rng.gauss(604-y*2.13, rng.choice([52, 66, 129])))
        if 0 <= x < W:
            a.dot(x, y, tone(a, x, y, rng.choice(["fffaff", "acd4ff", "e6c0fc"]),
                             rng.uniform(.12, .64)))
    for x, y, r in [(162, 65, 2), (254, 138, 3), (341, 118, 2), (405, 63, 3),
                    (464, 173, 2), (620, 49, 2), (681, 102, 3), (734, 195, 2)]:
        a.light(x, y, r*4, "8dbbff", .48)
        spark(a, x, y, "e0eeff", r)
    # Diffraction at the edge of Earth's atmosphere.
    x, y = EARTH
    circle = np.hypot(X-x, Y-y)
    halo = np.exp(-((circle-58)/12)**2)*.46 + np.exp(-((circle-58)/32)**2)*.34
    strength = halo*(.66+.54*glow(x-48, y-23, 78))
    colors = mix(np.asarray(a.img)[:, :, :3], "3088ff", strength)
    colors = mix(colors, "bbefff", np.exp(-((circle-58)/3.8)**2)*.7)
    return Art.pixels(colors).save("moon/sky")


def world_map():
    """Hand-plotted coastlines in longitude/latitude, then roughen the edges."""
    globe = Art(720, 360)
    for land in [
        # Africa, Arabia and Madagascar.
        [(-17, 16), (-12, 28), (-5, 36), (11, 37), (13, 32), (20, 31), (31, 32),
         (35, 23), (44, 11), (51, 12), (49, 5), (42, 0), (40, -13), (33, -19),
         (35, -25), (27, -34), (19, -35), (12, -18), (13, -10), (8, 4), (-7, 5)],
        [(34, 29), (49, 29), (50, 24), (57, 26), (60, 20), (46, 13), (42, 16)],
        [(43, -23), (46, -25), (50, -16), (49, -12), (44, -15)],
        # Eurasia, Japan, the islands of SE Asia and Australia.
        [(-9, 37), (-8, 44), (-1, 44), (-5, 49), (9, 54), (9, 58), (22, 55),
         (33, 62), (24, 69), (51, 70), (62, 66), (68, 71), (82, 72), (109, 77),
         (132, 71), (150, 72), (180, 68), (164, 59), (160, 51), (156, 51), (158, 62),
         (140, 57), (144, 48), (131, 42), (129, 33), (126, 35), (125, 40), (119, 38),
         (122, 31), (117, 23), (109, 21), (107, 16), (109, 12), (104, 10), (99, 16),
         (102, 2), (98, 6), (92, 22), (88, 22), (81, 16), (78, 7), (76, 9), (70, 21),
         (61, 25), (49, 26), (42, 33), (34, 31), (36, 36), (27, 37), (27, 41),
         (18, 43), (25, 37), (22, 36), (12, 45), (16, 38), (13, 37), (8, 44),
         (3, 42), (0, 36)],
        [(6, 57), (5, 61), (20, 71), (30, 71), (21, 62), (17, 56), (14, 55)],
        [(-5, 50), (2, 51), (-2, 59), (-5, 59), (-6, 55)],
        [(-11, 52), (-6, 51), (-6, 55), (-10, 55)],
        [(130, 31), (136, 35), (139, 36), (141, 43), (145, 45), (142, 37), (140, 35)],
        [(95, 5), (110, -6), (116, -8), (111, -9), (103, -6)],
        [(108, 2), (117, 6), (119, 1), (115, -5), (110, -3)],
        [(121, 18), (124, 14), (127, 6), (123, 8)],
        [(132, 0), (145, -4), (151, -10), (142, -8), (139, -5)],
        [(113, -22), (122, -17), (131, -12), (136, -11), (139, -16), (142, -11),
         (153, -26), (151, -35), (144, -39), (136, -33), (133, -31), (117, -35)],
        [(166, -46), (172, -44), (179, -37), (175, -35), (174, -41)],
        # The Americas, the Canadian archipelago and Greenland.
        [(-168, 65), (-163, 70), (-141, 70), (-130, 67), (-110, 69), (-94, 73),
         (-79, 62), (-86, 58), (-91, 53), (-83, 51), (-75, 54), (-69, 61), (-60, 54),
         (-53, 50), (-64, 46), (-72, 42), (-76, 36), (-81, 31), (-80, 25), (-84, 29),
         (-96, 28), (-96, 19), (-87, 22), (-85, 12), (-77, 8), (-79, 6), (-93, 14),
         (-106, 19), (-111, 28), (-115, 30), (-124, 41), (-124, 52), (-141, 60),
         (-152, 58), (-163, 56), (-159, 61)],
        [(-119, 76), (-110, 78), (-104, 74), (-109, 71)],
        [(-93, 78), (-78, 83), (-65, 81), (-61, 74), (-72, 66), (-87, 71)],
        [(-73, 78), (-50, 82), (-20, 82), (-13, 74), (-22, 70), (-42, 60),
         (-49, 61), (-55, 69)],
        [(-81, 7), (-73, 12), (-60, 9), (-50, 3), (-48, -1), (-35, -6), (-39, -17),
         (-41, -23), (-49, -30), (-59, -36), (-65, -47), (-66, -55), (-73, -51),
         (-74, -42), (-71, -30), (-70, -19), (-76, -13), (-81, -5)],
        [(-85, 23), (-78, 22), (-74, 19), (-83, 21)],
    ]:
        globe.poly([((x+180)*2, (90-y)*2) for x, y in land], "ffffff")
    v, u = np.indices((360, 720), dtype="f")
    shape = v.shape
    x = np.rint(u+noise(2, shape=shape)*1.8 + noise(6, shape=shape)*1.6).astype(int) % 720
    y = np.rint(v+noise(2, shape=shape)*1.56).astype(int) % 360
    continents = np.asarray(globe.img)[y, x, 3] > 0
    lat = np.abs(90-v*.5)
    ridges = noise(6, shape=shape)*.77 + noise(2, shape=shape)*.49
    coast = (np.roll(continents, 2, axis=1) | np.roll(continents, -3, axis=0))
    # 0-2: oceans, 3-5: forest/plateau/desert, 6: ice. The little lights
    # become visible only on the unlit side of the globe.
    types = np.where(ridges > .5, 1, 0)
    types[coast] = 2
    types[continents] = 3
    types[continents & (ridges > .23)] = 4
    types[continents & (np.abs(lat-25)+ridges*3 < 8)] = 5
    types[((lat+ridges*5 > 58) & continents) | (lat+ridges*4 > 72)] = 6
    towns = (continents & (lat < 58) & (noise(1, shape=shape) > 1.73))
    return types, towns


def cloud_bands():
    v, u = np.indices((360, 720), dtype="f")
    # Twist latitude bands around two tropical cyclones and a polar low.
    for x, y, radius, rotation in [(233, 135, 45, 3), (512, 215, 49, -3.5),
                                   (400, 78, 62, 3.4), (668, 152, 33, -3)]:
        dx, dy = u-x, v-y
        angle = rotation*np.exp(-(dx*dx+dy*dy)/radius**2)
        u = x+dx*np.cos(angle)-dy*np.sin(angle)
        v = y+dx*np.sin(angle)+dy*np.cos(angle)
    u = np.rint(u).astype(int) % 720
    v = np.rint(v+8*np.sin(u*.049)+6*np.sin(u*.036+v*.084)).astype(int) % 360
    field = noise(37, 9, u.shape)*.74 + noise(12, 3.6, u.shape)*.47 + noise(3, 2, u.shape)*.23
    return np.digitize(field[v, u], [.44, .79, 1.12])


def globe():
    """Project a tilted, rotating sphere, not a flat disc rotating in the sky.

    Bake one revolution into a compact indexed sprite sheet. Drawing any
    frame costs one blit; a periodic drift lets the clouds move independently.
    """
    land, towns = world_map()
    clouds = cloud_bands()
    y, x = np.indices((TILE, TILE), dtype="f")
    x, y = (x-59.5)/58.5, (59.5-y)/58.5
    z = np.sqrt((1-x*x-y*y).clip(0, 1))
    tilt = .31
    north = y*cos(tilt)+x*sin(tilt)
    east = x*cos(tilt)-y*sin(tilt)
    latitude = ((.5-np.arcsin(north.clip(-1, 1))/pi)*360).astype(int) % 360
    longitude = ((.5+np.arctan2(east, z)/(2*pi))*720).astype(int) + 69
    sun = -.69*x + .39*y + .6*z
    shade = (np.clip((sun+.34)/1.23, 0, 1)*10).round().astype(int)
    palette = [(0, 0, 0)]
    for night, noon in [
        ("0a1451", "1762db"), ("111b63", "1986e8"), ("0d2764", "21d8ef"),
        ("0d215d", "239ba7"), ("141e65", "52c7ae"), ("1b2455", "9bd1a3"),
        ("253982", "d0f8ff"), ("192d78", "65baff"), ("253b8c", "bcefff"),
        ("3b4d96", "efffff"), ("1e63bb", "9effff"),
    ]:
        for i in range(11):
            palette.append(lerp(night, noon, (i/10)**.91))
    palette.extend([(255, 216, 120), (215, 255, 255), (108, 180, 255)])
    atlas = np.zeros((16*TILE, 16*TILE), np.uint8)
    for frame in range(256):
        u = (longitude-round(frame*720/256)) % 720
        vapor = clouds[latitude, (u-round(18*sin(frame*pi/128))) % 720]
        body = land[latitude, u]
        kind = np.where(vapor > 0, vapor+6, body)
        kind[z < .29] = 10
        pixels = 1 + shade+11*kind
        pixels[(sun < -.04) & towns[latitude, u] & (z > .24) & (vapor < 2)] = 122
        pixels[z < .18] = np.where(sun[z < .18] > -.15, 123, 124)
        pixels[z == 0] = 0
        i, j = frame % 16*TILE, frame//16*TILE
        atlas[j:j+TILE, i:i+TILE] = pixels
    sheet = Image.fromarray(atlas)
    sheet.putpalette(np.asarray(palette, dtype=np.uint8).tobytes())
    sheet.info["transparency"] = 0
    sheet.save(OUT / "moon/earth.png", optimize=True)
    return Art(image=sheet.crop((0, 0, TILE, TILE)).convert("RGBA"))


def dish(a, x, y, r, ink, body, rim):
    """A parabolic radio dish tilted up and to the left."""
    a.line([(x-r*.5, y+r), (x, y), (x+r*.4, y+r)], ink, max(2, r//5))
    a.line([(x+r*.39, y+r), (x, y), (x-r*.5, y+r)], body, 1)
    a.box(x-r//2-1, y+r, r+3, 3, ink)
    a.line([(x-r, y-r*.1), (x-r*.7, y-r*1.2), (x+r*.6, y-r)], rim)
    a.line([(x, y), (x-r*.7, y-r*1.2)], ink, 2)
    a.oval(x-r*.7, y-r*1.2, max(1, r//7), max(1, r//7), rim)
    arc = curve((x-r, y-r*.08), (x, y+r*.52, x+r*.85, y+r*.14, x+r*.6, y-r))
    a.poly(arc, ink)
    a.line(arc, body, 2)
    a.line([arc[0], arc[-1]], rim, max(1, r//8))
    a.line([(x-r*.43, y-r*.35), (x-r*.17, y+r*.13)], body)


def ranges():
    a = Art()
    for n, (points, palette) in enumerate([
        ([(0, 202), (66, 222), (128, 210), (199, 240), (252, 221), (275, 231),
          (305, 198), (367, 232), (402, 248), (453, 224), (498, 236), (658, 221),
          (726, 181), (761, 201), (803, 173)], ("332e69", "5c5792", "8984bc", "b5a6e3")),
        ([(0, 179), (42, 194), (102, 238), (197, 249), (302, 234), (361, 258),
          (393, 245), (426, 249), (469, 238), (521, 225), (679, 241), (736, 222),
          (779, 188), (809, 188)], ("1c1e4e", "343572", "65699a", "969ace")),
        ([(0, 221), (104, 251), (179, 237), (265, 260), (379, 270), (449, 257),
          (551, 262), (642, 257), (732, 240), (803, 219)], ("121439", "252657", "475088", "787fc4")),
    ]):
        ridge = terrain(points, [.76, .56, .49][n])
        depth = np.maximum(0, Y-ridge)
        # Broken facets lit by a small glow below the distant rim.
        slope = np.interp(X + np.sign(411-X)*(depth*.87+3), np.arange(W), ridge)
        light = (slope-ridge)*.24 - depth*.046
        light += noise(8, 13)*.63+noise(2, 2)*.45
        idx = np.digitize(light, [-.66, .49, 1.43])
        colors = np.array([rgb(c) for c in palette])[idx]
        colors = mix(colors, "f0909a", glow(411, 244, 140, 57)*(.65-n*.24))
        colors = mix(colors, "ffe9ae", (depth < 2)*glow(408, 244, 103, 41))
        a.paste(Art.pixels(colors, Y >= ridge))
    # A lonely radio astronomy station on another rise of the plain.
    for x, y, r in [(108, 230, 18), (158, 244, 11), (190, 249, 7)]:
        dish(a, x, y, r, "181943", "444981", "a3b7f1")
        a.box(x-13, y+r, 27, 9, "151a42")
        for u in [x-5, x-2, x+4]:
            a.box(u, y+r+2, 2, 1, "f4827a")
    for _ in range(78):
        x = rng.randint(106, 480)
        y = rng.randint(257, 271)
        a.box(x, y, rng.randint(1, 3), 1, rng.choice(["6da7d8", "e58186", "9c89ac", "ffd99e"]))
    a.light(412, 247, 66, "f58175", .46, 13)
    a.light(416, 248, 29, "fff587", .53, 5)
    a.box(401, 248, 31, 1, "ffeca6")
    return a


def crater(a, x, y, w, h):
    # Broken rings: a sharp near lip, soft outer ejecta and a cold, deep
    # shadow cast from the left rim across the floor of each depression.
    h2, w2 = h*2, w*2
    v, u = np.indices((2*h2+1, 2*w2+1), dtype="f")
    grain = noise(3, 1.1, u.shape)
    u = (u-w2)/w
    v = (v-h2)/h
    r = np.hypot(u, v) + grain*.026
    base = a.img.getpixel((x, y))[:3]
    c = mix(base, "171939", np.clip(u*.75, 0, 1))
    c = mix(c, "b8baf5", (r < 1.18)*(.29-u*.29))
    c = mix(c, "111437", (r < 1.08)*(.5+u*.25))
    c = mix(c, "0b102f", (r < 1)*(.45+.26*r))
    c = mix(c, "a5ace5", (r < 1)*(r > .72)*(.11+u*.51))
    c = mix(c, "d5d8fd", (np.abs(r-1.04) < .066)*(.4-.35*u))
    c += (grain*5)[..., None]
    a.paste(Art.pixels(c, np.clip((1.45-r)*3.2, 0, 1)), x-w2, y-h2)


def rock(a, x, y, size, colors):
    ink, shadow, mid, rim = colors
    h = size*rng.uniform(.29, .84)
    left = x-size
    right = x+size
    ridge = [(left, y), (x-size*.64, y-h*(.68+.24*cos(y))), (x-size*.24, y-h),
             (x+size*(.32+.21*sin(x)), y-h*(.76+.22*sin(y))), (right, y)]
    a.poly([(left, y), (right, y+1), (right+size*2, y+h*.16),
            (right+size, y-h*.35), (x, y-h*.25)], ink)
    a.poly(ridge, shadow)
    a.poly([ridge[0], ridge[1], ridge[2], (x, y-h*.78), (x-size*.47, y)], mid)
    a.line(ridge[:3], rim)
    if size > 7:
        a.line([ridge[2], ridge[3]], mid, 2)
        a.line([(x+size*.1, y-h*.54), (x+size*.47, y-h*.7), (x+size*.7, y)], ink, 2)


def regolith():
    a = ranges()
    # Illuminated dust descends into the blue shadow at the rim of the scene.
    edge = terrain([(0, 254), (100, 249), (232, 268), (378, 271), (555, 263),
                    (724, 256), (803, 245)], .25)
    color = ramp([(242, "aba9d8"), (271, "807cb0"), (316, "575680"), (360, "434673"),
                  (411, "28294d"), (478, "141432")])
    grain = noise(25, 2.4)*.67 + noise(6, 1.4)*.6 + noise(1)*.36 + noise(47, 21)*.56
    color += grain.round()[..., None]*6
    color += (glow(417, 275, 162, 64)*(1+grain*.08))[..., None]*rgb("332231")
    a.paste(Art.pixels(color, Y >= edge))
    for _ in range(67):
        x, y = rng.randint(0, 799), rng.randint(274, 410)
        w = int((y-224)*rng.uniform(.022, .13))
        if x < 372 or x > 702 or y > 363:
            crater(a, x, y, w, max(1, w//5))
    for x, y, w, h in [
        (44, 294, 49, 6), (245, 284, 30, 4), (365, 285, 15, 3), (161, 317, 69, 12),
        (307, 331, 37, 7), (88, 369, 94, 19), (477, 385, 50, 11),
        (273, 419, 62, 16), (745, 285, 33, 5), (741, 356, 45, 9), (643, 398, 66, 16),
    ]:
        crater(a, x, y, w, h)
    # The freighter's double tread curves towards the airlock.
    for k in range(104):
        p = k/104
        x, y = 444-271*p, 338+78*p**2
        for side in [-1, 1]:
            u = x+(20*p+6)*side
            v = y+(9*p+5)*side
            a.box(u, v, 3, 3+round(2*p), "282743")
            a.box(u, v+3+round(2*p), 2, 1, "64628a")
    for _ in range(2030):
        x, y = rng.randint(1, 798), rng.randint(268, 467)
        if y <= edge[x]:
            continue
        c = tone(a, x, y, rng.choice(["f5d8df", "131436", "171935"]), rng.random()*.48)
        a.box(x, y, max(1, round((y-229)*rng.random()*.047)), 1, c)
    far = ("22204b", "31335d", "555887", "9d9ac0")
    for _ in range(265):
        x, y = rng.randrange(W), rng.randrange(265, 438)
        if edge[x] < y and not (363 < x < 716 and 306 < y < 377):
            rock(a, x, y, max(1, int((y-230)*rng.uniform(.011, .067))), far)
    # A feathered wedge of amber cast across the gouged, powdery surface.
    dust = np.asarray(a.img).copy()
    pool = glow(573, 340, 130, 31) + glow(572, 368, 87, 36)*.36
    pool += glow(462, 346, 61, 10)*.42
    path = (np.abs(X-581) < (Y-326)*.66+23) & (Y > 323)
    lamplight = pool * (.83+grain*.08+.4*path+.15*np.cos((X-563)/11))
    dust[:, :, :3] = (dust[:, :, :3]+lamplight[..., None]*rgb("bd531f")).clip(0, 255)
    a = Art(image=Image.fromarray(dust))
    for _ in range(210):
        x, y = rng.randint(426, 702), rng.randint(332, 382)
        a.box(x, y, rng.randint(1, 6), 1,
              tone(a, x, y, "ffcf76", rng.random()*.71*pool[y, x]))
    # Paired boot prints vanish across the regolith.
    for i in range(30):
        x = 582 - i*3 - sin(i*.29)*18 + 3*(i % 2)
        y = 341 + i*2.7 + 3*(i % 2)
        w = 2+i//13
        a.box(x, y, w, 2, "453148")
        a.box(x-1, y+2, w, 1, "c58485")
    return a.save("moon/ground")


def moon_rocks():
    a = Art()
    edge = terrain([(0, 319), (114, 393), (243, 442), (355, 432),
                    (500, 476), (685, 423), (739, 393), (799, 330)], 1.15)
    palette = ("0a0b23", "101334", "252850", "4a5180")
    a.poly([*enumerate(edge), (800, H), (0, H)], "0a0c26")
    for _ in range(167):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(0, 59)
        rock(a, x, y, rng.randint(5, 30), palette)
    for x, y, r in [(30, 352, 36), (68, 383, 24), (206, 422, 19),
                    (356, 409, 10), (719, 398, 23), (765, 377, 34)]:
        rock(a, x, y, r, palette)
    for _ in range(2000):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(-5, 80)
        a.box(x, y, rng.randint(1, 4), 1, rng.choice(["141835", "171f46", "2d3052"]))
    return a.save("moon/rocks")


def crescent(a, x, y, r, c, background):
    a.oval(x, y, r, r, c)
    a.oval(x+r*.42, y-r*.33, r*.84, r*.84, background)
    spark(a, x+round(r*.5), y-round(r*.4), c, max(1, r//4))


def roof(a):
    # Communications mast, signal cables and air recyclers.
    ink = "0b102d"
    a.line([(676, 240), (683, 154), (695, 240)], ink, 2)
    a.box(682, 130, 2, 94, "383c70")
    a.box(682, 130, 1, 78, "829ee2")
    for i in range(6):
        y = 162+i*9
        w = 2+i
        a.line([(683-w, y), (683+w, y+8), (683-w, y+8)], "64497b")
        a.line([(683-w, y+8), (683+w, y)], ink)
    for y, w in [(158, 12), (176, 9), (188, 16)]:
        a.box(683-w, y, w*2+1, 2, ink)
        a.box(683-w, y, w*2+1, 1, "9496c3")
        for dx in [-w+1, w-2]:
            a.box(683+dx, y-7, 3, 9, ink)
            a.box(683+dx, y-7, 1, 8, "7d78a3")
    a.light(683, 130, 9, "ff246b", .68)
    a.box(682, 128, 3, 4, "ffb9a9")
    for x, y, sag in [(613, 209, 22), (647, 197, 17), (736, 277, 4)]:
        a.arc(683, 159, x, y, sag, ink)
    a.arc(710, 251, 839, 184, 68, "121432")
    a.arc(713, 255, 839, 193, 69, "0d102b")
    a.arc(710, 251, 839, 242, 41, "111639")
    a.box(601, 201, 62, 32, ink)
    for x in (606, 625, 644):
        a.box(x, 203, 15, 12, "323462")
        a.box(x, 202, 16, 2, "8c8ec6")
        for j in range(3):
            a.box(x+2, 205+j*2, 11, 1, ink)
    dish(a, 638, 181, 18, "25284f", "5a6999", "c1dfff")
    a.line([(630, 181), (627, 163)], "535985")
    a.box(625, 158, 4, 3, "eff3ff")
    for x in [501, 529]:
        a.box(x, 201, 24, 12, ink)
        a.box(x+2, 199, 20, 3, "2e3665")
        a.box(x+2, 199, 19, 1, "91aae1")
        a.box(x+1, 202, 22, 1, "9d81a0")
        for u in range(x+2, x+22, 3):
            a.box(u, 204, 1, 5, "50567e")


def shelves(a, x, y, w, rows):
    # Tiny individual drinks, cereal boxes, tins and their price tags.
    for j in range(rows):
        v = y+j*12
        a.box(x, v-9, w, 10, "ec6b39")
        a.box(x, v-8, w, 5, "ffdc78")
        for u in range(x+1, x+w-4, 4):
            h = rng.randint(4, 8)
            c = rng.choice(["b5393d", "fc8337", "31848e", "df4546", "873d56", "f45433"])
            a.box(u, v-h, 3, h, c)
            if rng.random() < .39:
                a.box(u+1, v-h-2, 1, 3, c)
            a.box(u, v-h+2, 3, 2, rng.choice(["fcb24f", "fff298", "ffd586"]))
        a.box(x, v, w, 2, "9d3d37")
        a.box(x, v, w, 1, "ff9b50")
        for u in range(x+3, x+w-4, 8):
            a.box(u, v, 4, 1, "ffe897")


def doors():
    # A pair of sliding pressure doors. The shop behind them is fully painted.
    a = Art(40, 66)
    for x in (0, 20):
        a.box(x, 0, 20, 66, "271b35")
        a.box(x+1, 1, 18, 63, "9d4140")
        a.box(x+2, 1, 16, 63, "672638")
        a.box(x+3, 4, 14, 52, (238, 106, 52, 182))
        a.box(x+3, 4, 14, 18, (255, 209, 96, 224))
        a.box(x+3, 40, 14, 15, (220, 62, 48, 184))
        a.line([(x+3, 36), (x+15, 13)], (255, 236, 185, 115), 3)
        a.line([(x+5, 40), (x+16, 20)], (255, 242, 199, 104))
        a.box(x+2, 29, 16, 6, "be393b")
        a.box(x+2, 30, 16, 1, "ffa74d")
        a.box(x+2, 33, 16, 1, "fff3a3")
        a.box(x+1, 58, 18, 1, "fa8a4b")
        a.box(x+1, 60, 18, 4, "622a38")
        a.box(x+1, 62, 18, 1, "974541")
    for x in (15, 22):
        a.box(x, 36, 3, 9, "642036")
        a.box(x, 37, 1, 7, "ffe585")
    return a.save("moon/doors")


def shopfront(a):
    ink = "151632"
    a.box(492, 233, 177, 99, ink)
    a.box(497, 252, 168, 73, "a13632")
    a.box(500, 252, 162, 66, "ff9947")
    a.box(504, 259, 155, 43, "ffcd53")
    for x in (503, 535, 555, 581, 603, 630, 649):
        a.box(x-2, 255, 17, 1, "ffdc62")
        a.box(x, 256, 14, 2, "fffee5")
        a.light(x+6, 260, 12, "fff796", .8, 9)
    for x in (506, 531, 607, 632):
        a.box(x, 268, 22, 42, "d45938")
        a.box(x+1, 270, 20, 4, "fff8af")
        shelves(a, x+1, 284, 20, 3)
    # A very bright aisle behind the doors.
    a.box(555, 260, 47, 61, "ffb645")
    a.box(557, 260, 44, 43, "ffe778")
    a.box(576, 263, 10, 4, "fffbc8")
    a.box(577, 271, 7, 2, "fffbae")
    shelves(a, 560, 288, 40, 2)
    a.poly([(556, 321), (561, 302), (596, 302), (602, 321)], "ffda72")
    for x in range(559, 601, 10):
        a.line([(x, 321), (578+(x-578)*.58, 302)], "ed9f45")
    for y in (305, 312, 320):
        a.box(557, y, 44, 1, "eb9347")
    # Register, crates, an illuminated OPEN sign and tall glazed frames.
    a.box(608, 292, 44, 19, "c93c33")
    a.box(609, 293, 42, 3, "ff8543")
    a.box(608, 296, 43, 2, "993342")
    a.box(610, 290, 16, 4, "8c303a")
    a.box(614, 283, 10, 8, "692735")
    a.box(615, 284, 8, 4, "ffc65a")
    a.box(614, 290, 11, 2, "fab04a")
    a.box(628, 298, 18, 8, "ff702c")
    a.box(501, 309, 55, 13, "a23737")
    a.box(601, 309, 62, 13, "a23737")
    for x in [509, 519, 529, 539, 549, 610, 620, 630, 640, 650]:
        a.box(x, 311, 1, 10, "d15339")
    for x in (498, 523, 551, 602, 628, 656):
        a.box(x, 250, 4, 76, "57243a")
        a.box(x, 254, 1, 69, "f2884b")
        a.box(x+4, 252, 1, 57, "ca4134")
    for x, w in ((501, 50), (606, 50)):
        a.box(x, 264, w, 2, "8d2d32")
        a.box(x, 267, w, 1, "fff2a2")
        a.box(x, 309, w, 2, "5f2441")
        a.box(x, 311, w, 1, "fe8950")
        glare = Art(50, 51)
        for u in (-5, 20):
            glare.poly([(u, 51), (u+19, 0), (u+25, 0), (u+7, 51)], (255, 234, 162, 58))
            glare.line([(u+9, 51), (u+28, 0)], (252, 240, 198, 92))
        a.paste(glare, x, 256)
    a.box(554, 251, 48, 8, "571c31")
    a.box(556, 252, 44, 2, "b34639")
    a.box(573, 253, 11, 5, "3c1c35")
    a.box(577, 254, 3, 1, "b1fddd")
    for x in (554, 598):
        a.box(x, 256, 4, 70, "36162d")
        a.box(x+1, 257, 1, 67, "c34442")
    a.box(499, 322, 56, 3, "531f34")
    a.box(601, 322, 65, 3, "531f34")
    a.box(498, 323, 57, 1, "ff8946")
    a.box(601, 323, 65, 1, "ff8946")
    a.box(618, 255, 1, 15, "902a3a")
    a.box(640, 255, 1, 15, "902a3a")
    a.box(615, 267, 30, 15, "ff9540")
    a.box(616, 268, 28, 13, "752d47")
    a.box(617, 269, 26, 11, "42253d")
    lettering(a, 619, 271, "OPEN", "fff594")
    a.light(629, 274, 15, "ff3647", .28, 8)
    a.light(539, 274, 53, "ff9021", .24, 36)
    a.light(625, 277, 38, "ff8b20", .2)


def vending_machine(a):
    # A chilly pool of light from the drinks machine offsets the warm aisle.
    ink = "171330"
    a.light(683, 287, 42, "17bdff", .39)
    a.box(659, 268, 37, 61, ink)
    a.box(661, 266, 29, 60, "ba2747")
    a.box(662, 268, 27, 56, "e23a45")
    a.box(661, 266, 29, 2, "ff814c")
    a.box(690, 268, 4, 56, "62284c")
    a.box(663, 270, 25, 25, ink)
    a.box(664, 271, 23, 22, "96eff2")
    for y in [271, 279, 287]:
        for x in range(665, 685, 4):
            c = rng.choice(["d35151", "2293b4", "f6983f", "844d9c"])
            a.box(x, y+1, 3, 5, c)
            a.box(x+1, y, 1, 2, c)
            a.box(x, y+3, 3, 1, "fffab4")
        a.box(664, y+6, 23, 1, "38416d")
    a.box(677, 298, 11, 10, ink)
    a.box(678, 299, 9, 3, "90ffee")
    a.box(680, 304, 3, 2, "f28a56")
    a.box(665, 314, 21, 7, "8f2847")
    a.box(666, 315, 19, 4, ink)
    crescent(a, 670, 304, 4, "ffd875", "e23a45")
    a.light(675, 281, 16, "79fbff", .36)


def mart():
    a = Art()
    ink = "0e102a"
    a.oval(603, 329, 156, 9, "27203e")
    a.poly([(656, 300), (716, 306), (795, 331), (642, 332)], "201c40")
    a.light(574, 280, 127, "ff6a31", .25, 78)
    a.light(567, 222, 102, "ff4534", .17, 46)
    roof(a)
    # A second wall recedes from the fascia above the loading bay.
    a.poly([(659, 224), (726, 239), (726, 315), (659, 332)], ink)
    a.poly([(664, 239), (722, 248), (722, 311), (664, 327)], "24214a")
    for x in range(669, 723, 7):
        a.box(x, 252, 2, 58, "342c51")
    a.line([(666, 326), (724, 311)], "714867", 2)
    a.line([(666, 324), (724, 309)], "3f497e")
    for y, c in [(282, "0d1034"), (283, "485583"), (298, "232349")]:
        a.line([(664, y+4), (721, y)], c)
    a.box(699, 261, 19, 35, "171332")
    a.box(700, 262, 17, 31, "3a426a")
    for y in range(264, 290, 3):
        a.box(702, y, 13, 1, "20214f")
    a.box(715, 286, 2, 4, "76eff0")
    a.box(701, 252, 18, 2, "66e0fb")
    a.light(708, 254, 16, "3a9bfa", .42)
    shopfront(a)
    # Lit wraparound sign, teal ceramic band and projecting roof lip.
    for top, bottom, c in [(207, 250, ink), (211, 243, "7f2847"), (214, 218, "e76b4a"),
                           (219, 235, "a22a43"), (237, 240, "ee8e50"), (242, 246, "128c98")]:
        a.poly([(666, top), (731, 230+(top-207)*.62), (731, 230+(bottom-207)*.62),
                (666, bottom)], c)
    a.box(485, 207, 188, 45, ink)
    a.box(486, 208, 186, 2, "8986a7")
    a.box(487, 211, 185, 32, "ff713e")
    a.box(487, 212, 185, 2, "ffbb5b")
    a.box(487, 215, 185, 24, "db3133")
    a.box(487, 217, 185, 20, "eb3c2d")
    a.box(487, 239, 185, 3, "ffcf58")
    a.box(487, 243, 185, 4, "13a693")
    a.box(487, 243, 185, 1, "9dffe1")
    a.box(487, 249, 185, 1, "a3413a")
    a.light(577, 226, 103, "ff6422", .52, 24)
    a.oval(509, 227, 14, 14, "ff983c")
    a.oval(509, 227, 13, 13, "a12d42")
    crescent(a, 508, 226, 10, "fff69b", "a12d42")
    lettering(a, 533, 221, "MOON MART", "aa2636", 2, 2, 2)
    lettering(a, 532, 220, "MOON MART", "fff8bc", 2, 1, 3)
    for x in (504, 563, 621):
        a.box(x-2, 250, 35, 4, "6a2941")
        a.box(x, 250, 31, 2, "fff499")
        a.light(x+14, 251, 23, "ffc540", .51, 9)
    # A freestanding, illuminated marker beside the road.
    a.arc(452, 229, 485, 217, 17, ink)
    a.arc(452, 238, 485, 227, 12, "472247")
    a.box(448, 213, 7, 106, ink)
    a.box(450, 213, 2, 96, "9392a9")
    a.box(453, 213, 1, 96, "b14b52")
    a.light(451, 221, 34, "ff525f", .35)
    a.box(429, 200, 45, 44, ink)
    a.box(431, 202, 41, 40, "dd5045")
    a.box(432, 203, 39, 37, "ffb654")
    a.box(432, 206, 39, 30, "e63331")
    a.box(432, 237, 39, 4, "159a97")
    lettering(a, 438, 213, "24", "a52542", 2, 2, 2)
    lettering(a, 438, 212, "24", "fff69c", 2, 2, 2)
    a.box(435, 229, 32, 1, "ff995f")
    a.light(451, 220, 19, "ffaf51", .34)
    # The platform has an inset grating and illuminated step faces.
    a.box(487, 325, 194, 9, "46203e")
    a.box(488, 325, 187, 2, "ff9760")
    a.box(488, 327, 187, 1, "ffe07b")
    for x in range(491, 672, 12):
        a.box(x, 329, 1, 4, "271c3c")
    for i in range(3):
        a.box(549-3*i, 325+4*i, 58+6*i, 5, "722f42")
        a.box(549-3*i, 325+4*i, 58+6*i, 2, "f4894b")
        a.box(551-3*i, 325+4*i, 54+6*i, 1, "ffce6a")
    vending_machine(a)
    for x in (516, 639, 705):
        y = 337 if x < 700 else 326
        a.oval(x-4, y+1, 10, 2, "642e44" if x < 700 else "1a1633")
        a.box(x-3, y-18, 7, 19, ink)
        a.box(x-2, y-17, 5, 16, "e45032")
        a.box(x-1, y-17, 1, 16, "ff9744")
        a.box(x-2, y-14, 5, 4, "fff3a2")
    return a.save("moon/shop")


def freighter():
    """Low, wide six-wheel electric grocery van, cab facing right."""
    a = Art()
    ink = "10112c"
    a.oval(432, 346, 70, 6, "211836")
    a.box(380, 319, 112, 17, ink)
    a.box(391, 326, 79, 10, "463451")
    a.box(392, 329, 80, 6, "24203f")
    for x in (400, 428, 472):
        a.oval(x, 337, 12, 12, ink)
        a.oval(x, 337, 9, 9, "33334c")
        a.oval(x, 337, 8, 8, "1e1d37")
        a.oval(x, 337, 6, 6, "777291")
        a.oval(x, 337, 4, 4, "383556")
        a.oval(x, 337, 2, 2, "ff9151")
        a.box(x-3, 331, 5, 1, "d8ced8")
    # Insulated cargo box with access hatches and roof equipment.
    a.box(389, 281, 43, 8, ink)
    for x in range(390, 430, 5):
        a.box(x, 282, 4, 3, "63779f")
        a.box(x, 282, 4, 1, "a7bfdb")
    a.box(381, 286, 63, 40, ink)
    a.box(383, 288, 59, 35, "bab8c8")
    a.box(386, 288, 55, 29, "e1dee0")
    a.box(383, 288, 59, 2, "fff3cd")
    a.box(385, 316, 57, 6, "ed5636")
    a.box(385, 316, 57, 2, "ffa949")
    a.box(385, 313, 57, 2, "2d9ca6")
    a.box(387, 291, 2, 31, "737593")
    a.box(436, 291, 2, 31, "8b7087")
    a.box(389, 292, 1, 26, "faf5da")
    a.box(392, 293, 1, 20, "afb1c6")
    a.box(432, 293, 1, 20, "afb1c6")
    a.oval(412, 302, 11, 11, "d63a39")
    crescent(a, 411, 301, 8, "ffef99", "d63a39")
    for y in [296, 302, 307]:
        a.box(396, y, 5, 1, "9298b7")
        a.box(424, y, 5, 1, "9298b7")
    # Cocktail of cool reflected skylight and warm shop light on the cab.
    a.poly([(444, 323), (444, 295), (450, 289), (474, 289),
            (490, 311), (494, 328), (484, 332), (446, 331)], ink)
    a.poly([(446, 321), (446, 295), (451, 291), (473, 291),
            (488, 311), (490, 325), (448, 325)], "f26a37")
    a.box(445, 294, 31, 4, "ffd793")
    a.box(449, 291, 24, 3, "fcc159")
    a.poly([(448, 296), (473, 296), (484, 311), (448, 311)], ink)
    a.box(450, 298, 15, 10, "29426a")
    a.box(450, 298, 15, 4, "3871a2")
    a.poly([(469, 298), (472, 298), (482, 309), (470, 309)], "558bb2")
    a.line([(450, 308), (459, 298)], "87d5d9", 2)
    a.line([(455, 308), (465, 298)], "7aabd0")
    a.line([(472, 298), (482, 310)], "ffcc77", 2)
    a.box(447, 312, 21, 2, "ffbd62")
    a.box(450, 315, 5, 2, "632846")
    a.box(462, 312, 1, 11, "aa3a38")
    a.box(470, 310, 16, 2, "ffd577")
    a.box(480, 314, 10, 10, ink)
    a.box(482, 315, 8, 8, "c33935")
    a.box(482, 316, 8, 4, "fffcaa")
    a.box(480, 325, 15, 5, "63364a")
    a.box(483, 325, 12, 1, "d08267")
    a.box(379, 312, 5, 7, "dc3742")
    a.box(379, 313, 4, 2, "ffa575")
    a.box(378, 322, 15, 5, "30223c")
    a.box(460, 286, 10, 5, ink)
    a.box(461, 285, 8, 4, "e64133")
    a.box(462, 285, 5, 2, "fff275")
    a.box(395, 268, 1, 15, ink)
    a.oval(395, 267, 1, 1, "d15075")
    a.light(489, 318, 16, "ffc356", .56)
    a.light(464, 286, 8, "ff702d", .47)
    return a.crop(352, 262, 173, 98).save("moon/van")


def trolley():
    """One parcel and a tiny autonomous dolly, in separate rows."""
    a = Art(20, 24)
    a.box(2, 2, 16, 10, "4b2844")
    a.box(3, 3, 14, 8, "dc8042")
    a.box(3, 3, 14, 1, "ffcc79")
    a.box(8, 3, 3, 8, "ffbd61")
    a.box(12, 6, 4, 3, "fff4bb")
    for x in [4, 15]:
        a.oval(x, 21, 2, 2, "10132e")
        a.dot(x, 21, "918fba")
    a.box(0, 12, 20, 8, "211631")
    a.box(1, 13, 18, 6, "ffcb84")
    a.box(6, 14, 9, 4, "0c2145")
    a.box(8, 15, 1, 2, "87fff9")
    a.box(12, 15, 1, 2, "87fff9")
    return a.save("moon/bot")


def moon():
    rng.seed(716)
    np.random.seed(671)
    sky = deep_space()
    sky.paste(globe(), EARTH[0]-60, EARTH[1]-60)
    sky.paste(regolith())
    sky.paste(mart()).paste(doors(), 558, 259)
    sky.paste(freighter(), 352, 262).paste(trolley(), 495, 323)
    sky.paste(moon_rocks())
    preview("moon", sky, [(425, 124, 253), (463, 27, 171)])
    return sky


if __name__ == "__main__":
    ocean()
    moon()
