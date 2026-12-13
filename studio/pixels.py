"""Small, deterministic pixel-art tools. The website only needs the exported PNGs."""

from math import cos, sin
import random as rng

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom

from project import ASSETS as OUT


W, H = 800, 480
Y, X = np.indices((H, W), dtype="f")


def rgb(color):
    return np.array(tuple(bytes.fromhex(color)), dtype="f")


def mix(a, b, t):
    if isinstance(a, str):
        a = rgb(a)
    if isinstance(b, str):
        b = rgb(b)
    return a + (np.asarray(b) - a) * np.clip(t, 0, 1)[..., None]


def lerp(a, b, t):
    return tuple(map(int, mix(a, b, t)))


def ramp(stops, values=Y):
    positions, colors = zip(*stops)
    return np.stack([np.interp(values, positions, ch) for ch in zip(*map(rgb, colors))],
                    axis=-1).astype("f")


def glow(x, y, width, height=None):
    return np.exp(-((X - x) / width) ** 2 - ((Y - y) / (height or width)) ** 2)


def noise(width, height=None, shape=(H, W)):
    grid = np.random.standard_normal((max(2, round(shape[0] / (height or width))),
                                      max(2, round(shape[1] / width)))).astype("f")
    return zoom(grid, np.divide(shape, grid.shape))


def terrain(points, detail=1):
    x, y = zip(*points)
    rough = sum(noise(n, shape=(2, W))[0] * n**0.55 for n in (2, 4, 9, 18))
    return (np.interp(np.arange(W), x, y) + rough * detail).astype(int)


def color(c):
    return "#" + c if isinstance(c, str) else c


class Art:
    def __init__(self, w=W, h=H, image=None):
        self.img = image if image is not None else Image.new("RGBA", (w, h))
        self.pen = ImageDraw.Draw(self.img)

    @classmethod
    def pixels(cls, array, alpha=None):
        image = Image.fromarray(np.clip(array, 0, 255).astype(np.uint8))
        if alpha is not None:
            image.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
        return cls(image=image.convert("RGBA"))

    def dot(self, x, y, c):
        self.pen.point((int(x), int(y)), color(c))

    def box(self, x, y, w, h, c):
        if h > 0 and w > 0:
            self.pen.rectangle((x, y, x+w-1, y+h-1), color(c))

    def oval(self, x, y, rx, ry, c):
        self.pen.ellipse((x-rx, y-ry, x+rx, y+ry), color(c))

    def poly(self, points, c):
        self.pen.polygon(points, color(c))

    def line(self, points, c, size=1):
        self.pen.line(points, color(c), size)

    def arc(self, x, y, u, v, sag, c):
        self.line([(x + (u-x)*t, y + (v-y)*t + 4*t*(1-t)*sag)
                   for t in np.linspace(0, 1, 251)], c)

    def light(self, x, y, r, c, amount=1, ry=None):
        ry = ry or r
        left, top = round(x-r*2), round(y-ry*2)
        layer = Image.new("RGBA", (r*4, ry*4), color(c))
        j, i = np.indices((ry*4, r*4))
        falloff = np.exp(-((i/r-2)**2 + (j/ry-2)**2))
        layer.putalpha(Image.fromarray(np.minimum(255, 255*amount*falloff).astype(np.uint8)))
        self.paste(Art(image=layer), left, top)

    def paste(self, other, x=0, y=0):
        self.img.alpha_composite(other.img, (int(x), int(y)))
        return self

    def crop(self, x, y, w, h):
        return Art(image=self.img.crop((x, y, x+w, y+h)))

    def save(self, name):
        file = OUT / f"{name}.png"
        file.parent.mkdir(exist_ok=True, parents=True)
        img = self.img
        if img.getextrema()[3][0] == 255:
            img = img.convert("RGB")
        img.save(file, optimize=True)
        return self


def spark(art, x, y, c, radius):
    art.box(x-radius, y, 2*radius+1, 1, c)
    art.box(x, y-radius-1, 1, 2*radius+3, c)
    if radius >= 3:
        art.box(x-1, y-1, 3, 3, c)


def stars(art, count, low, palette):
    for _ in range(count):
        x, y = rng.randrange(W), rng.randrange(low)
        if rng.random() < (y/low)**2:
            continue
        c = rng.choice(palette)
        r = rng.random()
        if r < 0.05:
            art.light(x, y, 5, c, 0.35)
            spark(art, x, y, c, rng.choice([1, 1, 2]))
        else:
            art.box(x, y, 2 if r < 0.095 else 1, 1, c)


def cumulus(canvas, lobes, stops, rim, base, sunlight, intensity=1, rough=1):
    """Carve banks of clouds with multi-scale billows and pixel-stepped, lit edges."""
    dx = sum(noise(s, s*.72)*s**.72 for s in (2, 5, 10, 24, 50)) * .64 * rough
    dy = sum(noise(s*1.2, s)*s**.7 for s in (2, 4, 8, 17, 36)) * .46 * rough
    xx, yy = X+dx, Y+dy
    distance = np.full((H, W), 1000, dtype="f")
    for x, y, w, h in lobes:
        d = (np.hypot((xx-x)/w, (yy-y)/h)-1)*min(w, h)
        distance = np.minimum(d, distance)
    # The undersides break up into wind-swept horizontal wisps.
    distance = np.maximum(distance, (Y-base)*.8 + noise(28, 3)*2.2 + noise(8, 2)*1.1)
    mask = distance < 0
    blurred = gaussian_filter(distance, 2.0)
    gy, gx = np.gradient(blurred)
    facing = np.clip(((sunlight[0]-X)*gx + (sunlight[1]-Y)*gy)
                     / np.maximum(30, np.hypot(X-sunlight[0], Y-sunlight[1])), -.65, 1)
    lit = facing*.47 + np.exp(np.minimum(distance/10, 0))*.74
    lit += noise(25, 9)*.11 + noise(6, 3)*.054 + noise(2)*.03
    lit += np.exp(-np.maximum(0, base-Y)/10)*.2
    shade = ramp(stops, Y + (dy*.6).round())
    band = np.digitize(lit, [.16, .35, .56, .73, .92, 1.05])
    steps = np.array([0, .08, .24, .51, .73, .9, 1])
    clouds = mix(shade, ramp(rim), steps[band]*intensity)
    canvas.paste(Art.pixels(clouds, mask))


def wisps(art, x, y, w, h, c, angle=0):
    """A thin irregular strip of cloud, widest at the center."""
    for _ in range(8+int(w*.18)):
        u = rng.uniform(-.5, .5)
        a = x+int(u*w)
        b = y+int(u*angle+rng.gauss(0, .22)*h*(1-abs(u)*1.7))
        length = int(rng.uniform(.05, .34)*w*(1-abs(u)*1.6))
        art.box(a-length//2, b, length, rng.choice([1, 1, 2]), c)


def pine(art, x, y, h, dark, light=None, wind=0):
    art.line([(x, y), (x+wind, y-h)], dark, max(1, h//30))
    for k in range(h*2):
        t = rng.random()*.93
        u = x+int(wind*(1-t))
        d = y-h+int(h*t)
        extent = int(rng.uniform(-1, 1)*(.035 + .2*t)*h*(1+sin(36*t)*.22))
        tip = d+int(abs(extent)*rng.uniform(.25, .7))
        art.line([(u, d), (u+extent, tip)], dark, max(1, h//40))
        if h > 40:
            for _ in range(4):
                a = rng.random()
                b = int(u+extent*a)
                f = int(d+a*(tip-d))
                art.line([(b, f), (b+int(extent*.21), f-rng.randrange(1, h//16+1))], dark)
        if light and rng.random() < .32 and extent < 0:
            art.box(u+extent, tip-1, rng.randint(1, 3), 1, light)


def thicket(art, profile, colors, grain=1):
    dark, shade, leaf, edge = colors
    art.poly([*enumerate(profile), (W, H), (0, H)], dark)
    for _ in range(int(W*1.4/grain)):
        x = rng.randrange(W)
        y = profile[x]+rng.randrange(-3, 14)
        w = rng.randint(3, 9)*grain
        h = rng.randint(2, 5)*grain
        art.oval(x, y, w, h, shade)
        for _ in range(12):
            a, s = rng.uniform(3.14, 6.28), rng.uniform(.55, 1.24)
            u, v = int(x+w*s*cos(a)), int(y+h*s*sin(a))
            ink = rng.choices([dark, shade, leaf, edge], [2, 4, 3, .55])[0]
            art.oval(u, v, rng.choice([1, 2])*grain, grain, ink)


def meadow(art, edge, colors, flowers, count=1350, size=1):
    for _ in range(count):
        x = rng.randrange(W)
        y = edge[x]+rng.randint(0, 24)
        length = int(rng.uniform(.15, 1)**2*size*19)+1
        end = x + int(rng.uniform(-.45, .55)*length)
        sway = rng.randint(-4, 4)
        stem = [(x, y), ((x+end)//2, y-length*.57), (end+sway, y-length)]
        art.line(stem, rng.choice(colors), rng.choice([1, 1, 1, 2]))
        if rng.random() < .13 and length > 4 and flowers:
            a, b = end+sway, y-length
            c, center = rng.choice(flowers)
            if rng.random() < .5:
                art.box(a-1, b-1, 3, 2, c)
            else:
                for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
                    art.box(a+dx, b+dy, 2, 2, c)
                art.box(a-2, b, 6, 2, c)
            art.dot(a, b, center)


def preview(name, art, covers):
    art.img.resize((400, 240), Image.Resampling.BOX).convert("RGB").save(
        OUT / name / "preview.png", optimize=True)
    for k, (x, y, size) in enumerate(covers):
        square = art.crop(x, y, size, size).img.resize((128, 128), Image.Resampling.NEAREST)
        square.convert("RGB").save(OUT / name / f"{k}.png", optimize=True)
