/* Each background is a stack of original 800 × 480 pixel-art layers. Keep one
   low-resolution drawing surface, even on high-DPI and ultrawide screens. */
class PixelWorld {
  static scenes = {
    sunset: { layers: `line train bridge pole grass ${CoastalSky.layers}`, focus: 551, mobile: 0.67 },
    cafe: { layers: 'city shop street trees', focus: 604, mobile: 0.53 },
    camp: { layers: 'sky lake tent', focus: 573, mobile: 0.56 },
    meadow: { layers: 'sky hills mill sails grass', focus: 568, mobile: 0.57 },
    ride: { layers: 'fields valley tunnel town' },
    ...globalThis.NekoWorlds,
  };

  constructor(canvas, playNote, emit) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.emit = emit;
    this.air = new Atmosphere();
    this.hour = 18;
    this.intensity = 0.63;
    this.fire = 0;
    this.brewed = -10;
    this.flock = 514;
    this.blown = [];
    this.tripClock = 0;
    this.lastTrail = [];
    this.skyBook = [];
    this.cache = new Map();
    this.motion = matchMedia('(prefers-reduced-motion: reduce)');
    this.frame = this.frame.bind(this);
    this.pointer = { x: 0, y: 0, targetX: 0, targetY: 0 };
    this.particles = [];
    this.stroke = [];
    this.playNote = playNote;
    this.reseed(0);
    this.time = 0;
    this.lastFrame = 0;
    this.playing = false;
    this.recording = false;
    this.travel = 0;
    this.canvas.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.button !== 0) return;
      canvas.setPointerCapture(event.pointerId);
      this.lastTap = this.position(event);
      this.cursor = this.lastTap;
      Excursions.tap(this, this.lastTap);
      if (this.name === 'cafe') this.air.wipe(this.cursor.x, this.cursor.y, this.time, true);
      this.stroke = [];
      this.instrument(event);
    });
    this.canvas.addEventListener('pointermove', event => {
      if (event.pointerType === 'mouse') {
        this.pointer.targetX = event.clientX / canvas.clientWidth * 2 - 1;
        this.pointer.targetY = event.clientY / canvas.clientHeight * 2 - 1;
      }
      this.cursor = this.position(event);
      if (event.isPrimary && canvas.hasPointerCapture(event.pointerId)) {
        if (this.name === 'cafe') this.air.wipe(this.cursor.x, this.cursor.y, this.time, false);
        this.instrument(event);
      }
    });
    this.canvas.addEventListener('pointerup', event => {
      if (!event.isPrimary || !canvas.hasPointerCapture(event.pointerId)) return;
      if (this.stroke.length === 1 && this.lastTap) {
        const { x, y } = this.position(event);
        if (Math.hypot(x - this.lastTap.x, y - this.lastTap.y) < 8) {
          PixelWorld.scenes[this.name]?.tap?.(this, x, y);
        }
      }
      this.releaseStroke();
    });
    this.canvas.addEventListener('pointercancel', () => { this.stroke = []; });
    this.canvas.addEventListener('pointerleave', () => {
      this.pointer.targetX = this.pointer.targetY = 0;
    });
    this.resize = new ResizeObserver(() => {
      if (this.name) this.fit();
    });
    this.resize.observe(canvas);
    this.motion.addEventListener('change', () => this.schedule());
  }

  // An explicit GIF/video export needs motion even if the idle page is still.
  get moving() { return this.recording || !this.motion.matches; }

  position(event) {
    return {
      x: this.x + event.clientX * this.canvas.width / this.canvas.clientWidth,
      y: this.y + event.clientY * this.canvas.height / this.canvas.clientHeight,
      at: this.time,
    };
  }

  reseed(seed) {
    if (seed === this.seed) return;
    this.seed = seed;
    let n = (seed | 0) ^ 0x72a187;
    const next = () => ((n = (Math.imul(1664525, n) + 1013904223) >>> 0) / 4294967296);
    this.seeds = Array.from({ length: 520 }, () => [next(), next(), next()]);
  }

  conditions({ hour, weather, intensity, seed, baseHour }) {
    const darkness = h => Math.min(1, Math.max(0, (Math.abs(h - 12) - 5) / 3));
    this.hour = hour;
    this.night = darkness(hour);
    this.nativeNight = darkness(baseHour);
    this.weather = weather;
    this.intensity = intensity;
    this.reseed(seed);
    if (this.name && (!this.moving || this.covered)) this.render(performance.now());
  }

  load(name) {
    if (!this.cache.has(name)) {
      const files = PixelWorld.scenes[name].layers.split(' ');
      const layers = files.map(async file => [file, await NekoAssets.image(name, file)]);
      const task = Promise.all(layers).then(Object.fromEntries);
      this.cache.set(name, task);
      task.catch(() => this.cache.delete(name));
    }
    return this.cache.get(name);
  }

  transition() {
    if (!this.name || this.motion.matches) return;
    this.previous = document.createElement('canvas');
    this.previous.width = this.canvas.width;
    this.previous.height = this.canvas.height;
    this.previous.getContext('2d').drawImage(this.canvas, 0, 0);
    this.change = performance.now();
  }

  async select(name) {
    this.requested = name;
    const layers = await this.load(name);
    if (name !== this.requested || name === this.name) return;
    this.transition();
    this.name = name;
    this.layers = layers;
    this.lastTap = this.cursor = null;
    this.air.wipes = [];
    this.travel = 0;
    this.stroke = [];
    this.fit();
  }

  fit() {
    const { canvas, name } = this;
    const { focus, mobile } = PixelWorld.scenes[name];
    const aspect = canvas.clientWidth / Math.max(1, canvas.clientHeight);
    const portrait = aspect <= 0.84;
    const h = portrait ? 520 : Math.round(Math.min(468, Math.max(336, 788 / aspect)));
    const w = Math.round(Math.min(788, h * aspect));
    const anchor = portrait ? mobile : 0.69;
    this.x = Math.round(Math.max(6, Math.min(794 - w, focus - w * anchor)));
    const extraSky = { sunset: 51, cafe: 63, camp: 66, meadow: 57 };
    this.y = portrait ? -(extraSky[name] || 62) : Math.round((480 - h) * 0.61);
    canvas.width = w;
    canvas.height = h;
    this.ctx.imageSmoothingEnabled = false;
    // Put the leading carriage inside the crop even on very narrow phones.
    this.trainStart = Math.max(311, this.x + Math.round(w * 0.16));
    this.render(performance.now());
    this.schedule();
  }

  schedule() {
    if (this.name && !this.raf && !this.covered) this.raf = requestAnimationFrame(this.frame);
  }

  setCovered(covered) {
    this.covered = covered;
    if (covered) this.stroke = [];
    if (!covered) this.schedule();
  }

  frame(now) {
    this.raf = 0;
    const dt = now - this.lastFrame;
    if (dt >= 32 || !this.moving) {
      this.lastFrame = now;
      if (this.moving) {
        const seconds = Math.min(dt, 70) / 1000;
        this.time += seconds;
        if (this.trip && !this.trip.paused && this.trip.progress < 1) this.tripClock += seconds;
        if (!this.trip && this.name === 'sunset' && this.playing) {
          this.travel += seconds * 33;
          if (this.travel - this.trainStart > 810) this.travel = this.trainStart - 810;
        }
        const p = this.pointer;
        p.x += (p.targetX - p.x) * 0.085;
        p.y += (p.targetY - p.y) * 0.085;
      }
      this.render(now);
    }
    if (this.moving || this.particles.length || this.previous || this.stroke[0]?.cue) this.schedule();
  }

  render(now) {
    const { canvas, ctx, layers, pointer, time } = this;
    ctx.save();
    ctx.translate(-this.x, -this.y);
    if (this.y < 0 && this.name !== 'sunset') {
      // Extend the sky behind the portrait header instead of stretching the scene.
      ctx.save();
      ctx.scale(1, -1);
      ctx.drawImage(layers.sky || layers.city, 0, 0);
      if (layers.trees) ctx.drawImage(layers.trees, 0, 0);
      ctx.restore();
    }
    const dx = Math.round(pointer.x * 2);
    const dy = Math.round(pointer.y * 2);
    const extra = PixelWorld.scenes[this.name].draw;
    if (extra) extra(this, layers, time, dx, dy);
    else this[this.name](layers, time, dx, dy);
    ctx.restore();
    this.air.apply(this, time);
    if (this.previous) {
      const age = (now - this.change) / 560;
      if (age >= 1) {
        this.previous = null;
      } else {
        ctx.globalAlpha = (1 - age) ** 2;
        ctx.drawImage(this.previous, 0, 0, canvas.width, canvas.height);
        ctx.globalAlpha = 1;
      }
    }
    this.constellation(now);
    this.drawNotes(now);
  }

  pixel(x, y, w, h, color, opacity = 1) {
    this.ctx.fillStyle = color;
    this.ctx.globalAlpha = opacity;
    this.ctx.fillRect(Math.floor(x), Math.floor(y), w, h);
    this.ctx.globalAlpha = 1;
  }

  star(x, y, size, color, a) {
    this.pixel(x - size, y, 1 + 2 * size, 1, color, a);
    this.pixel(x, y - size - 1, 1, 3 + 2 * size, color, a);
    if (size > 2) this.pixel(x - 1, y - 1, 3, 3, color, a);
  }

  starlight(t, limit) {
    for (let i = 0; i < 106; i++) {
      const [x, y, r] = this.seeds[i];
      const a = Math.max(0, Math.sin(t * (1.3 + r * 2) + r * 43)) ** 7;
      if (r < 0.11) this.star(x * 800, y * limit, 1, '#fffbd8', a);
      else this.pixel(x * 800, y * limit, 1, 1, '#ffeed1', a);
    }
    // A slow, stepped comet and its shorter companion.
    for (let j = 0; j < 2; j++) {
      const p = ((t + 0.9 + j * 6.4) % 11.2) / 2.35;
      if (p >= 1) continue;
      const x = this.y < 0 ? this.x + this.canvas.width * (1.12 - p * 0.45) : 516 + j * 120 - p * 166;
      const y = 18 + p * 88 - j * 5;
      const energy = Math.sin(p * Math.PI);
      const length = j ? 36 : 69;
      for (let i = 0; i < length; i++) {
        this.pixel(x + i, y - i * 0.53, 2, 1, '#ffeac4', energy * (1 - i / length) * 0.85);
      }
      this.star(x, y, 1, '#fffac3', energy);
    }
  }

  gulls(t, baseY) {
    for (const [offset, height, size] of [[0, 0, 6], [15, -14, 4], [43, -8, 4], [58, 9, 3], [33, 13, 3]]) {
      const x = Math.round(443 + Math.sin(t * 0.12) * 35 + offset);
      const y = Math.round(baseY + Math.sin(t * 0.56 + offset) * 4 + height);
      const wing = Math.sin(t * 4.6 + offset) * 0.42 + 0.13;
      for (let i = 0; i < size; i++) {
        const dy = Math.round(Math.sin(i / size * 2.6) * wing * size);
        this.pixel(x + i, y - dy, 1, i < 2 ? 2 : 1, '#49304e');
        this.pixel(x - i, y - dy - 1, 1, i < 2 ? 2 : 1, '#49304e');
      }
    }
  }

  water(t, start, color) {
    for (let i = 0; i < 140; i++) {
      const [x, y, r] = this.seeds[i];
      const light = Math.sin(t * (1.5 + r * 4) + x * 45);
      if (light <= 0) continue;
      const pos = 548 + (x - 0.5) * 181 + Math.sin(t + y * 48) * 4;
      this.pixel(pos, start + y * 137, 1 + Math.floor(r * 8), 1, color, light * 0.74);
    }
  }

  motes(t, count, color, base) {
    for (let i = 0; i < count; i++) {
      const [x, y, r] = this.seeds[i + 88];
      const u = x * 800 + Math.sin(t * 0.48 + r * 82) * 9;
      const v = base + y * 142 + Math.cos(t * r + x * 53) * 14;
      const a = 0.5 + Math.sin(t * (1.15 + r) + x * 92) * 0.5;
      this.pixel(u - 1, v - 1, 4, 4, color, a * 0.13);
      this.pixel(u, v, r > 0.45 ? 2 : 1, r > 0.59 ? 2 : 1, color, a);
    }
  }

  sunset(art, t, dx, dy) {
    Excursions.ride(this, art, t, dx, dy);
  }

  camp(art, t, dx, dy) {
    const { ctx } = this;
    Excursions.campSky(this, art, t);
    ctx.drawImage(art.lake, -dx, -dy);
    this.water(t, 283 - dy, '#bdebff');
    this.air.refract(this, t, [155, 284, 610, 439]);
    ctx.save();
    ctx.translate(-2 * dx, -2 * dy);
    ctx.drawImage(art.tent, 0, 0);
    const radius = 47 + Math.sin(t * 14) * 3 + 38 * this.fire;
    const halo = ctx.createRadialGradient(512, 345, 1, 512, 345, radius);
    halo.addColorStop(0, '#ffcb55c9');
    halo.addColorStop(1, '#ff612300');
    ctx.fillStyle = halo;
    ctx.fillRect(425, 258, 174, 174);
    ctx.translate(512, 350);
    ctx.scale(1 + 0.7 * this.fire, 1 + 1.2 * this.fire);
    ctx.translate(-512, -350);
    for (let i = -8; i <= 8; i++) {
      const h = Math.ceil((10 - Math.abs(i)) * (1.98 + Math.sin(i * 1.33 + t * 8) * 0.88));
      this.pixel(512 + i, 350 - h, 1, h, '#ff8e23');
      this.pixel(512 + i, 350 - h * 0.7, 1, Math.ceil(h * 0.7), '#ffd342');
      this.pixel(512 + i, 350 - h * 0.37, 1, Math.ceil(h * 0.37), '#fffba3');
    }
    for (let i = 0; i < 16; i++) {
      const k = (this.seeds[i][0] + t * 0.53) % 1;
      this.pixel(512 + Math.sin(t + i) * 9 + k * 4, 343 - k * 62, 1, 2, '#ffdb63', 1 - k);
    }
    ctx.restore();
    this.motes(t, 72, '#ffe38e', 240);
  }

  cafe(art, t, dx, dy) {
    const { ctx } = this;
    ctx.drawImage(art.city, 0, 0);
    this.pixel(389, 64, 3, 3, '#ffded3', Math.max(0, Math.sin(t * 4)));
    ctx.drawImage(art.shop, -dx, -dy);
    ctx.drawImage(art.street, -dx, -dy);
    for (let i = 0; i < (this.weather === 'rain' ? 126 * this.intensity : 0); i++) {
      const [x, y, r] = this.seeds[i];
      const ring = (t * 1.32 + r) % 1;
      const u = x * 800;
      const v = 353 + y * 103;
      this.pixel(u - ring * 6, v, Math.ceil(ring * 12), 1, '#ffb1bb', (1 - ring) * 0.55);
      this.pixel(u - ring * 4, v + 2, Math.ceil(ring * 8), 1, '#fa9da5', (1 - ring) * 0.41);
    }
    this.air.refract(this, t, [100, 355, 760, 454]);
    Excursions.bistro(this, t);
    ctx.drawImage(art.trees, -2 * dx, -2 * dy);
  }

  balloon(x, y, size) {
    for (let i = -size; i <= size; i++) {
      const width = Math.sqrt(size ** 2 - i ** 2) * 0.82;
      const half = i > size * 0.34 ? Math.round((size - i) * 0.89 + 2) : Math.round(width);
      this.pixel(x - half, y + i, half * 2 + 1, 1, '#b83f4b');
      this.pixel(x - half + 1, y + i, half, 1, '#ff7255');
      this.pixel(x - half * 0.51, y + i, Math.ceil(half * 0.45), 1, '#fff0b6');
      this.pixel(x + half * 0.53, y + i, Math.ceil(half * 0.24), 1, '#ffb47f');
    }
    this.pixel(x - 2, y + size + 1, 1, 2, '#7d4f52');
    this.pixel(x + 2, y + size + 1, 1, 2, '#7d4f52');
    this.pixel(x - 2, y + size + 3, 5, 3, '#954742');
  }

  meadow(art, t, dx, dy) {
    const { ctx } = this;
    ctx.drawImage(art.sky, 0, 0);
    if (this.night > 0.2) {
      this.pixel(0, -80, 800, 560, '#18184d', this.night * 0.73);
      this.starlight(t, 210);
    }
    this.balloon(409 + Math.sin(t * 0.14) * 19, 121 + Math.sin(t * 0.46) * 4, 14);
    this.balloon(363 + Math.sin(t * 0.18) * 13, 137 + Math.sin(t * 0.56) * 5, 8);
    this.gulls(t * 0.66, this.y < 0 ? 182 : 91);
    ctx.drawImage(art.hills, -dx, -dy);
    ctx.drawImage(art.mill, -dx, -dy);
    Excursions.field(this, t);
    ctx.save();
    ctx.translate(568 - dx, 198 - dy);
    ctx.rotate(0.46 + t * 0.23);
    ctx.drawImage(art.sails, -100, -100);
    ctx.restore();
    ctx.drawImage(art.grass, -2 * dx, -2 * dy);
    Excursions.grass(this, t);
    for (let i = 0; i < 44; i++) {
      const [x, y, z] = this.seeds[i];
      const u = (x * 800 + t * (4 + 9 * z)) % 800;
      const v = 260 + y * 129 + Math.sin(t * 1.4 + z * 58) * 10;
      const size = Math.sin(t * 9 + z * 42) > 0 ? 2 : 1;
      this.pixel(u - size, v - 1, size, 2, '#fffecf');
      this.pixel(u + 1, v, size, 2, '#fffab7');
    }
  }

  ring(u, v, echo = false) {
    this.playNote(u, echo);
    this.particles.push({ u, v, at: performance.now(), echo });
    this.schedule();
  }

  instrument(event) {
    const now = performance.now();
    const u = Math.max(0, Math.min(1, event.clientX / this.canvas.clientWidth));
    const v = Math.max(0, Math.min(1, event.clientY / this.canvas.clientHeight));
    const last = this.stroke.at(-1);
    if (last && (now - last.at < 91 || Math.hypot(u - last.u, v - last.v) < 0.034)) return;
    this.stroke.push({ u, v, at: now });
    if (this.stroke.length > 18) this.stroke.shift();
    this.ring(u, v);
  }

  // A gesture becomes a little score. Preserve the visitor's rhythm but avoid
  // long silences if they stopped drawing to look at the scenery.
  releaseStroke() {
    if (this.stroke.length < 3) {
      this.stroke = [];
      return;
    }
    this.lastTrail = this.stroke.map(({ u, v }) => ({ u, v }));
    if (this.name === 'camp' && this.stroke.every(p => p.v < 0.58)) {
      this.skyBook = [...this.skyBook.slice(-15), this.lastTrail];
      this.emit('stars');
    } else this.emit('trail');
    let cue = performance.now() + 280;
    this.stroke.forEach((point, i) => {
      if (i) cue += Math.min(390, Math.max(135, point.at - this.stroke[i - 1].at));
      point.cue = cue;
    });
    this.schedule();
  }

  constellation(now) {
    const path = this.stroke;
    if (path.length < 2) return;
    const end = path.at(-1).cue;
    if (end && now > end + 700) {
      this.stroke = [];
      return;
    }
    const alpha = end ? Math.min(1, (end + 700 - now) / 700) : 1;
    const { width, height } = this.canvas;
    path.forEach((point, i) => {
      const x = point.u * width;
      const y = point.v * height;
      if (i) {
        const from = path[i - 1];
        const dx = (from.u - point.u) * width;
        const dy = (from.v - point.v) * height;
        const steps = Math.ceil(Math.hypot(dx, dy) / 2);
        for (let n = 0; n < steps; n++) {
          this.pixel(x + dx * n / steps, y + dy * n / steps, 1, 1, '#ffe59f', alpha * 0.79);
        }
        if (!this.motion.matches && from.cue <= now && now < point.cue) {
          const p = (point.cue - now) / (point.cue - from.cue);
          this.star(x + dx * p, y + dy * p, 3, '#ffffff', 1);
        }
      }
      if (point.cue <= now && !point.played) {
        point.played = true;
        if (now - point.cue < 130) this.ring(point.u, point.v, true);
      }
      this.star(x, y, point.played ? 2 : 1, point.played ? '#fffdea' : '#ffd367', alpha);
    });
  }

  drawNotes(now) {
    this.particles = this.particles.filter(p => now - p.at < 1050);
    for (const { u, v, at, echo } of this.particles) {
      const age = Math.max(0, (now - at) / 1050);
      const x = u * this.canvas.width;
      const y = v * this.canvas.height;
      const drift = this.motion.matches ? 0 : Math.sqrt(age);
      for (let j = 0; j < 8; j++) {
        const a = x + Math.cos(j * 0.788) * (6 + drift * 23);
        const b = y + Math.sin(j * 0.788) * (6 + drift * 24) - 8 * drift;
        this.star(a, b, j % 3 === 0 ? 2 : 0, j % 2 ? '#ffe077' : '#fffadd', 1 - age);
      }
      const top = y - drift * 36;
      for (const [a, b, w, h] of [[-3, 0, 5, 3], [-4, 1, 5, 3], [0, -8, 2, 10], [2, -8, 3, 3], [5, -7, 2, 4]]) {
        this.pixel(x + a + 1, top + b + 1, w, h, '#512c56', 1 - age);
        this.pixel(x + a, top + b, w, h, echo ? '#fffcea' : '#ffdf77', 1 - age);
      }
    }
  }
}
