"""Paint two little sanctuaries and their animation cels on the native pixel grid."""

from math import cos, pi, sin
import random as rng

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

from pixels import (Art, H, W, X, Y, cumulus, glow, lerp, mix, noise, preview, ramp,
                    rgb, spark, stars, terrain, thicket, wisps)


def curve(points):
    """Sample a hand-set contour in proportion to the length of each segment."""
    lengths = np.linalg.norm(np.diff(points, axis=0)[:, :2], axis=1)
    dist = np.r_[0, lengths.cumsum()]
    return CubicSpline(dist, points, bc_type="natural")(np.linspace(0, dist[-1], int(dist[-1])+2))


def grade(art, light):
    data = np.asarray(art.img)
    return Art.pixels(data[:, :, :3] + light, data[:, :, 3] / 255)


# ---- The lantern oak ---------------------------------------------------------

BARK = ("121624", "1c1c29", "30202c", "452833", "603537", "734134", "986044")
MOSS = ("10232c", "133632", "1c513c", "348348", "7ca644")
JADE = ("0a2029", "0a3335", "105045", "197659", "3eaa6a")
FERN = ("081623", "0c252f", "10383b", "135344", "267352")
BRASS = "f6af4a"


def limb(art, knots, colors):
    """A tapered, twisting branch. The grain follows the local normal of the trunk."""
    spine = curve(knots)
    normal = np.gradient(spine[:, :2], axis=0)[:, ::-1] * [-1, 1]
    normal *= np.maximum(1, spine[:, 2:]) / np.maximum(.01, np.linalg.norm(normal, axis=1)[:, None])
    t = np.arange(len(spine))
    depth = np.max(spine[:, 2])
    phase = rng.random()*6

    def grain(f):
        warp = np.sin(t*.04+f*7+phase)*.04 + np.sin(t*.121+f*13)*.018
        return spine[:, :2] + normal*(f+warp)[:, None]

    def ribbon(left, right, ink):
        art.poly([*map(tuple, left), *map(tuple, right[::-1])], ink)

    ribbon(grain(-1), grain(1), colors[0])
    n = int(depth*.46)+3
    for j in range(n):
        f = j*2/n-1
        end = f+2/n
        shade = min(len(colors)-2, int((f+1)*.32*len(colors)+rng.random()*.9))
        ribbon(grain(f), grain(end), colors[shade])
        if depth < 9:
            continue
        for _ in range(3+len(t)//38):
            k = rng.randint(0, len(t)-3)
            l = k+rng.randint(6, 72)
            edge = rng.uniform(f, end)
            path = grain(edge)[k:l]
            inset = grain(edge+rng.uniform(.012, .4/n))[k:l]
            c = rng.choice([max(0, shade-2), shade, shade+1])
            ribbon(path, inset, colors[c])
            if len(path) > 24:
                art.line(list(map(tuple, path[:13])), colors[max(0, c-1)])


def leaves(art, x, y, w, h, palette, size=1):
    """Overlapping boughs; clusters break up into small paired leaves at the edge."""
    for _ in range(6+int(w*h/(64*size*size))):
        angle, r = rng.random()*pi*2, rng.random()**.52
        u, v = int(x+w*cos(angle)*r), int(y+h*sin(angle)*r)
        s = rng.randint(5, 11)*size
        index = min(2, max(0, int((y-v)/h*1.56+rng.random()*1.7)))
        art.oval(u, v, s, s//2+1, palette[index])
        for _ in range(22):
            a, rad = rng.random()*pi*2, s*rng.uniform(.41, 1.35)
            i, j = int(u+cos(a)*rad), int(v+sin(a)*rad*.62)
            pen = min(4, max(0, int(index-sin(a)*.88+rng.random()*1.42)))
            length = rng.randint(1, 3)*size
            art.box(i, j, length, size, palette[pen])
            if length > 1:
                art.box(i+rng.choice([-1, 0, 1]), j-1, length-1, size, palette[pen])
            if rng.random() < .12:
                art.dot(i, j-1, palette[min(4, pen+1)])


def vine(art, x, y, height, palette=JADE):
    a = rng.random()*6
    for j in range(height):
        u = x+round(2*sin(j*.16+a)+3*sin(j*.08))
        art.box(u, y+j, 1, 2, palette[1])
        if rng.randrange(4) == 0:
            d = rng.choice([-1, 1])
            w = rng.randint(2, 5)
            art.poly([(u, y+j), (u+3*d, y+j), (u+w*d, y+j+5), (u+d, y+j+3)],
                     palette[rng.randint(1, 3)])
            art.box(u+d, y+j, 2, 1, palette[4])


def forest():
    mist = ramp([(0, "082a33"), (99, "0e5858"), (188, "399d82"),
                 (268, "5db69b"), (340, "297e7e"), (457, "122342")])
    mist += glow(374, 123, 120, 157)[..., None]*rgb("9b8b47")
    mist += (noise(36, 65)*6+noise(11, 4)*2)[..., None]
    sky = Art.pixels(mist)
    for stage in range(3):
        woods = Art()
        tone = ["227672", "114f56", "0b363e"][stage]
        palette = ["22756a", "145657", "0a3843"][stage]
        crown = [lerp(palette, "41ae73", b*.13) for b in range(5)]
        x = -29
        while x < W:
            h = rng.randint(104, 269)
            if stage == 2 and 283 < x < 452:
                x += 132
            w = rng.randint(3, 12)*(stage+1)
            drift = rng.randint(-40, 50)
            mid = x+drift//2+rng.randint(-15, 15)
            trunk = [(x, 340), (mid, h), (x+drift, -36)]
            woods.line(trunk, tone, w)
            woods.poly([(x-w, 341), (mid, h-22), (x+w, 334)], tone)
            for d in [-1, 1]:
                j = rng.randint(30, h)
                u = int(np.interp(j, [0, h, 340], [x+drift, mid, x]))
                dx = rng.randint(26, 75)*d
                woods.line([(u, j), (u+dx//2, j-34), (u+dx, j-48)], tone, 1+w//3)
                leaves(woods, u+dx, j-56, 34+stage*9, 14+stage*4, crown)
                if stage:
                    vine(woods, u+dx, j-55, rng.randint(27, 92), crown)
            x += rng.randint(13, 43)*(stage+1)
        ridge = terrain([(0, 217), (139, 239), (308, 286), (393, 293),
                         (621, 238), (800, 224)], 1.24) + 11*stage
        thicket(woods, ridge, crown[:4])
        opacity = .72+stage*.09-.42*glow(365, 237, 136, 117)
        woods.img.putalpha(Image.fromarray((np.asarray(woods.img)[:, :, 3]*opacity).astype("uint8")))
        sky.paste(woods)

    # Light slanting through the opening in the canopy and a still, shaded pool.
    bands = (X-422+Y*.45)/(1+Y*.001)
    shafts = sum(np.exp(-((bands-x)/r)**2)*a for x, r, a in [
        (-85, 17, .33), (-55, 4, .2), (-18, 23, .84), (6, 6, .22),
        (29, 4, .43), (45, 8, .32), (76, 22, .3), (119, 8, .3)])
    sun = (shafts+.17)*glow(374, 119, 147, 154)
    sky = grade(sky, sun[..., None]*rgb("6d7234") +
                glow(352, 277, 122, 46)[..., None]*rgb("0a4038"))
    sky.light(404, 86, 94, "f3ff92", .52)
    wav = noise(26, 1.3)+noise(5, 1.1)*.62
    u = np.clip(X+wav*(Y-309)*.077, 0, W-1).astype(int)
    v = np.clip(618-Y+wav*3, 0, H-1).astype(int)
    water = mix(np.asarray(sky.img)[v, u, :3], "04162c", .45+(Y-307)*.004+wav*.13)
    water += glow(429, 361, 54, 66)[..., None]*rgb("552719")
    sky.paste(Art.pixels(water, Y > 309))
    for _ in range(615):
        x, y = rng.randint(176, 500), rng.randint(310, 427)
        ink = rng.choice(["68dfba", "a8eaa1", "288883", "1a6869"]) if x < 401 else BRASS
        sky.box(x, y, rng.randint(1, 10), 1, lerp(sky.img.getpixel((x, y))[:3], ink, rng.random()*.78))
    # A second oak across the ravine.
    bark = ("081928", "0a2230", "0d2833", "113c3d", "204748", "34654d")
    limb(sky, [(111, 366, 66), (166, 219, 46), (203, 104, 31), (164, -36, 24)], bark)
    limb(sky, [(183, 171, 31), (222, 116, 21), (309, 77, 12), (370, -4, 3)], bark)
    limb(sky, [(180, 250, 18), (225, 217, 13), (236, 183, 6), (268, 153, 1)], bark)
    limb(sky, [(189, 187, 17), (98, 126, 14), (78, 85, 10), (-12, 51, 2)], bark)
    for x, y, w in [(5, 102, 80), (110, 117, 52), (226, 59, 95),
                    (330, 19, 50), (288, 67, 42), (65, 242, 55), (258, 166, 29)]:
        leaves(sky, x, y, w, int(w*.54), JADE, 2 if w > 70 else 1)
    for x, y, h in [(223, 89, 63), (290, 74, 64), (303, 79, 102), (326, 62, 37),
                    (331, 59, 51), (337, 48, 32), (349, 26, 61)]:
        vine(sky, x, y, h)
    ridge = terrain([(0, 242), (151, 254), (225, 272), (271, 297),
                     (305, 348), (372, 482), (780, 492)], .56)
    thicket(sky, ridge, FERN[:4])
    for x in range(-2, 303, 10):
        leaves(sky, x, ridge[x]-6, 17, 12, rng.choice([JADE, FERN]))
    return sky.save("library/sky")


def lantern(art, x, y, hook):
    art.box(x, hook, 1, y-hook, "17162a")
    for j in range(hook+4, y-8, 5):
        art.box(x-1, j, 3, 1, "705a3a")
    art.light(x, y, 29, "ff921a", .37)
    art.poly([(x-7, y-5), (x, y-11), (x+7, y-5), (x+4, y+7),
              (x, y+10), (x-4, y+7)], "2c1821")
    art.poly([(x-5, y-5), (x+5, y-5), (x+3, y+5), (x-3, y+5)], "ff981b")
    art.box(x-3, y-4, 7, 8, "fff2a2")
    for d in (-3, 3):
        art.box(x+d, y-5, 1, 11, "a0401d")
    art.box(x-6, y-6, 13, 1, BRASS)
    art.light(x, y, 9, "ff9e16", .68)
    art.box(x-1, y-3, 3, 7, "fffbd1")
    art.dot(x, y+10, "ffb34c")


def oak():
    a = Art()
    edge = terrain([(0, 516), (306, 475), (371, 404), (461, 365), (679, 323),
                    (800, 255)], .71)
    thicket(a, edge, FERN[:4])
    for branch in [
        [(368, -24, 19), (372, 33, 15), (396, 77, 21), (481, 124, 30), (509, 196, 40)],
        [(296, -5, 4), (332, 36, 8), (395, 62, 15), (443, 97, 22)],
        [(461, -18, 42), (484, 38, 35), (544, 86, 55), (571, 143, 71)],
        [(773, -38, 22), (735, 47, 31), (696, 118, 29), (635, 180, 40)],
        [(823, 49, 7), (775, 97, 13), (705, 117, 20), (635, 196, 39)],
        [(572, -28, 112), (584, 74, 85), (564, 202, 105), (573, 306, 116), (592, 395, 175)],
        [(557, 77, 26), (490, 167, 28), (452, 291, 15), (455, 346, 18),
         (402, 389, 12), (370, 436, 4)],
        [(605, 210, 33), (660, 257, 32), (706, 345, 29), (762, 391, 16), (818, 388, 4)],
        [(502, 307, 28), (489, 362, 25), (425, 413, 13), (417, 457, 2)],
        [(593, 318, 50), (645, 377, 25), (662, 434, 13), (697, 462, 3)],
    ]:
        limb(a, branch, BARK)
    for x, y, w in [(371, 7, 60), (422, 61, 36), (437, 82, 17), (499, 31, 69),
                    (509, 86, 27), (632, 15, 48), (686, 86, 52), (745, 67, 49),
                    (774, 94, 25), (703, 317, 38), (454, 353, 25), (641, 377, 30)]:
        leaves(a, x, y, w, w*.46, JADE, 2 if w > 45 else 1)
    for x, y, h in [(375, 45, 48), (389, 71, 63), (413, 93, 52),
                    (432, 91, 87), (452, 99, 46), (482, 56, 72), (727, 101, 51),
                    (753, 106, 99), (769, 91, 41), (779, 94, 53)]:
        vine(a, x, y, h, MOSS)
    lantern(a, 401, 150, 82)
    lantern(a, 722, 164, 97)
    # Colour bounced off the lanterns on the underside of the boughs.
    return grade(a, glow(376, 89, 94, 113)[..., None]*rgb("29612e") +
                 glow(562, 203, 178, 196)[..., None]*rgb("310900"))


def beam(a, x, y, w, h):
    a.box(x, y, w, h, "221221")
    a.box(x+1, y+1, w-2, h-3, "73322a")
    a.box(x, y+1, w, 1, "c5632e")
    a.box(x+1, y, w-2, 1, "f9a844")
    for _ in range(w//6):
        a.box(x+rng.randint(1, w-10), y+rng.randint(2, max(2, h-3)),
              rng.randint(2, 9), 1, rng.choice(["91432b", "552320", "4a2026"]))


def shelves(a, x, y, w, rows, step):
    # Rows of individually sized volumes, occasional flat stacks and leaning books.
    a.box(x-3, y-2, w+6, step*rows+5, "301522")
    palette = ["c03822", "dc5b16", "269170", "0d5867", "d29620", "ea9b27",
               "a92132", "6a2052", "18635c", "73212c", "db7721"]
    for row in range(rows):
        j = y+(row+1)*step-3
        a.box(x, j-step+4, w, step-4, "32101b")
        u = x+1
        while u < x+w-2:
            if rng.random() < .088 and x+w-u > 13:
                for level in range(rng.randint(2, 4)):
                    left = u+rng.randrange(3)
                    a.box(left, j-2-level*3, 10, 2, rng.choice(palette))
                    a.box(left, j-2-level*3, 8, 1, "e8aa62")
                u += 13
                continue
            ink = rng.choice(palette)
            h, b = rng.randint(step-10, step-5), rng.randint(2, 5)
            slant = 3 if rng.random() < .11 and u+b+4 < x+w else 0
            for k in range(h):
                i = u+round(slant*k/h)
                a.box(i, j-k, b, 1, ink)
                a.dot(i+b-1, j-k, "2c101b")
                a.dot(i, j-k, lerp(ink, "ffe574", .26))
            if rng.random() < .78:
                a.box(u+slant, j-h+2, b-1, 1, "f7b954")
                a.box(u, j-2, b-1, 1, "e78736")
            if b > 3:
                a.box(u+1+slant//2, j-h//2, 2, 2, "ffdc7a")
            u += b+slant
        a.box(x-2, j+1, w+4, 3, "351423")
        a.box(x-2, j+1, w+4, 1, "d8792c")
        a.box(x-2, j+2, w+4, 1, "883629")
    for u in (x-3, x+w):
        a.box(u, y-2, 4, step*rows+5, "522025")
        a.box(u, y-2, 1, step*rows+4, "e48838")


def balcony(a, x, right, y, gap):
    beam(a, x-3, y, right-x+6, 10)
    beam(a, x+3, y+8, right-x-6, 5)
    for start, end in [(x, x+gap), (right-gap, right)]:
        for i in range(start+1, end, 6):
            a.box(i, y-11, 2, 12, "441921")
            a.box(i, y-10, 1, 8, "b55422")
        a.box(start, y-14, gap, 4, "3e1824")
        a.box(start, y-14, gap, 1, "ffb744")
        for i in [start, end]:
            a.box(i-2, y-16, 5, 19, "381925")
            a.box(i-1, y-16, 2, 17, "8d3d2a")
            a.oval(i, y-16, 3, 3, "451922")
            a.box(i-2, y-18, 4, 2, BRASS)


def ladder(a, x, y, dx, dy):
    for i in range(2, dy-1, 8):
        u = round(x+i*dx/dy)
        a.box(u, y-i-1, 16, 4, "291322")
        a.box(u, y-i, 16, 1, "cf672b")
        a.box(u, y-i-1, 16, 1, "ffbc50")
    for u in (x, x+16):
        a.line([(u, y+2), (u+dx, y-dy)], "301625", 5)
        a.line([(u, y+1), (u+dx, y-dy)], "a94422", 3)
        a.line([(u-1, y), (u+dx-1, y-dy)], "ffb545", 1)
        a.box(u+dx-2, y-dy, 4, 2, "ffd670")


def bridge(a, x, y, end, tip, sag):
    """Suspension ropes and uneven planks lit along the upper edge."""
    def height(u):
        p = (u-x)/(end-x)
        return round(y+(tip-y)*p+4*p*(1-p)*sag)

    for u in range(x, end):
        j = height(u)
        a.box(u, j, 1, 7, "201524")
        a.box(u, j, 1, 3, "813829")
        if (u-x) % 7 != 6:
            a.box(u, j-1, 1, 2, "d7752c")
        if (u-x) % 20 == 0:
            a.box(u-1, j-23, 3, 28, "251723")
            a.box(u-1, j-23, 1, 26, "ae532b")
            a.box(u-1, j-23, 4, 2, "de8029")
        if (u-x) % 5 == 0:
            a.box(u, j-17, 1, 17, "392126")
        a.box(u, j-20, 1, 3, "2d1923")
        a.dot(u, j-20, "d98735")
    a.arc(x, y+4, end, tip+4, sag+8, "211325")
    for u in range(x+11, end, 40):
        j = height(u)-17
        a.light(u, j, 6, "ff9720", .72)
        a.box(u-1, j-1, 3, 3, "ffdf66")
        a.dot(u, j, "fffce4")
    for u in [x, end]:
        a.box(u-3, height(u)-29, 7, 36, "341924")
        a.box(u-1, height(u)-29, 2, 31, "ac4320")
        lantern(a, u, height(u)-31, height(u)-40)


def gable(a):
    # The curved cornice and overlapping scales are set along the same eave.
    roof = curve([(429, 153), (454, 158), (502, 142), (547, 99), (563, 76),
                  (581, 101), (622, 141), (661, 155), (694, 149)])
    line = [(int(u), int(v)) for u, v in roof]
    a.poly([*line, (638, 217), (482, 218)], "411a20")
    for n, c in [(21, "29121c"), (17, "8b3322"), (14, "f58525"),
                 (12, "61231e"), (8, "341823"), (6, "ae4c22")]:
        a.line([(u, v+n) for u, v in line], c, 3)
    a.line(line, "191321", 7)
    for k in range(6, -1, -1):
        for x in range(429+4*(k % 2), 691, 9):
            y = int(np.interp(x, roof[:, 0], roof[:, 1]))-k*4
            d = int(np.interp(x+9, roof[:, 0], roof[:, 1]))-k*4
            shade = rng.choice(["124044", "105050", "1f574f", "183742", "225149"])
            c = lerp(shade, "b2a748", (.26 if x < 563 else .08)*rng.random())
            a.poly([(x, y), (x, y-4), (x+8, d-4), (x+8, d), (x+5, (y+d)//2+2),
                    (x+2, y+2)], "0b2029")
            a.poly([(x+1, y), (x+1, y-4), (x+8, d-4), (x+8, d-1),
                    (x+4, (y+d)//2+1)], c)
            a.line([(x, y-4), (x+7, d-4)], lerp(c, "8ddd74", rng.random()*.48))
    for x, y, w in [(447, 130, 27), (492, 118, 24), (623, 115, 24), (680, 125, 22)]:
        leaves(a, x, y, w, 9, MOSS)
    for x, y, h in [(439, 132, 63), (460, 142, 48), (463, 130, 37), (667, 128, 43), (681, 133, 74)]:
        vine(a, x, y, h, MOSS)
    for x, y in [(432, 160), (691, 156)]:
        a.oval(x, y, 7, 8, "321c23")
        a.oval(x, y, 5, 6, "d2722c")
        a.oval(x, y, 4, 5, "672424")
        spark(a, x, y, "ffed8c", 2)
    a.box(561, 43, 4, 40, "441922")
    a.box(562, 51, 1, 29, BRASS)
    a.oval(563, 67, 5, 3, "81332b")
    a.box(560, 65, 7, 2, "ffdc70")
    a.light(563, 42, 24, "ff9823", .35)
    for y in range(-14, 15):
        for x in range(-14, 15):
            if x*x+y*y < 164 and (x-5)**2+(y+5)**2 > 115:
                a.dot(563+x, 43+y, "ffda68")
    spark(a, 568, 38, "fffabc", 2)


def rose_window(a, x, y):
    for r, c in [(42, "29141d"), (40, "994023"), (38, "ffaf39"), (37, "481523"),
                 (33, "c85b19"), (32, "ff9e17"), (29, "ffdd51"), (27, "fff487")]:
        a.oval(x, y, r, r, c)
    for i in range(16):
        angle = i*pi/8
        u = x+round(35*cos(angle))
        v = y+round(35*sin(angle))
        a.oval(u, v, 1, 1, BRASS)
        if i % 2 == 0:
            a.line([(x, y), (u, v)], "7f3119", 2)
    for i in range(8):
        angle = i*pi/4+pi/8
        u = x+round(20*cos(angle))
        v = y+round(20*sin(angle))
        a.oval(u, v, 9, 9, "a64314")
        a.oval(u, v, 7, 7, "ffb21f")
        a.oval(u, v, 5, 5, "fff388")
    a.oval(x, y, 14, 14, "70251b")
    a.oval(x, y, 12, 12, "ffb619")
    a.poly([(x, y-13), (x+4, y-4), (x+12, y), (x+4, y+4), (x, y+13),
            (x-4, y+4), (x-12, y), (x-4, y-4)], "fffddd")
    a.light(x, y, 45, "ff9615", .26)
    a.light(x, y, 14, "fff672", .47)


def candles(a, x, y, h):
    a.box(x-2, y-h, 5, h, "a63a21")
    a.box(x-1, y-h, 3, h, "ffce5b")
    a.box(x-1, y-h, 1, h, "fff7bc")
    a.box(x-3, y-1, 7, 2, "9d4023")
    a.box(x-4, y, 9, 1, "fda334")
    a.light(x, y-h-4, 15, "ff8211", .7)
    a.light(x, y-h-4, 6, "ffcc32", .87)
    a.oval(x, y-h-4, 1, 2, "fff99b")
    a.box(x, y-h-7, 1, 5, "ffffea")


def reading_room():
    a = oak()
    bridge(a, 649, 228, 800, 179, 20)
    bridge(a, 272, 297, 454, 320, 27)
    a.box(460, 172, 207, 153, "351520")
    for x in [468, 523, 605]:
        a.box(x, 174, 50, 143, "b3461d")
    gable(a)
    # A gallery of bookcases wraps around the luminous rose window.
    shelves(a, 477, 177, 51, 3, 17)
    shelves(a, 599, 177, 51, 3, 17)
    for x in (468, 531, 595, 658):
        a.box(x-4, 171, 9, 148, "4d1b20")
        a.box(x-3, 171, 2, 148, "ae4625")
        a.box(x+3, 170, 1, 149, "f7842d")
        for j in (175, 218, 246, 304):
            beam(a, x-6, j, 13, 7)
    rose_window(a, 563, 166)
    beam(a, 529, 205, 68, 6)
    for i, c in enumerate(["972119", "115458", "b95112", "6f1316"]):
        x = [552, 555, 551, 554][i]
        a.box(x, 225-4*i, 21, 4, c)
        a.box(x+2, 226-4*i, 17, 2, "ffcc71")
    balcony(a, 438, 685, 229, 37)
    for x in (443, 681):
        u = 463 if x == 443 else 662
        a.line([(x, 240), (u, 259)], "2d1222", 6)
        a.line([(x, 240), (u, 259)], "b75b27", 2)
    ladder(a, 470, 228, 30, 66)
    lantern(a, 457, 201, 163)
    lantern(a, 670, 195, 164)
    for x, y, h in [(540, 228, 12), (546, 228, 6), (584, 228, 9), (609, 228, 8),
                    (452, 319, 16), (459, 319, 10), (659, 319, 12)]:
        candles(a, x, y, h)

    shelves(a, 473, 253, 54, 3, 22)
    shelves(a, 600, 253, 54, 3, 22)
    for rad, c in [(34, "30101e"), (32, "a6411d"), (30, "ffc04d"),
                   (29, "60211b"), (25, "301323"), (23, "531d27")]:
        a.oval(563, 282, rad, rad, c)
        a.box(563-rad, 282, rad*2+1, 39, c)
    for x in [544, 549, 554, 559, 564, 569, 574, 579]:
        a.box(x, 270, 4, 50, "381527")
    for x in (537, 590):
        a.box(x, 277, 2, 40, "f77a2c")
        beam(a, x-5, 302, 11, 6)
    # Reading lectern and pools of candle light.
    a.box(557, 302, 13, 19, "63231b")
    a.box(559, 302, 4, 18, "f1822a")
    beam(a, 546, 301, 35, 7)
    beam(a, 551, 317, 25, 4)
    for x, h in [(516, 9), (524, 15), (531, 6), (541, 8), (585, 10), (594, 15), (601, 7)]:
        candles(a, x, 318, h)
    ladder(a, 607, 320, 22, 89)
    for x, y in [(475, 248), (518, 250), (602, 249), (654, 247)]:
        a.light(x, y+8, 24, "ff6c13", .55)
        a.box(x-3, y-7, 7, 7, "ff8524")
        a.box(x-2, y-6, 5, 5, "fff790")
    balcony(a, 431, 692, 320, 58)
    for i in range(12):
        beam(a, 538-6*i, 328+6*i, 52+4*i, 7)
    for x, y, w in [(435, 240, 14), (680, 232, 17), (460, 324, 20), (666, 326, 19),
                    (701, 344, 39), (611, 348, 18), (504, 343, 23), (442, 375, 35)]:
        leaves(a, x, y, w, 9, MOSS)
        for _ in range(3):
            vine(a, x+rng.randint(-w, w), y, rng.randint(15, 40), MOSS)
    for x, y in [(498, 189), (620, 183), (491, 296), (646, 293), (549, 338)]:
        a.light(x, y, 32, "ff8210", .19, 18)
    # Gilt drops set into the gable and leaves creeping back over the joinery.
    for x, y in [(515, 158), (611, 158), (563, 111)]:
        a.box(x, y-9, 1, 9, "ae5024")
        a.poly([(x, y-5), (x+3, y), (x, y+6), (x-3, y)], "f9b44c")
        a.box(x-1, y-2, 3, 5, "44af8d")
    for x, y, h in [(651, 157, 29), (656, 159, 40), (448, 236, 23),
                    (462, 239, 51), (665, 241, 44), (661, 239, 24), (684, 240, 29)]:
        vine(a, x, y, h, MOSS)
    a.light(561, 198, 136, "ff640f", .07)
    a.light(558, 338, 77, "ff8e25", .16, 30)
    return a.save("library/oak")


def fern(a, x, y, scale):
    for k in range(8):
        w = (k-3.5)*scale*rng.uniform(1.2, 2.1)
        h = (7-abs(k-3.5))*scale*rng.uniform(.65, 1.3)
        ink = FERN[rng.randint(1, 3)]
        start = x, y
        for i in range(13):
            t = i/12
            u, v = int(x+w*t), int(y-h*t*(1.95-t))
            a.line([start, (u, v)], ink)
            for side in [-1, 1]:
                dx = int(side*scale*.9*(1-t**2)+w*.09)
                dy = int(-scale*.36*(1-t)+side*w*.07)
                a.line([(u, v), (u+dx, v+dy)], ink, 2)
                a.dot(u+dx, v+dy-1, "2c8455" if t > .63 else FERN[3])
            start = u, v


def mushroom(a, x, y, r, blue):
    bright, shade, rim = (("6cfff0", "1177aa", "41dcca") if blue else
                          ("fff591", "e74927", "ff992a"))
    a.light(x, y-r, r*2+2, rim, .30)
    a.line([(x-1, y), (x+1, y-r//2), (x, y-r)], shade, r//3+1)
    a.line([(x-2, y), (x, y-r//2), (x-1, y-r)], bright, r//6+1)
    a.oval(x, y-r, r, r//4, bright)
    for i in range(-r, r+1):
        h = int((r*r-i*i)**.5*.72)
        a.box(x+i, y-r-h, 1, h, shade)
        a.box(x+i, y-r-h, 1, h//3+1, rim)
    for i in (-.5, -.19, .43):
        a.box(x+int(r*i), y-r-int(r*(.5+i*.28)), 2, max(1, r//5), bright)
    a.light(x, y-r, r, bright, .18)


def undergrowth():
    rng.seed(1214)
    a = Art()
    far = terrain([(0, 228), (128, 288), (258, 342), (322, 404), (371, 423),
                   (445, 409), (513, 410), (610, 384), (729, 332), (800, 254)], .73)
    thicket(a, far, FERN[:4])
    for x in range(0, W, 11):
        leaves(a, x, far[x]+5, 19, rng.randint(8, 18), rng.choice([JADE, FERN, MOSS]))
    for x in range(0, W, 14):
        fern(a, x, far[x]+15, rng.randint(2, 6))
    near = terrain([(0, 286), (140, 335), (215, 361), (270, 430), (441, 455),
                    (601, 421), (706, 376), (798, 313)], 1.12)
    thicket(a, near, FERN[:4], 2)
    for x in [65, 169, 201, 229, 275, 344, 389, 402, 411, 473, 587, 632, 673, 713, 750]:
        for j in range(rng.randint(2, 5)):
            u = x+rng.randint(-15, 15)
            blue = x not in (169, 229, 344, 473, 632, 713)
            mushroom(a, u, far[u]+rng.randint(-5, 22), rng.randint(4, 12), blue)
    for _ in range(340):
        x = rng.randrange(W)
        y = near[x]+rng.randint(0, 37)
        h = rng.randint(9, 60)
        dx = rng.randint(-26, 21)
        a.line([(x, y), (x+dx//3, y-h*.68), (x+dx, y-h)], FERN[rng.randrange(3)], 2)
        if rng.random() < .36:
            a.box(x+dx, y-h, 3, 3, rng.choice(["e37e42", "237976", "678676"]))
            a.dot(x+dx, y-h, "ffda76")
    for x in (16, 74, 133, 211, 250, 395, 490, 590, 643, 696, 736, 792):
        fern(a, x, near[x]+15, 8)
    # Overhanging green canopy, with a gap to let the shafts of sunlight through.
    dark_bark = ("06121f", "081923", "0a212a", "0c2c2c", "123a37")
    limb(a, [(-94, 437, 79), (-14, 295, 74), (61, 94, 51), (32, -34, 38)], dark_bark)
    limb(a, [(39, 176, 29), (130, 45, 18), (283, -23, 4)], dark_bark)
    for x, y, w in [(8, 262, 81), (77, 273, 33), (65, 65, 112), (177, 8, 111),
                    (301, -18, 61), (508, 2, 52), (625, -13, 58), (762, 11, 108),
                    (794, 82, 47), (786, 259, 73)]:
        leaves(a, x, y, w, w*.65, FERN, 2)
    for x, y in [(110, 67), (166, 59), (210, 45), (486, 7), (681, 29), (794, 93)]:
        vine(a, x, y, rng.randint(47, 114), FERN)
    for x, y in [(61, 316), (137, 360), (197, 403), (324, 478), (735, 434), (794, 414)]:
        leaves(a, x, y, 51, 24, FERN, 2)
    for x, y in [(91, 111), (179, 48), (283, 16), (491, 18), (704, 62), (763, 61)]:
        for j in range(6):
            u, v = x+j*6, y+rng.randint(-11, 7)
            h = rng.randint(14, 41)
            a.box(u, v, 1, h, "193949")
            for i in range(8, h):
                width = 2 if i > h-6 else 4
                a.box(u+rng.randint(-width, 0), v+i, width, 2,
                      rng.choice(["315777", "326979", "24625f", "4b928c", "7f9ca4"]))
    return a.save("library/ferns")


def folios():
    """Nine 64 × 48 cels: the boards open, then one page turns right to left."""
    a = Art(64*9, 48)
    a.box(21, 10, 23, 29, "4b1828")
    a.box(22, 10, 21, 27, "d3472e")
    a.box(23, 35, 19, 3, "ffdf79")
    a.box(25, 12, 17, 21, "ffbd50")
    a.box(26, 13, 15, 19, "8f2833")
    spark(a, 33, 22, "fff8aa", 4)
    for frame in range(1, 9):
        x = frame*64+32
        spread = [0, 7, 14, 19, 22, 22, 22, 22, 22][frame]
        for side in [-1, 1]:
            for i in range(spread+3):
                p = i/spread
                u = x+side*i
                top = 16-round(p*max(2, 16-frame*3)+sin(pi*p)*4)
                a.box(u, top-1, 1, 23, "4f1c28")
                a.box(u, top, 1, 20, "bf3022")
                a.dot(u, top+20, "ffc944")
                if i < spread:
                    a.box(u, top, 1, 16, "fffcd9" if side < 0 else "fff2a3")
                    a.box(u, top+16, 1, 2, "fba72e")
                    a.dot(u, top+17, "fffebd")
                    if i > 2 and i < spread-3:
                        for k in (4, 7, 10, 13):
                            if (i+k) % 7:
                                a.dot(u, top+k, "c97a39")
        a.box(x, 16, 1, 18, "e6a145")
        a.box(x+4, 28, 3, 13, "cb1929")
        a.dot(x+5, 40, "ffcd50")
        if frame >= 5:
            edge = (6-frame)*9
            a.poly([(x+edge, 3+abs(edge)//3), (x+edge, 19+abs(edge)//3),
                    (x, 32), (x, 15)], "fffcea")
            a.line([(x+edge, 3+abs(edge)//3), (x+edge, 19+abs(edge)//3), (x, 32)], "ffda85")
    return a.save("library/folio")


def canopy(light):
    # The phone's taller crop extends above y=0. Continue the foliage a little
    # way down into the scene so that the parallax layers can move independently.
    a = Art(W, 125)
    a.box(0, 0, W, 101, "071724")
    for x in range(-10, W+25, 32):
        leaves(a, x, rng.randint(40, 69), 38, 29, FERN, 2)
    for x in range(0, W, 17):
        leaves(a, x, rng.randint(87, 95), 16, 11, FERN)
    for x in range(37, W, 53):
        y = rng.randint(23, 89)
        a.paste(light, x-16, y-16)
        a.box(x, y, 1, 2, "fffa8b")
    a.save("library/canopy")


def library():
    rng.seed(926)
    np.random.seed(420)
    art = forest().paste(reading_room()).paste(undergrowth())
    sheet = folios()
    light = Art(32, 32)
    light.light(16, 16, 8, "c1fc39", .32)
    light.light(16, 16, 3, "ffde23", .72)
    light.save("library/firefly")
    for _ in range(116):
        x, y = rng.randrange(W), rng.randint(55, 429)
        if 442 < x < 687 and 120 < y < 326:
            continue
        if rng.random() < .55:
            art.paste(light, x-16, y-16)
        if rng.random() < .11:
            spark(art, x, y, "ffff89", 1)
        else:
            art.box(x, y, rng.randint(1, 2), 1, "ffffab")
    # The second sleeve sees the glade from the flying book's own height.
    glade = art.crop(291, 112, 128, 128)
    pages = sheet.crop(5*64, 0, 64, 48).img.resize((112, 84), Image.Resampling.NEAREST)
    glade.light(64, 73, 49, "ffb33a", .42)
    glade.paste(Art(image=pages.rotate(11)), 8, 31)
    for x, y, r in [(18, 70, 2), (35, 34, 3), (49, 43, 1), (74, 23, 1), (100, 96, 2)]:
        glade.light(x, y, 9, "ffb71a", .68)
        spark(glade, x, y, "fffed5", r)
    glade.save("library/1")
    for x, y, size, tilt, index in [(563, 281, 64, 0, 5), (390, 221, 52, 16, 4), (697, 269, 44, -14, 7)]:
        img = sheet.crop(64*index, 0, 64, 48).img
        img = img.resize((size, size*3//4), Image.Resampling.NEAREST).rotate(tilt)
        art.light(x, y, 28, "ffd142", .32)
        art.paste(Art(image=img), x-size//2, y-size*3//8)
        for _ in range(7):
            spark(art, x+rng.randint(-25, 25), y-rng.randint(13, 34), "ffe487", 1)
    preview("library", art, [(444, 94, 238)])
    canopy(light)
    return art


# ---- The room above the clouds ---------------------------------------------

def cloud_sea():
    sky = ramp([(0, "242467"), (43, "365bbf"), (95, "6299eb"), (128, "97b7fe"),
                (161, "eeaff0"), (189, "ffb6a4"), (207, "ffe291"),
                (245, "eba6d2"), (311, "8371c1"), (480, "302765")])
    sky += glow(540, 181, 94, 53)[..., None]*rgb("232d2c") + (noise(108, 3)*1.45)[..., None]
    a = Art.pixels(sky)
    stars(a, 781, 186, ["f1fcff", "fffbc6", "98e5fc", "f3d5ff", "b7ceff"])
    # A small pearl planet: latitude bands and two rings in a tilted orbital plane.
    x, y = 601, 122
    u = (X-x)*.94-(Y-y)*.34
    v = (X-x)*.34+(Y-y)*.94
    radius = np.hypot(u, v)
    orbit = np.hypot(u, v*5.4)
    disc = mix("fff9dc", "ffccd9", (v+14)/34)
    disc = mix(disc, "e9acfe", np.clip((X-x)*.035+.23, 0, .55))
    disc += np.round(noise(62, 3)*1.75)[..., None]*4
    disc = mix(disc, "fff8ec", (radius > 22)*.83)
    a.light(x, y, 53, "ffe6f9", .32)
    a.light(x, y, 30, "fff1eb", .37)
    a.paste(Art.pixels(disc, radius < 24))
    ring = ((orbit >= 36) & (orbit <= 44)) | ((orbit >= 47) & (orbit <= 48))
    a.paste(Art.pixels(ramp([(107, "fff8ea"), (143, "fff5b1")]),
                       ring & ((v > 0) | (radius > 24))))
    for u, v, r in [(634, 95, 3), (569, 147, 2), (572, 101, 1)]:
        a.oval(u, v, r, r, "fff4f3")
    for u, v, r in [(420, 103, 2), (483, 115, 1), (517, 89, 2), (541, 141, 1),
                     (633, 130, 2), (668, 89, 1), (576, 78, 1)]:
        a.light(u, v, r*5, "ffe4c9", .33)
        spark(a, u, v, "ffffe6", r)
    for u, v, w, c, slope in [
        (390, 103, 177, "8d9ded", 12), (453, 109, 85, "a9a4f3", 8),
        (476, 132, 136, "ffc2ec", 7), (556, 162, 94, "ffd4e1", 1),
        (663, 142, 122, "ffc7ea", -14), (691, 128, 178, "beb7fd", -14),
        (311, 91, 206, "8e85e1", 15), (633, 107, 31, "d2d9ff", -2),
    ]:
        wisps(a, u, v, w, 5, c, slope)
    far = [(125, "e998db"), (162, "fca2cb"), (188, "ffb2b8"), (210, "ffce9e")]
    light = [(120, "ffd5e0"), (182, "fff8da"), (206, "fffec0")]
    cumulus(a, [(330, 147, 67, 39), (422, 164, 59, 26), (462, 173, 29, 30),
                (489, 189, 38, 21), (521, 192, 26, 13), (527, 187, 13, 15),
                (554, 191, 21, 9), (578, 182, 25, 14), (622, 178, 39, 19),
                (643, 167, 16, 13), (668, 143, 24, 43), (701, 169, 68, 58)],
            far, light, 201, (559, 212), 1, .47)
    for _ in range(25):
        u, v = rng.randint(331, 730), rng.randrange(172, 216)
        wisps(a, u, v, rng.randint(20, 183), rng.randint(1, 6),
              lerp(a.img.getpixel((u, v))[:3], "fff8bf", rng.uniform(.17, .76)))
    a.light(552, 196, 54, "fff5ac", .46, 17)
    a.save("bedroom/sky")

    clouds = Art()
    cumulus(clouds, [(189, 190, 136, 116), (316, 182, 87, 88), (398, 118, 21, 19),
                     (389, 162, 51, 49), (442, 174, 15, 26), (446, 198, 38, 41),
                     (481, 195, 22, 13), (475, 184, 10, 12), (516, 208, 37, 12),
                     (576, 201, 36, 9), (625, 203, 31, 19), (665, 189, 48, 31),
                     (689, 159, 40, 56), (725, 127, 47, 53), (762, 143, 73, 93)],
            [(92, "696bc6"), (132, "8483e3"), (174, "ca88e6"), (202, "f299bc"),
             (221, "f881b2")],
            [(76, "f3bdff"), (113, "ffc4e7"), (154, "ffdfd2"), (195, "fffbc0")],
            228, (553, 212), 1.14, .6)
    cumulus(clouds, [(192, 205, 130, 99), (334, 225, 110, 65), (427, 223, 46, 36),
                     (460, 213, 23, 13), (499, 232, 57, 23), (522, 227, 14, 19),
                     (535, 239, 46, 24), (572, 228, 24, 13), (611, 218, 43, 28),
                     (642, 207, 17, 21), (663, 232, 59, 35), (734, 212, 91, 69),
                     (828, 133, 86, 112)],
            [(143, "716cc4"), (171, "c76cd3"), (208, "be7cca"), (228, "a986dd"),
             (254, "9070cb")],
            [(131, "ffa3ea"), (172, "ffbfda"), (205, "ffd2cb"), (226, "fffbc3")],
            253, (538, 104), .97, .45)
    cumulus(clouds, [(360, 277, 141, 63), (460, 249, 47, 40), (495, 249, 36, 23),
                     (527, 253, 29, 15), (562, 249, 39, 18), (590, 237, 31, 15),
                     (624, 255, 61, 14), (677, 248, 56, 38), (701, 206, 49, 28),
                     (771, 218, 101, 76)],
            [(153, "894bbc"), (194, "c67acf"), (216, "a36dc3"), (275, "5463ba")],
            [(166, "efa3ee"), (212, "ffb7c6"), (245, "ffddd7")],
            300, (568, 87), .96, .48)
    for _ in range(30):
        x, y = rng.randrange(360, 726), rng.randrange(186, 251)
        wisps(clouds, x, y, rng.randint(24, 91), 3,
              rng.choice(["ffbcde", "ffeabc", "ffd8d7", "ffa5ce"]))
    return a, clouds.save("bedroom/clouds")


def airship():
    """A mail dirigible, lit from below by the clouds."""
    a = Art(88, 50)
    ink = "553064"
    a.box(4, 19, 19, 3, ink)
    for i in [-1, 1]:
        a.poly([(29, 20), (13, 20+17*i), (6, 20+17*i), (13, 20)], ink)
        a.poly([(25, 20), (13, 20+16*i), (8, 20+16*i), (14, 20)], "d74465")
        a.line([(10, 20+12*i), (16, 20+12*i)], "ffcc8b", 2)
    for x in (23, 58, 67):
        a.line([(x, 26), (48, 45)], ink)
    a.box(38, 30, 2, 13, ink)
    a.poly([(29, 39), (64, 39), (61, 45), (56, 47), (37, 47), (32, 43)], ink)
    a.box(35, 40, 25, 4, "b24a5f")
    for x in range(36, 60, 5):
        a.box(x, 40, 3, 3, "fff487")
        a.box(x, 43, 3, 1, "f99156")
    a.box(37, 46, 21, 1, "ffbc88")
    for x in range(-36, 37):
        k = (1-(x/37)**2)**.57
        height = round(15*k)
        u = x+47
        a.box(u, 20-height, 1, height*2+1, ink)
        for p, q, c in [(-14, 13, "a15a7c"), (-14, 5, "ffc083"), (-12, -6, "fff5bd"),
                        (-6, 1, "ffe5aa"), (2, 5, "cf4356"), (6, 9, "f7a46a"),
                        (11, 13, "af4d62")]:
            a.box(u, 20+round(k*p), 1, round(k*(q-p)), c)
        if x in (-27, -26, 24, 25):
            a.box(u, 20-height, 1, height*2, "9d3c60")
        if x in (-25, -12, 8, 23):
            a.box(u, 21-height, 1, height*2-1, "ec864e")
    a.oval(46, 20, 8, 8, "ac385a")
    a.oval(46, 20, 6, 6, "d34656")
    a.poly([(46, 14), (48, 18), (52, 20), (48, 22), (46, 26),
            (44, 22), (40, 20), (44, 18)], "fff6ac")
    a.box(47, 1, 1, 5, ink)
    a.poly([(46, 1), (39, 2), (46, 3)], "e94468")
    a.box(3, 18, 4, 5, "863556")
    a.box(5, 19, 2, 3, "ffb866")
    a.light(82, 20, 4, "ff9b47", .5)
    a.box(82, 19, 2, 2, "fffabc")
    return a.save("bedroom/ship")


INK = "2c2049"


def soft(a, points, fill, outline=None):
    border = list(map(tuple, curve([*points, points[0]])))
    a.poly(border, fill)
    if outline:
        a.line(border, outline, 2)


def stem(a, points, c, size=1):
    a.line(list(map(tuple, curve(points))), c, size)


def houseplant(a, x, y, r):
    for i in range(19):
        d = -1 if i % 2 else 1
        u, v = x+rng.uniform(-1, 1)*r, y-(2.92-i*.072)*r
        stem(a, [(x, y-r*.6), ((u+x)*.5, v+r*.29), (u, v)], "342953", max(1, r//16))
        c = rng.choice(["3e3270", "3a4781", "277886", "275079"])
        w = rng.uniform(.61, .96)*r*d
        h = r*rng.uniform(.45, .84)
        soft(a, [(u, v), (u+w*.36, v-h*.36), (u+w*.87, v-h*.08),
                 (u+w, v+h*.76), (u+w*.25, v+h*.39)], c)
        a.poly([(u, v), (u+w*.58, v+h*.04), (u+w, v+h*.76),
                (u+w*.23, v+h*.38)], "282655")
        stem(a, [(u, v), (u+w*.33, v-h*.36), (u+w*.83, v-h*.13)], "db8894")
        a.line([(u+w*.61, v-h*.31), (u+w*.8, v-h*.15)], "ffcd95")
        for k in (.3, .55, .72):
            a.line([(u+w*k, v+h*k*.39), (u+w*(k+.06), v+h*k*.68)], "4f5191")
    a.poly([(x-r*.7, y-r), (x+r*.7, y-r), (x+r*.46, y), (x-r*.48, y)], "493265")
    a.poly([(x-r*.36, y-r), (x+r*.6, y-r), (x+r*.43, y-1), (x-r*.22, y-1)], "a34c73")
    for j in range(r//7):
        a.box(x-r*.19, y-r+3+j*6, r*.6, 2, "c66276")
    a.box(x-r*.76, y-r, r*1.55, max(2, r//5), "e58176")
    a.box(x-r*.32, y-r, r*1.1, 1, "ffd997")
    a.line([(x+r*.54, y-r*.8), (x+r*.37, y-2)], "ffae78", max(1, r//10))


def garland(a, x, y, u, v, drop, n):
    a.arc(x, y, u, v, drop, "36204c")
    for i in range(n):
        t = (i+.5)/n
        j = int(y+(v-y)*t+4*t*(1-t)*drop)
        k = int(x+(u-x)*t)
        a.box(k-1, j, 3, 4, "4b294f")
        a.light(k, j+5, 11, "ff814a", .47)
        a.oval(k, j+5, 2, 3, "ff9f51")
        a.oval(k, j+4, 1, 2, "fffaad")


def attic():
    """The dim side of the room: a pin board, record sleeves and a timber floor."""
    wall = ramp([(0, "392964"), (188, "735186"), (351, "523966"), (479, "28204c")])
    wall += glow(323, 168, 123, 188)[..., None]*rgb("7c2a28")
    wall += (noise(34, 75)*3)[..., None]
    a = Art.pixels(wall)
    for x in range(0, W, 32):
        a.box(x, 302, 31, 62, "553458")
        a.box(x, 302, 30, 62, "653e6a")
        a.box(x+1, 303, 2, 58, "975470")
    for y in (300, 354):
        a.box(0, y, W, 11, "322145")
        a.box(0, y, W, 3, "bc6478")
    a.box(0, 365, W, 115, "2b2048")
    for y, h in [(365, 10), (375, 13), (388, 17), (405, 22), (427, 29), (456, 36)]:
        a.box(0, y, W, h-1, "5c365e")
        a.box(0, y, W, 1, "8c506d")
        for _ in range(h*4):
            a.box(rng.randint(-10, W), y+rng.randint(1, h-1), rng.randint(4, 60), 1,
                  rng.choice(["764468", "5f3e69", "573863", "4d3259"]))
        for u in range(rng.randint(-62, 50), W, h*15):
            a.line([(u, y), (u+(u-492)*.08, y+h-1)], "312043")
    for p in [-1, 0, 1]:
        x = 207*p+278
        sunlight = Art()
        sunlight.poly([(x, 365), (x+153, 365), (x-20, 480), (x-235, 480)], (255, 130, 100, 80))
        a.paste(sunlight)
    a.poly([(0, 0), (250, 0), (0, 149)], "191a3a")
    for x in range(40, 302, 44):
        a.line([(x, 0), (0, int(x*.6))], "362456", 32)
        a.line([(x, 0), (0, int(x*.6))], "4f3166", 3)
        for j in (6, 17, 31):
            a.line([(x+j, 0), (0, int((x+j)*.6))], "452e64")
    a.line([(0, 176), (270, 0)], "211b3e", 22)
    a.line([(0, 182), (274, 4)], "985572", 3)
    a.box(212, 0, W, 14, "211938")
    a.box(234, 12, W, 3, "814367")
    a.box(260, 1, 19, 363, "442657")
    a.box(276, 0, 4, 365, "d47276")
    for _ in range(132):
        a.box(rng.randrange(261, 276), rng.randint(0, 352), 1, rng.randint(3, 17),
              rng.choice(["723564", "392250", "6b305d"]))
    # A postcard collection on cork and a set of little moon phases.
    a.box(67, 135, 167, 91, "432449")
    a.box(69, 137, 161, 86, "89506d")
    a.box(72, 140, 155, 79, "6e3e62")
    for x, y, w, h in [(82, 146, 34, 43), (126, 163, 37, 34), (172, 148, 43, 42),
                       (157, 181, 29, 33), (96, 184, 29, 28)]:
        a.box(x, y, w, h, "cf8990")
        a.box(x+3, y+3, w-6, h-11, "816eac")
        a.oval(x+10, y+10, 4, 4, "f5b287")
        a.poly([(x+3, y+h-9), (x+w*.26, y+h-17), (x+w*.43, y+h-14),
                (x+w*.72, y+h-23), (x+w-4, y+h-9)], "503e7b")
        a.box(x+w//2-5, y-2, 9, 5, "9c5f80")
        a.box(x+4, y+h-5, w//2, 1, "794972")
    a.box(129, 166, 30, 22, "d4687d")
    a.oval(144, 176, 9, 8, "793358")
    a.oval(144, 176, 3, 3, "ffa163")
    a.box(174, 152, 38, 24, "383369")
    for i in range(9):
        a.box(174+i*4, 175-i, 3, i+4, "70518a")
        a.box(176+i*4, 157+i%3, 1, 1, "ffd482")
    a.oval(184, 160, 5, 5, "f38981")
    a.box(130, 143, 29, 14, "f0a194")
    for j in range(3):
        a.box(132, 146+3*j, 20-j*3, 1, "905276")
    a.dot(142, 143, "ffc18d")
    for j in range(5):
        x = 151+j*20
        a.oval(x, 113, 6, 6, "ffbf88")
        if j != 2:
            a.oval(x+j-2 if abs(j-2) == 2 else x+(j-2)*5, 111, 5, 6, "73477b")
    # Turntable, a stack of vinyl and a little storage cabinet.
    a.box(30, 282, 214, 98, INK)
    a.box(35, 292, 204, 79, "43284e")
    for x in [36, 108, 178]:
        a.box(x, 293, 60, 55, "241c41")
        a.box(x, 351, 60, 3, "9d5165")
        a.box(x+23, 357, 14, 3, "cf847b")
        for i in range(12):
            j = rng.randint(30, 48)
            u = x+2+i*4
            a.box(u, 347-j, 3, j, rng.choice(["766097", "a45577", "46568b", "bd736f"]))
            a.box(u, 350-j, 3, 2, "ffbca1")
            a.box(u, 342, 3, 1, "f59083")
            a.box(u+1, 356-j, 1, j//3, "be8ba1")
    a.box(20, 281, 235, 9, "794061")
    a.box(20, 281, 235, 2, "f49573")
    for x in (56, 200):
        a.box(x-19, 232, 37, 49, "26203f")
        a.box(x-17, 234, 33, 45, "4d355a")
        for j, r in [(244, 6), (264, 12)]:
            a.oval(x, j, r, r, "21193e")
            a.oval(x, j, r-3, r-3, "6a4168")
            a.oval(x, j, r//3, r//3, INK)
    a.box(82, 265, 95, 16, "221a39")
    a.box(83, 267, 93, 5, "844465")
    a.oval(122, 262, 33, 6, "211932")
    a.oval(122, 261, 9, 2, "ea6b66")
    a.line([(163, 264), (159, 249), (139, 258)], "e08086", 2)
    for x in (94, 138, 160):
        a.box(x, 276, 6, 2, "ffe282")
        a.light(x, 276, 5, "ff7135", .31)
    for j in range(5):
        a.box(178, 368+j, 54, 1, "632f57")
    a.light(211, 273, 48, "ee7a78", .24)
    a.oval(111, 379, 156, 14, "372142")
    a.oval(142, 431, 183, 38, "272044")
    a.oval(142, 428, 182, 36, "8d5377")
    for r in (31, 28, 21, 16, 12):
        a.oval(142, 428, r*5, r, "b66b85")
        a.oval(142, 428, r*5-3, r-1, "714875")
    for _ in range(1300):
        t = rng.random()*2*pi
        r = rng.uniform(13, 35)
        a.box(142+round(sin(t)*r*5), 428+round(cos(t)*r), rng.randint(1, 5), 1,
              rng.choice(["935a7e", "613e69", "b36279"]))
    for x, y in [(180, 398), (211, 405)]:
        a.oval(x-3, y+9, 19, 9, "4e2859")
        a.oval(x, y, 13, 16, "eb7089")
        a.oval(x, y-6, 10, 9, "6d3869")
        a.oval(x-1, y+6, 13, 9, "ffada0")
        spark(a, x-1, y+5, "fff0a3", 2)
    houseplant(a, 32, 396, 52)
    houseplant(a, 244, 279, 20)
    garland(a, -10, 44, 277, 45, 40, 14)
    for u, v in [(68, 87), (120, 82), (223, 71), (239, 251), (232, 389)]:
        a.light(u, v, 31, "fa845e", .23)
    # Let the wall recede into blue shadow behind the station title.
    rays = X+Y*.87
    sunlight = np.exp(-((rays-479)/13)**2)*.4 + np.exp(-((rays-540)/33)**2)*.65
    warm = (sunlight+.37)*glow(269, 265, 126, 139)
    colors = mix(np.asarray(a.img)[:, :, :3], "111340", np.clip((350-X)/243, 0, 1)*.55)
    colors += warm[..., None]*rgb("4e1a08")
    colors -= glow(134, 324, 120, 66)[..., None]*rgb("0f0c11")
    return Art.pixels(colors)


def curtains(a):
    """Pleats curve in to the ties, then flare out over the sill."""
    for side in (1, -1):
        tie = 198 if side == 1 else 193
        end = 282 if side == 1 else 267
        x = 293 if side == 1 else 773
        top = [12, 42, 96, 155, tie, 221, end]
        outer = CubicSpline(top, [3, 1, 5, 13, 19, 6, -7])(Y)
        edge = CubicSpline(top, [127, 119, 103, 75, 51, 70, 98])(Y)
        pos = (X-x)*side
        f = (pos-outer)/(edge-outer)
        pleat = np.sin(f*29+np.sin(f*21+Y*.023)*.5+Y*.005)
        hems = np.sin(f*27)*3+np.cos(f*12)*4
        frame = (Y >= 13) & (Y <= end+hems) & (f >= 0)
        # A translucent layer of voile projects a little further into the light.
        veil = (f > 1) & (f < 1.16) & frame & (Y <= end-25+hems)
        a.paste(Art.pixels(ramp([(27, "e8bafa"), (175, "ffdacb")]),
                           veil*np.where(f > 1.13, .74, .35)))
        base = ramp([(10, "523769"), (90, "935697"), (200, "e87991"), (275, "783e77")])
        warm = ramp([(6, "b278b5"), (104, "ff9fb1"), (174, "ffd8ac"), (265, "ffa481")])
        fold = np.digitize(pleat, [-.93, -.75, -.12, .2, .72, .92])*.12 + .44*f-.25
        fabric = mix(base, warm, fold)
        fabric += (np.maximum(0, .38-f)*-1.4)[..., None]*rgb("bb7050")
        fabric = mix(fabric, "fff3bd", ((f > .96) | (np.abs(Y-end+8-hems) < 1.5))*.7)
        fabric = mix(fabric, "592952", (np.abs(Y-tie) <= 9)*.47)
        a.paste(Art.pixels(fabric, frame & (f < 1)))
        for j in range(5):
            u = x+side*(20+j*23)
            a.box(u, 8, 5, 13, "573762")
            a.box(u+2, 8, 2, 12, "f6a194")
        for i in range(8):
            u = x+side*(29+i*5)
            spark(a, u, 54+(i*37) % 119, "ffd29e", 1)
        # Loose fabric bows and a weighted cord.
        u = x+35*side
        a.box(u-18, tie-4, 37, 9, "69417a")
        a.box(u-18, tie-3, 37, 3, "ffd390")
        for d in [-1, 1]:
            soft(a, [(u, tie), (u+d*15, tie-10), (u+d*19, tie),
                     (u+d*14, tie+7)], "c94f77", "692b5d")
            a.line([(u+d*3, tie), (u+d*15, tie-7)], "ffae8e", 2)
            a.poly([(u, tie), (u+d*7, tie+2), (u+d*17, tie+29),
                    (u+d*11, tie+25), (u+d*9, tie+31)], "98305b")
            a.line([(u+d*4, tie), (u+d*14, tie+27)], "ed6883", 2)
        a.oval(u, tie, 5, 6, "ff9a78")
        a.box(u-3, tie-5, 6, 2, "ffde89")


def room():
    a = attic()
    a.box(305, 20, 460, 252, INK)
    a.box(313, 19, 440, 4, "c07386")
    a.box(314, 26, 442, 240, "a46991")
    a.box(324, 35, 421, 228, (0, 0, 0, 0))
    for x in [325, 440, 657, 731]:
        a.box(x-3, 33, 12, 231, "393059")
        a.box(x-1, 36, 8, 228, "a36790")
        a.box(x, 38, 4, 226, "734c82")
        a.box(x+8, 38, 1, 226, "ffd2c2")
        a.box(x-3, 116, 1, 146, "fec3ab")
    a.box(326, 64, 418, 11, "322a55")
    a.box(326, 65, 418, 7, "8c5e90")
    a.box(326, 67, 418, 3, "634580")
    a.box(326, 75, 418, 1, "ffb7a4")
    for x in [374, 492, 547, 602, 699]:
        a.box(x, 34, 4, 31, "6b4c87")
        a.box(x+3, 34, 1, 31, "f09fa1")
    a.box(317, 30, 430, 5, "613a6d")
    a.box(317, 35, 430, 1, "e7a5ac")
    # Reflections in the panes.
    glass = Art()
    for x, w in [(421, 10), (429, 5), (483, 4), (553, 19), (591, 7), (692, 11)]:
        glass.poly([(x, 76), (x+w, 76), (x+w-111, 262), (x-111, 262)],
                   (251, 237, 255, 28))
    a.paste(glass)
    a.box(302, 262, 464, 18, "542c58")
    a.box(302, 261, 464, 9, "ff9a89")
    a.box(302, 260, 464, 3, "ffdec0")
    a.box(302, 271, 464, 4, "af5674")
    a.box(282, 7, 502, 6, "382044")
    a.box(282, 9, 502, 2, "ee987e")
    curtains(a)
    garland(a, 276, 28, 537, 14, 45, 10)
    garland(a, 537, 14, 801, 24, 37, 10)
    for x, y in [(392, 110), (459, 95), (638, 78), (668, 107), (689, 94)]:
        a.box(x, 40, 1, y-40, "a05c86")
        a.light(x, y, 14, "ff9c56", .59)
        a.poly([(x, y-9), (x+3, y-2), (x+6, y), (x+2, y+3), (x, y+9),
                (x-2, y+2), (x-7, y), (x-3, y-2)], "ffb350")
        spark(a, x, y, "fffab7", 3)
    # The hanging planter sits just inside the window.
    for x in [278, 303, 328]:
        a.line([(301, 0), (x, 111)], "382148")
    houseplant(a, 303, 124, 27)
    for n in (277, 283, 313, 324):
        for j in range(rng.randrange(16, 33)):
            x, y = round(n+5*sin(j*.37)), 96+j*3
            a.box(x, y, 2, 5, "29254a")
            d = rng.choice([-1, 1])
            a.poly([(x, y), (x+d*5, y), (x+d*8, y+7), (x+d*2, y+6)],
                   rng.choice(["2a435e", "356570", "393d6d"]))
            a.dot(x+d*5, y, "ffa996")
    houseplant(a, 542, 261, 10)
    houseplant(a, 676, 261, 17)
    a.light(532, 196, 114, "ff9874", .13, 57)
    return a.save("bedroom/room")


def computer(a):
    # A little blue-hour landscape and a row of level meters on a chunky display.
    a.box(366, 258, 13, 24, "4d305b")
    a.box(368, 258, 8, 24, "b87786")
    a.box(351, 279, 46, 4, "432753")
    a.box(353, 279, 42, 2, "e39988")
    a.box(323, 211, 99, 60, INK)
    a.box(321, 214, 103, 55, INK)
    a.box(324, 213, 97, 54, "b06788")
    a.box(326, 213, 95, 52, "f69694")
    a.box(326, 213, 94, 2, "ffcdab")
    a.box(328, 217, 89, 44, "3a2145")
    for i in range(39):
        a.box(331, 219+i, 84, 1, lerp("372677", "eb6398", i/38))
    for _ in range(38):
        a.dot(rng.randint(331, 413), rng.randint(219, 246), "ffc5c8")
    a.oval(387, 236, 9, 9, "ffb97c")
    a.oval(387, 234, 8, 7, "ffeb92")
    a.poly([(331, 238), (343, 234), (352, 242), (367, 233), (380, 246),
            (393, 240), (398, 243), (414, 233), (414, 257), (331, 257)], "553573")
    a.poly([(331, 253), (352, 243), (370, 253), (389, 249),
            (414, 242), (414, 257), (331, 257)], "322661")
    for x in range(340, 405, 3):
        h = 1+round(rng.randint(4, 11)*abs(sin(x*.23)))
        a.box(x, 254-h, 2, h, "ffdeac")
    for x in [402, 406, 410]:
        a.box(x, 263, 2, 2, "974870")
    a.box(415, 263, 3, 2, "fff797")
    a.poly([(343, 283), (411, 283), (417, 292), (336, 292)], INK)
    a.poly([(344, 283), (410, 283), (415, 290), (339, 290)], "efa194")
    for j in range(3):
        for i in range(16):
            a.box(343+i*4, 284+j*2, 3, 1, "9c5878")
    # Headphones hung over one corner.
    arc = [(308, 240), (307, 221), (314, 208), (330, 205), (342, 217), (342, 236)]
    stem(a, arc, INK, 6)
    stem(a, arc, "9167a2", 2)
    for x in (309, 342):
        a.oval(x, 236, 7, 11, INK)
        a.oval(x, 235, 5, 9, "774381")
        a.oval(x+1, 234, 3, 6, "f48691")
        a.box(x-3, 226, 5, 1, "ffc697")
    stem(a, [(308, 243), (308, 264), (334, 280), (345, 262)], INK)


def lamp(a, on):
    # The lit shade replaces the unlit one exactly, including the slant of its rim.
    if on:
        cone = (Y > 224+(X-477)*.43) & (Y < 295) & (X > 457-(Y-222)*.94) & (X < 498+(Y-230)*.12)
        a.paste(Art.pixels(ramp([(218, "fff59f"), (284, "ff992a")]),
                           cone*(.38-(Y-225)*.003)))
        a.light(470, 235, 52, "ff9c28", .43)
        a.light(456, 281, 68, "ff9331", .37, 33)
        a.light(455, 290, 54, "ffe77d", .38, 8)
    else:
        a.oval(512, 287, 20, 4, INK)
        a.oval(512, 285, 18, 4, "bd4d6e")
        a.box(497, 284, 30, 2, "ff9980")
        for k in (0, 7):
            a.line([(508+k, 285), (521+k, 238), (491+k, 208)], INK, 5)
            a.line([(510+k, 282), (522+k, 238), (492+k, 208)], "be5c73", 2)
            a.line([(509+k, 282), (521+k, 238), (491+k, 208)], "ffb07f")
        for x, y in [(512, 279), (525, 238), (493, 209)]:
            a.oval(x, y, 6, 6, INK)
            a.oval(x, y, 4, 4, "a13a68")
            a.oval(x, y, 2, 2, "ffb96f")
    a.poly([(455, 222), (462, 213), (479, 203), (492, 206), (498, 212),
            (500, 237), (497, 242)], "54204e")
    a.poly([(457, 221), (466, 213), (479, 205), (492, 208), (496, 213),
            (498, 238)], "fb7441" if on else "b94572")
    a.poly([(463, 222), (479, 206), (488, 209), (481, 229)], "ffad42" if on else "df6581")
    a.line([(465, 215), (480, 205), (492, 208)], "ffdc91", 2)
    a.line([(491, 213), (494, 234)], "b03353", 3)
    a.line([(455, 221), (498, 240)], "60254e", 6)
    a.line([(455, 220), (498, 239)], "ffe862" if on else "f79587", 3)
    a.oval(475, 232, 7, 6, "ffd786" if on else "86486b")
    if on:
        a.light(475, 232, 25, "ffc63c", .76)
        a.light(472, 235, 13, "ffef6b", .85)
        a.oval(475, 232, 6, 5, "ffffc9")
        a.line([(458, 222), (495, 238)], "fffcc9", 3)


def desk():
    a = Art()
    a.oval(406, 393, 153, 19, "362042")
    for x in [289, 515]:
        a.box(x, 295, 16, 101, INK)
        a.box(x+3, 299, 10, 93, "773b65")
        a.box(x+11, 300, 2, 92, "bd6376")
    a.box(301, 296, 217, 23, "4a2447")
    a.box(453, 302, 72, 83, INK)
    for j in range(3):
        y = 308+j*24
        a.box(457, y, 61, 21, "8c3f65")
        a.box(459, y, 57, 18, "ad5066")
        a.box(457, y, 61, 2, "dd836e")
        a.box(480, y+8, 17, 5, "58214a")
        a.box(482, y+7, 13, 3, "ffb971")
    a.poly([(300, 278), (529, 278), (543, 297), (279, 297)], "cc646f")
    for _ in range(44):
        a.box(rng.randint(297, 511), rng.randrange(280, 297), rng.randint(3, 23), 1,
              rng.choice(["b95069", "f18275", "e97774"]))
    a.box(278, 296, 267, 12, INK)
    a.box(280, 296, 262, 8, "934066")
    a.box(280, 296, 262, 3, "ed7368")
    a.box(280, 296, 262, 1, "ffe18a")
    computer(a)
    # Notebooks, pencil pot, mug, and a half-written letter.
    for j, c in enumerate(["663c80", "cc4b64", "567a9d"]):
        x, y = 292+j%2*5, 280-j*6
        a.box(x, y, 38, 7, INK)
        a.box(x+1, y, 35, 6, c)
        a.box(x+4, y+1, 31, 4, "fbb29b")
        a.box(x+12, y+2, 22, 1, "d5697d")
    for k, c in enumerate(["e94c4f", "f49c58", "483265", "507ea3"]):
        a.line([(307+k*5, 262), (297+k*10, 229+k*3)], c, 3)
    a.box(302, 247, 22, 22, "6c3869")
    a.box(305, 248, 16, 19, "d66977")
    a.box(306, 249, 3, 18, "ffb78d")
    a.box(301, 247, 23, 2, "ffb180")
    a.oval(438, 286, 18, 3, "753356")
    a.oval(427, 275, 7, 7, "f89986")
    a.oval(427, 275, 4, 4, "743666")
    a.poly([(428, 265), (451, 265), (448, 284), (432, 284)], "9c4e6d")
    a.poly([(433, 265), (451, 265), (448, 283), (436, 283)], "fbaea0")
    a.oval(439, 265, 11, 3, "ffdb9c")
    a.oval(439, 265, 9, 2, "773646")
    a.box(446, 268, 2, 12, "fff1b9")
    spark(a, 439, 276, "e7626c", 2)
    a.poly([(448, 282), (465, 281), (473, 283), (491, 281), (499, 293),
            (474, 295), (439, 293)], "693053")
    a.poly([(448, 281), (466, 280), (473, 282), (491, 280), (497, 291),
            (474, 293), (441, 291)], "ffd6a4")
    for j in (284, 287, 290):
        a.box(450, j, 17, 1, "cb8476")
        a.box(477, j, 12, 1, "cb8476")
    a.line([(472, 283), (474, 292)], "8a526b")
    a.line([(476, 290), (495, 285)], "483058", 2)
    lamp(a, False)
    # Wooden chair, with a knitted cardigan slung over one corner.
    for x in (318, 399):
        a.line([(x+5, 322), (x, 423)], INK, 10)
        a.line([(x+7, 324), (x+2, 422)], "93416a", 5)
    a.box(315, 356, 103, 16, INK)
    a.box(315, 353, 103, 12, "8b3d65")
    a.box(316, 353, 98, 2, "ce6b78")
    for x in range(319, 408, 14):
        a.box(x, 297, 7, 64, "462149")
        a.box(x+4, 299, 3, 58, "a25471")
    soft(a, [(312, 296), (341, 289), (396, 293), (412, 299), (408, 324),
             (365, 321), (315, 326)], "7e385b", INK)
    stem(a, [(315, 299), (357, 293), (407, 299)], "dd6769", 3)
    soft(a, [(323, 292), (361, 288), (369, 325), (373, 370), (354, 376),
             (330, 371), (314, 380), (311, 361)], "443977", INK)
    soft(a, [(318, 313), (327, 292), (358, 289), (365, 308), (345, 306),
             (339, 324), (326, 346)], "7261ad")
    stem(a, [(315, 329), (334, 292), (358, 290), (364, 298)], "ff999b", 3)
    stem(a, [(347, 312), (336, 341), (336, 370)], "2f295a", 4)
    stem(a, [(367, 315), (358, 343), (367, 373)], "a270a2", 3)
    return a.save("bedroom/desk")


def pillow(a, x, y, w, h, colors):
    dark, shadow, cloth, edge = colors

    def coords(points):
        return [(x+u*w/100, y+v*h/100) for u, v in points]

    soft(a, coords([(1, 2), (19, 6), (39, 1), (65, 2), (81, 8), (98, 3),
                    (96, 27), (99, 69), (96, 85), (99, 98), (80, 94), (57, 98),
                    (28, 96), (3, 99), (6, 83), (1, 64), (4, 31)]), shadow, dark)
    soft(a, coords([(5, 6), (17, 10), (36, 4), (66, 4), (81, 11), (94, 7),
                    (84, 22), (91, 33), (91, 58), (74, 77), (59, 84),
                    (33, 73), (15, 78), (7, 55), (11, 23)]), cloth)
    stem(a, coords([(5, 7), (22, 11), (44, 4), (65, 6), (79, 10)]), edge, 3)
    for points in [[(5, 84), (18, 64), (31, 62), (17, 71)], [(3, 28), (7, 20), (31, 32), (15, 30)],
                   [(77, 42), (92, 18), (79, 51)], [(50, 82), (55, 72), (69, 62), (63, 83)]]:
        a.poly(coords(points), shadow)
    for points in [[(7, 18), (12, 23), (21, 26)], [(9, 44), (10, 60), (16, 65)],
                   [(71, 69), (80, 59), (88, 43)], [(45, 10), (51, 9), (60, 13)]]:
        stem(a, coords(points), edge, 2)


def sleepy_hare(a):
    # A hand-sewn hare with one patched ear and a tiny bell on its bow.
    outline, shadow, cream = "703957", "dd7782", "ffe1bd"
    for d in (-1, 1):
        x, top = 615+13*d, (218 if d < 0 else 212)
        soft(a, [(x-6, 254), (x-8+d*3, 235), (x-4+d*6, top+4),
                 (x+2+d*7, top), (x+7+d*6, top+9), (x+7, 253)], cream, outline)
        soft(a, [(x-4, 249), (x-2+d*5, top+10), (x+2+d*6, top+7),
                 (x+4+d*4, top+15), (x+3, 249)], "f48b91")
        stem(a, [(x-5, 232), (x-4+d*6, top+5), (x+1+d*7, top+2)], "fff4bf", 2)
    a.line([(600, 232), (596, 242)], "ae525f", 2)
    for j in (231, 235, 239):
        a.box(599-(j-231)//3, j, 3, 1, "fef9dc")
    a.oval(615, 299, 34, 11, "8b4470")
    a.oval(615, 287, 22, 21, outline)
    a.oval(615, 286, 20, 19, shadow)
    a.oval(615, 287, 14, 17, cream)
    for d in (-1, 1):
        for u, v, r in [(615+d*21, 286, 8), (615+d*14, 300, 10)]:
            a.oval(u, v, r, r, outline)
            a.oval(u, v, r-1, r-1, shadow)
            a.oval(u, v-2, r-2, r-3, cream)
            a.box(u-3, v-r+2, 6, 2, "fff2cc")
            if r == 10:
                a.oval(u, v+1, 4, 3, "f09895")
    a.oval(615, 260, 27, 21, outline)
    a.oval(615, 260, 25, 20, shadow)
    a.oval(614, 258, 24, 18, cream)
    a.oval(611, 253, 21, 13, "ffe9c6")
    stem(a, [(592, 255), (599, 245), (614, 241), (629, 245)], "fff9d7", 3)
    for x in [602, 626]:
        a.oval(x, 264, 5, 3, "fd9890")
        stem(a, [(x-3, 258), (x, 260), (x+3, 258)], "49203c", 2)
    a.box(612, 261, 4, 2, "97385c")
    a.line([(610, 265), (611, 266), (614, 264), (616, 266), (618, 265)], "772b42")
    a.poly([(615, 284), (602, 276), (603, 288), (615, 284), (626, 289), (626, 276)], "b23155")
    a.oval(615, 284, 5, 5, "842e52")
    a.oval(615, 283, 4, 4, "ffab4d")
    a.box(613, 281, 4, 2, "fff396")


def quilt(a):
    """Duvet folds and the embroidery share the same warped fabric coordinates."""
    y = np.arange(H)
    x = np.arange(W)
    roll = CubicSpline([0, 463, 516, 548, 586, 617, 660, 693, 730, 800],
                       [430, 328, 302, 293, 299, 308, 303, 294, 289, 295])(x)
    side = CubicSpline([0, 243, 306, 334, 370, 427, 480],
                       [721, 605, 538, 509, 492, 448, 405])(y)
    distance = X-side[:, None] + noise(10, 8)*1.6
    t = Y-roll - noise(13, 9)*1.43
    length = 22+noise(25, 55)*4
    mask = (distance > 0) & (t > 0)
    ripple = noise(14, 32)*.22+noise(37, 41)*.44
    grain = X+(Y-298)*.48+ripple*9
    folds = np.sin(grain*.089)*.47 + np.sin(grain*.214)*.25 + ripple
    folds -= np.exp(-((distance-11)/5)**2)*1.7
    folds -= np.exp(-((t-length-3)/4)**2)*1.4
    folds += np.exp(-((t-8)/6)**2)*.76
    folds = np.round(np.clip(folds, -1.8, 1.7)*2.6)/2.6
    cover = ramp([(292, "d7abdb"), (321, "c199ed"), (348, "9390e3"),
                  (390, "6867cb"), (445, "45468e"), (479, "31295e")])
    cover += folds[..., None]*rgb("22191c")
    edge = ramp([(278, "ffbeac"), (304, "ff9ea9"), (344, "db628f")])
    edge += folds[..., None]*rgb("1f201b")
    fabric = mix(cover, edge, t < length)
    fabric = mix(fabric, "ffe0be", ((t < 3) | (np.abs(t-length+5) < 1.4))*.74)
    fabric = mix(fabric, "4b2864", (distance < 2) | (np.abs(t-length) < 1.3))
    cloth = Art.pixels(fabric, mask)
    # Small constellations stitched in alternating rows.
    for j in range(5):
        for i in range(10):
            u = 466+36*i+15*(j % 2)+rng.randint(-3, 3)
            v = 341+j*25+rng.randint(-5, 5)
            if u >= W or distance[v, u] < 14 or t[v, u] <= length[v, u]+5:
                continue
            c = lerp("c392a5", "fff9be", .81+folds[v, u]*.19)
            if (i+j) % 3:
                spark(cloth, u, v, c, 2 if (i+j) % 2 else 1)
                cloth.box(u-7, v+4, 2, 2, c)
                cloth.dot(u+7, v-3, c)
            else:
                pts = [(u+cos(k*pi/5-1.43)*(3 if k % 2 else 6),
                        v+sin(k*pi/5-1.43)*(3 if k % 2 else 6)) for k in range(10)]
                cloth.poly(pts, c)
    a.paste(cloth)
    # A folded throw lying across the foot of the bed, with a fringe.
    top = CubicSpline([0, 444, 508, 579, 652, 720, W], [479, 438, 395, 387, 410, 402, 427])(x)
    hem = Y-top-ripple*3
    weave = mix("702f6d", "bc527e", .74+folds*.21)
    weave = mix(weave, "ffc79e", ((hem % 31) < 5)*.41+((grain % 37) < 6)*.39)
    weave = mix(weave, "ffad97", (hem < 4)*.6)
    a.paste(Art.pixels(weave, (hem > 0) & (distance > -9)))
    for u in range(476, 800, 6):
        v = top[u]+rng.randrange(5)
        a.line([(u, v), (u+5, v-7)], "dc7b8c", 2)


def bed():
    a = Art()
    # A low wooden bedstead and rounded pillows catching light from the window.
    a.box(556, 254, 244, 140, "6e345d")
    a.box(556, 248, 244, 16, "8d3d61")
    a.box(556, 249, 244, 4, "ef755e")
    a.box(556, 248, 244, 1, "ffefaf")
    for x in [557, 783]:
        a.box(x-6, 237, 13, 132, "5e2651")
        a.box(x-3, 239, 6, 98, "d75f63")
        a.oval(x, 238, 10, 9, "8d3e5e")
        a.oval(x, 236, 8, 6, "fca657")
        a.oval(x-2, 234, 5, 3, "fff38e")
    soft(a, [(548, 302), (621, 310), (576, 397), (413, 469), (457, 402), (493, 343)], "55396d")
    soft(a, [(554, 288), (593, 302), (544, 354), (455, 414), (482, 369), (508, 327)], "885893")
    stem(a, [(461, 400), (493, 353), (528, 310), (559, 292)], "d87c9b", 4)
    pillow(a, 565, 245, 104, 57, ["72315d", "bd5781", "ff9ca9", "ffe8ae"])
    pillow(a, 634, 233, 126, 61, ["7f456b", "ca87ab", "ffcfbc", "fff9d7"])
    pillow(a, 685, 256, 89, 59, ["57245e", "844597", "b98ed9", "ffcdf8"])
    for x, y in [(719, 277), (727, 293), (744, 266), (753, 284), (695, 280)]:
        spark(a, x, y, "ffecc7", 2)
    sleepy_hare(a)
    quilt(a)
    a.light(585, 242, 90, "ff9657", .13, 58)
    return a.save("bedroom/bed")


def wind_bell():
    a = Art(34, 111)
    a.box(17, 0, 1, 46, "593359")
    a.box(16, 42, 3, 6, "92385e")
    a.oval(17, 48, 4, 3, "ffab51")
    a.oval(17, 59, 13, 13, (255, 246, 229, 108))
    stem(a, [(4, 64), (5, 54), (10, 49), (17, 47), (26, 50), (30, 64)], "a34c7d", 2)
    a.oval(17, 65, 13, 3, "f6afae")
    a.oval(17, 65, 11, 2, "9c598a")
    a.oval(14, 58, 5, 3, "e34757")
    a.dot(11, 58, INK)
    a.poly([(18, 58), (24, 54), (24, 61)], "fd6459")
    a.box(8, 53, 3, 3, "ffffda")
    a.box(15, 65, 4, 5, "fbae66")
    a.box(17, 68, 1, 8, "772453")
    a.box(11, 75, 12, 34, "704581")
    a.box(12, 76, 10, 32, "6fe1e4")
    for y in [79, 83, 93, 97, 101, 103]:
        a.box(15, y, rng.randint(3, 6), 2, "5082b8")
    a.box(13, 85, 8, 5, "fff5c3")
    a.box(15, 86, 4, 3, "f36770")
    return a.save("bedroom/chime")


def ceiling():
    a = Art.pixels(ramp([(0, "181637"), (88, "44285a"), (95, "201937")], Y[:96]))
    for y in (9, 34, 59, 84):
        a.box(0, y, W, 4, "211837")
        a.box(0, y+4, W, 1, "6b3a64")
        for _ in range(93):
            a.box(rng.randrange(W), y+rng.randint(6, 22), rng.randint(4, 50), 1,
                  rng.choice(["39254e", "332449", "482955"]))
    for x in range(20, W, 170):
        a.line([(x-6, 0), (x+16, 91)], "201738", 15)
        a.line([(x-10, 0), (x+12, 91)], "684168", 2)
    a.light(555, 88, 96, "fa806e", .19, 21)
    a.save("bedroom/ceiling")


def bedroom():
    rng.seed(124)
    np.random.seed(1345)
    sky, clouds = cloud_sea()
    art = sky.paste(airship(), 466, 116).paste(clouds)
    flight = art.crop(446, 54, 212, 212)
    Art(image=flight.img.resize((128, 128), Image.Resampling.NEAREST)).save("bedroom/1")
    art.paste(room()).paste(wind_bell(), 402, 75).paste(desk())
    light = Art()
    lamp(light, True)
    art.paste(light.save("bedroom/lamp")).paste(bed())
    preview("bedroom", art, [(542, 192, 146)])
    ceiling()
    return art


if __name__ == "__main__":
    library()
    bedroom()
