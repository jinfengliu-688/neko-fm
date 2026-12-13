"""Four stops along the evening railway, painted at the native 800 × 480 scale.

Run with python -B studio/ride.py. The rolling stock, bridge, overhead lines and
near vegetation are separate live layers; keep the landmarks above their path.
"""

from math import cos, pi, sin
import random as rng

import numpy as np

from pixels import (H, W, X, Y, Art, cumulus, glow, lerp, mix, noise, pine, ramp,
                    rgb, spark, stars, terrain, wisps)


def crown(a, x, y, h, inks, spread=.46, side=-1):
    """A deciduous tree, with clumps of leaves lit along one edge."""
    trunk, deep, shade, mid, light, tip = inks
    r = max(2, round(h * spread))
    a.line([(x, y), (x, y-h*.72)], trunk, max(1, h//13))
    clumps = []
    for _ in range(8+h//4):
        angle, size = rng.uniform(0, 2*pi), rng.random()**.6
        dx, dy = cos(angle)*size, sin(angle)*size
        u, v = x+round(dx*r*.82), y+round((dy*.29-.63)*h)
        k = rng.randint(max(1, r//6), max(2, r*2//5))
        a.line([(x, y-h*.24), (x+(u-x)*.46, v+k), (u, v)], trunk, max(1, h//35))
        a.oval(u, v, k, k, deep)
        clumps.append((u, v, k, .56*dx*side-dy*.65+rng.uniform(-.26, .26)))
    for u, v, k, t in sorted(clumps, key=lambda item: item[3]):
        shadow, face, edge = ((deep, shade, mid) if t < -.16 else
                              (shade, mid, light) if t < .51 else (mid, light, tip))
        a.oval(u, v, k, max(1, k*4//5), shadow)
        for _ in range(6+2*k):
            p, q = rng.uniform(0, 2*pi), rng.uniform(.45, 1.24)
            dx, dy = cos(p)*q, sin(p)*q
            i, j = u+round(k*dx), v+round(.82*k*dy)
            col = face if side*dx-dy > -.1 else shadow
            s = rng.randint(1, max(1, k//3))
            a.oval(i, j, s, max(1, s-1), col)
            if side*dx-dy > .3:
                a.box(i+side*s, j-s, rng.randint(1, 3), 1, edge)
                a.dot(i+side*(s+2), j-s+1, face)


def fire_sky():
    sun = (501, 161)
    field = ramp([(0, "13153e"), (45, "443781"), (83, "ae4c82"), (119, "fa695b"),
                  (151, "ff994b"), (184, "ffcc65"), (215, "f27b59")])
    field += glow(*sun, 251, 108)[..., None]*rgb("562d14")
    field += noise(105, 5)[..., None]*1.4
    a = Art.pixels(field)
    stars(a, 269, 105, ["ffd3ac", "e1b8ea", "aa95d7", "7767b6", "fff6cd"])

    # The slanting undersides of the clouds funnel the light into the valley.
    for x, y, w, h, c, slope in [
        (286, 44, 198, 12, "68407c", 18), (321, 52, 110, 6, "b65495", 13),
        (377, 71, 132, 7, "d96687", 9), (421, 80, 69, 3, "fb8088", 4),
        (681, 25, 196, 10, "56387c", -34), (636, 42, 154, 6, "9c507f", -26),
        (569, 63, 149, 7, "dd6082", -20), (556, 68, 100, 3, "ff8e80", -13),
        (502, 84, 86, 3, "fd8a7d", -7), (459, 100, 103, 5, "ff8862", 4),
    ]:
        wisps(a, x, y, w, h, c, slope)
    rim = [(12, "a650a6"), (56, "f75389"), (93, "ff8c53"),
           (143, "ffdf62"), (186, "fffbaa")]
    cumulus(a, [(192, 130, 154, 44), (303, 115, 72, 36), (359, 130, 46, 38),
                (404, 137, 40, 26), (438, 149, 34, 12), (573, 135, 41, 19),
                (618, 124, 51, 33), (695, 108, 75, 52), (741, 114, 93, 58)],
            [(63, "a44175"), (101, "dc475e"), (139, "ff7340"), (175, "ffa640")],
            rim, 157, sun, .97, .58)
    cumulus(a, [(-11, 46, 94, 82), (68, 71, 86, 36), (112, 47, 54, 41),
                (168, 66, 45, 43), (215, 86, 38, 32), (258, 91, 50, 36),
                (311, 107, 30, 26), (349, 117, 36, 19), (385, 131, 44, 11),
                (122, 112, 223, 31)],
            [(4, "181440"), (63, "35205b"), (102, "6c2c62"), (147, "c84b4e")],
            rim, 131, sun, .94, .79)
    cumulus(a, [(800, 53, 82, 62), (731, 61, 53, 36), (681, 73, 47, 28),
                (633, 89, 39, 26), (590, 99, 44, 17), (556, 109, 29, 7),
                (723, 99, 78, 28)],
            [(15, "332265"), (53, "793378"), (83, "bb3e63"), (117, "fa673f")],
            rim, 110, sun, .92, .57)
    for x, y, w, c, slope in [
        (122, 119, 292, "812d56", 7), (206, 136, 287, "ce474b", 5),
        (297, 142, 192, "f44e42", 4), (334, 147, 175, "ff8941", 4),
        (416, 136, 84, "ff9841", 3), (440, 141, 70, "ffca57", 3),
        (589, 110, 131, "ff7544", -9), (567, 115, 64, "ffb14d", -5),
        (663, 125, 167, "f76b3f", -8), (628, 131, 115, "ff923e", -6),
        (665, 156, 255, "ff9f44", -5), (542, 150, 62, "ffdb5d", -2),
    ]:
        wisps(a, x, y, w, 5, c, slope)
    # Stray shafts between billows, then the low sun slipping behind the ridge.
    rays = np.arctan2(X-sun[0], sun[1]-Y)
    beams = sum(np.exp(-((rays-t)/w)**2) for t, w in
                [(-1.32, .066), (-.92, .13), (-.46, .055), (.63, .16), (.92, .045)])
    a.paste(Art.pixels(np.broadcast_to(rgb("ffdb67"), (H, W, 3)),
                       beams * glow(*sun, 225, 97) * .19))
    a.light(*sun, 133, "ff961b", .29, 85)
    a.light(*sun, 70, "ffd138", .74)
    a.light(*sun, 40, "fff879", .93)
    a.paste(Art.pixels(ramp([(131, "ffffed"), (161, "fffed1"), (185, "ffec80")]),
                       np.hypot(X-sun[0], Y-sun[1]) < 30.4))
    for x, y, w, c in [(441, 160, 80, "ffd757"), (457, 163, 66, "fff08b"),
                       (550, 166, 93, "ffdc63"), (567, 169, 108, "ffb744")]:
        wisps(a, x, y, w, 3, c)
    for x, y, s in [(382, 90, 5), (403, 96, 3), (414, 89, 4), (426, 104, 3),
                    (447, 107, 2), (441, 100, 2), (579, 71, 3), (591, 66, 2)]:
        a.line([(x-s, y-2), (x-1, y), (x, y+1), (x+2, y-1), (x+s, y-1)], "552342")
    return a


def farmhouse(a, x, y, w, h):
    """Tile roof and sunward gable. The width includes the long side of the house."""
    wood, tile = "502540", "602444"
    e, peak, g = y-h, y-h-w//4, x+w//4
    a.oval(x+w//2, y, w*2//3, max(1, h//5), wood)
    if w < 36:
        a.box(x, e, w, h, "913348")
        a.box(x, e, w//3, h, "d95e3e")
        a.poly([(x-3, e+1), (x+4, peak), (x+w-5, peak), (x+w+2, e+1)], wood)
        a.line([(x-3, e), (x+4, peak), (x+w-5, peak)], "fa8039")
        for u in range(x+2, x+w-3, 5):
            a.box(u, e+2, 4, h-3, wood)
            a.box(u, e+3, 2, h//3, "ffb43f")
        return
    a.box(x, e, w, h, "b45444")
    a.box(x, e, w//2, h, "ffb45b")
    a.poly([(x, e), (g, peak), (x+w//2, e)], "ffcb74")
    a.box(x, e, w, 2, "873144")
    a.box(x, y-2, w, 3, wood)
    a.box(g, peak, 1, e-peak, "a84334")
    a.box(g-2, e-4, 5, 3, wood)
    for i in range(x, x+w, max(4, w//8)):
        a.box(i, e+1, 2, h-2, wood)
        if i+w//10 < x+w:
            a.box(i+2, e+3, max(2, w//12), h//2, wood)
            a.box(i+2, e+4, max(1, w//12-1), h//2-2, rng.choice(["ffd66d", "ff9340", "f05d34"]))
    a.box(g-3, e+3, 6, h-3, wood)
    a.box(g-2, e+4, 2, h-6, "ff953a")
    a.poly([(g, peak-1), (x+w*3//4, peak-1), (x+w+4, e+2), (x+w//2, e+2)], tile)
    for i in range(0, w//2, 4):
        a.line([(g+i, peak), (x+w//2+i+1, e)], "923044")
    for i in range(2, e-peak, 3):
        a.box(g+i, peak+i, w//2, 1, "75304a")
    a.box(g-2, peak-2, w//2+5, 2, wood)
    a.box(g-1, peak-2, w//2+2, 1, "ff9650")
    a.box(x+w//2, e, w//2+5, 3, wood)
    a.line([(x-4, e+2), (g, peak-2), (x+w//2+4, e+2)], wood, 3)
    a.line([(x-5, e+2), (g-1, peak-3), (x+w//2+5, e+1)], "ffc464")
    if w >= 42:
        a.box(x+w-11, peak-6, 5, 11, wood)
        a.box(x+w-11, peak-5, 1, 9, "ff9a50")
        a.box(x+w-12, peak-7, 7, 2, wood)
        a.light(g-2, e+6, 7, "ff952c", .58)
        a.box(g-3, e+4, 2, 4, "fff4a0")


def paddies(a):
    # Water shows through between terraces. Cut different vanishing lines into
    # each planted plot so the rows turn with the hillside.
    wave = noise(13, 1)*.22 + noise(4, 1)*.12 + noise(67, 2)*.11
    glare = glow(491, 214, 136, 130)
    water = mix(ramp([(180, "fa6d37"), (261, "c94b52"), (374, "773767"), (473, "38204a")]),
                "ffbf47", glare*(1+wave))
    reflection = np.exp(-((X-497+wave*36)/31)**2)
    water = mix(water, "fff69a", reflection*(1.3+wave*2))
    a.paste(Art.pixels(water + (wave*21).round()[..., None], Y >= 187))
    hues = {
        "gold": ("9a4035", "d86327", "f78720", "ffb130", "ffdf54", "fff58b"),
        "rice": ("783344", "b6422c", "de5624", "f47522", "ffa72c", "ffdb53"),
        "moss": ("462541", "753732", "9c512d", "c87023", "ef982c", "ffc342"),
        "rust": ("642644", "972643", "bf3834", "e65324", "fc7b2a", "ffad41"),
        "umber": ("331d43", "572345", "79253e", "a83a35", "c94d2b", "f37630")
    }
    grain = noise(2.2, 1)*.36 + noise(9, 2)*.21 + noise(43, 6)*.24
    for hue, slope, step, pts in [
        ("rice", 3, 7, [(0, 186), (461, 186), (479, 191), (270, 206), (0, 207)]),
        ("gold", -3, 7, [(536, 186), (800, 181), (800, 202), (499, 197)]),
        ("moss", 2, 8, [(0, 200), (279, 197), (457, 194), (503, 200), (0, 221)]),
        ("gold", -1, 10, [(323, 207), (498, 201), (525, 205), (393, 219)]),
        ("rice", -4, 8, [(507, 199), (800, 194), (800, 231), (567, 220)]),
        ("rice", 3.4, 12, [(0, 219), (305, 206), (426, 226), (0, 258)]),
        ("gold", 2, 11, [(389, 220), (529, 207), (554, 219), (486, 231)]),
        ("rust", 1.5, 9, [(539, 224), (670, 209), (800, 222), (800, 250), (584, 244)]),
        ("moss", 4, 16, [(0, 253), (389, 221), (483, 233), (0, 303)]),
        ("gold", -3.1, 18, [(556, 224), (800, 226), (800, 252), (627, 263), (496, 238)]),
        ("rice", 1.35, 14, [(273, 269), (478, 236), (581, 259), (491, 281)]),
        ("gold", 1.9, 20, [(0, 288), (278, 270), (486, 283), (244, 319), (0, 310)]),
        ("moss", -3, 19, [(502, 284), (633, 267), (800, 252), (800, 311), (772, 323)]),
        ("rust", -.58, 17, [(244, 323), (492, 286), (706, 319), (530, 354)]),
        ("umber", 2.4, 24, [(0, 311), (241, 321), (524, 359), (98, 404), (0, 383)]),
        ("rice", -2.2, 25, [(320, 386), (800, 313), (800, 422), (633, 440)]),
        ("umber", 1, 27, [(0, 421), (292, 386), (800, 460), (800, 480), (0, 480)]),
    ]:
        left, top = np.min(pts, axis=0)
        right, bottom = np.max(pts, axis=0)
        sl = np.s_[top:bottom+1, left:right+1]
        v = Y[sl]-top
        u = (X[sl]-left + slope*v - .006*v**2)/(step+.031*v)
        furrow = .46*np.cos(u*2*pi) + .19*np.sin(u*4*pi)
        t = grain[sl] + furrow + (glare[sl]-.5)*.63
        band = np.digitize(t, [-.95, -.63, -.29, .26, .86])
        colors = np.array([rgb(c) for c in hues[hue]])
        crop = Art.pixels(colors[band])
        mask = Art(*crop.img.size)
        mask.poly([(x-left, y-top) for x, y in pts], "ffffff")
        crop.img.putalpha(mask.img.getchannel("A"))
        depth = max(1, (top-139)//34)
        a.poly([(x, y+depth) for x, y in pts], hues[hue][0])
        a.paste(crop, left, top)
        a.line(pts[:2], hues[hue][-2])
    for _ in range(1570):
        x, y = rng.randrange(W), rng.randint(188, 368)
        c = a.img.getpixel((x, y))[:3]
        a.box(x, y, rng.randint(1, 4), 1, lerp(c, "fff49d", rng.random()*.75))
    a.light(495, 198, 81, "ffbe35", .54, 23)


def berm(a, pts, depth, colors):
    """Earthen lips, flecked with grass and broken at the corners of plots."""
    shadow, shade, ochre, sun = colors
    top = terrain(pts, depth*.031)
    for x in range(pts[0][0], pts[-1][0]):
        y = top[x]
        a.box(x, y, 1, depth+1, shadow)
        a.box(x, y, 1, rng.randint(1, depth), shade)
        if rng.random() < .74:
            a.box(x, y-1, 1, 2, ochre)
        if rng.random() < .22:
            a.line([(x, y), (x+1, y-rng.randint(1, depth))], sun)


def fields():
    a = fire_sky()
    for pts, colors, detail in [
        ([(0, 112), (254, 144), (318, 136), (399, 163), (432, 154), (486, 174),
          (521, 172), (601, 137), (651, 146), (705, 113), (797, 130)],
         ("653063", "d24b47", "ff9c3d"), .44),
        ([(0, 103), (138, 134), (245, 116), (338, 168), (382, 158), (442, 173),
          (482, 184), (535, 179), (565, 167), (607, 161), (636, 149), (800, 133)],
         ("3e2459", "a0354d", "ff6830"), .36),
        ([(0, 133), (206, 142), (312, 170), (352, 167), (399, 174), (466, 188),
          (526, 189), (590, 173), (664, 163), (741, 139), (800, 134)],
         ("291c48", "7f284a", "e85028"), .29),
    ]:
        top = terrain(pts, detail)
        col = mix(colors[0], colors[1], glow(503, 177, 253, 134))
        col = mix(col, colors[2], glow(501, 176, 118, 51))
        a.paste(Art.pixels(col+np.round(noise(6, 3))[..., None]*2, Y >= top))
    a.light(501, 177, 123, "ff9638", .38, 21)
    a.light(500, 175, 49, "ffdd45", .68, 11)
    paddies(a)

    oak = ("32193c", "521e3c", "832432", "b73721", "ee641c", "ffa725")
    maple = ("401c3e", "722131", "a93323", "db5120", "ff8a17", "ffda3a")
    dark = ("201736", "29173b", "411b40", "68203b", "972d39", "da5031")
    bank = ("5a2234", "97292a", "dc5223", "ffb134")
    for pts, size in [
        ([(333, 230), (389, 222), (455, 216), (492, 212)], 2),
        ([(281, 267), (359, 256), (407, 246), (465, 237), (508, 229), (544, 220)], 3),
        ([(541, 228), (634, 225), (708, 220), (800, 219)], 2),
        ([(470, 235), (528, 243), (567, 254), (610, 263)], 3),
        ([(595, 262), (677, 258), (744, 249), (800, 251)], 4),
        ([(0, 287), (219, 275), (276, 267), (408, 278), (493, 282)], 5),
        ([(0, 310), (170, 315), (251, 318), (398, 292), (512, 280), (610, 262)], 5),
        ([(0, 411), (155, 395), (365, 376), (629, 332), (800, 315)], 9),
        ([(303, 384), (426, 404), (586, 425), (800, 436)], 10),
    ]:
        berm(a, pts, size, bank)
    for _ in range(94):
        x = rng.choice([rng.randrange(50, 453), rng.randrange(535, 800)])
        y = 189-abs(x-493)//33+rng.randint(-3, 4)
        a.oval(x, y+2, 13, 3, "922e39")
        if rng.random() < .24:
            farmhouse(a, x, y, rng.randint(11, 20), 6)
        else:
            pine(a, x, y, rng.randint(6, 14), "7a2741", "ed5426")
    a.light(493, 187, 106, "ff9226", .59, 12)

    # Farmstead on a curving embankment; a row of tall cedars at the back.
    a.poly([(520, 217), (570, 204), (794, 166), (803, 218), (592, 227)], "7b2a32")
    a.line([(525, 219), (592, 227), (806, 218)], "ff9d29", 2)
    for x in range(550, 800, 6):
        y = 213-(x-563)//12+rng.randint(-3, 3)
        crown(a, x, y, rng.randint(12, 27), rng.choice([oak, dark]))
    for x, h in [(548, 38), (556, 55), (563, 49), (573, 33), (631, 56), (650, 43)]:
        pine(a, x, 215, h, "502043", "d24928", rng.randint(-2, 2))
    crown(a, 676, 213, 67, maple, .51)
    crown(a, 708, 217, 46, oak)
    farmhouse(a, 620, 217, 31, 14)
    farmhouse(a, 571, 218, 51, 21)
    farmhouse(a, 549, 219, 22, 11)
    for i in range(8):
        x, y = 613+3*i, 176-2*i
        a.light(x, y, 3+i, "ffb16e", .32-i*.036, 2+i//2)
    for x, y in [(576, 205), (597, 204), (606, 205), (642, 208)]:
        a.light(x, y, 6, "ff9b33", .57)
        a.box(x, y, 2, 2, "fff38f")
    for x in range(537, 769, 7):
        if not 565 < x < 648:
            crown(a, x, 222-abs(x-590)//19, rng.randint(6, 17), oak)
    for x in range(540, 700, 9):
        y = 225-abs(588-x)//11
        a.box(x, y-6, 2, 7, "501b36")
        a.dot(x, y-6, "ffbf50")
        a.box(x, y-4, 10, 1, "80312f")
    a.light(548, 191, 58, "ff7c26", .31, 34)
    # A handful of stooks, each with a long shadow on the stubble.
    for x, y, h in [(464, 249, 8), (476, 247, 7), (512, 255, 9), (622, 245, 9),
                    (636, 247, 10), (653, 248, 10), (672, 251, 11), (393, 294, 14)]:
        d = h//2
        end = x+h*(3 if x >= 501 else -3)
        a.poly([(x-d, y), (x+d, y), (end, y+4)], "a63a2a")
        a.poly([(x-d, y), (x, y-h), (x+d, y)], "7c2b2e")
        a.line([(x-d, y), (x, y-h), (x+1, y-2)], "ffb428")
        a.box(x-2, y-h+2, 5, 1, "b94d22")
    # Dark side hills keep the lights concentrated in the middle distance.
    for points, inks, size in [
        ([(0, 174), (182, 181), (212, 193), (319, 190), (378, 212), (414, 219)], oak, 27),
        ([(0, 181), (120, 153), (182, 219), (272, 213), (340, 241)], dark, 44),
        ([(701, 216), (738, 206), (800, 177)], dark, 56),
        ([(0, 211), (136, 230), (198, 264), (260, 273)], dark, 53),
    ]:
        ridge = terrain(points, .52)
        u, v = points[0][0], points[-1][0]
        edge = terrain([(u, max(ridge[u:v])+size//2), (v, ridge[v-1]+5)], .33)
        if u:
            edge = terrain([(u, 227), (759, 235), (v, 224)], .32)
        a.poly([*enumerate(ridge[u:v], u), *reversed(list(enumerate(edge[u:v], u)))], inks[1])
        for x in range(u, v, 5):
            h = int(rng.uniform(.25, 1)*size*min(1, abs(x-481)/244))+3
            crown(a, x, ridge[x]+4, h, inks, side=1 if u == 0 else -1)
            crown(a, x, edge[x]+2, rng.randint(6, 19), dark, .61)
    for x, y, w in [(361, 209, 22), (305, 224, 32), (260, 220, 40), (729, 227, 35)]:
        farmhouse(a, x, y, w, w//2)
    for x, y, h in [(318, 230, 14), (301, 225, 30), (353, 226, 15), (731, 234, 17),
                    (772, 233, 24), (255, 228, 19), (288, 225, 12)]:
        crown(a, x, y, h, dark)
    for _ in range(49):
        x = rng.randrange(263, 434)
        y = int(190+(435-x)*.22+rng.uniform(0, 18))
        a.light(x, y, 4, "ff6645", .43)
        a.box(x, y, rng.randint(1, 2), 1, rng.choice(["ffc452", "ff864a", "ff7056"]))
    for _ in range(60):
        x, y = rng.randint(387, 460), rng.randint(184, 193)
        a.oval(x, y, rng.randint(2, 6), rng.randint(1, 4), "ae4039" if x < 424 else "cf5731")
        if rng.random() < .56:
            a.box(x, y, rng.randint(1, 3), 1, "ffaf57")
    a.light(479, 191, 50, "ff9d32", .67, 11)
    a.paste(Art.pixels(np.broadcast_to(rgb("171039"), (H, W, 3)),
                       np.clip((Y-257)/248 + (1-glow(501, 252, 345, 238))*.38, 0, .94)))
    return a


def blue_hour():
    moon = (485, 116)
    sky = ramp([(0, "090d36"), (55, "1a256d"), (103, "434fac"), (140, "8461bd"),
                (170, "e375a4"), (191, "ffac8a"), (223, "f79392")])
    sky += glow(478, 161, 134, 94)[..., None]*rgb("232238")
    sky += noise(67, 8)[..., None]*1.8
    a = Art.pixels(sky)
    stars(a, 1280, 161, ["ffefcd", "eeeaff", "b7c6ff", "9288cf", "6f81c6", "92dcff"])
    cumulus(a, [(0, 89, 192, 66), (162, 99, 88, 59), (216, 98, 76, 43),
                (270, 91, 30, 37), (311, 95, 42, 28), (357, 106, 31, 21),
                (393, 120, 48, 14), (583, 134, 61, 17), (634, 110, 72, 24),
                (682, 97, 34, 43), (724, 88, 51, 46), (762, 104, 123, 22)],
            [(36, "161e58"), (88, "343081"), (119, "63388f"), (152, "b94c92")],
            [(37, "433a96"), (83, "ac63c7"), (131, "fa8bb7"), (167, "ffbfad")],
            147, (479, 224), .83, .6)
    for x, y, w, h, ink, tilt in [
        (684, 38, 160, 7, "4847a1", -36), (593, 59, 97, 3, "6a57b7", -17),
        (565, 67, 69, 5, "785ec6", -13), (301, 58, 124, 4, "46459f", 14),
        (362, 74, 95, 5, "7054aa", 9), (407, 87, 75, 4, "8766b3", 7),
        (443, 123, 74, 4, "bc7dca", 3), (408, 126, 98, 3, "da82c5", 3),
        (556, 126, 82, 5, "cb83dc", -6), (553, 131, 64, 3, "f493da", -5),
        (457, 146, 168, 6, "fb98bf", 3), (463, 152, 97, 3, "ffb5bf", 1),
        (405, 157, 180, 4, "fb8eaf", 3), (491, 162, 112, 3, "ffadad", -2),
    ]:
        wisps(a, x, y, w, h, ink, tilt)
    # Gibbous moon, a dim earth-lit limb and stepped patches of lunar maria.
    for radius, ink, strength in [(86, "4487fb", .5), (46, "8ac9ff", .72),
                                  (29, "c1edff", .93)]:
        a.light(*moon, radius, ink, strength)
    x, y = moon
    disc = np.hypot(X-x, Y-y) <= 24.4
    limb = np.hypot(X-x-4, Y-y-1)
    ground = noise(5, 4)+noise(1.7)*.54
    ivory = ramp([(91, "fbffff"), (116, "fffbd9"), (143, "ffebb5")])
    ivory = mix(ivory, "e9cba4", np.digitize(ground, [.91, 1.59])*.19)
    ivory = mix(ivory, "b8dbff", np.digitize(limb, [23, 26])*.28)
    a.paste(Art.pixels(ivory, disc))
    wisps(a, 458, 135, 58, 2, "a7b9fb", 2)
    wisps(a, 465, 138, 53, 2, "c3c3fc", 2)
    for x, y, r in [(445, 59, 2), (530, 85, 1), (559, 36, 3), (406, 106, 1)]:
        a.light(x, y, 8, "a8d1ff", .4)
        spark(a, x, y, "fff8cc", r)
    return a


def escarpment(a, crest, shore, palette, size, gaps=()):
    """Fluted rock faces. Skewed faults split the vertical planes into ledges."""
    lo, hi = crest[0][0], crest[-1][0]
    roof, base = terrain(crest, .42), terrain(shore, .18+size*.002)
    reach = (X >= lo) & (X < hi)
    body = reach & (Y >= roof) & (Y <= base)
    seams = noise(24, 4)*.9 + noise(5, 2)*.5
    faults = np.floor((Y+.22*X+seams*2)/16)
    ix = X+np.floor(noise(33, 50)*2+noise(5, 8)*.8+faults*.94)
    veins = noise(3, 62) + noise(10, 33)*.94 + noise(42, 110)*.66
    slope = veins[Y.astype(int), ix.astype(int).clip(0, W-1)]
    slope += noise(2, 2)*.34 + noise(9, 19)*.48 - (seams > 1.55)*.88
    slope += .9*np.exp(-np.maximum(0, Y-roof)/11) + glow(486, 194, 140, 131)*.76
    band = np.digitize(slope, [-1.35, -.18, .88, 1.94, 3.38])
    stone = np.array([rgb(c) for c in palette])[band]
    mist = np.exp(-np.maximum(0, base-Y)/(12+size*.36))
    stone = mix(stone, palette[5], .48*mist)
    a.paste(Art.pixels(stone, body))
    # Jagged ledges, little fir trees breaking the silhouette and wet shore.
    for x in range(lo, hi):
        top, foot = roof[x], base[x]
        if foot <= top:
            continue
        if x % 2 == 0 and not any(l <= x <= r for l, r in gaps):
            h = rng.randint(3, max(4, int(size*(.68+.34*cos(x*.13)))))
            pine(a, x, top+3, h, rng.choice(palette[:3]), palette[4])
        if rng.random() < .24:
            y = rng.randint(top, foot)
            s = rng.randint(2, 7)
            a.oval(x, y, s, 1, palette[1])
            a.box(x-s//2, y-1, s-1, 1, palette[4])
            if rng.random() < .38:
                pine(a, x, y, rng.randint(9, 17), palette[0], palette[4])
        if rng.random() < .37:
            a.box(x, foot, rng.randint(2, 9), 1, palette[4])
            a.box(x, foot+1, rng.randint(2, 9), 1, palette[0])
    # Reflected cliffs: sample back up the wall in short, broken ripples.
    jitter = noise(11, 1.16)*5 + noise(3, 1)*1.9
    xx = (X+jitter).clip(0, W-1).astype(int)
    yy = (base*2-Y+jitter*.6).clip(0, H-1).astype(int)
    reflected = np.asarray(a.img)[yy, xx, :3]
    alpha = np.exp(-np.maximum(0, Y-base)/41)*(.81+jitter*.018)
    a.paste(Art.pixels(reflected, alpha.clip(0, 1)*body[yy, xx]*(Y > base)))


def outcrop(a, x, y, w, h, palette):
    # Wooded tongues of land protruding from the base of the cliffs.
    ink, deep, shade, edge, blue, light = palette
    a.oval(x, y+2, w+2, 3, ink)
    for _ in range(w):
        u, v = rng.randint(x-w, x+w), rng.randint(y-4, y+2)
        r = rng.randint(1, 7)
        a.oval(u, v, r, r//2+1, rng.choice([ink, ink, deep, shade]))
        a.box(u-r//2, v-r//2, r, 1, rng.choice([edge, shade, blue]))
        if rng.random() < .69:
            k = round(h*rng.uniform(.3, 1)*(1-abs(x-u)/w)**.5)
            if k > 6:
                pine(a, u, v-2, k, rng.choice([ink, ink, deep]), edge)
        a.box(u, y+rng.randint(4, 9), rng.randint(2, 13), 1,
              rng.choice([deep, shade, blue, light]))


def waterfall(a, x, y, foot, width, drift):
    """A split veil of moonlit water, wind-blown spray, foam and its reflection."""
    h = foot-y
    span = width+abs(drift)+17
    j, i = np.mgrid[:h+1, -span:span+1]
    t = j/h
    wind = drift*(1-np.exp(-t*11)) + np.sin(t*7)*t*2
    u = (i-wind+noise(3, 12, t.shape)*(.4+t))/(width*(1-.23*np.sin(t*pi)+.12*t))
    thread = noise(1.2, 18, t.shape)+noise(3, 31, t.shape)*.68+noise(1, 4, t.shape)*.3
    intensity = thread*.36 + .53 - u*.7 + (t < .055)*.52 + t**5*.7
    water = ramp([(0, "274ca2"), (1, "396ddd"), (2, "65b9f4"), (3, "9de7ff"),
                  (4, "fffce3")], np.digitize(intensity, [-.13, .32, .87, 1.48]))
    mask = (abs(u) < .51) & (thread > -2.15)
    a.light(x, (y+foot)//2, width+5, "4174ff", .39, h//2)
    a.paste(Art.pixels(water, mask), x-span, y)
    for i in range(-width//2, width//2+1):
        a.box(x+i, y+rng.randint(-1, 0), 1, rng.randint(1, 4), "d2fbff")
    for _ in range(width*3):
        k = rng.randrange(h)
        dx = rng.uniform(-.72, .72)*width
        u = round(x+dx+wind[k, 0])
        a.box(u, y+k, 1, min(h-k, rng.randrange(1, h//6+2)),
              rng.choice(["4fa5ef", "74d2f4", "baeeff"]))
    x += drift
    a.light(x, foot, width*2, "57cfff", .5, width)
    a.light(x, foot+2, width, "8ce7ff", .77, max(5, width//3))
    for _ in range(4*width):
        u, v = int(rng.gauss(x, width*.65)), int(rng.gauss(foot, width*.16))
        k = rng.randint(1, width//6+1)
        c = rng.choice(["629afa", "98ddff", "cafaff", "a8f4ff"])
        if abs(u-x) < width and v < foot:
            a.oval(u, v, k+1, k, c)
        a.dot(u, v-rng.randint(0, 12), c)
        a.box(u, foot+rng.randint(0, 3), rng.randint(2, 9), 1, c)
    for _ in range(width*7):
        u, v = int(rng.gauss(x, width*.73)), foot+int(rng.random()**2*68)+2
        if 0 <= u < W and v < H:
            color = lerp(a.img.getpixel((u, v))[:3], "72eaff", .8*rng.random()*(1-(v-foot)/73))
            a.box(u, v, rng.randrange(1, 13), 1, color)


def valley():
    a = blue_hour()
    for points, shade, light in [
        ([(0, 102), (296, 136), (338, 117), (396, 162), (425, 141), (468, 183),
          (495, 160), (523, 172), (593, 117), (698, 161), (800, 114)], "5e449a", "ea82ad"),
        ([(0, 120), (304, 92), (364, 150), (398, 144), (457, 189), (492, 180),
          (554, 145), (601, 168), (720, 96), (800, 134)], "39398a", "a868b6"),
        ([(0, 123), (319, 144), (392, 137), (403, 164), (440, 185), (477, 199),
          (521, 175), (538, 175), (598, 130), (799, 119)], "222869", "6559b0"),
    ]:
        line = terrain(points, .57)
        face = mix(shade, light, glow(461, 202, 115, 51))
        face += (np.round(noise(9, 26))*2+np.round(noise(3, 6))*1.5)[..., None]
        a.paste(Art.pixels(face, Y >= line))
    a.light(468, 198, 85, "ff97b3", .39, 19)
    for _ in range(47):
        u, v = rng.randint(381, 556), rng.randint(193, 201)
        a.box(u, v, rng.choice([1, 2]), 1, rng.choice(["ffb6bc", "ff9e7f", "ffd995"]))
    ripple = noise(16, 1.2)*.19 + noise(4, 1)*.09 + noise(53, 2.6)*.11
    river = ramp([(201, "df84b7"), (214, "8d67bc"), (245, "5067bf"), (289, "3049a0"),
                  (359, "203572"), (395, "172256"), (478, "090e2d")])
    river += np.round(ripple*5)[..., None]*rgb("070913")
    stripe = np.exp(-((X-484+ripple*59)/(22+.13*(Y-200)))**2)
    river = mix(river, ramp([(202, "ffb4ad"), (248, "a8ceff"), (307, "76bfff"), (450, "364694")]),
                stripe*(ripple+.66))
    river = mix(river, "fff8d6", (stripe*(1+ripple) > 1.13)*np.clip((370-Y)/140, 0, 1))
    a.paste(Art.pixels(river, Y >= 201))
    for _ in range(2390):
        x, y = rng.randrange(W), rng.randint(203, 440)
        c = lerp(a.img.getpixel((x, y))[:3], "b6e5ff", rng.random()*.47*(440-y)/224)
        a.box(x, y, rng.randint(1, 12), 1, c)
    far = ("333582", "3b3b91", "44459e", "5756b9", "7265c8", "b18cd4")
    mid = ("1a1e56", "222867", "2c327d", "3b4591", "555bb3", "8187e6")
    near = ("0e1236", "141946", "1c2058", "282d72", "304187", "525fbb")
    blue = ("090b26", "0c0f30", "0f143c", "141c4a", "202961", "343e79")
    escarpment(a, [(0, 157), (332, 106), (388, 153), (407, 151), (413, 174),
                   (451, 194), (461, 204)], [(0, 249), (372, 217), (461, 204)], far, 14)
    escarpment(a, [(503, 210), (520, 189), (537, 182), (547, 147), (584, 127),
                   (650, 91), (710, 79), (800, 111)], [(503, 210), (612, 228), (800, 261)], far, 18)
    escarpment(a, [(0, 71), (277, 90), (300, 123), (351, 128), (371, 132), (388, 192),
                   (411, 191), (436, 203), (471, 215)],
               [(0, 287), (277, 235), (357, 222), (471, 215)], mid, 22, [(338, 352)])
    waterfall(a, 346, 128, 221, 9, 4)
    escarpment(a, [(514, 226), (531, 186), (551, 179), (558, 139), (580, 134),
                   (635, 132), (655, 91), (688, 82), (704, 105), (786, 69), (800, 72)],
               [(514, 226), (568, 241), (626, 244), (719, 264), (800, 296)],
               mid, 24, [(568, 611)])
    outcrop(a, 662, 181, 28, 11, near)
    waterfall(a, 672, 86, 179, 12, -5)
    waterfall(a, 644, 184, 222, 5, -3)
    waterfall(a, 605, 133, 242, 6, -3)
    waterfall(a, 584, 132, 241, 22, -7)
    # A little lantern gate, just above the precipice.
    for x in (621, 635):
        a.box(x, 111, 3, 22, "411d4b")
        a.box(x, 114, 1, 17, "db5159")
        a.box(x-1, 128, 5, 4, "251a47")
    a.box(617, 116, 25, 2, "c54b53")
    a.line([(613, 107), (618, 109), (641, 109), (645, 107)], "191b4c", 3)
    a.box(618, 111, 23, 2, "ec6458")
    a.box(628, 111, 3, 6, "552047")
    for x in (617, 641):
        a.light(x, 120, 8, "ff5363", .75)
        a.box(x-1, 119, 3, 4, "ff7841")
        a.box(x, 119, 1, 3, "fff99d")
    escarpment(a, [(0, 84), (178, 67), (226, 107), (275, 139), (294, 135),
                   (315, 191), (337, 189), (376, 230), (402, 231), (437, 248)],
               [(0, 331), (315, 271), (373, 251), (432, 249), (437, 248)], near, 43)
    escarpment(a, [(605, 260), (637, 216), (673, 208), (688, 136), (722, 132),
                   (751, 59), (800, 48)],
               [(605, 260), (668, 274), (800, 309)], near, 50)
    for points, shore in [
        ([(0, 79), (119, 141), (189, 143), (248, 206), (289, 231), (337, 301)],
         [(0, 420), (131, 385), (183, 346), (257, 334), (337, 301)]),
        ([(552, 387), (618, 328), (734, 253), (758, 191), (800, 131)],
         [(552, 387), (622, 416), (659, 411), (800, 475)]),
    ]:
        escarpment(a, points, shore, blue, 75)
    for x, y, w, h, palette in [
        (529, 223, 22, 12, mid), (401, 246, 48, 19, near), (332, 265, 48, 28, near),
        (673, 266, 53, 32, near), (209, 306, 98, 75, blue), (89, 298, 93, 98, blue),
        (261, 331, 54, 53, blue), (117, 386, 100, 71, blue), (24, 426, 116, 127, blue),
        (744, 383, 118, 103, blue), (615, 407, 71, 66, blue), (708, 426, 91, 75, blue),
    ]:
        outcrop(a, x, y, w, h, palette)
    mist = glow(549, 239, 126, 19)+glow(351, 227, 109, 16)+glow(462, 196, 51, 9)
    mist *= (1+noise(47, 4)*.54+noise(8, 1.6)*.12)
    a.paste(Art.pixels(ramp([(196, "ffc3d6"), (239, "86e0ff")]), np.clip(mist*.28, 0, .62)))
    # Seven tiny votive lights float downstream; the last catches the bend.
    for x, y, w in [(475, 208, 1), (497, 212, 1), (493, 221, 2), (522, 233, 2),
                    (510, 245, 3), (462, 257, 3), (416, 277, 4)]:
        a.light(x, y, 3*w+1, "ff7257", .7)
        a.box(x-w, y, w*2, 1, "48336b")
        a.box(x-w//2, y-w-1, w, w+1, "ffad49")
        a.box(x-w//2, y-w-1, w, 1, "fffca2")
        for j in range(2, 4*w, 2):
            a.box(x-w+rng.randint(-2, 2), y+j, w+1, 1, "ff9073" if j < 6 else "b36998")
    return a


def loop_noise(w, h):
    """Hide each end of the noise field in the middle of a second one."""
    field = noise(w, h)
    weight = np.sin(X*pi/W)**2
    return field*weight+np.roll(field, W//2, axis=1)*(1-weight)


def loop_dx(x):
    return abs((X-x+W/2) % W-W/2)


def loop_glow(x, y, w, h):
    return np.exp(-(loop_dx(x)/w)**2-((Y-y)/h)**2)


def lamp_light():
    # Falloff wraps over the edges, just like the pipework and the brick joints.
    warm = np.zeros_like(X)
    for x, power in [(116, .63), (516, 1)]:
        dx = loop_dx(x)
        dy = Y-149
        beam = np.clip((dy*.78+26-dx)/16, 0, 1)*(dy >= -6)
        halo = np.exp(-(dx/82)**2-(dy/97)**2)
        cone = beam*np.exp(-((dy-51)/89)**2-(dx/90)**2)
        warm += (halo*.66+cone*.66)*power
    return warm


def tunnel_wall():
    # Courses recede towards the crown of the vault. Every brick bond closes on
    # a whole number of bricks, including the partial bricks at either edge.
    grain = loop_noise(3, 2)+loop_noise(8, 4)*.52+loop_noise(1, 1)*.34
    wash = loop_noise(19, 42)*.56+loop_noise(3, 48)*.38
    mortar = np.zeros_like(X)
    y = 0
    for row, h in enumerate([6, 7, 8, 9, 10, 11, 12, 12]+[13]*18+[21]*9):
        zone = np.s_[y:y+h, :]
        w = 32 if y < 309 else 50
        if y >= 356:
            w = 80
        u = (X[zone]+row%2*w//2+7) % W
        i, j = u % w, Y[zone]-y
        value = np.random.uniform(.76, 1.21, W//w)[(u//w).astype(int)]
        chips = grain[zone]
        gap = ((i == 0) | (j == 0) | ((i*j <= 2) & (chips < -.75)))
        bevel = (j == 1) | (i == 1)
        lip = (i == w-1) | (j == h-1)
        value += .08*np.round(chips*1.3)+.09*np.round(wash[zone])
        value[bevel & (chips > -.73)] += .31
        value[lip & (chips < .98)] *= .71
        value[gap] = .35
        mortar[zone] = value
        y += h
    warm = lamp_light()
    # Light grazes the damp, bevelled bricks under the enamel shades.
    base = ramp([(0, "0b0b1f"), (65, "191329"), (96, "22182e"), (240, "24182b"),
                 (308, "130e20"), (356, "181326"), (365, "100e20"), (480, "0b0b1b")])
    base += (warm**1.3)[..., None]*rgb("903913")
    base += (warm**3)[..., None]*rgb("381a02")
    base += loop_glow(289, 172, 103, 122)[..., None]*rgb("111f3b")
    brick = base*mortar[..., None] + rgb("080820")*.4
    wet = loop_noise(12, 1)*.26+loop_noise(4, 1)*.12
    for x, ink in [(116, "a54422"), (290, "444a88"), (516, "d25e22"), (687, "984d36")]:
        dx = loop_dx(x-wet*32)
        pool = np.exp(-(dx/52)**2-np.maximum(0, Y-369)/67)*np.clip(wet+.4, 0, 1)
        brick += (pool*(Y > 362))[..., None]*rgb(ink)
    a = Art.pixels(brick)
    # Dark mineral runs under the ceiling pipes; chipped mortar and repairs.
    streak = (wash < -.74) & (grain < .6) & (Y > 63) & (Y < 150+wash*38)
    a.paste(Art.pixels(np.broadcast_to(rgb("0f0a23"), (H, W, 3)), streak*.46))
    for x, y in [(172, 105), (373, 89), (476, 177), (565, 115), (582, 201), (84, 207)]:
        for _ in range(9):
            u, v = x+rng.randint(-4, 3), y+rng.randint(2, 7)
            a.line([(x+1, y), (u+1, v)], "824238")
            a.line([(x, y), (u, v)], "201124", 2)
            x, y = u, v
    for y, h, c in [(74, 5, "0c0b1f"), (75, 1, "50324a"), (78, 1, "2c1e34"),
                    (305, 5, "0a091b"), (307, 1, "482838"), (353, 9, "0b0819"),
                    (354, 1, "463046"), (360, 1, "231932")]:
        a.box(0, y, W, h, c)
    for x in (32, 240, 413, 650):
        a.poly([(x, 378), (x+88, 378), (x+103, 389), (x-16, 389)], "09081a")
        a.box(x, 378, 88, 1, "463042")
        for i in range(0, 90, 6):
            a.line([(x+i, 379), (x+i*1.33-15, 389)], "21182c", 2)
    return a


def arch(a, x, y, radius, sill, ink):
    a.oval(x, y, radius, radius, ink)
    a.box(x-radius, y, radius*2+1, sill-y, ink)


def voussoirs(a, x, y, inside, outside, foot, count, palette):
    """The radial brick joints and quoined jambs around a service recess."""
    ink, deep, mid, lit, edge = palette
    arch(a, x, y, outside+3, foot+5, ink)
    arch(a, x, y, outside+1, foot, deep)
    for i in range(count):
        t, u = pi*i/count, pi*(i+1)/count
        keystone = i == count//2
        r, s = inside-(4 if keystone else 0), outside+(4 if keystone else 0)
        pts = [(round(x+w*cos(angle)), round(y-w*sin(angle)))
               for w, angle in [(r, t), (s, t), (s, u), (r, u)]]
        c = rng.choice([mid, mid, deep, lit])
        a.poly(pts, lit if keystone else c)
        a.line(pts[1:], edge if keystone else lit)
        a.line(pts[:2], ink, 2)
        a.line([pts[-1], pts[0]], ink)
        a.line([(q+1, v+1) for q, v in pts[1:3]], edge if i > count//2 else lit)
        for _ in range(9):
            w, theta = rng.uniform(r+1, s-1), rng.uniform(t+.007, u-.007)
            a.box(round(x+w*cos(theta)), round(y-w*sin(theta)), rng.choice([1, 2]), 1,
                  rng.choice([deep, mid, lit]))
    width = outside-inside
    for left in (x-outside, x+inside):
        for top in range(y, foot, 17):
            a.box(left, top, width, 16, rng.choice([mid, mid, lit, deep]))
            a.box(left, top, width, 1, lit)
            a.box(left, top, 1, 16, edge)
            a.box(left+width-2, top, 2, 17, ink)
        a.box(left-4, y-5, width+9, 13, ink)
        a.box(left-3, y-4, width+7, 8, mid)
        a.box(left-3, y-4, width+7, 2, edge)
        a.box(left-1, y+5, width+3, 1, lit)
    arch(a, x, y, inside, foot, ink)


def ventilator(a, x, y):
    # A blue inspection light behind the iron fan and its cast circular grille.
    dark = "0c0a1d"
    for r, col in [(61, "422842"), (59, "261c36"), (56, dark), (53, "51405b"),
                   (50, "181831"), (43, "10112b"), (42, "4775ac")]:
        a.oval(x, y, r, r, col)
    a.light(x, y, 40, "55bfff", .94)
    for i in range(7):
        t = i*2*pi/7
        a.poly([(x+cos(t+u)*r, y+sin(t+u)*r) for u, r in
                [(0, 7), (.24, 26), (.18, 39), (.48, 41), (.8, 37), (.82, 31), (.57, 10)]], dark)
    for r in (14, 27, 41, 47, 54):
        a.pen.ellipse((x-r, y-r, x+r, y+r), outline="#1d1d33", width=2)
    for k in range(16):
        t = k*pi/8
        u, v = x+round(51*cos(t)), y+round(51*sin(t))
        a.line([(x, y), (u, v)], dark)
        a.oval(u, v, 2, 2, "100e20")
        a.box(u-1, v-1, 2, 1, "73617b")
    a.oval(x, y, 11, 11, "312c49")
    a.oval(x, y, 8, 8, dark)
    a.oval(x, y, 4, 4, "61506b")
    a.light(x, y+27, 49, "265aac", .31)
    for y in range(241, 298, 8):
        a.box(x-62, y, 125, 5, "261b31")
        a.box(x-62, y, 125, 1, "45334e")


def passage(a, x):
    # Repeated archways and pools of light recede up a flight of stone steps.
    for r, y, floor, edge, inside in [
        (62, 175, 307, "562334", "241123"), (43, 185, 273, "622c2f", "271121"),
        (29, 194, 254, "74362e", "341626"), (18, 201, 237, "9b4a2b", "58232c"),
        (11, 204, 228, "c55528", "92352a"), (6, 207, 221, "f27433", "ffb946"),
    ]:
        arch(a, x, y, r, floor, edge)
        arch(a, x, y+1, r-2, floor, inside)
        if r > 16:
            for k in range(1, 13):
                t = pi*k/13
                a.line([(x+w*cos(t), y-w*sin(t)) for w in (r, r-4)], "170b1c")
        for sign in (-1, 1):
            u = x+sign*(r-6)
            for j in range(y, floor, 4+r//11):
                a.box(u-4, j, 8, 1, "1c1122")
    a.poly([(x-61, 304), (x-61, 286), (x-8, 219), (x+8, 219), (x+61, 286),
            (x+61, 304)], "1a1122")
    for i, y in enumerate([220, 223, 227, 232, 238, 246, 256, 269, 286, 301]):
        w = min(61, 8+round((y-220)*.8))
        a.box(x-w, y, 2*w+1, 1+i, lerp("682637", "191128", i/6))
        a.box(x-w, y, 2*w+1, 1, lerp("e57431", "492035", i/7))
        a.box(x-w//2, y, w, 1, lerp("ffbd62", "954835", i/7))
    for sign in (-1, 1):
        for dx, y, size in [(53, 169, 4), (38, 182, 3), (27, 191, 2), (17, 199, 1)]:
            u = x+sign*dx
            a.light(u, y, size*5+1, "ff501d", .79)
            a.light(u, y, size*2+1, "ffac29", .88)
            a.box(u-size, y-size*2-1, size*2+1, 2, "36101d")
            a.box(u-size+1, y-size*2+1, size*2-1, size*4-2, "ffae35")
            a.box(u-size//2, y-size*2+1, size, size*3, "fff9ae")
            a.box(u-size, y+size*2-1, size*2+1, 1, "6d1b13")
    a.light(x, 212, 22, "ff671f", .51)
    a.light(x, 209, 9, "ffe37b", .83)


def cat(a, x, y, dark, edge):
    # A silhouette small enough to perch on a step or the end of a ridge tile.
    a.line([(x+4, y-2), (x+9, y-2), (x+12, y-5), (x+12, y-8), (x+11, y-9)], dark, 2)
    a.oval(x, y-5, 5, 6, dark)
    a.oval(x-1, y-11, 5, 4, dark)
    a.poly([(x-6, y-11), (x-6, y-17), (x-2, y-14), (x, y-14),
            (x+4, y-17), (x+4, y-11)], dark)
    a.line([(x-6, y-14), (x-6, y-17), (x-3, y-14)], edge)
    a.line([(x+1, y-15), (x+4, y-17), (x+4, y-14)], edge)
    a.dot(x-3, y-11, "ffdf75")
    a.dot(x+1, y-11, "ffdf75")


def pipe(a, x, y, length, width, upright=False):
    """Segmented cast iron pipe; narrow specular bands, flanges and lag bolts."""
    colors = ["0c0b1d", "23182b", "482337", "78404a", "3e2239",
              "271832", "1c1329", "120f23", "2e1c31", "0b091d"]
    if upright:
        colors.reverse()

    def band(start, offset, length, breadth, ink):
        if upright:
            a.box(x+offset, y+start, breadth, length, ink)
        else:
            a.box(x+start, y+offset, length, breadth, ink)

    band(0, -2 if upright else 3, length, width+3, "0c091c")
    for i in range(width):
        band(0, i, length, 1, colors[round(i*9/(width-1))])
    for i in range(length//4):
        k = rng.randrange(length-5)
        band(k, rng.randrange(1, width-1), rng.randint(1, 4), 1, rng.choice(colors[3:8]))
    period = 100 if not upright else 73
    for i in range(29 if upright or width >= 11 else 50, length-9, period):
        band(i-2, -4, 13, width+8, "0b0a1c")
        band(i, -3, 8, width+6, "2c1d32")
        band(i, -3, 1, width+6, "73404a")
        band(i+6, -3, 2, width+6, "140f25")
        band(i+1, width//3, 5, 3, "654353")
        band(i+1, width//3, 3, 1, "b66759")
        for j in [-3, width+1]:
            band(i+2, j, 3, 2, "96564a")


def valve(a, x, y):
    for width, color in [(32, "0a0b1f"), (29, "4a2537"), (26, "2e1a32"), (22, "140e23")]:
        a.oval(x, y, width, width, color)
    for i in range(8):
        angle = i*pi/4
        u, v = x+round(cos(angle)*27), y+round(sin(angle)*27)
        a.oval(u, v, 2, 2, "130d1c")
        a.box(u, v-1, 2, 1, "946053")
        a.line([(x, y), (x+20*cos(angle), y+20*sin(angle))], "843039", 3)
    for r in [20, 7]:
        a.pen.ellipse((x-r, y-r, x+r, y+r), outline="#8e2934", width=4)
        a.pen.arc((x-r, y-r, x+r, y+r), 222, 335, fill="#ef7440", width=1)
    a.oval(x, y, 4, 4, "b45935")
    a.box(x-2, y-2, 4, 4, "552433")


def tunnel_lamp(a, x, y):
    ink = "1c0e20"
    # Bracket, corrugated porcelain neck and a turned enamel reflector.
    a.box(x-26, y-54, 14, 30, ink)
    a.box(x-25, y-53, 3, 27, "653034")
    for j in (-50, -29):
        a.box(x-20, y+j, 4, 3, "9f553a")
        a.dot(x-19, y+j, "ffd176")
    a.line([(x-18, y-40), (x-18, y-48), (x-12, y-54), (x-5, y-54),
            (x, y-48), (x, y-28)], ink, 5)
    a.line([(x-13, y-52), (x-6, y-52), (x-2, y-46), (x-2, y-32)], "ac5236")
    a.box(x-6, y-38, 13, 16, ink)
    for j in range(4):
        a.box(x-6, y-37+j*3, 13, 1, "824038")
    a.light(x, y+5, 48, "ff4c0b", .51)
    a.light(x, y+10, 28, "ff9221", .86, 37)
    a.oval(x, y+2, 15, 21, "ff9630")
    a.oval(x, y, 12, 19, "ffdf60")
    a.oval(x, y, 8, 16, "ffffc4")
    for k in (-1, 1):
        a.line([(x+15*k, y-10), (x+14*k, y+10), (x+10*k, y+21), (x+6*k, y+22)],
               "71261b", 2)
        a.line([(x+8*k, y-10), (x+7*k, y+14), (x+4*k, y+22)], "df7426")
    for dy, width in [(1, 15), (13, 13), (21, 8)]:
        a.box(x-width, y+dy, 2*width+1, 1, "d3691d")
    a.box(x-8, y+22, 17, 3, "552228")
    a.box(x-5, y+25, 11, 2, ink)
    a.poly([(x-27, y-10), (x-23, y-15), (x-8, y-24), (x+8, y-24),
            (x+23, y-15), (x+27, y-10)], ink)
    a.poly([(x-24, y-13), (x-8, y-23), (x+4, y-23), (x+16, y-13)], "68232a")
    a.line([(x-21, y-15), (x-7, y-23), (x+8, y-23)], "aa4b34")
    a.box(x-29, y-12, 59, 4, ink)
    a.box(x-27, y-9, 55, 1, "f57621")
    a.box(x-23, y-8, 47, 2, "ffe179")
    a.light(x, y, 16, "ffdc51", .54)
    a.box(x-3, y-7, 7, 16, "fffecf")
    a.box(x-2, y+9, 5, 3, "fffbae")


def tunnel():
    a = tunnel_wall()
    voussoirs(a, 289, 169, 65, 86, 301, 23,
              ["100d21", "2f2035", "392839", "493449", "895255"])
    ventilator(a, 289, 174)
    voussoirs(a, 688, 170, 66, 86, 301, 23,
              ["130b1c", "342033", "412336", "5b3040", "af6048"])
    passage(a, 688)
    cat(a, 698, 245, "100a1c", "ff9754")
    for x, w in [(19, 10), (35, 19), (64, 7), (416, 9), (433, 26), (462, 6)]:
        pipe(a, x, 0, 310, w, True)
    valve(a, 445, 193)
    for y, h in [(18, 9), (33, 22), (60, 8), (270, 13), (290, 8)]:
        pipe(a, 0, y, W, h)
    # A little brass pressure gauge and a bolted strip of chipped safety paint.
    for r, ink in [(19, "140e22"), (16, "995442"), (14, "492339"), (12, "ac8263")]:
        a.oval(45, 176, r, r, ink)
    for i in range(11):
        theta = pi*(.75+i*.15)
        a.line([(45+r*cos(theta), 176+r*sin(theta)) for r in (8, 11)], "301731")
    a.line([(45, 176), (50, 169)], "8e1c29", 2)
    a.oval(45, 176, 2, 2, "2f1430")
    a.box(551, 185, 40, 22, "1f1122")
    a.box(552, 186, 37, 18, "582334")
    a.box(553, 187, 35, 15, "321630")
    for x in [555, 565, 575]:
        a.poly([(x, 201), (x+7, 188), (x+12, 188), (x+5, 201)], "bc6630")
    for x in (554, 586):
        for y in (188, 200):
            a.box(x, y, 2, 2, "b67854")
    for _ in range(55):
        a.dot(rng.randrange(555, 588), rng.randrange(187, 202), rng.choice(["341329", "692d30"]))
    # Amber grazing light picks out the wet faces on the exposed fittings.
    pixels = np.asarray(a.img)[..., :3].astype("f")
    shine = np.minimum(1., (pixels[..., 0]/102)**2)
    warm = lamp_light()
    pixels += (warm*shine)[..., None]*rgb("522716")
    bright = warm+loop_glow(688, 195, 76, 84)*1.35+loop_glow(282, 187, 87, 99)*.6
    bright += np.clip((Y-348)/96, 0, .25)
    pixels *= (.43+.46*np.minimum(1.45, bright))[..., None]
    pixels += rgb("05031a")*.44
    haze = loop_glow(326, 202, 81, 34)+loop_glow(248, 185, 61, 41)
    haze *= np.maximum(0, .44+loop_noise(43, 7)*.24+loop_noise(14, 4)*.16)
    pixels += haze[..., None]*rgb("1b4181")
    pixels += (loop_glow(688, 206, 66, 62)**2)[..., None]*rgb("2b0c04")
    a = Art.pixels(pixels)
    for x in (116, 516):
        tunnel_lamp(a, x, 149)
        for _ in range(132):
            u, v = rng.randint(x-75, x+75), rng.randint(122, 267)
            if abs(u-x) < 40 and v < 185:
                continue
            c = lerp(a.img.getpixel((u, v))[:3], "fff18c", rng.uniform(.14, .88))
            a.dot(u, v, c)
    pixels = np.asarray(a.img)[..., :3].astype("f")
    for x in (116, 516):
        shaft = np.exp(-((Y-166)/79)**2)*np.clip((.79*(Y-137)+22-loop_dx(x))/18, 0, 1)
        shaft *= (Y >= 141)*(.8+loop_noise(27, 77)*.11)
        pixels += shaft[..., None]*rgb("492004")
        pixels += loop_glow(x, 150, 57, 61)[..., None]*rgb("240800")
    # Close the last half-pixel of the texture in the middle of a brick.
    pixels[:, 0] = pixels[:, -1] = (pixels[:, 0]+pixels[:, -1])*.5
    return Art.pixels(pixels)


def star_river():
    sky = ramp([(0, "06071f"), (51, "0b1140"), (109, "1c3075"),
                (149, "3354a6"), (177, "9666b1"), (201, "f48391"), (242, "422f84")])
    # The galactic arm rises over the station. Dust lanes run between a violet
    # bank and a cyan one, studded with clusters rather than a uniform scatter.
    axis = 99-.48*(X-512)-.00058*(X-512)**2
    clouds = noise(32, 23)*.59+noise(11, 8)*.45+noise(4)*.31+noise(1.6)*.18
    drift = Y-axis+noise(55, 28)*10+clouds*7
    core = glow(530, 78, 198, 124)
    arm = np.exp(-(drift/46)**2)
    lane = np.exp(-((drift-7+clouds*8)/6)**2)*.66
    dust = (clouds*.63+.93).clip(.15, 1.86)
    sky += (core*arm*dust)[..., None]*rgb("353875")
    sky += (core*np.exp(-((drift-21)/17)**2)*dust)[..., None]*rgb("52276b")
    sky += (core*np.exp(-((drift+8)/14)**2)*dust)[..., None]*rgb("186d77")
    sky = mix(sky, "292359", lane*core)
    sky += glow(538, 159, 134, 48)[..., None]*rgb("1c4c61")
    sky += (np.round(noise(3, 2)*1.4))[..., None]
    a = Art.pixels(sky)
    stars(a, 1690, 194, ["ffddbc", "d8edff", "abb8ef", "7876c6", "77aeed", "4f6095"])
    for _ in range(3590):
        x = round(rng.gauss(525, 136))
        if 0 <= x < W:
            y = round(rng.gauss(axis[0, x], 27))
            if 0 <= y < 180:
                c = rng.choice(["fff9cf", "77cafe", "bdb7ff", "ffe2fb", "c4f8ff"])
                a.dot(x, y, lerp(a.img.getpixel((x, y))[:3], c, rng.uniform(.23, .98)))
    for x, y, r, c in [(352, 66, 2, "ffc988"), (415, 41, 2, "82e6ff"),
                       (477, 86, 2, "85eeff"), (516, 110, 4, "ffe49f"),
                       (566, 105, 1, "ffcd78"), (640, 72, 2, "91d7ff"),
                       (691, 107, 2, "acafff"), (342, 120, 1, "ffdf97")]:
        a.light(x, y, r*5+3, c, .44)
        a.light(x, y, r*2+1, c, .75)
        spark(a, x, y, "ffffe4", r)
        if r > 3:
            a.box(x-8, y, 17, 1, "ffefbb")
            a.box(x, y-12, 1, 25, "ffefbb")
            spark(a, x, y, "ffffff", 3)
    # Low, wind-sheared clouds recede behind the mountain peaks.
    for x, y, w, h, c, dy in [
        (123, 103, 382, 11, "1e2a6a", 25), (234, 118, 191, 6, "434493", 8),
        (314, 133, 170, 9, "6058ac", 8), (365, 142, 112, 3, "9780cc", 5),
        (778, 96, 199, 10, "263273", -31), (720, 121, 165, 7, "36468e", -23),
        (683, 130, 146, 4, "5863ad", -14), (653, 138, 132, 3, "8673b4", -10),
    ]:
        wisps(a, x, y, w, h, c, dy)
    return a


def rooftops(a):
    for points, shade, lit in [
        ([(0, 80), (92, 120), (163, 101), (237, 153), (319, 123), (372, 162),
          (427, 145), (484, 178), (605, 153), (659, 163), (757, 108), (800, 122)],
         "192159", "5065b7"),
        ([(0, 72), (142, 138), (214, 123), (295, 156), (381, 148), (460, 201),
          (609, 160), (686, 167), (732, 152), (800, 134)], "101440", "30387b"),
    ]:
        crest = terrain(points, .47)
        sides = mix(shade, lit, glow(510, 174, 233, 124))
        slope = noise(14, 29)*1.9+noise(3, 5)
        sides += np.round(slope)[..., None]*1.6
        a.paste(Art.pixels(sides, Y >= crest))
    lights = ["ff854d", "ffb652", "ffda8e", "e47790", "82b6f6"]
    for u, v, w, c in [(236, 189, 125, "e44f77"), (401, 201, 124, "ff8359"),
                       (701, 179, 122, "ff6052")]:
        a.light(u, v, w, c, .24, 35)
    # Thousands of tiny windowpanes running down the two hillsides.
    for points, bottom, scale, shade, roof in [
        ([(0, 106), (172, 167), (213, 147), (323, 185), (370, 163), (447, 204),
          (600, 187), (703, 167), (794, 143)], 241, 7, "27204e", "493d7c"),
        ([(0, 149), (121, 171), (161, 153), (263, 184), (295, 176), (425, 204),
          (586, 181), (725, 197), (794, 155)], 267, 16, "171638", "333265"),
        ([(0, 187), (119, 183), (240, 231), (354, 214), (425, 236),
          (642, 212), (720, 226), (800, 177)], 314, 28, "100f2b", "24234a"),
    ]:
        ridge = terrain(points, .41)
        for y in range(min(ridge), bottom, max(3, scale//2)):
            for _ in range(W//scale):
                x, w = rng.randrange(W), rng.randint(scale//2, scale*2)
                if y < ridge[x]:
                    continue
                h = rng.randint(scale//2, scale*2)
                wall = lerp(shade, roof, rng.random()*.68)
                a.box(x, y, w, h, wall)
                a.box(x+w*3//4, y, w//3, h, shade)
                a.box(x-1, y, w+2, max(1, scale//8), roof)
                if w > 12 and rng.random() < .52:
                    a.poly([(x-3, y), (x+w//6, y-w//4), (x+w*4//5, y-w//4),
                            (x+w+3, y)], shade)
                    a.box(x+w//6, y-w//4, w*2//3, 1, "6867a1")
                    a.box(x-2, y, w+5, 1, "59528c")
                elif rng.random() < .3:
                    a.box(x+w//2, y-3, w//3, 4, shade)
                for j in range(y+3, y+h, max(3, scale//3)):
                    window = rng.choice(lights)
                    for i in range(x+2, x+w-1, max(3, scale//4)):
                        if rng.random() < .51:
                            a.box(i, j, max(1, scale//6), max(1, scale//7), window)
                            if rng.random() < .4:
                                a.light(i, j, max(3, scale//3), window, .51)
    # A three-storey hill shrine with little lamps under its curved roofs.
    x, y = 349, 188
    a.box(x-1, y-68, 2, 23, "181435")
    for i in range(4):
        a.box(x-3, y-65+4*i, 7, 1, "282049")
    for i in range(3):
        w = 24-4*i
        v = y-15*i
        a.box(x-w//2, v-12, w, 13, "211733")
        for u in range(x-w//2+1, x+w//2, 4):
            a.box(u, v-9, 2, 6, "ff8151")
            a.dot(u, v-8, "ffda70")
        a.poly([(x-w, v-13), (x-w+6, v-14), (x, v-24), (x+w-6, v-14),
                (x+w, v-13), (x+w-4, v-10), (x-w+4, v-10)], "181532")
        a.line([(x-w, v-15), (x-w+5, v-12), (x+w-5, v-12), (x+w, v-15)], "5a5e9c")
        a.box(x-w+4, v-10, 2*w-7, 1, "d9443c")
    a.light(x, y-12, 29, "f9552d", .34)
    a.light(x, y-68, 6, "fb4353", .75)
    a.dot(x, y-68, "ffdb87")
    # Recess the houses at the sides; save the sharp contrast for the station.
    veil = (.63-.43*glow(518, 196, 241, 182))*np.clip((Y-98)/111, 0, 1)
    a.paste(Art.pixels(np.broadcast_to(rgb("111231"), (H, W, 3)), veil))


def chochin(a, x, y, crimson=False):
    a.box(x-1, y-15, 2, 11, "1f1330")
    a.light(x, y, 13, "ff572b" if crimson else "ff9224", .68)
    a.oval(x, y, 5, 8, "c52b37" if crimson else "f4771c")
    a.oval(x, y, 4, 8, "ff5930" if crimson else "ffb72d")
    a.oval(x, y, 2, 7, "ffc243" if crimson else "fff8a1")
    for i in [-6, -3, 0, 3, 6]:
        a.box(x-4, y+i, 9, 1, "e8352a" if crimson else "ffac36")
    a.box(x-3, y-9, 7, 2, "3e1427")
    a.box(x-3, y+8, 7, 2, "48142a")
    a.light(x, y, 6, "ffb841", .32)


def station_windows(a):
    # Through the glass: the stationmaster's room, benches and waiting passengers.
    ink = "1c112a"
    a.box(407, 203, 275, 90, "61243a")
    for x, w in [(410, 61), (478, 27), (508, 63), (575, 27), (606, 72)]:
        a.box(x, 214, w, 62, ink)
        a.box(x+2, 218, w-4, 54, "d2492b")
        a.box(x+2, 221, w-4, 32, "ff8d25")
        a.box(x+2, 224, w-4, 19, "ffd355")
        a.box(x+2, 225, w-4, 3, "fff080")
        for _ in range(w//2):
            u, h = rng.randint(x+3, x+w-4), rng.randint(4, 22)
            a.box(u, 266-h, rng.randint(1, 4), h, rng.choice(["70253a", "a4362c", "c03927"]))
        for u in range(x+5, x+w-5, 17):
            a.box(u, 220, 12, 2, "fff8bc")
            a.light(u+6, 223, 9, "ffdf53", .42)
        for u in range(x+9, x+w-3, 11):
            a.box(u, 218, 2, 56, "722333")
            a.box(u+1, 220, 1, 49, "a7422c")
        for v in [231, 260, 269]:
            a.box(x+1, v, w-2, 2, "5f1b2a")
        a.box(x-1, 274, w+2, 3, "2b1125")
        a.box(x-1, 274, w+2, 1, "d86537")
    # Sliding entrance screens and inset glass.
    for x in (507, 552):
        a.box(x, 220, 19, 69, ink)
        a.box(x+2, 221, 15, 65, "e96833")
        a.box(x+3, 225, 13, 44, "ffb444")
        a.box(x+3, 226, 13, 22, "ffd969")
        for u in (x+7, x+12):
            a.box(u, 225, 1, 45, "9f3434")
        for v in range(236, 275, 10):
            a.box(x+2, v, 15, 2, "692032")
    a.box(527, 218, 24, 72, "ffbb41")
    a.box(529, 226, 20, 60, "ffda69")
    a.box(530, 241, 18, 43, "e06723")
    a.box(536, 247, 12, 37, "8b2d25")
    a.box(529, 244, 20, 2, "9d3a29")
    a.box(529, 280, 20, 6, "ffaf3a")
    a.box(529, 226, 20, 3, "fffab8")
    a.box(529, 236, 20, 1, "da6830")
    for u in range(530, 548, 4):
        a.box(u, 237, 2, 3, "a63d31")
    for u in (531, 537, 543):
        a.box(u, 248, 5, 23, "fb812d")
        a.box(u+1, 249, 3, 14, "ffcf55")
        a.box(u, 254, 4, 1, "ba4628")
    a.box(531, 271, 17, 3, "ad3832")
    a.box(530, 278, 19, 1, "fe9c32")
    # Two silhouettes waiting for the last train, and a uniformed attendant.
    for x, y, cap in [(438, 247, False), (448, 250, False), (639, 242, True)]:
        a.oval(x, y, 4, 5, ink)
        a.box(x-2, y+4, 5, 5, ink)
        a.oval(x, y+12, 6, 6, ink)
        if cap:
            a.box(x-6, y-5, 12, 3, ink)
            a.box(x-8, y-3, 13, 1, ink)
            a.box(x-4, y+7, 9, 1, "df4932")
    for x in (420, 620):
        a.box(x, 255, 46, 3, "3b1426")
        a.box(x+1, 258, 44, 9, "631932")
    for x in (405, 469, 502, 571, 602, 678):
        a.box(x, 207, 7, 86, ink)
        a.box(x+1, 209, 2, 76, "944431")
        a.box(x+1, 215, 1, 57, "ff8f39")
        a.box(x-2, 278, 11, 15, "2d1732")
        a.box(x-2, 278, 11, 2, "ac5038")
        for k in (-1, 1):
            a.line([(x+3, 231), (x+3+k*17, 209)], "2d1426", 3)
            a.line([(x+3, 233), (x+3+k*17, 211)], "c35731")
    for x in (483, 581):
        a.box(x, 231, 14, 24, "4c233b")
        a.box(x+1, 232, 12, 21, "ffcd7e")
        a.box(x+2, 233, 10, 3, "d94832")
        for v in range(237, 252, 2):
            a.box(x+2, v, rng.randint(5, 10), 1, "94504a")


def station_roof(a):
    ink = "100d25"
    # Copper blue roof, tiled in stepped courses. The eaves flare out at each end.
    a.box(421, 158, 245, 8, ink)
    a.box(423, 158, 241, 2, "41416d")
    for v in range(8):
        y = 163+v*6
        margin = 5*v+v*v//6
        left, right = 423-margin, 663+margin
        a.box(left, y, right-left, 6, "1e1c43")
        for x in range(left, right, 6):
            tone = rng.choice(["242351", "24284e", "282c5b", "2c3765", "303268"])
            a.box(x, y, 5, 5, tone)
            a.box(x, y, 1, 4, "41487a")
            a.box(x, y+4, 4, 1, rng.choice(["3b4075", "353764", "4a5382"]))
            if rng.random() < .21:
                a.box(x, y+4, rng.randint(1, 4), 1, "717fb4")
    for x in range(427, 660, 9):
        a.box(x, 159, 4, 2, "4a5985")
    a.light(621, 167, 54, "3589de", .22, 18)
    a.light(435, 165, 59, "4e7bcf", .2, 23)
    for x, k in [(423, -1), (663, 1)]:
        a.line([(x, 162), (x+23*k, 193), (x+45*k, 206)], ink, 5)
        a.line([(x, 159), (x+23*k, 190), (x+45*k, 203)], "536299", 2)
        a.box(x-2, 154, 6, 6, ink)
        a.box(x-1, 154, 4, 1, "7782bc")
    a.box(375, 206, 340, 11, ink)
    a.box(376, 207, 337, 2, "434671")
    a.box(377, 211, 335, 2, "643347")
    a.box(380, 214, 329, 1, "ec733a")
    for x in range(382, 710, 8):
        a.box(x, 207, 3, 10, "23172e")
        a.box(x, 212, 3, 2, "9f4740")
    # Exposed timber in the high central gable, with the clock set into it.
    c = 539
    a.poly([(c-64, 202), (c, 124), (c+64, 202)], "32152b")
    a.poly([(c-58, 202), (c, 134), (c+58, 202)], "ac4c2d")
    for u in range(-50, 51, 5):
        y = 136+abs(u)*7//6
        a.box(c+u, y, 4, 202-y, "b95831" if abs(u) < 31 else "ad4436")
        a.box(c+u, y, 1, 202-y, "e97b42")
        a.box(c+u, y+1, 4, 5, "78303b")
        a.box(c+u+1, rng.randint(y, 196), 1, 5, "f97831")
    for u in [-34, -19, 0, 19, 34]:
        y = 131+abs(u)*7//6
        a.box(c+u-2, y, 5, 203-y, "422032")
        a.box(c+u-2, y, 1, 203-y, "ffb955")
    a.box(484, 188, 110, 5, "4e2032")
    a.box(486, 192, 106, 1, "ffb346")
    for off, width, ink in [(0, 11, "100c21"), (-4, 6, "262853"), (-7, 2, "7075a3"),
                            (3, 2, "c24e31"), (5, 1, "ffb143")]:
        a.line([(c-72, 205+off), (c-60, 196+off), (c, 123+off),
                (c+60, 196+off), (c+72, 205+off)], ink, width)
    a.box(c-5, 116, 11, 6, "161531")
    a.box(c-3, 115, 7, 2, "7580ad")
    a.box(c-2, 121, 5, 6, "e46932")
    for sign in (-1, 1):
        a.line([(c+sign*21, 176), (c+sign*32, 187)], "5d2531", 3)
        a.line([(c+sign*21, 178), (c+sign*32, 189)], "ffb040")
    a.light(c, 168, 34, "ff9227", .54)
    for r, color in [(18, "2a1227"), (16, "96402b"), (15, "ffb843"),
                     (14, "60222d"), (13, "ffed93"), (11, "fffac5")]:
        a.oval(c, 168, r, r, color)
    for k in range(12):
        theta = k*pi/6
        a.line([(round(c+cos(theta)*r), round(168+sin(theta)*r)) for r in (11, 12)], "693344")
    a.line([(c-6, 164), (c, 168), (c+8, 162)], "311833", 2)
    a.oval(c, 168, 1, 1, "bc3a30")
    cat(a, 617, 157, "12122b", "8496d0")


def station_board(a, x, y):
    # Hand-set 11-pixel lettering: 星見駅 (Hoshimi, the stargazing station).
    characters = [
        [".#########.", ".#.......#.", ".#########.", ".#.......#.", ".#########.",
         ".#...#.....", ".#########.", "#....#.....", "..#######..", ".....#.....", "###########"],
        ["..#######..", "..#.....#..", "..#######..", "..#.....#..", "..#######..",
         "..#.....#..", "..#######..", "...#...#...", "...#...#...", "..#....#..#", "##.....####"],
        ["######.####", "#..#...#..#", "#####..#..#", "#..#...#..#", "#####..####",
         "#..#...#.#.", "######.#.#.", ".....#.#.#.", "#.#..#.#..#", "#.##.#.#..#", "#...##.#..#"],
    ]
    a.box(x-40, y-4, 81, 23, "251128")
    a.box(x-38, y-2, 77, 18, "b45534")
    a.box(x-36, y-1, 73, 16, "20142c")
    a.box(x-34, y, 69, 14, "ffca61")
    a.box(x-33, y, 67, 12, "fff0a6")
    for k, glyph in enumerate(characters):
        for j, row in enumerate(glyph):
            for i, p in enumerate(row):
                if p == "#":
                    a.dot(x-21+k*16+i, y+j+1, "34142d")
    for u in (x-29, x+29):
        a.box(u-2, y+5, 5, 3, "b92a36")
        a.box(u-1, y+4, 3, 5, "b92a36")
    a.light(x, y+6, 54, "ffb63c", .11, 19)


def town():
    a = star_river()
    rooftops(a)
    indigo = ("090921", "0d0e27", "121438", "21204d", "31316a", "585296")
    garden = ("150d2a", "26122f", "461b42", "842752", "c8424a", "ff8753")
    for x, y, h in [(16, 293, 114), (124, 287, 77), (218, 296, 66), (286, 281, 34),
                    (369, 285, 70), (695, 260, 46), (791, 283, 116)]:
        crown(a, x, y, h, indigo, .49)
    crown(a, 729, 280, 97, garden, .49)
    a.box(328, 284, 411, 31, "32162a")
    a.box(372, 287, 360, 7, "a84431")
    station_windows(a)
    station_roof(a)
    station_board(a, 539, 201)
    for x in [401, 425, 457, 490, 587, 619, 651, 677, 698]:
        chochin(a, x, 225, x in (401, 490, 587, 698))
    for x in (446, 539, 637):
        a.light(x, 245, 43, "ff6b1a", .25)
    # Pools of light gather beneath individual paper lanterns.
    spill = sum(glow(x, 229, 19, 23) for x in [425, 457, 490, 587, 619, 651, 677])
    timber = ((X >= 404) & (X < 683) & (Y >= 218) & (Y < 290))
    fade = np.minimum(.75, (.17+np.clip((Y-236)/75, 0, 1))*(1-.57*spill))
    a.paste(Art.pixels(np.broadcast_to(rgb("271433"), (H, W, 3)), fade*timber))
    a.light(539, 244, 15, "fff390", .32, 30)
    a.box(530, 226, 18, 2, "fffbb8")
    for x in (425, 457, 619, 651, 677):
        a.light(x, 225, 10, "ffda4a", .71)
        a.box(x-1, 220, 3, 10, "fff7ae")
    for x in range(372, 715):
        color = lerp("512032", "ff9946", .82*rng.random()**3)
        a.box(x, rng.randrange(287, 296), rng.randint(1, 6), 1, color)
    # A covered timetable and postbox under the last lantern.
    for x in (355, 390):
        a.box(x, 238, 4, 56, "100d23")
    a.box(351, 235, 46, 35, "261734")
    a.box(354, 237, 40, 28, "deb078")
    a.box(355, 238, 38, 5, "6d3040")
    for x in (356, 375):
        for y in range(245, 264, 3):
            a.box(x, y, rng.randint(8, 17), 1, "955549")
    a.box(347, 231, 54, 6, "21132c")
    a.box(351, 235, 46, 1, "ffdc68")
    a.light(373, 238, 24, "ff9c45", .46)
    a.oval(400, 259, 8, 5, "e34a35")
    a.box(392, 259, 17, 21, "ba2635")
    a.box(394, 259, 3, 20, "fd5b29")
    a.box(396, 261, 10, 3, "310e26")
    a.box(397, 267, 7, 1, "ffd591")
    a.box(397, 269, 7, 1, "ffd591")
    a.box(400, 270, 1, 4, "ffd591")
    a.box(397, 280, 7, 11, "3a162e")
    for x, y in [(170, 229), (249, 238), (312, 218), (742, 212)]:
        a.box(x-2, y, 5, 299-y, "111029")
        a.box(x, y, 1, 37, "985056")
        a.box(x-5, y-6, 11, 14, "131029")
        a.poly([(x-8, y-5), (x, y-12), (x+8, y-5)], "151229")
        a.light(x, y, 23, "ff5026", .44)
        a.light(x, y, 11, "ffad21", .76)
        a.box(x-3, y-4, 7, 10, "ffba44")
        a.box(x-1, y-4, 3, 9, "fffaac")
        a.box(x-4, y+6, 9, 1, "763243")
    for x in (0, 61, 137, 229, 272, 326, 705, 753, 796):
        crown(a, x, 311, rng.randint(25, 44 if 220 < x <= 326 else 77), indigo, .69)
    for _ in range(83):
        x = rng.choice([rng.randrange(164, 354), rng.randrange(724, W)])
        y = rng.randint(183, 237)
        color = rng.choice(["ff7375", "ffc765", "ff935e", "8197cd"])
        a.light(x, y, 3, color, .31)
        a.box(x, y, rng.choice([1, 2]), 1, color)
    # Stone revetment above a canal. The bridge gaps reveal broken gold and
    # vermilion reflections from the station's windows.
    a.box(0, 297, W, 36, "100e28")
    for j in range(4):
        for i in range(-23+j%2*11, W, 23):
            a.box(i, 298+8*j, 22, 7, rng.choice(["201932", "271a33", "18142d"]))
            a.box(i, 298+8*j, 20, 1, "31203f")
    a.box(0, 296, W, 1, "552747")
    water = ramp([(330, "21143a"), (357, "1c1232"), (417, "100f28"), (480, "08091e")])
    wave = noise(15, 1.1)*.43+noise(5, 1)*.17+noise(38, 2)*.19
    reflections = [(169, 16, "725178"), (238, 34, "4951b0"), (312, 19, "f35446"),
                   (376, 22, "fa6357"), (439, 31, "eb493a"), (539, 53, "ffa237"),
                   (626, 36, "ff5b32"), (694, 13, "ff7551"), (742, 18, "cc625a")]
    for x, w, ink in reflections:
        energy = np.exp(-((X-x+wave*22)/w)**2-(Y-329)/71)*np.maximum(0, wave+.51)
        water += (np.minimum(1, energy))[..., None]*rgb(ink)
    a.paste(Art.pixels(water, Y >= 331))
    for _ in range(1821):
        x, w, ink = rng.choice(reflections)
        u, v = round(rng.gauss(x, w*.74)), rng.randint(332, 441)
        if 0 <= u < W:
            c = lerp(ink, "fff7a1", rng.uniform(.08, .97))
            a.box(u, v, rng.randint(1, 10), 1,
                  lerp(a.img.getpixel((u, v))[:3], c, rng.random()*.95*(449-v)/120))
    a.light(542, 307, 94, "ff5d11", .18, 14)
    return a


if __name__ == "__main__":
    for scene, seed in [(fields, 823), (valley, 1204), (tunnel, 308), (town, 2240)]:
        rng.seed(seed)
        np.random.seed(seed)
        scene().save(f"ride/{scene.__name__}")
