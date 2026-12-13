"""Publish the install icons, file: recording assets and service-worker index."""

from base64 import b64encode
from hashlib import sha256
import json

from PIL import Image

from project import ASSETS, WEB, site_sources


LOCAL = ASSETS / 'local'


def uri(file, mime):
    return f'data:{mime};base64,' + b64encode(file.read_bytes()).decode('ascii')


def bundle(name, items):
    # A file opened directly by the browser cannot fetch neighbouring files
    # into a readable canvas. These bundles stay out of the web/PWA build.
    data = json.dumps(items, separators=(',', ':'))
    (LOCAL / (name + '.js')).write_text(f'(globalThis.nekoLocal ??= {{}})["{name}"]={data};\n')


def portable():
    LOCAL.mkdir(exist_ok=True)
    for folder in sorted(ASSETS.iterdir()):
        if not folder.is_dir() or folder.name in ('local', 'pet', 'music', 'fonts'):
            continue
        files = sorted(folder.glob('*.png'))
        layers = {f.stem: uri(f, 'image/png') for f in files if f.stem not in ('0', '1', 'preview', 'poster')}
        if layers:
            bundle(folder.name, layers)
    for song in (ASSETS / 'music').glob('*.mp3'):
        bundle('song-' + song.stem, uri(song, 'audio/mpeg'))


def icons():
    logo = Image.open(ASSETS / 'cat.png').convert('RGBA')
    for name, size, scale in [('192', 192, 5), ('512', 512, 14), ('mask', 512, 11)]:
        img = Image.new('RGBA', (size, size), '#24233f')
        w, h = logo.width * scale, logo.height * scale
        img.alpha_composite(logo.resize((w, h), Image.Resampling.NEAREST), ((size-w)//2, (size-h)//2))
        img.convert('RGB').save(ASSETS / f'app-{name}.png', optimize=True)


def index():
    worker = WEB / 'sw.js'
    files = [f for f in site_sources() if f != worker]
    files.extend(f for f in ASSETS.rglob('*') if f.is_file() and LOCAL not in f.parents
                 and f.suffix != '.txt' and f.name != 'offline-index.js')
    digest = sha256(worker.read_bytes())
    paths = []
    size = 0
    for f in sorted(files):
        path = f.relative_to(WEB).as_posix()
        digest.update(path.encode())
        digest.update(f.read_bytes())
        paths.append(path)
        size += f.stat().st_size
    data = {'version': digest.hexdigest()[:16], 'files': paths, 'bytes': size}
    (ASSETS / 'offline-index.js').write_text('const NEKO_CACHE = ' + json.dumps(data, indent=2) + ';\n')
    print(f'{len(files)} assets, {size / 1048576:.2f} MiB to cache, version {data["version"]}')


if __name__ == '__main__':
    icons()
    portable()
    index()
