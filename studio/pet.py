"""Station cat cels, fitted headwear, and the little window in its cabin."""

from math import cos, sin, tau
from random import Random

from PIL import ImageChops

from mascot import CREAM, GOLD, INK, companion
from pixels import Art, lerp, spark


# Every strip is 16 cels long. The 50 × 35 cat sits at (10, 14) in each
# drawing. Leave seven more pixels above for headwear during the highest leap.
W, H, FRAME_H = 70, 49, 56
STRIPS = (
    "idle", "listen", "sleep", "stretch", "chase", "rain", "fireflies", "steam",
    "neon", "float", "bubbles", "read", "pat", "feed", "arrive", "breeze",
)
COAT, EDGE, PAW = "242039", "514063", "e8b98f"
PINK, AQUA = "ff879a", "92faff"


def headphones():
    # Reuse the original face, masking off the shoulder under the right cup.
    face = companion(False, False).crop(0, 0, 30, 22)
    mask = Art(30, 22)
    mask.box(0, 0, 30, 18, INK)
    mask.oval(16, 13, 10, 8, INK)
    mask.oval(24, 14, 5, 6, INK)
    face.img.putalpha(ImageChops.multiply(face.img.getchannel("A"), mask.img.getchannel("A")))
    return face


HEAD = headphones()


def face(c, x, y, look):
    c.paste(HEAD, x, y)
    if not look:
        return
    c.box(x+9, y+12, 10, 4, "19152f")
    for eye in (x+10, x+16):
        if look in ("smile", "lick"):
            c.box(eye-1, y+14, 4, 1, GOLD)
            c.box(eye, y+14, 2, 1, "19152f")
            c.box(eye, y+13, 2, 1, CREAM)
            c.box(eye-1, y+16, 3, 1, PINK)
        elif look == "shut":
            c.box(eye-1, y+14, 4, 1, GOLD)
        else:
            u = eye + (1 if look == "right" else -1 if look == "left" else 0)
            v = y + (13 if look == "down" else 11)
            c.box(u, v, 2, 3, GOLD)
            c.dot(u, v, CREAM)
    if look == "lick":
        c.box(x+13, y+17, 2, 2, PINK)


def tail(c, path):
    for width, color in [(5, INK), (3, EDGE), (2, COAT)]:
        c.line(path, color, width)
    x, y = path[-1]
    c.box(x-2, y-1, 4, 3, "ffaf56")


def toes(c, x, y):
    c.box(x, y, 4, 2, PAW)
    c.box(x+1, y, 3, 1, CREAM)


def sit(c, x, y, flick):
    tail(c, [(x+23, y+32), (x+39-flick, y+32), (x+45-flick, y+29-flick),
             (x+46-flick//2, y+26-2*flick)])
    c.oval(x+23, y+26, 10, 9, INK)
    c.oval(x+24, y+25, 8, 8, EDGE)
    c.oval(x+23, y+26, 8, 7, COAT)
    c.box(x+13, y+22, 9, 12, INK)
    c.box(x+14, y+23, 6, 10, COAT)
    c.box(x+20, y+21, 8, 8, COAT)
    c.box(x+16, y+27, 2, 5, INK)
    c.box(x+11, y+31, 21, 4, INK)
    c.box(x+22, y+30, 8, 3, INK)
    for u in (12, 18, 24):
        toes(c, x+u, y+32)
    c.box(x+14, y+20, 12, 4, INK)
    c.box(x+14, y+21, 11, 2, "eb704b")
    c.box(x+16, y+22, 3, 3, GOLD)


def nap(c, x, y, i):
    breath = int(4 <= i < 11)
    c.oval(x+29, y+26-breath, 15, 8, INK)
    c.oval(x+29, y+25-breath, 14, 6, EDGE)
    c.oval(x+28, y+27-breath, 14, 6, COAT)
    c.box(x+9, y+31, 29, 4, INK)
    for u in (10, 16):
        toes(c, x+u, y+32)
    tail(c, [(x+41, y+24), (x+43, y+28), (x+38, y+32), (x+23, y+32-breath)])
    for n in (i, (i+8) % 16):
        a, b = x+31+n//3, y+11-n
        c.line([(a, b), (a+4, b), (a, b+4), (a+4, b+4)], INK, 3)
        c.line([(a, b), (a+4, b), (a, b+4), (a+4, b+4)], CREAM)
    return x-1, y+11-breath


def stretch(c, x, y, k):
    # Hind paws stay planted while the front paws slide out and the back rises.
    u, v = x+23+k, y+26-k
    tail(c, [(u+3, v+3), (x+40, y+28-2*k), (x+45, y+23-2*k), (x+48, y+21-2*k)])
    c.oval(u, v, 10, 9, INK)
    c.oval(u+1, v-1, 8, 7, EDGE)
    c.oval(u, v, 8, 7, COAT)
    for leg in (0, 6):
        line = [(u+2, v), (x+18+leg, y+24+k), (x+13+leg-2*k, y+32)]
        c.line(line, INK, 7)
        c.line(line, COAT, 4)
    c.line([(u+2, v+1), (u+3, y+32)], INK, 7)
    c.line([(u+2, v+1), (u+3, y+32)], COAT, 4)
    for a in (x+12-2*k, x+18-2*k, u+1):
        c.box(a-1, y+31, 6, 4, INK)
        toes(c, a, y+32)
    c.box(x+15-k, y+21+k, 11, 2, "eb704b")
    c.box(x+18-k, y+22+k, 3, 3, GOLD)
    return x-k, y+k


def reach(c, x, y, lift):
    end = x+12-lift, y+31-lift
    path = [(x+16, y+25), (x+12, y+28-lift//2), end]
    c.line(path, INK, 7)
    c.line(path, COAT, 4)
    c.oval(*end, 3, 3, INK)
    c.oval(*end, 2, 2, CREAM)
    c.box(end[0]-1, end[1], 2, 2, PINK)


def heart(c, x, y, color=PINK):
    for a, b in [(-2, -1), (2, -1)]:
        c.oval(x+a, y+b, 3, 3, INK)
        c.oval(x+a, y+b, 2, 2, color)
    c.poly([(x-5, y), (x+5, y), (x, y+5)], INK)
    c.poly([(x-4, y-1), (x+4, y-1), (x, y+4)], color)
    c.box(x-3, y-2, 2, 1, CREAM)


def fish(c, x, y):
    c.poly([(x+9, y-5), (x+9, y+5), (x+2, y)], INK)
    c.poly([(x+8, y-3), (x+8, y+3), (x+4, y)], "ff7958")
    c.oval(x-2, y, 7, 5, INK)
    c.oval(x-2, y, 6, 4, "ff9354")
    c.box(x-6, y-2, 8, 1, GOLD)
    c.box(x-6, y+2, 8, 1, CREAM)
    c.box(x-6, y-1, 2, 2, INK)
    c.box(x, y-4, 2, 7, CREAM)
    c.box(x+1, y-2, 2, 4, "f36d4f")


def butterfly(c, x, y, i):
    width = (4, 2, 1, 3)[i % 4]
    for sign in (-1, 1):
        u = x + sign*width
        c.oval(u, y-2, width, 3, INK)
        c.oval(u, y-2, width-1, 2, AQUA)
        c.oval(u, y+2, width, 2, INK)
        c.oval(u, y+2, width-1, 1, "879cff")
        c.dot(u, y-3, CREAM)
    c.box(x-1, y-3, 2, 7, INK)
    c.box(x, y-2, 1, 5, GOLD)


def music(c, x, y, color):
    c.oval(x, y, 3, 2, INK)
    c.box(x+1, y-8, 3, 9, INK)
    c.box(x+3, y-7, 4, 4, INK)
    c.oval(x, y, 2, 1, color)
    c.box(x+2, y-7, 1, 8, color)
    c.box(x+3, y-6, 3, 2, color)


def steam(c, x, y, i):
    for n in range(3):
        h = (i+5*n) % 16
        c.line([(x+n*3+round(1.3*sin(j+h)), y-h-j) for j in range(5)], "ffeeda", 2)


def book(c, i):
    for s in (-1, 1):
        c.poly([(22, 40), (22+s*13, 37), (22+s*13, 46), (22, 49)], INK)
        c.poly([(22, 41), (22+s*12, 38), (22+s*12, 45), (22, 47)], "bb4e53")
        c.poly([(22, 40), (22+s*10, 37), (22+s*10, 43), (22, 46)], CREAM)
        for y in (41, 43):
            c.line([(22+s*2, y), (22+s*8, y-2)], "d39378")
    c.box(22, 40, 1, 7, "b56662")
    if i >= 10:
        a = 31-3*(i-10)
        c.poly([(22, 40), (a, 35), (a, 41), (22, 46)], "fffef5")
        c.line([(22, 40), (a, 35), (a, 41)], GOLD)
    c.box(27, 43, 2, 5, "6acaac")


def cel(move, i):
    c = Art(W, H)
    t = tau*i/16
    x, y = 10, 14
    dx = dy = lift = 0
    flick = (0, 0, 0, 0, 1, 2, 3, 4, 3, 4, 3, 2, 1, 0, 0, 0)[i]
    look = "shut" if i == 13 else ""
    if move in ("listen", "neon"):
        dy = round(1-2*cos(2*t))
        dx = round(sin(t))
        look = "smile" if move == "neon" or 8 < i < 14 else ""
    elif move == "chase":
        x -= (0, 0, 0, 0, 0, 0, 1, 3, 5, 7, 7, 6, 4, 2, 1, 0)[i]
        y -= (0, 0, 0, 0, 0, 0, 0, 2, 5, 6, 5, 2, 0, 0, 0, 0)[i]
        lift = (0, 0, 0, 0, 0, 1, 3, 6, 8, 10, 8, 5, 2, 0, 0, 0)[i]
        dy = 3 if i in (5, 6, 12) else 0
        look = "right" if i < 5 else "left" if i < 13 else "smile"
    elif move in ("rain", "steam"):
        dy = round(1-cos(t))
        look = "shut" if 3 <= i <= 12 else ""
    elif move in ("fireflies", "bubbles", "breeze"):
        dx = round(cos(t))
        look = "right" if dx > 0 else "left"
        lift = max(0, round(-8*cos(t)))
    elif move in ("float", "arrive"):
        y -= round(3-3*cos(t))
        look = "up" if move == "float" else "smile"
        lift = round(4-4*cos(t))
    elif move == "read":
        dx = round(-cos(t))
        dy = 2 + int(4 < i < 9)
        look = "down" if i != 11 else "shut"
    elif move == "pat":
        look = "smile"
        dx, dy = round(2*sin(t)), round(cos(2*t)-1)
        flick = 4-flick
    elif move == "feed":
        dx = -3
        dy = 3+round(2-2*cos(3*t))
        look = "lick" if dy > 4 else "down"

    if move == "sleep":
        hx, hy = nap(c, x, y, i)
        look = "shut"
    elif move == "stretch" and 1 < i < 15:
        hx, hy = stretch(c, x, y, min(8, round(5-5*cos(t))))
        look = "lick" if 5 <= i <= 10 else "shut"
    else:
        sit(c, x, y, flick)
        hx, hy = x+dx, y+dy
    face(c, hx, hy, look)
    if lift:
        reach(c, x, y, lift)

    if move == "chase":
        # A swoop past the ears, then out of reach of the outstretched paw.
        u = (59, 54, 50, 44, 35, 26, 17, 12, 10, 9, 10, 13, 20, 31, 43, 53)[i]
        v = (19, 16, 12, 9, 7, 6, 7, 11, 18, 22, 19, 13, 8, 6, 8, 13)[i]
        butterfly(c, u, v, i)
    elif move in ("listen", "neon"):
        color = GOLD if move == "listen" else PINK
        music(c, 47+round(3*sin(t)), 26-i, color)
        if move == "neon":
            for j in range(5):
                n = round(5+3*sin(2*t+j))
                c.box(44+3*j, 29-n, 2, n, AQUA if j % 2 else PINK)
    elif move == "rain":
        c.oval(5, 43, 4, 4, INK)
        c.oval(5, 43, 3, 3, CREAM)
        c.oval(5, 43, 2, 2, INK)
        c.box(5, 37, 13, 12, INK)
        c.box(6, 38, 11, 9, "97b2cf")
        c.box(6, 38, 9, 7, CREAM)
        c.box(7, 38, 8, 2, "974f4d")
        steam(c, 8, 35, i)
        for j in range(3):
            yy = (i*3+j*19) % H
            c.line([(51+j*6, yy), (50+j*6, yy+4)], AQUA)
    elif move == "steam":
        steam(c, 45, 31, i)
        steam(c, 6, 36, i+3)
        c.oval(50, 43, 6, 5, INK)
        c.oval(50, 43, 5, 4, "ff9c38")
        c.oval(49, 42, 4, 3, GOLD)
        c.line([(49, 39), (54, 36)], "94ee99", 2)
    elif move == "fireflies":
        for j in range(4):
            u = 34+round(26*cos(t+j*2))
            v = 21+round(14*sin(t+j))
            c.light(u, v, 5, "faff7b", .45)
            spark(c, u, v, "fffba5", (i+j) % 2)
    elif move == "float":
        for j in range(3):
            spark(c, 45+j*8, 12+round(4*sin(t+j)), CREAM, j % 2 + 1)
        c.oval(52, 25, 6, 6, "ffdd8d")
        c.oval(54, 23, 5, 5, (0, 0, 0, 0))
    elif move == "bubbles":
        for j in range(5):
            u = 6+round(sin(t+j)*4) if j % 2 else 50+j*2
            v, r = 44-(i*2+j*11) % 37, 2+j % 3
            c.oval(u, v, r, r, AQUA)
            c.oval(u, v, r-1, r-1, "537bcc")
            c.dot(u-1, v-1, CREAM)
    elif move == "read":
        book(c, i)
    elif move == "feed":
        if i < 12:
            fish(c, 12, 41+i//4)
        c.poly([(1, 40), (24, 40), (21, 48), (4, 48)], INK)
        c.poly([(3, 41), (22, 41), (20, 47), (5, 47)], "ed585a")
        c.box(3, 41, 20, 2, CREAM)
        c.box(10, 44, 5, 2, GOLD)
        if i > 8:
            heart(c, 48, 27-i)
    elif move in ("pat", "arrive"):
        heart(c, 46+round(2*sin(t)), 23-i)
        spark(c, 56, 18, CREAM, i//3 % 3)
        if move == "arrive":
            for j in range(9):
                u = 4+j*7
                v = 5+(2*i+13*j) % 31
                c.box(u, v, 2, 3, [GOLD, AQUA, PINK][j % 3])
    elif move == "breeze":
        u, v = 62-i*4, 13+round(6*sin(t*2))
        c.oval(u, v, 4, 2, "e66b45")
        c.line([(u-5, v+2), (u+3, v-1)], GOLD, 2)
        c.box(u+2, v-2, 2, 1, CREAM)
    return c, hx, hy


def wardrobe():
    # Centres relative to the head, not the sheet: hats stay fitted even
    # when the cat curls up or leans down to its bowl.
    sprout = Art(24, 24)
    sprout.box(11, 10, 3, 9, INK)
    sprout.box(12, 11, 1, 7, "8ee586")
    for x, y in [(8, 11), (16, 8)]:
        sprout.oval(x, y, 5, 3, INK)
        sprout.oval(x, y, 4, 2, "4cca89")
        sprout.box(x-2, y-1, 4, 2, "d4ff91")
    bow = Art(24, 24)
    for s in (-1, 1):
        bow.line([(12, 12), (12+4*s, 19)], INK, 5)
        bow.line([(12, 12), (12+4*s, 19)], "d83f68", 3)
        bow.oval(12+5*s, 11, 4, 5, INK)
        bow.oval(12+5*s, 11, 3, 4, "fd5e7c")
        bow.box(11+5*s, 8, 3, 2, "ffb9bd")
        bow.box(11+4*s, 12, 3, 2, "ba355f")
    bow.oval(12, 12, 3, 3, INK)
    bow.oval(12, 12, 2, 2, GOLD)
    flower = Art(24, 24)
    for x, y in [(6, 15), (16, 6)]:
        flower.oval(x, y, 4, 3, INK)
        flower.oval(x, y, 3, 2, "79e092")
    petals = [(12+round(5*cos(tau*j/6)), 12+round(5*sin(tau*j/6))) for j in range(6)]
    for r, color in [(4, INK), (3, "ffbaa6"), (2, "fff7e1")]:
        for x, y in petals:
            flower.oval(x, y, r, r, color)
    flower.oval(12, 12, 4, 4, "ed7935")
    flower.oval(12, 11, 3, 3, GOLD)
    beret = Art(24, 24)
    beret.line([(12, 10), (16, 4)], INK, 3)
    beret.oval(12, 11, 11, 6, INK)
    beret.oval(12, 11, 10, 5, "7350be")
    beret.oval(13, 10, 8, 4, "ad83ee")
    beret.box(11, 7, 6, 2, "ebc4ff")
    beret.box(3, 14, 17, 4, INK)
    beret.box(4, 15, 15, 2, "774cc8")
    spark(beret, 17, 13, CREAM, 1)
    crown = Art(24, 24)
    crown.poly([(2, 5), (8, 10), (12, 3), (16, 10), (22, 5), (20, 19), (4, 19)], INK)
    crown.poly([(4, 8), (9, 13), (12, 6), (15, 13), (20, 8), (19, 17), (5, 17)], GOLD)
    crown.box(5, 16, 15, 2, "e8842d")
    crown.box(6, 15, 13, 1, "fffaad")
    for x, y in ((4, 7), (12, 5), (20, 7)):
        crown.box(x-1, y-1, 3, 3, CREAM)
    crown.oval(12, 13, 2, 2, "d8546b")
    crown.dot(12, 12, CREAM)
    return [("sprout", sprout, 16, -3), ("bow", bow, 23, 4), ("flower", flower, 9, 3),
            ("beret", beret, 19, -1), ("crown", crown, 16, -2)]


def icons(gear):
    row = Art(240, 24)
    for j, (_, tile, _, _) in enumerate(gear):
        row.paste(tile, j*24)
    paw = Art(24, 24)
    for x, y, r in [(4, 10, 3), (9, 5, 3), (15, 5, 3), (20, 10, 3),
                    (12, 14, 5), (8, 18, 4), (16, 18, 4)]:
        paw.oval(x, y, r, r, INK)
        paw.oval(x, y, r-1, r-1, PAW)
    paw.oval(12, 16, 4, 4, PINK)
    row.paste(paw, 120)
    fish(row, 156, 12)
    heart(row, 180, 12)
    row.oval(204, 9, 6, 7, "efecfe")
    row.oval(204, 9, 3, 4, "3f3b59")
    row.box(196, 10, 16, 12, "efecfe")
    row.box(203, 13, 3, 6, "3f3b59")
    row.line([(221, 19), (235, 5)], CREAM, 6)
    row.line([(231, 9), (235, 5)], PINK, 6)
    row.line([(223, 17), (230, 10)], GOLD, 2)
    row.box(218, 19, 3, 3, GOLD)
    row.save("pet/items")


def window():
    """A platform at blue hour, vanishing into shadow behind the nameplate."""
    a = Art(192, 64)
    rng = Random(88)
    for y in range(64):
        a.box(0, y, 192, 1, lerp("292863", "b76894", (y/48)**1.5))
    for _ in range(76):
        a.dot(rng.randrange(192), rng.randrange(30), rng.choice(["9697f0", "ffd694", CREAM]))
    for x, y in [(9, 24), (18, 7), (48, 17), (77, 10), (173, 48)]:
        spark(a, x, y, CREAM, 1)
    a.light(58, 12, 12, "ffb658", .32)
    a.oval(58, 12, 6, 6, "ffde88")
    a.oval(60, 10, 5, 5, "534078")
    for _ in range(34):
        x, y = rng.randrange(110), rng.randrange(25, 42)
        a.box(x, y, rng.randrange(4, 21), 1, "e89294")
    for j, color in enumerate(["685088", "453b72", "302e59"]):
        for x in range(-3, 192, 8):
            top = rng.randrange(30+5*j, 44+4*j)
            a.box(x, top, 9, 60-top, color)
            if rng.random() < .4:
                a.box(x+4, top-5, 1, 6, color)
                a.dot(x+4, top-5, "ffad84")
            for u in range(x+1, x+8, 3):
                for v in range(top+2, 55, 4):
                    if rng.random() < .5:
                        a.box(u, v, 1, 2, rng.choice(["a790de", "ffb679", "ffe695"]))
    a.box(0, 48, 192, 2, INK)
    for x in range(4, 192, 9):
        a.box(x, 50, 2, 7, INK)
    for v, color in enumerate(["f2b072", "c16b63", "754767", "37284e", "201e3c", INK, INK]):
        a.box(0, v+57, 192, 1, color)
    for x in range(0, 192, 13):
        a.box(x, 57, 1, 3, "6c405e")
    shade = Art(192, 64)
    for x in range(64, 192):
        shade.box(x, 0, 1, 64, (28, 27, 58, min(238, (x-64)*11)))
    a.paste(shade).save("pet/window")


if __name__ == "__main__":
    # The headwear layers use the same grid as the body; the radio loads
    # just the selected one and animates both backgrounds in lockstep.
    gear = wardrobe()
    sheet = Art(W*16, FRAME_H*len(STRIPS))
    layers = [Art(W*16, FRAME_H*len(STRIPS)) for _ in gear]
    for j, action in enumerate(STRIPS):
        top = j*FRAME_H + FRAME_H-H
        for i in range(16):
            body, hx, hy = cel(action, i)
            sheet.paste(body, i*W, top)
            for layer, (_, image, x, y) in zip(layers, gear):
                layer.paste(image, i*W+hx+x-12, top+hy+y-12)
    sheet.save("pet/cat")
    for layer, (name, *_) in zip(layers, gear):
        layer.save("pet/"+name)
    icons(gear)
    window()
