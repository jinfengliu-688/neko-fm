"""Little headphone-wearing station cats."""

from pixels import Art


INK = "100f29"
GOLD = "ffcb58"
CREAM = "fff7de"


def badge():
    p = Art(28, 24)
    for w, y, h, c in [
        (14, 0, 3, INK), (18, 2, 3, INK), (22, 4, 3, INK), (24, 6, 12, INK),
        (14, 1, 2, GOLD), (18, 3, 2, GOLD), (20, 5, 2, GOLD), (22, 7, 5, GOLD),
    ]:
        p.box(14-w//2, y, w, h, c)
    p.box(7, 4, 14, 6, INK)
    p.box(5, 6, 18, 11, INK)
    p.box(4, 10, 20, 10, INK)
    p.box(6, 19, 16, 3, INK)
    p.box(9, 21, 10, 2, INK)
    for x in [6, 19]:
        p.box(x, 4, 3, 5, INK)
        p.box(x+1, 6, 1, 4, CREAM)
        p.box(x, 7, 3, 4, CREAM)
        p.box(x+1, 8, 1, 2, "f88770")
    p.box(7, 10, 14, 10, CREAM)
    p.box(9, 8, 10, 13, CREAM)
    p.box(6, 11, 16, 8, CREAM)
    p.box(7, 6, 2, 2, GOLD)
    p.box(8, 7, 2, 4, GOLD)
    p.box(10, 8, 3, 2, GOLD)
    p.box(6, 10, 5, 2, GOLD)
    for x in [9, 17]:
        p.box(x, 13, 2, 3, INK)
        p.box(x-1, 17, 3, 1, "ff8b71")
    p.box(13, 16, 2, 1, INK)
    p.dot(12, 17, INK)
    p.dot(15, 17, INK)
    for x in [0, 22]:
        p.box(x, 12, 6, 6, INK)
        p.box(x+1, 10, 4, 10, INK)
        p.box(x+1, 12, 4, 6, GOLD)
        p.box(x+2, 11, 2, 8, GOLD)
        p.box(x+1, 13, 1, 4, "ff9b3b")
        p.box(x+2, 13, 1, 3, "fff2a9")
    p.save("cat")


def companion(blink, flick):
    c = Art(50, 35)
    coat = "242039"
    edge = "514063"
    ear = "f88a56"
    # Tail lies behind the body.
    if flick:
        tail = [(23, 32), (37, 32), (40, 29), (40, 25), (45, 20)]
    else:
        tail = [(23, 32), (39, 32), (45, 29), (46, 26)]
    c.line(tail, INK, 5)
    c.line(tail, edge, 3)
    c.line(tail, coat, 2)
    c.box(tail[-1][0]-2, tail[-1][1]-1, 4, 3, "ffaf56")
    # Torso and little paws.
    c.oval(23, 26, 10, 9, INK)
    c.oval(24, 25, 8, 8, edge)
    c.oval(23, 26, 8, 7, coat)
    c.box(13, 22, 9, 12, INK)
    c.box(14, 23, 6, 10, coat)
    c.box(20, 21, 8, 8, coat)
    c.box(16, 27, 2, 5, INK)
    c.box(11, 31, 21, 4, INK)
    c.box(22, 30, 8, 3, INK)
    for x in [12, 18, 24]:
        c.box(x, 32, 4, 2, "e8b98f")
        c.box(x+1, 32, 3, 1, CREAM)
    c.box(14, 20, 12, 4, INK)
    c.box(14, 21, 11, 2, "eb704b")
    c.box(16, 22, 3, 3, GOLD)
    # Ears and the light catching the left of the face.
    c.box(8, 2, 3, 12, INK)
    c.box(9, 4, 5, 6, INK)
    c.box(10, 5, 1, 4, ear)
    c.box(11, 7, 2, 2, "ae5c55")
    c.box(22, 1, 3, 12, INK)
    c.box(20, 4, 4, 6, INK)
    c.box(18, 6, 4, 6, INK)
    c.box(22, 4, 2, 5, ear)
    c.box(20, 6, 2, 5, "ae5c55")
    c.oval(16, 13, 10, 8, INK)
    c.box(6, 10, 18, 8, INK)
    c.box(9, 8, 13, 11, coat)
    c.box(8, 10, 17, 7, coat)
    c.box(10, 7, 10, 2, edge)
    c.box(8, 10, 1, 5, edge)
    c.box(9, 12, 10, 5, "19152f")
    c.box(11, 18, 8, 2, coat)
    for x in (10, 16):
        if blink:
            c.box(x-1, 14, 4, 1, GOLD)
        else:
            c.box(x, 12, 2, 3, GOLD)
            c.dot(x, 12, CREAM)
    c.box(13, 16, 2, 1, "ffad8a")
    c.box(9, 16, 2, 1, "ab525c")
    c.box(17, 16, 2, 1, "ab525c")
    c.box(3, 15, 5, 1, INK)
    c.box(4, 17, 4, 1, INK)
    # Oversize headphones.
    c.box(11, 2, 10, 2, INK)
    c.box(13, 1, 6, 2, GOLD)
    c.box(18, 2, 3, 2, GOLD)
    c.box(20, 3, 2, 2, GOLD)
    c.box(24, 5, 2, 7, INK)
    c.box(25, 6, 2, 6, GOLD)
    c.oval(24, 14, 5, 6, INK)
    c.oval(24, 14, 4, 5, "ff9339")
    c.oval(24, 13, 4, 4, GOLD)
    c.oval(24, 14, 2, 3, "f58b34")
    c.box(23, 11, 2, 1, "fff698")
    c.box(5, 10, 2, 6, "e48a47")
    c.box(5, 10, 1, 4, GOLD)
    return c


def cursor():
    pointer = Art(30, 27)
    pointer.poly([(0, 0), (16, 14), (10, 14), (14, 21), (9, 24),
                  (5, 16), (0, 21)], INK)
    pointer.poly([(2, 4), (12, 12), (7, 12), (11, 20), (10, 21),
                  (6, 13), (2, 17)], CREAM)
    pointer.oval(21, 19, 4, 3, INK)
    pointer.box(22, 7, 4, 13, INK)
    pointer.box(25, 8, 3, 5, INK)
    pointer.box(27, 10, 3, 5, INK)
    pointer.oval(21, 19, 3, 2, GOLD)
    pointer.box(23, 8, 2, 12, GOLD)
    pointer.box(25, 9, 2, 3, GOLD)
    pointer.box(27, 11, 2, 3, GOLD)
    pointer.save("cursor")


if __name__ == "__main__":
    badge()
    cursor()
    sheet = Art(100, 70)
    for i in range(2):
        for j in range(2):
            sheet.paste(companion(j, i), i*50, j*35)
    sheet.save("companion")
