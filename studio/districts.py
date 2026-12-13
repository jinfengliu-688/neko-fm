"""Two stops after dark: the yuzu baths and a rooftop pirate radio station."""

from math import cos, pi, sin
import random as rng

import numpy as np
from PIL import Image, ImageFilter

from pixels import (W, H, X, Y, Art, cumulus, glow, lerp, mix, noise, pine,
                    preview, ramp, rgb, spark, stars, terrain, wisps)


def wash(art, opacity):
    """Make a translucent copy without replacing the sprite's own alpha."""
    copy = art.img.copy()
    copy.putalpha(copy.getchannel("A").point(lambda a: a*opacity))
    return Art(image=copy)


# Snow country ---------------------------------------------------------------


def moonrise():
    field = ramp([(0, "101336"), (58, "2d3375"), (106, "5965ba"),
                  (150, "9c91dc"), (187, "ffbccc"), (247, "c1d6ff")])
    field += glow(454, 105, 157, 94)[..., None]*rgb("154564")
    field += (noise(77, 15)*2.3)[..., None]
    sky = Art.pixels(field)
    stars(sky, 367, 146, ["adc3ff", "95a0df", "fff8df", "768cca", "bdecff"])
    cumulus(sky, [(48, 88, 104, 64), (159, 122, 53, 54), (231, 132, 34, 37),
                  (280, 159, 55, 49), (354, 162, 71, 46), (567, 137, 54, 53),
                  (711, 129, 125, 77), (785, 64, 51, 80)],
            [(26, "202456"), (107, "50569d"), (166, "8e8bd2")],
            [(44, "616ba3"), (137, "d4d5fe"), (174, "ffd3db")],
            167, (454, 101), .81, .65)
    for x, y, w, c in [(265, 86, 174, "7073b8"), (328, 96, 105, "9896d8"),
                       (391, 123, 143, "c6c9f4"), (517, 74, 86, "7e95e2"),
                       (555, 67, 71, "6b85d4"), (593, 113, 182, "c3bceb")]:
        wisps(sky, x, y, w, 5, c, -6)
    sky.light(455, 103, 72, "81bcff", .54)
    sky.light(455, 103, 39, "bdedff", .82)
    sky.light(455, 103, 25, "fdffed", .89)
    disc = ramp([(82, "fffee8"), (114, "fff7cf"), (128, "ffdfcf")])
    disc += (noise(4) < -1.1)[..., None]*np.array([0, -7, -10])
    sky.paste(Art.pixels(disc, np.hypot(X-455, Y-103) <= 21.5))
    wisps(sky, 490, 118, 83, 3, "ffe8db", -2)
    return sky.save("spring/sky")


def fir(a, x, y, h, palette):
    """Tiered, drooping branches with a crust of blue shadow below the powder."""
    bark, needle, blue, frost, rim = palette
    a.line([(x, y-h+1), (x, y)], bark, max(2, h//21))
    tiers = max(6, h//12)
    for i in range(tiers, 0, -1):
        t = i/tiers
        v = y-h+int(h*t*.85)
        for side in (-1, 1):
            length = int(h*(.02+.19*t**.81)*rng.uniform(.76, 1.19))
            u = x+side*length
            tail = v+int(length*rng.uniform(.2, .49))
            depth = max(4, h//14)
            a.poly([(x, v-depth), (u, tail), (x+side*length//2, tail+depth*.4),
                    (x, v+depth)], bark)
            for j in range(length):
                f = j/length
                b = int(v-depth*.66+(tail-v+depth*.66)*f**.77)
                px = x+side*j
                a.line([(px, b), (px+side*depth//3, b+rng.randrange(2, depth+2))],
                       rng.choice([bark, needle, needle]), 2)
                if rng.random() < .54 or j == 0:
                    w = rng.randint(1, max(2, depth//2))
                    a.oval(px, b, w+1, max(1, w*2//3), blue)
                    a.oval(px, b-1, w, max(1, w//2), frost)
                    if rng.random() < (.75 if side == 1 else .35):
                        a.box(px-w, b-max(1, w//2)-1, w+1, 1, rim)
    a.line([(x-3, y-h+9), (x, y-h), (x+3, y-h+9)], frost, 2)
    a.box(x, y-h, 2, 5, rim)


def snowy_valley():
    a = Art()
    for pts, rock, blue, snow, lit, detail in [
        ([(0, 94), (127, 159), (237, 93), (321, 141), (373, 91), (409, 129),
          (454, 166), (508, 115), (547, 149), (625, 76), (690, 139), (800, 80)],
         "6461ad", "858cd7", "b0bdf8", "ffe2e6", .8),
        ([(0, 116), (150, 139), (197, 176), (271, 131), (310, 165), (349, 138),
          (399, 166), (417, 151), (460, 190), (506, 159), (583, 181), (788, 69)],
         "424784", "5059a6", "7989cf", "b7c6f8", .56),
    ]:
        ridge = terrain(pts, detail)
        d = Y-ridge
        grain = noise(9, 18)*2 + noise(3, 5)*1.5 + noise(2)*.83
        # Cast broken diagonal chutes down the moonlit face of each summit.
        face = np.interp(X + np.sign(455-X)*d*.72 + grain, np.arange(W), ridge)-ridge
        levels = (face-d*.4)*.51 + grain
        plane = mix(rock, blue, (levels > -3)*.88)
        plane = mix(plane, snow, (levels > -.8)*.98)
        plane = mix(plane, lit, (levels > 2.1)*.84)
        plane = mix(plane, "b4acf2", ((Y-135)/103).clip(0, .7))
        a.paste(Art.pixels(plane, Y >= ridge))
    for profile, shadow, light, size in [
        ([(0, 139), (199, 161), (293, 193), (362, 183), (473, 213), (763, 105)],
         "4b529c", "7a87d4", 15),
        ([(0, 148), (214, 167), (343, 203), (425, 217), (516, 211), (790, 127)],
         "333d81", "636eb0", 20),
    ]:
        edge = terrain(profile, .84)
        a.poly([*enumerate(edge), (800, 330), (0, 330)], shadow)
        for x in range(0, W, 2):
            pine(a, x, edge[x]+8, rng.randint(8, size+8), shadow, light)
        a.light(428, 205, 195, "a7c2ff", .35, 24)
    # A handful of inns stepping down into the mist.
    for x, y, w in [(286, 191, 25), (317, 195, 18), (338, 207, 31), (376, 209, 21),
                    (399, 219, 29), (428, 213, 17), (463, 212, 31), (347, 221, 27)]:
        a.box(x, y, w, 16, "35386a")
        a.poly([(x-4, y+1), (x+6, y-9), (x+w-5, y-9), (x+w+4, y)], "adb2ee")
        a.box(x-3, y, w+6, 2, "555b98")
        for b in range(x+3, x+w-2, 5):
            if rng.random() < .73:
                a.box(b, y+4, 3, 4, "ffa27a")
                a.box(b, y+4, 2, 1, "ffe5a7")
                a.light(b, y+6, 4, "ff7964", .34)
    middle = ("1e2457", "29316a", "384a88", "586cb0", "93aaeb")
    near = ("101634", "172051", "293568", "43549b", "8297d6")
    for x in range(2, W, 11):
        height = 36+int(min(97, abs(x-422)*.44)*rng.uniform(.5, 1.16))
        fir(a, x, 275+rng.randrange(-14, 13), height, middle)
    for x, h in [(29, 276), (96, 198), (134, 269), (176, 159), (214, 190),
                 (268, 154), (296, 109), (329, 133), (361, 64), (483, 115),
                 (508, 143), (725, 181), (762, 234), (789, 271)]:
        fir(a, x, 287, h, near)
    return a.save("spring/ridge")


def snow(a, x, y, u, v, depth, palette=("6165a4", "a2b3f1", "e5efff")):
    """A ridge of fresh snow on a rail, roof edge, branch or stepping stone."""
    bottom, body, top = palette
    steps = max(3, (u-x)//6)
    offsets = [rng.uniform(-.24, .23)*depth for _ in range(steps+1)]
    for i in range(u-x+1):
        t = i/(u-x)
        j = min(steps-1, int(t*steps))
        wobble = offsets[j]+(offsets[j+1]-offsets[j])*(t*steps-j)
        cap = min(i, u-x-i, depth*.52)
        base = round(y+(v-y)*t+wobble*.36)
        crest = base-round(depth*.56+cap*.84-wobble)
        a.box(x+i, crest, 1, base-crest+1, bottom)
        a.box(x+i, crest, 1, max(1, base-crest-depth//4), body)
        a.box(x+i, crest, 1, max(1, int(depth*.18-wobble*.36)), top)


def lantern(a, x, y, r):
    a.light(x, y, r*3, "ff4d27", .49)
    a.light(x, y, r+6, "ff6129", .78)
    h = r*5//4
    for k in (-1, 1):
        a.box(x-r//2-1, y+k*h-2, r+3, 4, "48203a")
        a.box(x-r//2, y+k*h-1, r+1, 1, "de5141")
    a.box(x, y+h+1, 1, r, "802741")
    a.box(x-1, y+h+5, 3, r//2, "fa5733")
    a.oval(x, y, r, h-1, "b0182e")
    a.oval(x, y, r-1, h-2, "ff3723")
    a.oval(x, y, r*3//4, h-3, "ff9520")
    a.oval(x, y, r//2, h-3, "ffef67")
    for j in range(-h+3, h-2, 4):
        w = int((1-(j/h)**2)**.5*r)
        a.box(x-w+1, y+j, w*2-1, 1, "e75028")
        a.box(x-w//2, y+j, w, 1, "ffb93b")
    a.light(x, y, r//2+1, "fff897", .59, r)
    a.box(x-2, y-h//2, r//3, h-1, "ffffcb")


def inn():
    a = Art()
    ink = "22152f"
    # Side wing, seen around the corner of the main gable.
    a.poly([(655, 145), (774, 143), (774, 242), (668, 261)], "442039")
    for i in range(7):
        x, y = 687+11*i, 190-i
        a.box(x, y, 9, 42, "c94638")
        a.box(x+2, y+2, 6, 34, "f98b48")
        a.box(x+2, y+7, 6, 13, "ffcc73")
        for j in range(3):
            a.box(x, y+j*9, 9, 1, "892f36")
        a.box(x, y+35, 11, 3, "5c1f31")
    a.light(722, 205, 51, "ff6437", .24)
    # Rear roof plane. A warm chimney peeks out over the drift.
    a.box(671, 85, 18, 50, ink)
    a.box(674, 85, 11, 46, "653652")
    for j in range(7):
        a.box(674+3*(j % 2), 88+j*6, 7, 4, "a54b50")
    a.box(668, 81, 24, 6, "342244")
    snow(a, 667, 82, 692, 82, 5)
    a.poly([(587, 105), (697, 94), (795, 160), (793, 171), (672, 187)], ink)
    a.poly([(587, 104), (696, 94), (795, 158), (683, 173)], "8893d7")
    a.poly([(590, 106), (697, 93), (779, 150), (688, 160)], "becdf9")
    for _ in range(94):
        t = rng.random()
        x = 595+int(t*94)+rng.randrange(80)
        y = 102+int(t*59)-(x-595-int(t*94))//9
        a.line([(x, y), (x+8, y+5)], rng.choice(["8e9bdc", "e3e8ff", "a4b4e7"]), 2)
    snow(a, 591, 106, 696, 95, 8)
    snow(a, 680, 175, 793, 161, 9)
    a.line([(682, 179), (788, 166)], "b35246", 2)
    # Timber wall and paper screens with warm light spilling through.
    a.box(502, 176, 183, 84, ink)
    for x in range(507, 682, 6):
        a.box(x, 182, 5, 72, rng.choice(["763238", "9b3733", "682536"]))
    for x, w in [(514, 55), (629, 42)]:
        a.box(x-2, 191, w+4, 53, ink)
        for j, c in enumerate(["ed5830", "ff9536", "ffca52", "ffe483",
                               "ffe595", "ffc866", "ff9840", "dd432a"]):
            a.box(x, 193+j*6, w, 7, c)
        a.light(x+w//2, 213, w//2, "ffec87", .73, 19)
        for u in range(x+4, x+w, 10):
            a.box(u, 193, 1, 49, "ac352d")
        for y in (199, 208, 220, 231):
            a.box(x, y, w, 1, "ba432d")
        for u in (x+w//2, x, x+w-2):
            a.box(u-1, 192, 3, 52, "612137")
            a.box(u-1, 194, 1, 46, "df5b2a")
        a.box(x-1, 240, w+2, 3, "3f1b31")
        a.box(x, 242, w, 1, "ff7037")
    for u in (503, 572, 621, 675):
        a.box(u, 174, 9, 84, ink)
        a.box(u+2, 177, 5, 76, "693035")
        a.box(u+6, 182, 1, 66, "ed6942")
        a.box(u+3, 201, 1, 37, "3d182c")
    a.box(577, 185, 46, 69, ink)
    a.box(581, 192, 38, 61, "942e2f")
    a.box(584, 198, 31, 55, "ff6c27")
    a.box(587, 210, 25, 42, "ffc04a")
    for x in (591, 606):
        a.box(x, 196, 3, 57, "813031")
    a.box(584, 238, 30, 3, "9f382d")
    # Split indigo noren with a hand-painted hot spring emblem.
    a.box(577, 187, 46, 4, "d76339")
    for i in range(2):
        x = 578+i*22
        a.box(x, 190, 21, 34-i, "231d47")
        a.box(x+2, 192, 18, 29-i, "3d3974")
        a.box(x+2+14*i, 192, 3, 29-i, "59457d")
        a.box(x, 220-i, 19, 1, "b66976")
    a.arc(588, 210, 611, 210, 6, "ffe39c")
    a.arc(589, 210, 610, 210, 4, "ffc380")
    for x in (594, 600, 606):
        a.line([(x, 200), (x-2, 203), (x+1, 207), (x, 211)], "ffe0a2", 2)
    # Wood braces and a little round attic window under the eaves.
    a.poly([(492, 181), (593, 111), (693, 181)], "71313b")
    for i in range(13):
        r = i*7
        a.box(593-r, 120+i*5, r*2+1, 2, "472039")
        a.box(593-r, 122+i*5, r*2+1, 1, "ae4f42")
    for x in (545, 568, 593, 617, 640):
        h = 58-int(abs(x-593)*.63)
        a.box(x-3, 181-h, 7, h, "361832")
        a.box(x+3, 181-h, 1, h, "ec6b45")
    a.oval(593, 154, 17, 17, ink)
    a.oval(593, 154, 15, 15, "e9602e")
    a.oval(593, 155, 13, 13, "ffcf55")
    a.oval(593, 155, 9, 10, "fff596")
    for u in (-8, 0, 8):
        d = 14-abs(u)//3
        a.box(593+u, 154-d, 2, 2*d+1, "983133")
        a.box(593-d, 154+u, 2*d+1, 2, "b53c2a")
    a.light(593, 155, 26, "ff8031", .39)
    a.box(488, 176, 215, 12, ink)
    a.box(492, 178, 206, 5, "863237")
    a.box(509, 183, 172, 1, "d7502f")
    for x in range(504, 688, 14):
        a.box(x, 180, 8, 10, "38172a")
        a.box(x+1, 182, 6, 5, "602535")
        a.box(x+2, 188, 4, 1, "ff8144")
    profile = [(479, 177), (516, 161), (561, 133), (592, 108), (625, 134),
               (672, 163), (710, 176)]
    a.line(profile, ink, 20)
    a.line(profile, "51294a", 13)
    a.line(profile, "b75546", 8)
    a.line(profile, "38203a", 5)
    for (x, y), (u, v) in zip(profile, profile[1:]):
        snow(a, x-2, y-3, u+2, v-3, 12)
    for x, y in [(486, 183), (494, 180), (518, 169), (673, 169), (698, 180),
                 (705, 183), (732, 173), (749, 171), (781, 168)]:
        for j in range(3):
            u = x+3*j
            h = rng.randint(4, 13)
            a.line([(u, y), (u, y+h)], "9585b9", 2)
            a.line([(u, y), (u, y+h+1)], "ffcfcd")
    # Veranda, steps and railings.
    a.box(487, 251, 240, 32, ink)
    a.box(496, 249, 225, 8, "772734")
    a.box(500, 250, 218, 2, "e5562e")
    for k in range(3):
        a.box(566-k*4, 254+5*k, 68+8*k, 5, "541f32")
        a.box(567-k*4, 254+5*k, 66+8*k, 2, "b64632")
        a.box(585, 254+5*k, 30, 1, "ff9850")
    for x, w in [(489, 77), (634, 131)]:
        for u in range(x, x+w, 10):
            a.box(u, 237, 4, 19, ink)
            a.box(u+3, 237, 1, 15, "e15731")
        a.box(x, 234, w, 5, ink)
        a.box(x, 235, w, 1, "fa6938")
        snow(a, x, 234, x+w, 234, 4, ("ae6980", "ffb9a1", "ffdfbd"))
    a.light(574, 215, 112, "ff6d17", .2, 54)
    return a


def stones(a, x, y, rx, ry, near=False):
    """Faceted basalt with a thick, uneven overhang of snow."""
    shadow, face, edge, crust, powder, top = (
        ("10132c", "1b1d44", "30325c", "3d4b85", "596caf", "91aaec") if near else
        ("181936", "30264b", "564669", "7066a0", "abbbee", "e4f1ff"))
    left, right = x-rx, x+rx
    a.poly([(left, y-3), (left+rx*.27, y-ry*.66), (x, y-ry),
            (right-4, y-ry*.61), (right, y+ry*.33), (x+rx*.65, y+ry*.78),
            (x-rx*.46, y+ry), (left, y+ry*.41)], shadow)
    a.poly([(left+2, y), (x, y-ry), (right-3, y-ry*.5),
            (right-2, y+ry*.28), (x-rx*.16, y+ry*.53), (x-rx*.39, y)], face)
    a.poly([(left+2, y-2), (x, y-ry), (x+rx*.34, y-ry*.16), (x-rx*.43, y)], edge)
    a.line([(x+rx*.5, y-1), (x+rx*.85, y), (right-3, y+4)], edge, 2)
    for k in range(rx//3):
        a.box(rng.randint(left+5, right-5), y+rng.randrange(max(1, ry//3)),
              rng.randint(1, 4), 1, rng.choice([face, edge, shadow]))
    mid = lerp(crust, powder, .54)
    a.oval(x, y-ry//2, rx-2, ry//2+1, crust)
    a.oval(x-1, y-ry//2-3, rx-3, ry//2, mid)
    a.oval(x-2, y-ry*2//3-3, rx-5, ry//3, powder)
    for _ in range(rx//3):
        u = rng.randint(-rx+5, rx-5)
        w = min(rng.randint(3, 9), rx-abs(u))
        b = y-ry+ry*u*u//(2*rx*rx)
        a.oval(x+u, b, w, w//2+2, powder)
        a.oval(x+u-1, b-w//2, w-2, 2, top)
        a.box(x+u, b+3, w, 1, mid)
        a.box(x+u, b+ry//2, w//2, 1, powder)
        if w >= 7:
            a.oval(x+u, b+ry//2, w-3, 3, mid)
            a.oval(x+u, b+ry//2-2, w-3, 2, powder)


def garden():
    a = Art()
    dark = "1a1837"
    a.box(0, 249, W, H-249, "5971ab")
    # Privacy screen, lantern string and piled snow on the wooden crosspieces.
    for i in range(0, 505, 6):
        a.box(i, 222+rng.randrange(4), 6, 45, dark)
        a.box(i+1, 224, 4, 36, rng.choice(["352741", "563247", "492c42"]))
        a.box(i+1, 224, 1, 36, "7d4350")
    for i in range(0, 509, 62):
        a.box(i, 216, 9, 50, dark)
        snow(a, i-1, 217, i+10, 217, 4)
    for j in (226, 251):
        a.box(0, j, 509, 6, "2e1f37")
        snow(a, 0, j, 506, j, 5)
    a.box(365, 151, 9, 118, dark)
    a.box(371, 153, 2, 104, "99504e")
    snow(a, 363, 152, 375, 152, 6)
    a.arc(369, 156, 528, 165, 26, dark)
    for j in range(4):
        t = .04+j*.186
        x, y = 369+round(159*t), 156+round(9*t+104*t*(1-t))
        a.box(x, y, 1, 10, dark)
        lantern(a, x, y+15, 7+j//3)
    a.paste(inn())
    for x, y, r in [(508, 211, 14), (681, 211, 12), (747, 196, 8)]:
        a.box(x-1, 170 if x == 747 else 183, 2, 18, dark)
        lantern(a, x, y, r)
    for x in range(1, W, 27):
        y = rng.randint(259, 268)
        stones(a, x, y, rng.randint(16, 31), rng.randint(9, 21))
    # A squat granite lamp at the edge of the pool.
    x = 395
    a.box(x-6, 239, 13, 30, dark)
    a.box(x-3, 242, 5, 23, "484470")
    a.box(x-15, 241, 31, 6, dark)
    a.box(x-11, 222, 23, 20, dark)
    a.box(x-8, 224, 17, 15, "ffa33e")
    a.light(x, 230, 26, "ff6c27", .67)
    a.box(x-5, 225, 11, 11, "fff9a4")
    a.box(x, 223, 1, 16, "822e3e")
    a.box(x-9, 230, 18, 1, "993a39")
    a.poly([(x-22, 222), (x, 207), (x+22, 222), (x+16, 225), (x-15, 225)], dark)
    snow(a, x-21, 221, x, 210, 5)
    snow(a, x, 210, x+21, 221, 5)
    a.oval(x, 205, 4, 5, "3a2d51")
    a.oval(x, 201, 4, 2, "c3c9fc")
    a.light(509, 237, 52, "ff7224", .2, 44)
    a.light(677, 241, 52, "ff7238", .22, 37)
    return a.save("spring/lodge")


def mineral_pool(scene):
    # Displace the woodwork and the lights separately: a high frequency shimmer
    # on top of broad warm ribbons that stretch towards the viewer.
    surface = terrain([(0, 292), (270, 285), (428, 274), (594, 274),
                       (697, 276), (800, 289)], .28)
    d = np.maximum(0, Y-surface)
    wave = noise(23, 1.32)*.67 + noise(6, 1.1)*.36 + noise(66, 3)*.34
    u = np.clip(X+wave*(4+.13*d), 0, W-1).astype(int)
    v = np.clip(surface-d*1.41+wave*9, 0, H-1).astype(int)
    reflection = np.array(scene.img)[v, u, :3]
    base = ramp([(0, "304579"), (9, "4883ab"), (24, "45a7bf"),
                 (65, "2887af"), (101, "245584"), (160, "122045")], d)
    base += (glow(484, 324, 118, 56)*(1+.18*wave))[..., None]*rgb("024038")
    base += (glow(678, 337, 92, 59)*(1+.18*wave))[..., None]*rgb("08383a")
    water = mix(base, reflection, (.56+wave*.17)*np.exp(-d/81))
    column = np.zeros_like(X)
    for x, width, length in [(394, 13, 76), (508, 22, 88), (538, 17, 56),
                             (602, 10, 55), (656, 18, 63), (682, 22, 105)]:
        column += np.exp(-((u-x)/width)**2-(d/length)**2)
    water = mix(water, ramp([(5, "ff8c46"), (45, "ff9674"), (130, "914971")], d),
                column*(.65+wave*.45))
    water = mix(water, "fff297", (column*(1+wave*.71) > 1.51)*.88)
    water += (np.round(wave*2)*4)[..., None]
    a = Art.pixels(water, Y >= surface)
    for _ in range(1712):
        x, y = rng.randrange(211, 778), rng.randrange(275, 422)
        if y < surface[x]:
            continue
        ink = "b7fbf3" if column[y, x] < .44 else "ffe39a"
        a.box(x, y, rng.randint(2, 12), 1,
              lerp(a.img.getpixel((x, y))[:3], ink, rng.random()**2*.76))
    return a.crop(0, 266, W, H-266).save("spring/water")


def twigs(a, x, y, length, angle, size):
    """Crooked winter branches, little red berries and clumps of wet snow."""
    for _ in range(4):
        angle += rng.uniform(-.34, .34)
        u, v = x+round(length*cos(angle)/4), y+round(length*sin(angle)/4)
        a.line([(x, y), (u, v)], "101432", size)
        if size > 3:
            a.line([(x, y-2), (u, v-2)], "33294a", size//3)
            if abs(x-u) > 6 and rng.random() < .82:
                left, right = sorted([(x, y-size//3), (u, v-size//3)])
                snow(a, *left, *right, size//2+1, ("384d89", "5c76b6", "a4bfeb"))
        if size > 1:
            twigs(a, u, v, length*.52, angle+rng.choice([-1, 1])*.74, size//2)
        elif rng.random() < .24:
            a.oval(u, v, 2, 2, "701e45")
            a.oval(u, v-1, 1, 1, "e94848")
            a.dot(u, v-2, "ffa77b")
        x, y = u, v


def yuzu(a, x, y, r):
    a.oval(x, y, r, r-1, "852c32")
    a.oval(x, y-1, r-1, r-2, "ff751a")
    a.oval(x-1, y-2, r-2, r-3, "ffb715")
    a.box(x-r+2, y-r+2, 3, 2, "fff797")
    a.line([(x, y-r+1), (x+2, y-r-2)], "352635", 2)
    a.oval(x+4, y-r-1, 3, 1, "41734b")
    a.box(x+3, y-r-2, 3, 1, "acce61")


def winter_heath(a, bank):
    # Ragged islands of evergreen foliage peeking out of the snow.
    for x in range(0, W, 4):
        y = int(bank[x]+66+sin(.023*x)*12+rng.uniform(-14, 20))
        a.oval(x, y+49, 35, 59, "0e1231")
    for x in range(0, W, 6):
        y = int(bank[x]+48+sin(.023*x)*12+rng.uniform(-15, 23))
        for _ in range(16):
            u, v = x+rng.randint(-13, 13), y+rng.randint(-15, 20)
            w = rng.randrange(3, 9)
            ink = rng.choice(["151942", "151942", "1b2254", "101535", "252c55"])
            a.oval(u, v, w, w//2, ink)
            if rng.random() < .31:
                a.oval(u-1, v-w//2, w, w//3, "354577")
                a.box(u-2, v-w//2-1, w, 2, "53639b")
        if rng.random() < .51:
            h = rng.randint(18, 43)
            dx = rng.randint(-24, 24)
            a.line([(x, y), (x+dx, y-h)], "141433", 2)
            for j in range(5):
                u, v = x+dx+rng.randint(-7, 7), y-h+rng.randint(-6, 4)
                a.oval(u, v, 2, 2, "772349")
                a.box(u-1, v-1, 3, 2, "d33655")
                a.dot(u, v-2, "ff966c")


def rim():
    a = Art()
    bank = terrain([(0, 200), (152, 240), (235, 290), (330, 333), (405, 371),
                    (504, 403), (593, 419), (686, 381), (800, 281)], .75)
    a.poly([*enumerate(bank), (800, H), (0, H)], "101634")
    for x, h in [(77, 282), (166, 201), (230, 156), (284, 102), (780, 184), (799, 231)]:
        fir(a, x, 316, h, ("0d112c", "161c44", "29305e", "384789", "697ec0"))
    for x in range(3, W, 34):
        stones(a, x, int(bank[x]), rng.randint(28, 46), rng.randint(15, 26), True)
    for x in range(18, W, 49):
        stones(a, x, int(bank[x])+39, rng.randint(28, 55), rng.randint(24, 39), True)
    # Bamboo spout and black hemp ties.
    a.box(351, 257, 19, 68, "28203a")
    for x, w, c in [(353, 14, "744035"), (354, 4, "a56d43"), (365, 2, "e19a53")]:
        a.box(x, 260, w, 60, c)
    for y in (269, 289, 308):
        a.box(350, y, 20, 4, "4b2634")
        a.box(350, y, 19, 1, "f19954")
    for j, w, c in [(0, 15, "301a34"), (-1, 11, "ad5c31"), (-4, 4, "f19b4e")]:
        a.line([(297, 253+j), (427, 281+j)], c, w)
    for x in [326, 355, 359, 363, 394, 419]:
        y = 253+int((x-297)*.215)
        a.line([(x+1, y-7), (x-2, y+6)], "4b2734", 3)
    snow(a, 294, 250, 375, 267, 7)
    a.oval(427, 281, 6, 7, "ffb464")
    a.oval(428, 282, 5, 6, "532038")
    # A little wooden wash bucket with a hand towel and citrus fruit.
    a.oval(698, 348, 29, 5, "172337")
    a.poly([(672, 324), (724, 324), (721, 347), (677, 347)], "48203b")
    for i in range(9):
        x = 675+i*5
        a.box(x, 324, 4, 22, lerp("e9934b", "66273c", i/8))
    for y in (329, 342):
        a.box(675, y, 46, 3, "381d39")
        a.box(676, y, 21, 1, "ac6754")
    a.oval(698, 324, 26, 6, "ffb35a")
    a.oval(698, 324, 23, 4, "783533")
    yuzu(a, 687, 320, 7)
    yuzu(a, 700, 318, 8)
    a.poly([(704, 322), (711, 316), (722, 317), (726, 339), (714, 342), (712, 322)],
           "8596dc")
    a.line([(705, 322), (711, 317), (720, 318), (723, 337), (715, 339)], "ffecd4", 3)
    for x, y, l, angle, size in [(-18, 94, 245, -.49, 14), (851, 26, 126, 3.23, 13),
                                 (50, 313, 173, -1.08, 8), (829, 386, 102, -2.27, 6),
                                 (284, 399, 101, -1.36, 5), (680, 446, 102, -1, 4)]:
        twigs(a, x, y, l, angle, size)
    winter_heath(a, bank)
    return a.save("spring/bank")


def bather(cat, pose):
    """Three expressions: drowsy, curious, and waving with both paws."""
    a = Art(80, 72)
    ink = "3c1c32"
    coat, fur, light = (("c48479", "fff2cf", "fffde3") if cat else
                        ("a5442c", "e98432", "ffc75b"))
    r = 19 if cat else 26
    cy = 49 if cat else 46
    a.oval(40, 65, r+4, 15, ink)
    a.oval(40, 65, r+2, 13, coat)
    a.oval(40, 66, r-6, 10, fur)
    for side in (-1, 1):
        x = 40+side*(r-6)
        if cat:
            a.poly([(x-side*9, 36), (x+side*2, 23), (x+side*5, 23), (x+side*8, 49),
                    (x-side*7, 41)], ink)
            a.poly([(x-side*8, 37), (x+side*3, 25), (x+side*6, 45)], fur)
            a.poly([(x-side*3, 37), (x+side*3, 29), (x+side*4, 40)], "eb756a")
        else:
            a.oval(x, 32, 6, 7, ink)
            a.oval(x, 31, 4, 5, light)
            a.oval(x, 32, 3, 4, coat)
    a.oval(40, cy, r+1, r-2, ink)
    a.oval(40, cy, r-1, r-4, coat)
    a.oval(40, cy-2, r-2, r-6, fur)
    a.oval(39, cy-4, r-4, r-9, light)
    if cat:
        a.poly([(22, 44), (26, 37), (31, 35), (36, 34), (35, 39), (31, 43)], "ef923f")
        a.poly([(48, 35), (54, 39), (58, 45), (53, 45), (49, 41)], "61384b")
        a.box(31, 29, 19, 7, "533153")
        a.box(32, 28, 17, 7, "9ecfff")
        a.box(34, 27, 13, 7, "fffefa")
        a.box(33, 30, 13, 1, "a3c9ea")
        a.box(38, 52, 4, 2, "ba4960")
        a.box(39, 54, 2, 2, ink)
        a.box(36, 56, 3, 1, ink)
        a.box(41, 56, 3, 1, ink)
    else:
        # Broad cocoa muzzle, tiny notches of fur and a yuzu balanced on top.
        a.oval(40, 56, 13, 10, "93412c")
        a.oval(40, 55, 12, 9, "ba5a31")
        a.oval(40, 52, 9, 6, "d56c32")
        a.oval(40, 50, 6, 3, "78312a")
        a.box(35, 49, 3, 3, ink)
        a.box(42, 49, 3, 3, ink)
        a.box(39, 52, 2, 6, ink)
        a.box(35, 57, 10, 1, ink)
        a.box(34, 56, 2, 1, ink)
        a.box(44, 56, 2, 1, ink)
        a.box(23, 36, 4, 2, "ffde7c")
        a.box(50, 34, 3, 1, "ffdb7e")
        yuzu(a, 40, 22 if pose != 2 else 14, 8)
    for side in (-1, 1):
        x, y = 40+side*(9 if cat else 15), cy-1
        a.oval(x+side*2, y+5, 4, 2, "ff9476" if cat else "ff7951")
        if pose == 1:
            a.oval(x, y, 2, 3, ink)
            a.dot(x-1, y-2, "fffbd6")
        else:
            d = 2 if pose == 2 else -1
            a.line([(x-3, y+d), (x-1, y), (x+1, y), (x+3, y+d)], ink, 2)
        if cat:
            for j in (-1, 1):
                a.line([(x+side*5, y+5), (x+side*14, y+5+j*3)], "934651")
        lifted = pose == 2 and (not cat or side == 1)
        u, v = 40+side*(r if lifted else r-5), 55 if lifted else 66
        a.oval(u, v, 5, 7, ink)
        a.oval(u, v, 4, 5, light)
        if lifted:
            a.oval(u, v, 2, 2, "ff8167" if cat else coat)
        else:
            a.box(u-2, v-2, 1, 3, coat)
            a.box(u+1, v-2, 1, 3, coat)
    if pose == 2:
        a.oval(40, 58, 4, 3, ink)
        a.box(38, 59, 5, 2, "ff9290")
    return a


def steam():
    # Two different curls and a low, diffuse puff. Keep the contours stepped.
    sheet = Art(72*3, 96)
    y, x = np.indices((96, 72), dtype="f")
    t = 1-y/96
    fade = np.maximum(0, np.sin(t*pi))
    for k in range(3):
        jitter = noise(9, 13, y.shape)*3+noise(3, 5, y.shape)*1.27
        wind = np.sin(t*10+k*3+.7)*(4+t*9)
        u = (x-34-wind-jitter)/(3+10*t+4*k)
        alpha = np.exp(-u*u)*fade**1.5
        alpha *= (.87+noise(8, 8, y.shape)*.26).clip(.26, 1)
        if k != 2:
            # A thin bright wisp separates from each cloud as the vapor rises.
            curl = (x-32-wind*1.35-jitter*.29-5*np.sin(t*7))/(1.5+t*2)
            alpha += np.exp(-curl*curl)*fade**.7*.67
        alpha = np.round(np.minimum(1, alpha)*8)/8
        sheet.paste(Art.pixels(mix("fff9ef", "d1eeff", t), alpha), k*72)
    return sheet.save("spring/steam")


def spring():
    rng.seed(4051)
    np.random.seed(1152)
    scene = moonrise().paste(snowy_valley()).paste(garden())
    scene.paste(mineral_pool(scene), 0, 266)
    vapor = steam()
    for x, y, k, amount in [(680, 91, 0, .28), (414, 343, 1, .62), (453, 333, 2, .41),
                             (502, 336, 0, .74), (540, 308, 2, .32), (587, 328, 1, .58),
                             (641, 339, 0, .67), (686, 332, 2, .45), (349, 343, 2, .42)]:
        scene.paste(wash(vapor.crop(k*72, 0, 72, 96), amount), x-36, y-96)
    sprites = Art(240, 144)
    for row in range(2):
        for pose in range(3):
            sprites.paste(bather(row, pose), pose*80, row*72)
    sprites.save("spring/bathers")
    for k, (x, y, pose) in enumerate([(549, 320, 0), (611, 330, 1)]):
        friend = sprites.crop(pose*80, 72*k, 80, 66)
        scene.oval(x, y, 34-5*k, 5, "216884")
        scene.paste(friend, x-40, y-66)
        scene.arc(x-38+5*k, y, x+38-5*k, y, 5, "bcfff3")
        scene.arc(x-28+5*k, y+7, x+20-5*k, y+7, 2, "97e7f4")
        scene.box(x-14, y, 31, 1, "e3f9e6")
    scene.paste(rim())
    scene.line([(428, 283), (434, 287), (438, 296), (439, 315)], "7cceda", 4)
    scene.arc(419, 315, 459, 315, 4, "c5f7fa")
    preview("spring", scene, [(495, 216, 158), (379, 58, 174)])
    return scene


# Radio district -------------------------------------------------------------


def bloom(a, gain=.67):
    """Spread only the emissive colors, leaving the pixel silhouettes sharp."""
    rgba = np.array(a.img, dtype="f")
    alpha = rgba[:, :, 3:]/255
    base = rgba[:, :, :3]*alpha
    hot = base*((base.max(axis=2, keepdims=True)-160)/95).clip(0, 1)
    lamps = Image.fromarray(hot.astype("uint8"))
    for size, amount in [(2, .63), (8, 1.2)]:
        light = np.array(lamps.filter(ImageFilter.GaussianBlur(size)), dtype="f")
        base += light*(amount*gain)
    opacity = np.maximum(alpha, base.max(axis=2, keepdims=True)/255).clip(0, 1)
    return Art.pixels(base/np.maximum(opacity, .001), opacity[:, :, 0])


def stratosphere():
    field = ramp([(0, "080c2e"), (69, "221859"), (148, "442791"),
                  (213, "8e4eac"), (272, "ed75b4"), (398, "392285")])
    field += glow(473, 167, 171, 117)[..., None]*rgb("093b76")
    field += glow(646, 190, 119, 136)[..., None]*rgb("30153f")
    field += (noise(83, 23)*3.4+noise(26, 4)*1.1)[..., None]
    # Faint cones of reflected street light in the haze.
    for x, y, size, slope, color in [(377, 172, 28, -.38, "131a49"),
                                      (434, 155, 14, .31, "0054a0"),
                                      (480, 240, 29, .61, "560753"),
                                      (662, 179, 18, -.18, "410d4b")]:
        beam = np.exp(-((X-x-(Y-y)*slope)/(size+np.abs(Y-y)*.12))**2)
        field += (beam*np.exp(-np.abs(Y-y)/66))[..., None]*rgb(color)
    a = Art.pixels(field)
    stars(a, 548, 160, ["869cff", "6069c9", "bae5ff", "c29be7", "91a0e7"])
    cumulus(a, [(83, 76, 127, 53), (194, 107, 67, 62), (263, 104, 55, 42),
                (331, 137, 43, 51), (369, 153, 82, 36), (727, 80, 79, 43),
                (687, 121, 92, 31), (745, 136, 113, 89)],
            [(0, "11113f"), (62, "241653"), (149, "39206b")],
            [(24, "47368a"), (108, "8534a7"), (165, "df49ba")],
            164, (519, 220), .65, .86)
    for x, y, c, tilt in [(283, 56, "49317b", 8), (337, 65, "503b91", 8),
                          (395, 87, "5751a1", 6), (579, 86, "6655c7", -11),
                          (614, 73, "6545ac", -10), (686, 51, "422683", -13)]:
        wisps(a, x, y, rng.randrange(54, 112), 4, c, tilt)
    # A distant orbital ribbon through the opening between buildings.
    a.arc(138, 97, 856, -42, 39, "443880")
    a.arc(138, 99, 856, -40, 39, "463382")
    for j in range(82):
        p = rng.random()
        x = round(138+718*p)
        y = round(97-139*p+156*p*(1-p))
        a.box(x, y, rng.choice([1, 2, 4]), 1, rng.choice(["915ddb", "4c8fec", "e396ed"]))
    for k, (tint, bright, levels) in enumerate([
        ("4850ad", "5e65cd", ["85cffa", "bf80ed", "777cdd"]),
        ("342f8e", "423fa7", ["5b6fd5", "3db6ef", "cb71e7", "d499f1"]),
        ("231d6b", "2e2984", ["326ad8", "be52c1", "ff89b3", "458aff"]),
    ]):
        x = -6
        while x < W:
            w = rng.randrange(9, 23+k*9)
            height = 88+int(78*np.exp(-((x-534)/185)**2))+k*39
            y = height+rng.randint(-33, 42)
            a.box(x, y, w, 352-y, tint)
            a.box(x+2, y-3, w-4, 5, tint)
            a.box(x+w*2//3, y, w//3, 348-y, bright)
            if rng.random() < .7:
                a.box(x+4, y-14, 1, 15, tint)
                a.dot(x+4, y-14, "ff9ccd")
            for b in range(y+2, 319, 4):
                c = rng.choice(levels)
                if rng.random() < .09:
                    a.box(x+1, b, w-1, 1, c)
                else:
                    for u in range(x+2, x+w-1, 4):
                        if rng.random() < .4:
                            a.box(u, b, rng.choice([1, 2, 3]), 1, c)
            x += w+rng.randrange(-2, 4)
        a.light(478, 196+36*k, 150, "2f8aff", .32, 61)
        a.light(605, 195+28*k, 112, "b92aff", .31, 52)
    return a.save("neon/sky")


def highrise(a, x, y, w, theme, near):
    """Cluster floors into mechanical decks, apartments and illuminated crowns."""
    color, core, shadow = {
        "cyan": ("0881e4", "62fafd", "123a83"),
        "rose": ("e52491", "ff94c6", "5f1d71"),
        "violet": ("734bdd", "b79eff", "372177"),
        "blue": ("215ad6", "68caff", "21286b"),
    }[theme]
    wall, slab = ("100f37", "191949") if near else ("211956", "2a2168")
    side = int(w*rng.uniform(.18, .38))
    end = x+w
    a.box(x, y, w, 350-y, wall)
    a.box(x+2, y, side, 350-y, slab)
    a.box(x+side+2, y+1, 1, 350-y, shadow)
    # Recesses full of rooftop machinery.
    a.box(x+4, y-4, w-9, 5, wall)
    for _ in range(w//8):
        u = rng.randint(x+5, end-9)
        h = rng.randint(5, 26)
        a.box(u, y-h, 1, h, wall)
        a.box(u, y-h, 2, 1, "ff77aa")
        a.box(u-2, y-h//3-2, 5, h//3+2, slab)
    for j in (1, 4):
        a.box(x+1, y+j, w-2, 1, color)
        a.box(x+side+5, y+j, max(w//2, 5), 1, core)
    a.light(x+w//2, y+2, w//2, color, .34, 6)
    for v in range(y+10, 319, 24):
        a.box(x, v+20, w, 3, wall)
        a.box(x+2, v+21, w-4, 1, shadow)
        if rng.random() < .21:
            a.box(x-2, v+18, w+4, 4, wall)
            a.box(x-1, v+19, w//2, 1, color)
        for u in range(x+4, end-4, 5):
            c = rng.choice([shadow, shadow, color, "2964c4", slab])
            for i in range(4):
                if rng.random() < .37:
                    continue
                ink = rng.choice([core, "ffb692", "e383e1"]) if rng.random() < .11 else c
                a.box(u, v+5*i, 3, rng.choice([1, 2, 3]), ink)
    for u in (x, x+side, end-4):
        a.box(u, y, 3, 317-y, wall)
        a.box(u+1, y+6, 1, rng.randint(53, 151), shadow)
    a.box(end-2, y+4, 1, rng.randint(15, 105), color)
    if rng.random() < .62:
        a.box(x+side, y+10, 2, 51, color)
        a.box(x+side, y+10, 1, 40, core)
        a.light(x+side, y+25, 6, color, .62, 34)


def beacon(a):
    ink = "191748"
    x = 433
    # A communication spire with an elliptical observation deck.
    a.box(x-1, 39, 3, 72, "e2268c")
    a.box(x, 42, 1, 58, "ffd2e2")
    for y in (48, 55, 62):
        a.box(x-2, y, 5, 2, "e34f99")
    a.light(x, 38, 11, "ff0d65", .84)
    spark(a, x, 38, "ffe0ea", 2)
    a.poly([(x-3, 64), (x+3, 64), (x+22, 198), (x-22, 198)], ink)
    for sign in [-1, 1]:
        a.line([(x+sign*3, 68), (x+sign*17, 197)], "04a5ff", 2)
        a.line([(x+sign*4, 69), (x+sign*19, 197)], "84e9ff")
    for y in range(84, 203, 5):
        w = 2+(y-78)//10
        a.box(x-w, y, w*2, 2, rng.choice(["2e3f9a", "164fbf", "4576ee", "8757d1"]))
        a.box(x+1, y, w-1, 1, "b559ec")
    for y, w in [(78, 9), (87, 15), (97, 26), (150, 22)]:
        a.oval(x, y-1, w, 5, ink)
        a.oval(x, y-4, w-1, 4, "ff57c9")
        a.oval(x, y-5, w-3, 3, "2b2272")
        a.arc(x-w+1, y-1, x+w, y-1, 5, "5af0ff")
        for j in range(-w+5, w-3, 4):
            a.box(x+j, y-1, 2, 2, "ffc1ed")
        a.light(x, y, w, "9034ed", .37, 7)
    a.arc(391, 96, 475, 82, 9, "79efff")
    a.arc(391, 96, 475, 82, -9, "38baf4")
    a.light(400, 97, 8, "1ebcff", .91)
    spark(a, 400, 97, "ceffff", 2)
    highrise(a, 410, 191, 46, "cyan", False)
    for i in range(4):
        a.box(417+9*i, 168, 6, 44, ink)
        a.box(420+9*i, 171, 1, 29, "50ffe8")
    a.light(x, 165, 49, "146efa", .29, 118)


def towers():
    a = Art()
    for x, y, w, theme in [(5, 87, 62, "rose"), (81, 109, 44, "cyan"),
                            (147, 127, 48, "violet"), (203, 94, 40, "blue"),
                            (284, 157, 37, "rose"), (343, 115, 44, "violet"),
                            (472, 152, 28, "cyan"), (615, 149, 51, "blue"),
                            (657, 108, 57, "rose"), (730, 61, 70, "cyan")]:
        highrise(a, x, y, w, theme, False)
    beacon(a)
    a.light(490, 208, 87, "1978ff", .42, 103)
    a.light(584, 202, 124, "6322e0", .37, 87)
    # A skyway with streams of tiny brake lights bending away into the haze.
    for j, ink in enumerate(["6233a9", "ff689e", "671f91", "23124e",
                             "1f1a57", "1f1a57", "25bcff"]):
        a.arc(242, 142+j, 736, 187+j, 45, ink)
    for i in range(135):
        p = rng.random()
        a.box(242+494*p, 140+45*p+180*p*(1-p), rng.randrange(1, 5), 1,
              rng.choice(["6caedf", "ffa3d8", "ff86b1"]))
    for x, y, w, theme in [(-20, 39, 75, "blue"), (57, 157, 37, "rose"),
                            (92, 135, 79, "blue"), (165, 185, 52, "violet"),
                            (221, 151, 54, "blue"), (268, 190, 63, "cyan"),
                            (324, 145, 42, "rose"), (374, 201, 31, "blue"),
                            (445, 217, 38, "violet"), (628, 184, 49, "violet"),
                            (653, 97, 38, "cyan"), (705, 86, 59, "violet")]:
        highrise(a, x, y, w, theme, True)
    # A recessed glass lift shaft and a series of pink chevrons.
    a.box(303, 123, 21, 154, "181447")
    a.box(305, 126, 17, 149, "561465")
    for x in (304, 321):
        a.box(x, 123, 2, 144, "ff2a98")
    for y in range(130, 222, 14):
        a.line([(308, y+7), (313, y), (318, y+7)], "ff88d8", 2)
    a.light(312, 166, 23, "cc197b", .28, 76)
    a.light(565, 200, 86, "311179", .71, 108)
    # The left bank falls away into shadow under the station title.
    alpha = np.minimum(1, np.maximum(0, (404-X)/194))*.53
    tint = np.ones_like(X)[..., None]*rgb("10103a")
    a.paste(Art.pixels(tint, alpha*(Y < 315)))
    return bloom(a, .45).save("neon/towers")


def guideway():
    a = Art()
    ink = "100c34"
    for x in range(38, 810, 97):
        a.box(x, 270, 13, 94, ink)
        a.box(x+1, 271, 2, 64, "323575")
        a.box(x+10, 271, 1, 70, "8c296a")
        for side in (-1, 1):
            a.line([(x+6, 290), (x+6+side*25, 269)], ink, 6)
            a.line([(x+7, 290), (x+7+side*25, 269)], "52236e", 2)
    a.box(0, 263, W, 14, ink)
    for y, color in [(263, "46d8ff"), (265, "3f4ca8"), (267, "d32583"),
                     (268, "772496"), (274, "30215e")]:
        a.box(0, y, W, 1, color)
    for x in range(0, W, 17):
        a.box(x, 266, 3, 9, ink)
        a.box(x+3, 267, 6, 1, "ff87b7")
        a.box(x+6, 270, 10, 2, "37205a")
        a.box(x, 263, 13, 1, "4c55b1")
    return bloom(a, .91).crop(0, 250, W, 105).save("neon/rail")


def maglev():
    """Three linked cars suspended over the induction strip."""
    a = Art(372, 56)
    ink = "120d37"
    # The train runs to the right; ion trails hang in the space below the cars.
    for y, w, c in [(18, 65, "3762e3"), (33, 94, "fd3ca0"), (41, 85, "39ecfb")]:
        a.box(69-w, y, w, 1, c)
    for i in range(3):
        x = 42+91*i
        a.box(x, 20, 97, 16, ink)
        a.box(x+1, 16, 87, 24, ink)
        a.box(x+2, 15, 85, 21, "564bad")
        a.box(x+2, 17, 85, 16, "539be9")
        a.box(x+5, 14, 78, 2, "aaeefa")
        a.box(x+6, 17, 79, 2, "eaffff")
        a.box(x+3, 32, 84, 3, "fb449e")
        a.box(x+2, 35, 84, 1, "ffb6d0")
        a.box(x+7, 20, 74, 11, ink)
        a.box(x+4, 39, 81, 1, "377fea")
        a.box(x+21, 41, 52, 2, "207def")
        a.box(x+25, 41, 45, 1, "90fffb")
        a.light(x+43, 42, 32, "09c4ff", .56, 4)
        for j in range(8):
            u = x+9+j*9
            a.box(u, 21, 7, 8, "da6571")
            a.box(u, 21, 7, 4, "ffbc6d")
            a.box(u, 21, 7, 1, "fff8bd")
            if rng.random() < .61:
                a.oval(u+3, 26, 1, 1, "73366a")
                a.box(u+2, 27, 4, 2, "592158")
            if j in (1, 6):
                a.box(u-2, 18, 1, 20, ink)
                a.box(u+6, 18, 1, 20, ink)
                a.box(u+2, 21, 1, 14, ink)
        a.box(x+18, 12, 29, 2, "382779")
        for u in (x+5, x+72):
            a.box(u, 36, 12, 3, ink)
            a.box(u+1, 38, 10, 1, "5984ec")
    # Swept-back windscreen, undercut silver nose and front running light.
    a.poly([(283, 14), (301, 13), (321, 18), (343, 32), (332, 40), (284, 40)], ink)
    a.poly([(283, 15), (302, 14), (321, 20), (340, 32), (332, 36), (284, 36)], "739eff")
    a.poly([(286, 16), (306, 16), (320, 20), (340, 32), (325, 32), (300, 19),
            (286, 19)], "d6f8ff")
    a.poly([(298, 18), (311, 17), (323, 22), (335, 30), (314, 29)], "171540")
    a.line([(306, 18), (320, 22), (328, 27)], "24adf6", 2)
    a.line([(284, 33), (308, 33), (317, 29)], "fc479a", 3)
    a.box(283, 20, 12, 10, ink)
    a.box(284, 21, 9, 4, "2455b4")
    a.box(284, 21, 6, 1, "2febff")
    a.light(337, 33, 24, "5bdfff", .86, 4)
    a.box(328, 32, 15, 2, "f7ffed")
    a.light(46, 33, 16, "ff226e", .73, 6)
    a.box(42, 32, 5, 2, "ffecd3")
    return bloom(a, .24).save("neon/train")


def tube(a, points, outer, inner, thickness=5):
    a.line(points, outer, thickness)
    a.line(points, inner, max(1, thickness-3))


def air_cat(a, blink):
    # The broadcast mascot: a single continuous neon tube around the face.
    pink, cream = "ff148a", "fff1bf"
    cyan, ice = "009ae9", "89ffff"
    band = [(84+round(51*cos(t)), 72+round(50*sin(t))) for t in np.linspace(pi, 2*pi, 104)]
    tube(a, band, "7818bf", "ff53c4", 9)
    tube(a, [(x, y-4) for x, y in band], cyan, ice, 4)
    head = [(44, 65), (46, 34), (48, 31), (52, 31), (69, 46), (78, 44),
            (91, 44), (100, 46), (116, 31), (120, 31), (122, 34), (124, 65),
            (128, 74), (128, 87), (123, 96), (116, 102), (105, 106),
            (94, 108), (75, 108), (62, 106), (51, 102), (43, 95), (39, 86),
            (39, 75), (44, 65)]
    a.poly(head, "47124f")
    a.oval(84, 77, 38, 30, "361462")
    a.light(85, 107, 39, "f429ae", .64, 14)
    tube(a, head, pink, cream, 6)
    for side in (-1, 1):
        x = 84+side*31
        a.poly([(x, 43), (x+2*side, 58), (x-7*side, 52)], "ff5d9e")
        a.line([(x, 43), (x+side, 55)], "ffc777", 2)
        x = 84+side*52
        a.oval(x, 79, 13, 18, "381875")
        a.oval(x+side, 78, 10, 15, cyan)
        a.oval(x+side, 78, 7, 13, "27fced")
        a.oval(x+side*2, 79, 5, 10, "134287")
        for j in (-4, 0, 4):
            a.box(x+side*2-2, 78+j, 5, 2, "36e6f9")
        a.box(x-1, 66, 4, 6, "e3ffff")
        a.box(x-side*11-3, 62, 7, 32, "4732c0")
        a.box(x-side*11-2, 61, 4, 31, ice)
        x = 84+side*18
        if blink:
            tube(a, [(x-6, 78), (x-2, 72), (x+2, 72), (x+6, 78)], pink, "fff49d", 4)
        else:
            a.oval(x, 75, 5, 8, pink)
            a.oval(x, 74, 3, 6, "fff8ae")
            a.box(x-2, 68, 4, 5, "ffffff")
        for j in (-1, 1):
            a.line([(x+side*5+3*j, 83), (x+side*5+3*j-2, 87)], "ff789e", 3)
            a.line([(x+side*12, 83+4*j), (x+side*20, 84+6*j)], "fab7d0", 2)
    a.poly([(80, 79), (88, 79), (84, 83)], "ff909e")
    tube(a, [(75, 85), (77, 89), (81, 89), (84, 86), (87, 89), (91, 89), (93, 85)],
         pink, "ffefbc", 4)
    spark(a, 84, 55, "ffcd85", 3)
    for x, y in [(21, 46-5*blink), (144, 30+6*blink)]:
        a.oval(x, y, 4, 3, "ffcb83")
        a.box(x+2, y-11, 3, 12, "ffcb83")
        a.line([(x+3, y-11), (x+9, y-7)], "ffcb83", 3)


def air_planet(a, turn):
    def ring(start):
        orbit = []
        for t in np.linspace(start, start+pi, 154):
            x = round(71*cos(t))
            orbit.append((84+x, 68+round(16*sin(t)-.26*x)))
        tube(a, orbit, "f3258c", "ffe886", 7)
        a.line([(x, y+6) for x, y in orbit], "ff8ca7", 2)

    ring(pi)
    a.oval(84, 67, 43, 43, "13b5fd")
    a.oval(84, 67, 40, 40, "7dfffd")
    a.oval(84, 67, 37, 37, "145897")
    for j in range(-36, 37):
        half = int((37**2-j*j)**.5)
        for i in range(-half, half+1):
            cloud = sin(j*.36+i*.065+sin(i*.18+j*.32+turn)*.62)
            level = (.41+cloud*.26-.007*(j-i*.35))
            a.dot(i+84, j+67, lerp("3624b3", "54ffdf", round(level*7)/7))
    a.oval(101-7*turn, 47, 8, 4, "42ffda")
    a.oval(101-7*turn, 47, 4, 2, "0673cf")
    ring(0)
    a.oval(36+turn*4, 32-turn*4, 7, 7, "ff75c0")
    a.oval(38+turn*4, 30-turn*4, 5, 5, "ffed86")
    spark(a, 113, 79, "fffbee", 5)


def air_jelly(a, wave):
    for i in range(6):
        x = 51+13*i
        strand = []
        for j in range(48-abs(2*i-5)*4):
            u = x+round(sin(i+j*.16+wave*1.5)*(j*.08+3))
            strand.append((u, 72+j))
        tube(a, strand, "8725fe", "ff99ff" if i % 2 else "65fdfe")
    dome = [(84+round(43*cos(t)), 69+round(46*sin(t))) for t in np.linspace(pi, 2*pi, 112)]
    for j in range(86):
        dome.append((127-j, 69+int(abs(sin(j*.18))*11)))
    dome.append(dome[0])
    a.poly(dome, "ad226b")
    a.oval(84, 51, 30, 25, "de336e")
    tube(a, dome, "ff4179", "ffed9b", 6)
    a.line([(56, 47), (63, 39), (72, 34)], "ffb75e", 5)
    for x, y, r in [(99, 39, 4), (107, 45, 2), (83, 32, 1), (62, 50, 2)]:
        a.oval(x, y, r, r, "ffe29e")
    for x in (70, 98):
        a.oval(x, 59, 3, 5, "381451")
        a.box(x-1, 55, 2, 2, "fcffff")
    a.arc(79, 62, 89, 62, 4, "ffe69d")
    for x, y in [(30, 37), (135, 83), (144, 54), (31, 71)]:
        a.oval(x, y-wave*6, 4, 4, "75feef")
        a.oval(x-1, y-wave*6+1, 3, 3, "6654b5")


def programs():
    sheet = Art(168*3, 136*2)
    y, x = np.indices((136, 168))
    fade = np.minimum.reduce([x, 167-x, y, 135-y, np.full_like(x, 13)])/13
    for k, graphic in enumerate((air_cat, air_planet, air_jelly)):
        for phase in range(2):
            a = Art(168, 136)
            a.light(84, 64, 63, ["ec0da1", "03c5ed", "ff2b79"][k], .47, 49)
            graphic(a, phase)
            for x, y, size in [(17, 101, 2), (45, 19, 3), (124, 108, 4),
                               (65, 116, 1), (148, 54, 2)]:
                spark(a, x, y, "fffcca" if phase else "beffff", size)
            a = bloom(a, .5)
            # Fine horizontal dropout lines give the projection a glassy look.
            scan = np.array(a.img)
            scan[:, :, 3] = (scan[:, :, 3]*fade).astype("uint8")
            scan[phase::4, :, 3] = (scan[phase::4, :, 3]*.7).astype("uint8")
            sheet.paste(Art(image=Image.fromarray(scan)), k*168, phase*136)
    return sheet.save("neon/shows")


def projector():
    y, x = np.indices((170, 168), dtype="f")
    t = y/169
    radial = (x-84)/(13+(1-t)*105)
    stripe = np.sin(radial*38)*.5+np.sin(radial*89)*.5
    fade = np.clip(1.14-np.abs(radial), 0, 1)
    alpha = fade*t**1.9*(.76+stripe*.45)
    alpha += (np.abs(np.abs(radial)-.78) < .016)*t*.41
    shade = mix("fa5cd3", "00d8ff", t)
    a = Art.pixels(shade, np.clip(alpha, 0, .92))
    for y in (99, 104):
        a.arc(30, y, 138, y, 8, "4feaff")
    a.light(84, 166, 27, "0aceff", .68, 9)
    a.oval(84, 167, 12, 2, "d9ffff")
    return bloom(a, .46).save("neon/beam")


def sky_sign(a):
    # The neon 夜空 sign is bolted to a maintenance gantry.
    ink = "0d0b2e"
    a.box(730, 46, 84, 292, ink)
    for x in [742, 751, 778, 792]:
        a.box(x, 33, 6, 246, "231241")
        a.box(x+1, 33, 1, 222, "5a2582")
    for y in range(66, 298, 33):
        a.box(728, y, 74, 15, "271744")
        a.box(726, y, 74, 1, "566ac6")
        for x in range(732, 800, 9):
            a.box(x, y+3, 6, 6, rng.choice(["0a1133", "263177", "182054", "283d91"]))
            if rng.random() < .49:
                a.box(x, y+3, 6, 1, "23c6ec")
    for y in (111, 187, 218):
        a.box(700, y, 57, 5, ink)
        a.box(709, y, 31, 1, "a54198")
        a.line([(709, y), (738, y-17)], ink, 3)
    a.box(676, 101, 50, 121, ink)
    a.box(678, 99, 42, 120, "7a216d")
    a.box(680, 101, 38, 116, "ff398e")
    a.box(682, 103, 34, 112, "4c104d")
    a.box(683, 104, 32, 110, "360d42")
    a.box(720, 103, 2, 114, "382469")
    for j in range(5):
        a.box(686+5*j, 108, 3, 2, "ff589c")
    for x, y in [(688, 183), (697, 183), (706, 183)]:
        a.line([(x, y), (x+3, y+3), (x+6, y)], "ff4193", 2)
    strokes = [
        [(698, 116), (700, 119)], [(687, 121), (711, 121)], [(694, 123), (686, 133)],
        [(691, 127), (691, 142)], [(702, 123), (695, 132)], [(700, 126), (709, 126),
         (705, 135), (696, 142)], [(701, 129), (703, 131)], [(697, 131), (703, 138), (712, 142)],
        [(698, 150), (700, 153)], [(688, 159), (688, 155), (710, 155), (710, 159)],
        [(696, 158), (688, 164)], [(702, 158), (710, 164)], [(690, 167), (708, 167)],
        [(699, 168), (699, 176)], [(687, 176), (711, 176)],
    ]
    for stroke in strokes:
        tube(a, stroke, "f02572", "fff4c6", 4)
    a.light(699, 149, 35, "ff0672", .29, 76)
    # An audio pulse in a smaller blue window.
    a.box(686, 192, 26, 18, "073277")
    a.line([(687, 201), (692, 201), (695, 197), (698, 206),
            (702, 194), (705, 201), (710, 201)], "54fffc", 2)
    a.light(700, 201, 18, "0aa0ff", .39, 9)
    a.box(739, 226, 42, 13, ink)
    for x in range(743, 778, 6):
        a.line([(x+3, 228), (x, 232), (x+3, 235)], "00dcff", 2)


def receiver(a):
    """A persimmon-colored cassette radio with a new projector in its handle."""
    ink = "140c2a"
    a.line([(525, 287), (482, 213)], ink, 4)
    a.line([(525, 285), (483, 213)], "97e8ff", 2)
    a.line([(524, 286), (505, 252)], "dd658c", 3)
    a.oval(482, 213, 3, 3, ink)
    a.oval(482, 213, 2, 2, "ff4488")
    a.light(482, 213, 7, "ff1b66", .49)
    a.dot(482, 212, "fff4e0")
    for x in (513, 609):
        a.box(x, 338, 18, 9, ink)
        a.box(x+2, 342, 15, 1, "fd5879")
        a.box(x, 278, 13, 7, ink)
        a.box(x+1, 278, 10, 2, "ff8793")
    a.box(535, 271, 71, 26, ink)
    a.box(538, 274, 65, 18, "ab2f59")
    a.box(542, 277, 57, 9, ink)
    a.box(536, 271, 68, 2, "67dffa")
    a.box(548, 269, 44, 6, "191237")
    a.box(552, 269, 36, 3, "27ffff")
    for j in range(5):
        a.box(548+9*j, 279, 7, 5, "742e63")
        a.box(548+9*j, 279, 7, 2, "fec47a")
    a.box(501, 285, 139, 55, ink)
    a.box(504, 282, 133, 61, ink)
    a.box(504, 286, 132, 53, "a02951")
    a.box(507, 284, 125, 54, "ee6646")
    a.box(507, 284, 124, 4, "ffbe68")
    a.box(509, 283, 122, 2, "ffe69b")
    a.box(505, 286, 2, 48, "ffbd83")
    a.box(638, 287, 1, 49, "d843af")
    a.box(509, 333, 121, 5, "c52c4c")
    a.box(509, 338, 122, 1, "fc4e91")
    for x in (509, 628):
        for y in (290, 333):
            a.box(x, y, 2, 2, ink)
    for x in [527, 612]:
        for r, c in [(20, "9d294e"), (19, ink), (17, "4d3867"), (16, "151034"),
                     (11, "36265c"), (8, "24143d"), (6, ink), (5, "53325a")]:
            a.oval(x, 313, r, r, c)
        for j in range(-14, 15, 3):
            w = int((15**2-j*j)**.5)
            a.box(x-w, 313+j, w*2, 1, "120f2c")
        a.arc(x-15, 309, x+15, 309, -11, "fc8877")
        a.arc(x-15, 317, x+15, 317, 11, "05d5ec")
        a.arc(x-5, 313, x+5, 313, -4, "a66eb5")
        a.box(x-3, 311, 3, 2, "6d5a91")
    # Tuning scale, two tape reels and a bank of physical push buttons.
    a.box(546, 291, 47, 18, ink)
    a.box(548, 293, 43, 13, "482144")
    a.box(549, 294, 41, 11, "171238")
    for j in range(13):
        a.box(551+3*j, 302, 2, 2, "74f8e7")
    a.box(548, 311, 43, 16, ink)
    a.box(550, 312, 39, 13, "8a3554")
    a.box(551, 313, 37, 4, "ffb463")
    a.box(554, 315, 31, 8, "421332")
    for x in (560, 578):
        a.oval(x, 319, 4, 4, "30143c")
        a.oval(x, 319, 3, 3, "ffca81")
        a.oval(x, 319, 1, 1, ink)
    for j in range(6):
        a.box(550+7*j, 329, 6, 6, "501436")
        a.box(550+7*j, 329, 5, 3, "ed3973" if j == 0 else "ffd49b")
    a.light(570, 275, 57, "ff5673", .15, 38)


def parapet():
    a = Art()
    ink = "0c0b29"
    sky_sign(a)
    a.box(0, 329, W, 25, ink)
    for x in range(0, W, 58):
        a.box(x, 292, 5, 55, ink)
        a.box(x+4, 294, 1, 45, "743678")
        a.box(x-2, 334, 10, 9, ink)
        a.box(x-1, 334, 6, 1, "b23876")
        a.box(x, 292, 58, 6, ink)
        a.box(x, 292, 58, 1, "4064a6")
        a.box(x, 308, 59, 2, ink)
        a.box(x, 321, 59, 2, ink)
        if x >= 352:
            a.box(x+1, 292, 56, 1, "eb4897")
            a.box(x+2, 294, 37, 1, "ad276c")
    for x in range(0, W, 42):
        a.box(x, 331, 40, 9, "14143d")
        a.box(x, 331, 40, 1, "712568")
        a.box(x+3, 333, 2, 2, "2e3571")
    a.light(700, 277, 69, "ef2079", .19, 86)
    a.light(445, 295, 69, "006ef4", .21, 68)
    # Rooftop vents beside the rail.
    for x, y, w in [(3, 208, 91), (128, 290, 134), (276, 313, 90), (739, 286, 73)]:
        a.box(x, y, w, 352-y, ink)
        a.box(x+3, y+4, w-8, 343-y, "1d194a")
        a.box(x+2, y, w-5, 2, "564384")
        a.box(x+2, y+1, 12, 1, "4285cc")
        for j in range(y+10, 341, 6):
            a.box(x+6, j, w-24, 4, "0b0b29")
        for j in range(3):
            a.box(x+w-13, y+7*j+8, 5, 3, "ed3d76" if j == 0 else "4b4489")
    # One cold soda on the warm receiver side.
    for x, color in [(458, "23529c"), (461, "17a4ce"), (468, "3172ab")]:
        a.box(x, 319, 10, 25, color)
    a.box(457, 322, 1, 19, "91e0ef")
    a.box(460, 317, 15, 3, "594576")
    a.box(461, 317, 11, 1, "ff9acf")
    a.box(458, 342, 19, 2, "b4589b")
    a.poly([(459, 332), (475, 326), (475, 332), (459, 338)], "ef5179")
    spark(a, 466, 332, "fff6af", 2)
    receiver(a)
    return bloom(a, .36)


def terrace(background, objects):
    # Sample a vertically stretched and broken-up mirror of the city in the
    # puddles; the grooves in the steel plates converge behind the transmitter.
    top = np.asarray(Art().paste(background).paste(objects).img)
    jitter = noise(9, 1.1)*1.5+noise(3, 1.8)
    u = np.clip(X+jitter*(Y-340)*.059, 0, W-1).astype(int)
    v = np.clip(345-(Y-346)*1.41+jitter*1.35, 0, H-1).astype(int)
    base = ramp([(345, "212251"), (406, "100f30"), (480, "090921")])
    tile = noise(48, 11)*.55+noise(12, 4)*.26+noise(4, 1.3)*.11
    amount = .13 + .31*(tile > .29)+.11*(tile > .65)+.034*jitter
    field = mix(base, top[v, u, :3], amount)
    field += (glow(687, 389, 63, 52)*(1+tile*.66))[..., None]*rgb("660138")
    field += (glow(432, 374, 122, 47)*(1+tile*.45))[..., None]*rgb("001b5f")
    field += (glow(566, 381, 65, 31)*(1+tile*.83))[..., None]*rgb("490e37")
    a = Art.pixels(field, Y >= 345)
    for x in range(-185, 1050, 146):
        u = 530+int((x-530)*.58)
        a.line([(u, 345), (x, 480)], "070921", 3)
        a.line([(u+2, 345), (x+2, 480)], "452259")
    for y in (349, 367, 401, 457):
        a.box(0, y, W, 2, "0b0d2c")
        a.box(373, y+2, 221, 1, "293774")
        a.box(575, y+2, 157, 1, "722a54")
    for _ in range(678):
        x, y = rng.randrange(W), rng.randrange(347, 460)
        color = "ff437c" if x > 524 else "23b5ff"
        a.box(x, y, rng.randint(2, 14), 1,
              lerp(a.img.getpixel((x, y))[:3], color, rng.random()**3*.54))
    # Recessed grille and inset marker lamps on the edge of the walkway.
    a.poly([(185, 410), (373, 410), (339, 452), (128, 452)], "080820")
    for x in range(193, 372, 11):
        u = int((x-193)*1.13)+135
        a.line([(x, 411), (u, 450)], "272049", 5)
        a.line([(x, 411), (u, 450)], "121134", 3)
    for x, c in [(179, "594999"), (363, "1379da"), (641, "c53379"), (697, "cf407d")]:
        a.box(x, 402, 24, 4, "100b28")
        a.box(x+3, 403, 17, 1, c)
        a.light(x+12, 404, 12, c, .45, 3)
    a.oval(569, 346, 75, 3, "110c28")
    a.oval(470, 345, 14, 2, "100e33")
    return a.paste(objects).save("neon/roof")


def cables():
    """A dark foreground frame with tangled patch cords and silhouette plants."""
    a = Art()
    ink = "090923"
    for x, y, u, v, bend in [(-80, -16, 202, 34, 46), (-80, 21, 202, 45, 41),
                             (202, 34, 468, -51, 35), (202, 44, 472, -43, 29),
                             (202, 34, 639, -55, 14), (493, -48, 755, 66, 31),
                             (463, -45, 755, 76, 38), (570, -48, 755, 70, 33),
                             (586, -32, 755, 79, 42), (610, -89, 756, 132, 42)]:
        a.arc(x, y, u, v, bend, ink)
        a.arc(x, y+2, u, v+2, bend, "171034")
    for x, y in [(202, 20), (756, 9)]:
        a.box(x-3, y, 9, 345-y, ink)
        a.box(x+4, y+2, 1, 282, "402169")
        for j in (12, 23, 56, 69):
            a.box(x-15, y+j, 34, 4, ink)
            a.box(x-12, y+j-4, 3, 5, ink)
            a.box(x+11, y+j-4, 3, 5, ink)
        a.box(x-7, y+105, 23, 43, ink)
        a.box(x-6, y+108, 11, 37, "231540")
        a.box(x-5, y+109, 2, 8, "e22d76")
        for j in (27, 38, 84, 162, 205, 253):
            a.box(x-5, y+j, 12, 5, ink)
            a.box(x-5, y+j+1, 12, 1, "4c2b6c")
        for i in range(3):
            a.arc(x-7+i*4, y+122, x+15, y+27+i*6, 98+i*14, ink)
    for j in range(2):
        a.arc(0, 219+j*12, 202, 156+j*9, 83, ink)
        a.arc(202, 151+j*8, 369, 344+j*7, 41, ink)
    # Coil of patch leads, one end plugged into the radio.
    for j in range(3):
        a.arc(355-11*j, 344, 462, 353+j*8, 18+j*4, ink)
        a.arc(355-11*j, 342, 462, 351+j*8, 18+j*4, "524184")
        a.arc(355-11*j, 344, 462, 353+j*8, -2, ink)
    a.box(491, 326, 12, 6, ink)
    a.box(493, 326, 7, 2, "ea4e85")
    a.arc(426, 365, 492, 328, 12, ink)
    a.arc(425, 366, 491, 329, 12, ink)
    # Violet succulents pick up light from the billboard.
    for x, y, r in [(28, 394, 78), (125, 398, 40),
                    (767, 397, 63), (677, 350, 23)]:
        a.oval(x, y, r, r//7, "0a091f")
        for _ in range(49):
            tilt, h = rng.uniform(-1.4, 1.4), rng.uniform(.45, 1.45)*r
            px, py = x+sin(tilt)*h, y-r-cos(tilt)*h
            u, v = x+sin(tilt)*h*.54, y-r-cos(tilt)*h*.36
            color = rng.choice(["12133e", "201552", "351455", "0c0b2b", "1a1d51"])
            w = r*rng.uniform(.065, .21)
            a.poly([(x, y-r+3), (u-w, v), (px, py), (u+w, v)], color)
            a.poly([(x, y-r+2), (u, v), (px, py), (u+w, v)], "1d1a48")
            if rng.random() < .57:
                a.line([(px, py), (u+w, v)], rng.choice(["614ead", "db3c8c", "357aba"]))
        a.poly([(x-r, y-r), (x+r, y-r), (x+r*.73, y), (x-r*.72, y)], ink)
        a.box(x-r, y-r-3, r*2, 7, "211541")
        a.box(x-r, y-r-4, r*2, 1, "ac4886")
        a.line([(x-r+5, y-r+4), (x-r*.68, y)], "472061", 3)
        a.box(x-r+9, y-r+9, r, 2, "251649")
        for i in range(0, r, 7):
            a.line([(x+i, y-r+8), (x+i*.76, y-3)], "151333", 3)
    return a.save("neon/frame")


def neon():
    rng.seed(337)
    np.random.seed(725)
    scene = stratosphere().paste(towers()).paste(guideway(), 0, 250)
    roof = terrace(scene, parapet())
    scene.paste(maglev(), 275, 215).paste(roof)
    for j in range(13):
        h = round(4+2*sin(j*.93)+2*sin(j*2.45))
        scene.box(551+3*j, 304-h, 2, h, "73ffeb")
    scene.paste(projector(), 486, 103)
    scene.paste(programs().crop(0, 0, 168, 136), 486, 101)
    scene.paste(cables())
    preview("neon", scene, [(465, 81, 207), (477, 222, 186)])
    return scene


if __name__ == "__main__":
    spring()
    neon()
