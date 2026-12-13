"""Build self-hosted WOFF2 subsets from the four OFL Fontsource packages."""

from pathlib import Path
import shutil
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from project import ASSETS, ROOT, site_sources


DEST = ASSETS / "fonts"
MODULES = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "node_modules"


def package(path):
    src = MODULES / path
    shutil.copyfile(src / "LICENSE", DEST / f"{src.name}-LICENSE.txt")
    return src / "files"


def build(chars, files, family, weight):
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (1000, 0)}
    cmap = {}
    for path in files:
        with TTFont(path) as font:
            lookup = font.getBestCmap()
            needed = (set(lookup) & chars) - set(cmap)
            if not needed:
                continue
            units = font["head"].unitsPerEm
            ascent, descent = font["hhea"].ascent, font["hhea"].descent
            outlines = font.getGlyphSet(location={"wght": weight} if "fvar" in font else None)
            for u in sorted(needed):
                key = f"uni{u:04X}"
                raw = outlines[lookup[u]]
                path = DecomposingRecordingPen(outlines)
                raw.draw(path)
                pen = TTGlyphPen(None)
                path.replay(pen)
                glyphs[key] = pen.glyph()
                metrics[key] = (round(raw.width), round(raw.lsb))
                cmap[u] = key
    builder = FontBuilder(units, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=ascent, descent=descent)
    builder.setupNameTable({"familyName": family, "styleName": "Regular",
                            "licenseDescription": "SIL Open Font License, Version 1.1"})
    builder.setupOS2(sTypoAscender=ascent, sTypoDescender=descent,
                     usWinAscent=ascent, usWinDescent=abs(descent), usWeightClass=weight)
    builder.setupPost()
    builder.font.flavor = "woff2"
    builder.save(DEST / (family + ".woff2"))
    print(family, len(cmap), "glyphs; missing:", "".join(chr(i) for i in chars - set(cmap)))


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True, parents=True)
    text = "".join(path.read_text(encoding="utf-8") for path in site_sources())
    chars = {ord(c) for c in text if "\u3000" <= c <= "\u9fff" or c in "，。！？：、（）～；"}
    # Letters, postcards and pet names can contain more than the UI copy.
    for high in range(0xb0, 0xd8):
        for low in range(0xa1, 0xff):
            chars.update(map(ord, bytes([high, low]).decode("gb2312", errors="ignore")))
    build(chars, sorted(package("@fontsource-variable/noto-sans-sc").glob("*.woff2")), "NekoText", 500)
    titles = set(map(ord, "落日列车雨夜咖啡星河营地云上牧场深海邮局月球便利店雪国温泉赛博天台森林图书馆云端卧室"
                         "时光专注旅程海岸金色田野下谷穿山隧道星见站"))
    build(titles, package("@fontsource/fusion-pixel-12px-proportional-sc").glob("*.woff2"), "NekoType", 400)
    for src, filename, dest in [
        ("@fontsource/pixelify-sans", "pixelify-sans-latin-700-normal.woff2", "pixel.woff2"),
        ("@fontsource-variable/space-grotesk", "space-grotesk-latin-wght-normal.woff2", "space.woff2"),
    ]:
        shutil.copyfile(package(src) / filename, DEST / dest)
