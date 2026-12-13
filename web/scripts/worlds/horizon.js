/* The 800 × 480 bay, down to (but not including) the overhead wires.
   Each plate in studio/daycycle.py packs sky, sea, land and cirrus, in that
   order. Sun and moon are separate sprites, occulted by the actual coast. */
(() => {
  'use strict';

  const { abs, cos, sin, round, floor, PI } = Math;
  const clamp = x => Math.min(1, Math.max(0, x));
  const ease = (a, b, x) => {
    const k = clamp((x - a) / (b - a));
    return k * k * (3 - 2 * k);
  };
  const cache = new WeakMap();
  const times = [
    [0, 'night'], [3.6, 'night'], [4.85, 'blue'], [6.3, 'dawn'],
    [9.3, 'day'], [14.4, 'day'], [16.55, 'gold'], [18, 'sunset'],
    [19.18, 'coral'], [20.28, 'blue'], [21.65, 'night'], [24, 'night'],
  ];

  // Independent streams for the town, sky and water. Scrubbing time never
  // advances the generator, and visiting another scene cannot change the bay.
  function random(seed) {
    return () => {
      seed = (seed + 0x6d2b79f5) | 0;
      let n = Math.imul(seed ^ (seed >>> 15), seed | 1);
      n ^= n + Math.imul(n ^ (n >>> 7), n | 61);
      return ((n ^ (n >>> 14)) >>> 0) / 4294967296;
    };
  }

  function layer(w, h) {
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    return ctx;
  }

  function glow(ctx, x, y, r, color, alpha) {
    const gradient = ctx.createRadialGradient(x, y, 0, x, y, r);
    gradient.addColorStop(0, color);
    gradient.addColorStop(1, color + '00');
    ctx.fillStyle = gradient;
    ctx.globalAlpha = alpha;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
    ctx.globalAlpha = 1;
  }

  function firmament(state, details) {
    const { seed, stars, dust } = state;
    const rand = random(seed ^ 0x419f);
    // The opaque cloud stencil keeps even the shifted Milky Way behind
    // the billows. A separate set of brighter stars appears before dusk.
    dust.save();
    if (seed && rand() < .5) {
      dust.translate(800, 0);
      dust.scale(-1, 1);
    }
    dust.drawImage(details, 0, 0, 800, 352, seed ? round(rand() * 210 - 100) : 0, 0, 800, 352);
    dust.restore();
    if (!seed) stars.drawImage(details, 0, 740, 800, 176, 0, 76, 800, 176);
    const palette = ['#9db1ff', '#ffdfb9', '#b1dfff', '#fffed8', '#d3bfff'];
    for (let i = 0; i < 2630; i++) {
      const x = floor(rand() * 800);
      const y = floor(rand() * 282);
      const color = palette[floor(rand() * palette.length)];
      const p = rand();
      const first = i < 790;
      if (first && !seed && y >= 76) continue;
      const ctx = first ? stars : dust;
      const opacity = (first ? .86 : .25 + .59 * rand()) * (1 - ease(116, first ? 239 : 284, y));
      if (p < .037) glow(ctx, x, y, 4 + floor(rand() * 7), color, opacity * .52);
      ctx.globalAlpha = opacity;
      ctx.fillStyle = color;
      ctx.fillRect(x, y, p < .075 ? 2 : 1, 1);
      if (p < .037) {
        const r = p < .006 ? 2 : 1;
        ctx.fillRect(x - r, y, 2 * r + 1, 1);
        ctx.fillRect(x, y - r - 1, 1, 2 * r + 3);
      }
    }
    for (const ctx of [stars, dust]) {
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'destination-out';
      ctx.drawImage(details, 0, 352, 800, 228, 0, 76, 800, 228);
      ctx.globalCompositeOperation = 'source-over';
    }
  }

  // The first three pairs grade each ridge towards the bright centre of
  // the inlet. The others are rooftops and walls at three different depths.
  const rock = {
    day:    '6289c3 bce4ed 365996 82cbdc 294177 63a2cc 87bada 456497 6991bf 313e73 585f96 262856',
    gold:   '965581 ffb365 623e83 f67b60 392d68 d75c64 bd6b80 6e4073 704375 48295d 593360 271e4c',
    sunset: '863d76 ffaa58 4c306b fb7854 34285e e55f59 98537e 683a68 584076 392454 49326c 241e4b',
    coral:  '70245d ff6b32 371e53 e63b4b 261951 c52c4a 803659 511f54 472757 241743 331d49 181336',
    blue:   '39205a c94448 241944 a33451 161338 6e2d58 532856 361d49 322054 19163c 271b48 121031',
    night:  '25245b 8051a0 151943 623c83 11113c 422b76 383574 1b1c46 2b275a 151539 211d45 0c0e29',
    dawn:   '745996 ffbb74 50447f f99679 37396b c16181 af7698 684276 75518b 3e2b67 5b427c 241e51',
  };

  function relief(rand, largest = 128) {
    const height = new Float32Array(800);
    for (const [size, amplitude] of [[128, 26], [61, 17], [25, 8], [11, 4], [5, 2], [2, 1.4]]) {
      if (size > largest) continue;
      let a = rand() * 2 - 1;
      for (let x = 0; x < 800; x += size) {
        const b = rand() * 2 - 1;
        for (let i = 0; i < size && x + i < 800; i++) {
          height[x + i] += amplitude * (a + (b - a) * i / size);
        }
        a = b;
      }
    }
    return height;
  }

  function town(state) {
    const rand = random(state.seed ^ 0x7123);
    const grain = random(state.seed ^ 0xf49a);
    const inlet = 539 + round(rand() * 18);
    const { panes, blocks, masts } = state;
    state.ridges = [0, 1, 2].map(index => {
      const profile = relief(rand), crags = relief(grain, 11);
      const peak = 316 + rand() * 135, right = 639 + rand() * 122;
      return profile.map((n, x) => {
        const d = abs(x - inlet) - 9 - index * 22;
        const peaks = 35 * Math.exp(-(((x - peak) / 49) ** 2)) + 32 * Math.exp(-(((x - right) / 38) ** 2));
        const rise = clamp(d / 206) ** .83 * (73 - 17 * index + n + peaks);
        // Compress only the tallest peaks. Fine outcrops continue down
        // both sides to the water without filling in the central channel.
        const height = rise < 93 ? rise : 93 + 25 * (1 - Math.exp((93 - rise) / 25));
        const detail = (crags[x] + (grain() - .5) * 2) * clamp(d / 46);
        return 272 - Math.max(0, round(height + detail - 2));
      });
    });
    state.grit = layer(105, 64);
    for (let i = 0; i < 950; i++) {
      state.grit.fillStyle = i % 2 ? '#fff2be09' : '#150f3311';
      state.grit.fillRect(floor(grain() * 105), floor(grain() * 64), 1 + floor(grain() * 7), 1);
    }

    const windows = ['#fff2ad', '#ff9e66', '#ffc459', '#ff7f8f', '#9fcdff'];
    const box = (x, y, w, h, tone) => {
      blocks.push([x, y, w, h, tone]);
      panes.clearRect(x, y - 144, w, h);
    };
    function district(start, end, bottom, rise, tone) {
      const edge = relief(rand);
      const centre = start ? 660 + rand() * 83 : end - 34 - rand() * 88;
      for (let x = start; x < end;) {
        const w = 3 + floor(rand() * (tone === 6 ? 6 : 8));
        const distance = (start ? x - start : end - x) / (end - start);
        const cluster = Math.exp(-(((x - centre) / 49) ** 2));
        const high = tone === 6 ? cluster * (11 + rand() ** 2 * 40) : 0;
        const top = Math.max(150, round(bottom - (rise + edge[x] * .71) * distance ** .79 - high - 3));
        box(x, top, w, bottom - top, tone + 1);
        for (let y = top; y < bottom;) {
          const h = Math.min(bottom - y, 3 + floor(rand() * 6 + (y === top ? high * .78 : 0)));
          box(x, y, w, 1, tone);
          if (rand() < .66) box(x + w - 1, y + 1, 1, h - 1, tone);
          if (y === top && rand() < .37) box(x + 1, y - 3, 1 + floor(rand() * 2), 3, tone + 1);
          for (let u = x + 1; u < x + w - 1; u += 3) {
            for (let v = y + 2; v < y + h; v += 3) {
              if (rand() < .54) {
                panes.fillStyle = windows[floor(rand() * windows.length)];
                panes.fillRect(u, v - 144, rand() < .35 ? 2 : 1, 1);
              }
            }
          }
          y += h;
        }
        x += w;
      }
      box(start, bottom, end - start + 4, 1, tone);
    }
    district(0, 450 + floor(rand() * 32), 271, 70, 6);
    district(600 + floor(rand() * 41), 800, 271, 42, 6);
    for (const x of [296 + floor(rand() * 60), 385 + floor(rand() * 49), 645 + floor(rand() * 41)]) {
      const tip = 191 + floor(rand() * 37);
      for (let v = tip; v <= 265; v++) {
        const spread = floor((v - tip) / 14);
        box(x - spread, v, 1, 1, 7);
        box(x + spread, v, 1, 1, 7);
        if ((v - tip) % 6 === 3) box(x - spread - 1, v, spread * 2 + 3, 1, 7);
      }
      masts.push([x, tip]);
    }
    district(0, 406 + floor(rand() * 42), 282, 98, 8);
    district(0, 317 + floor(rand() * 60), 299, 84, 10);
  }

  function land(state, key) {
    if (state.coasts[key]) return state.coasts[key];
    const ctx = layer(800, 160);
    const palette = rock[key].split(' ').map(tone => '#' + tone);
    ctx.translate(0, -144);
    state.ridges.forEach((ridge, i) => {
      const grad = ctx.createLinearGradient(0, 0, 800, 0);
      for (const stop of [0, .29, .69, 1]) grad.addColorStop(stop, palette[2 * i + (stop === .69 ? 1 : 0)]);
      ctx.fillStyle = grad;
      ridge.forEach((y, x) => ctx.fillRect(x, y, 1, 272 - y));
      ridge.forEach((y, x) => {
        const slope = ridge[x + (x < 550 ? 8 : -8)] - y;
        if (abs(slope) < 2) return;
        ctx.fillStyle = slope > 0 ? '#fff1d120' : '#21164e1a';
        ctx.fillRect(x, y, 1, Math.min(272 - y, floor(abs(slope) * .71)));
      });
    });
    ctx.globalCompositeOperation = 'source-atop';
    ctx.fillStyle = ctx.createPattern(state.grit.canvas, 'repeat');
    ctx.fillRect(0, 144, 800, 128);
    ctx.globalCompositeOperation = 'source-over';
    for (const [x, y, w, h, color] of state.blocks) {
      ctx.fillStyle = palette[color];
      ctx.fillRect(x, y, w, h);
    }
    state.coasts[key] = ctx.canvas;
    return ctx.canvas;
  }

  function build(seed, art) {
    const rand = random(seed ^ 0x7277);
    const state = {
      seed, art, sky: layer(800, 352), coast: layer(800, 336), orb: layer(384, 384),
      stars: layer(800, 352), dust: layer(800, 352), panes: layer(800, 160),
      lamps: layer(800, 160), switches: layer(160, 96), masts: [], blocks: [], coasts: {},
      thresholds: Float32Array.from({ length: 40 * 32 }, rand),
      points: Array.from({ length: 173 }, () => [rand(), rand(), rand()]),
    };
    firmament(state, art['cycle-stars']);
    if (seed) town(state);
    else {
      state.panes.drawImage(art['cycle-stars'], 0, 580, 800, 160, 0, 0, 800, 160);
      state.masts = [[377, 228], [695, 223], [334, 232]];
    }
    state.sky.translate(0, 76);
    state.coast.translate(0, -144);
    return state;
  }

  function illuminate(state, amount) {
    const { panes, lamps, switches, thresholds } = state;
    // One tiny, deterministic switchboard controls groups of windows, not
    // the brightness of the whole town. The pane mask clips it to the walls.
    switches.clearRect(0, 0, 160, 96);
    thresholds.forEach((threshold, i) => {
      if (amount <= threshold) return;
      switches.globalAlpha = clamp((amount - threshold) * 38);
      switches.fillRect(i % 40 * 4, floor(i / 40) * 3, 4, 3);
    });
    lamps.clearRect(0, 0, 800, 160);
    lamps.fillStyle = lamps.createPattern(switches.canvas, 'repeat');
    lamps.fillRect(0, 0, 800, 160);
    lamps.globalCompositeOperation = 'source-in';
    lamps.drawImage(panes.canvas, 0, 0);
    lamps.globalCompositeOperation = 'source-over';
    state.coast.drawImage(lamps.canvas, 0, 144);
  }

  function celestial(state, h) {
    const { sky, orb } = state;
    const orbit = state.art['cycle-orbit'];
    const pm = h >= 12;
    const d = pm ? (h - 12) / 6 : (12 - h) / 7;
    // At 18:00 this is (551, 211), radius 43.5. At 19:00 the centre
    // reaches the catenary; by 20:00 the upper limb has set below y=272.
    const sx = round(501 + (pm ? 54 * sin(d * 1.3) ** 2 : 42 * d ** 2));
    const sy = round(124 + (pm ? 87 * d ** 2.8 : 194 * d ** 2.38));
    const midnight = pm ? h - 24 : h;
    const mx = round(538 - midnight * (8 + 2.7 * abs(midnight)));
    const my = round(140 + 170 * (abs(midnight) / (pm ? 3.8 : 5)) ** 2.55);
    const lunar = 1 - ease(219, 304, my);
    if (sy < 378) {
      const heat = ease(120, 211, sy) + ease(211, 276, sy);
      const half = round(126 + 66 * ease(114, 211, sy));
      const depth = round(half * (1 - .13 * ease(228, 313, sy)));
      orb.clearRect(0, 0, 384, 384);
      orb.globalCompositeOperation = 'lighter';
      for (let i = 0; i <= 2; i++) {
        const weight = 1 - abs(heat - i);
        if (weight <= 0) continue;
        orb.globalAlpha = weight;
        orb.drawImage(orbit, i % 2 * 384, floor(i / 2) * 384, 384, 384, 0, 0, 384, 384);
      }
      sky.globalAlpha = 1 - ease(311, 378, sy);
      sky.drawImage(orb.canvas, sx - half, sy - depth, half * 2, depth * 2);
    }
    if (my < 358) {
      // The moon rises on the far side of the right-hand clouds. Keep
      // its disc solid, warming the pearl as it grazes the horizon.
      orb.globalCompositeOperation = 'copy';
      orb.globalAlpha = 1;
      orb.drawImage(orbit, 384, 384, 384, 384, 0, 0, 384, 384);
      orb.globalCompositeOperation = 'source-atop';
      orb.globalAlpha = .46 * (1 - lunar);
      orb.fillStyle = '#ffb57c';
      orb.fillRect(0, 0, 384, 384);
      orb.globalCompositeOperation = 'destination-out';
      orb.globalAlpha = 1;
      orb.drawImage(state.art['cycle-stars'], 0, 352, 800, 228, 192 - mx, 192 - my, 800, 228);
      sky.globalAlpha = 1 - ease(305, 358, my);
      sky.drawImage(orb.canvas, mx - 192, my - 192);
    }
    sky.globalAlpha = 1;
    state.sourceX = lunar ? mx : sx;
    state.sourceY = lunar ? my : sy;
    state.reflection = round(551 + (sx - 551) * (1 - ease(285, 345, sy)) + lunar * (mx - 551));
    state.reflectionWidth = 87 - 49 * ease(231, 321, sy) + lunar * 4;
    const gold = ease(138, 211, sy) * (1 - lunar), red = ease(211, 282, sy) * (1 - lunar);
    state.waterColor = `rgb(${round(255 - 49 * lunar)},${round(255 - 13 * gold - 62 * red)},${round(255 - 94 * gold - 63 * red)})`;
  }

  function paint(state, h) {
    const { sky, coast, art } = state;
    const i = times.findIndex(([time]) => time > h);
    const [start, a] = times[i - 1], [end, b] = times[i];
    const blend = a === b ? 0 : ease(start, end, h);
    state.hour = h;
    state.first = 1 - ease(4.95, 6.85, h) + ease(16.85, 18, h);
    state.dark = 1 - ease(3.7, 5.5, h) + ease(18.72, 21.45, h);
    function band(ctx, srcY, height, y) {
      ctx.drawImage(art['cycle-' + a], 0, srcY, 800, height, 0, y, 800, height);
      if (!blend) return;
      ctx.globalAlpha = blend;
      ctx.drawImage(art['cycle-' + b], 0, srcY, 800, height, 0, y, 800, height);
      ctx.globalAlpha = 1;
    }
    band(sky, 0, 352, -76);
    if (state.dark) {
      sky.globalAlpha = state.dark;
      sky.drawImage(state.dust.canvas, 0, -76);
    }
    if (state.first) {
      sky.globalAlpha = state.first;
      sky.drawImage(state.stars.canvas, 0, -76);
    }
    sky.globalAlpha = 1;
    celestial(state, h);
    band(sky, 720, 48, 210);

    coast.clearRect(0, 144, 800, 336);
    band(coast, 352, 208, 272);
    if (!state.seed) band(coast, 560, 160, 144);
    else {
      coast.drawImage(land(state, a), 0, 144);
      if (blend) {
        coast.globalAlpha = blend;
        coast.drawImage(land(state, b), 0, 144);
        coast.globalAlpha = 1;
      }
    }
    state.lit = .56 * ease(16.8, 18.2, h) + .44 * ease(18, 20.72, h) -
      .38 * ease(21.7, 24, h) + .62 * (1 - ease(4.5, 6.8, h));
    if (state.lit) illuminate(state, state.lit);
    if (state.dark) {
      for (const [x, y] of state.masts) glow(coast, x, y, 6, '#ff6144', state.dark * .68);
    }
  }

  function twinkle(world, state, t) {
    const { first, points, sourceX, sourceY } = state;
    if (!first) return;
    for (let i = 0; i < 135; i++) {
      const [u, v, r] = points[i];
      const a = Math.max(0, sin(t * (1.3 + r * 2) + r * 43)) ** 7 * first;
      const x = u * 800, y = v * 204 - 65;
      if (a < .035 || (x - sourceX) ** 2 + (y - sourceY) ** 2 < 1850) continue;
      if (r < .12) world.star(x, y, 1, '#fffbd8', a);
      else world.pixel(x, y, 1, 1, '#ffeed1', a);
    }
    const p = ((t + .9 + state.seed % 13) % 13.7) / 2.35;
    if (p >= 1) return;
    const x = world.y < 0 ? world.x + world.canvas.width * (1.06 - p * .62) : 530 - p * 171;
    const y = 15 + p * 91, power = sin(PI * p) * first;
    for (let i = 0; i < 62; i++) world.pixel(x + i, y - i * .53, 2, 1, '#ffeac4', power * (1 - i / 62) * .8);
    world.star(x, y, 1, '#fffac3', power);
  }

  function shimmer(world, state, t) {
    const { reflection, reflectionWidth, waterColor, dark, points } = state;
    for (const [u, v, r] of points) {
      const light = sin(t * (1.5 + r * 4) + u * 45);
      if (light <= 0) continue;
      const x = reflection + (u - .5) * (reflectionWidth * 1.75 + v * 52) + sin(t + v * 48) * 4;
      world.pixel(x, 273 + v * 137, 1 + floor(r * 8), 1, waterColor, light * .73);
    }
    if (!dark) return;
    const strength = dark * (.65 + .35 * (world.night ?? dark));
    for (const [x, y] of state.masts) {
      world.pixel(x, y, 1, 1, '#fff4a8', strength * (.6 + .4 * cos(t * 2 + x)));
    }
    const quays = [367, 404, 432, 646, 674, 711];
    for (let i = 0; i < 83; i++) {
      const [u, v, r] = points[i];
      const x = quays[i % 6] + 11 * (u - .5) + sin(t + i);
      const a = strength * (1 - v) * (.4 + .36 * sin(t * 2.6 + r * 51));
      world.pixel(x, (x < 450 ? 284 : 273) + v * 40, 1 + floor(5 * r), 1, '#ffad79', a);
    }
  }

  function splash(world, state, x, age, height) {
    if (age < 0 || age > 1.8) return;
    const p = age / 1.8;
    for (let i = 0; i < 54; i++) {
      const [u, v, r] = state.points[i];
      const q = clamp((age - u * .21) / (.42 + .86 * v));
      if (q > 0 && q < 1) {
        const dx = (r - .5) * (16 + 56 * q);
        world.pixel(x + dx, 283 - 4 * q * (1 - q) * height * v, 1 + floor(2 * u), 1 + floor(2 * v),
          i % 2 ? '#fff5d5' : '#b1ecff', .9 * (1 - q ** 3));
      }
    }
    for (let i = 0; i < 12; i++) {
      world.pixel(x + cos(i * .53) * (7 + p * 39), 283 + sin(i * .53) * (1 + p * 3),
        3 + floor(p * 4), 1, '#d4fbff', (1 - p) * .8);
    }
  }

  function breach(world, state, t) {
    const { ctx } = world;
    const { seed } = state;
    const age = t % (61 + seed % 19) - 13 - (seed % 13) * .68;
    if (age < 0 || age > 4.25) return;
    const dir = (floor(t / (61 + seed % 19)) + seed) % 2 ? -1 : 1;
    const p = clamp(age / 2.8);
    const x = round(546 + dir * (p - .5) * 107);
    const y = round(316 - 112 * 4 * p * (1 - p));
    const frame = round(4 + 4 * sin(p * PI * 2 - .67));
    state.waterline ??= [new Path2D('M400 120h300v163H400z'), new Path2D('M400 283h300v56H400z')];
    for (let reflected = 1; reflected >= 0; reflected--) {
      ctx.save();
      ctx.clip(state.waterline[reflected]);
      ctx.translate(x, reflected ? 284 + round((283 - y) * .24) : y);
      ctx.scale(dir, reflected ? -.24 : 1);
      ctx.rotate((p - .5) * 2.35);
      if (reflected) ctx.globalAlpha = .3;
      ctx.drawImage(state.art['cycle-whale'], 64 * frame, 0, 64, 40, -32, -20, 64, 40);
      ctx.restore();
    }
    splash(world, state, 546 - dir * 39, age, 24);
    splash(world, state, 546 + dir * 42, age - 2.41, 38);
  }

  function fireworks(world, state, t) {
    const { seed, dark, points } = state;
    const age = t % (52 + seed % 17) - 7 - (seed % 11) * .91;
    if (dark < .45 || age < 0 || age > 5.2) return;
    const step = (seed + floor(t / (52 + seed % 17))) % 27;
    const w = world.canvas.width;
    const blooms = world.y < 0 && w < 320 ? [
      [0, world.x + round(w * .23), 143, round(w * .18), '#ff984d'],
      [1, world.x + round(w * .87), 151, round(w * .12), '#ff52a8'],
      [2, world.x + round(w * .34), 177, round(w * .1), '#43d9ff'],
    ] : [
      [0, 412 + step, 143, 49, '#ff984d'], [1, 628 - step, 151, 37, '#ff52a8'], [2, 464 - step, 174, 26, '#43d9ff'],
    ];
    for (const [i, x, y, radius, color] of blooms) {
      const since = age - i * 1.02;
      if (since < 0 || since > 3) continue;
      if (since < .88) {
        const p = since / .88;
        for (let j = 0; j < 15; j++) {
          const q = clamp(p - j * .012);
          world.pixel(x - (1 - q) * 17, y + (265 - y) * (1 - q) ** 2, 1, 2, '#ffdc99', (1 - j / 15) * dark);
        }
        continue;
      }
      const p = (since - .88) / 2.12;
      const intensity = dark * (1 - ease(.45, 1, p));
      glow(world.ctx, x, y, 23 + radius * Math.min(1, p * 3), color, intensity * (.36 + .55 * (1 - p) ** 8));
      world.star(x, y, 2, '#fffad8', intensity * (1 - p) ** 4);
      world.ctx.globalCompositeOperation = 'lighter';
      for (let j = 0; j < 44; j++) {
        const [u, v, r] = points[i * 44 + j];
        const angle = j * PI * 2 / 44 + u * .09;
        const speed = radius * (j % 3 ? .83 + .29 * v : .48 + .17 * v);
        const dx = cos(angle), dy = sin(angle);
        for (let k = 0; k < 7; k++) {
          const q = Math.max(0, p - k * .026);
          const d = speed * (1 - (1 - q) ** 3);
          const alpha = intensity * (1 - k * .14) * (.8 + .2 * sin(t * 22 + r * 50));
          const u0 = x + d * dx, v0 = y + d * dy + q * q * (25 + 15 * r);
          if (!k && j % 7 === 2) world.star(u0, v0, 1, color, alpha * .7);
          world.pixel(u0, v0, k ? 1 : 2, k ? 1 : 2, k ? color : '#fff3ad', alpha);
        }
      }
      world.ctx.globalCompositeOperation = 'source-over';
    }
  }

  globalThis.CoastalSky = {
    layers: 'cycle-day cycle-gold cycle-sunset cycle-coral cycle-blue cycle-night cycle-dawn cycle-stars cycle-orbit cycle-whale',
    draw(world, art, t, dx, dy) {
      const { ctx } = world;
      const seed = world.seed || 0;
      let state = cache.get(world);
      if (!state || state.seed !== seed || state.art !== art) {
        state = build(seed, art);
        cache.set(world, state);
      }
      // The wall clock moves much more slowly than the animation clock.
      const h = (round((world.hour ?? 18) * 720) / 720) % 24;
      if (h !== state.hour) paint(state, h);
      const { moving } = world;
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(state.sky.canvas, 0, -76);
      if (moving) twinkle(world, state, t);
      const flight = (1 - ease(5.24, 6.28, h)) + ease(18.73, 19.82, h);
      if (flight < 1) world.gulls(moving ? t : 0, (world.y < 0 ? 171 : 157) - 273 * flight);
      if (moving) fireworks(world, state, t);
      ctx.translate(-dx, -dy);
      ctx.drawImage(state.coast.canvas, 0, 144);
      if (moving) shimmer(world, state, t);
      world.air.refract(world, t, [425, 272, 742, 442]);
      if (moving) breach(world, state, t);
      ctx.restore();
    },
  };
})();
