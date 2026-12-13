/* Optional worlds. All image loading, weather and timekeeping belong to PixelWorld. */
(() => {
  'use strict';

  const bank = globalThis.NekoWorlds ??= {};
  const { sin, cos, PI, round } = Math;

  // Both sets of touch targets sit on the second parallax plane. Consume each
  // tap once, even when the reduced-motion clock stays on the same frame.
  function touch(world, state, t, dx, dy) {
    const tap = world.lastTap;
    if (!tap || (state.lastAt === tap.at && (state.lastTap === tap || !world.motion?.matches))) return;
    state.lastTap = tap;
    state.lastAt = tap.at;
    if (t - tap.at > 1) return;
    return { x: tap.x + 2 * dx, y: tap.y + 2 * dy, at: tap.at };
  }

  function ripple(world, x, y, radius, opacity) {
    const depth = Math.max(2, round(radius / 7));
    let edge = round(radius);
    for (let j = 1; j <= depth; j++) {
      const next = round(radius * Math.sqrt(1 - (j / depth) ** 2));
      const width = edge - next + 1;
      world.pixel(x - edge, y + j, width, 1, '#b1fff6', opacity);
      world.pixel(x + next, y + j, width, 1, '#e2fdec', opacity);
      if (j < depth) {
        world.pixel(x - edge, y - j, width, 1, '#adfaff', opacity * 0.55);
        world.pixel(x + next, y - j, width, 1, '#adfaff', opacity * 0.55);
      }
      edge = next;
    }
  }

  const vents = [
    [680, 89, 0, 0.31], [414, 342, 1, 0.54], [453, 327, 2, 0.47],
    [502, 335, 0, 0.7], [540, 309, 2, 0.36], [587, 326, 1, 0.57],
    [641, 338, 0, 0.65], [686, 332, 2, 0.46], [349, 342, 2, 0.48],
  ];

  function vapor(ctx, image, t, x, y, curl, opacity) {
    for (let j = 0; j < 2; j++) {
      const p = (t / (4.7 + curl) + x * 0.19 + j * 0.5) % 1;
      const w = round(51 + 43 * p);
      const h = round(68 + 47 * p);
      const left = round(x - w / 2 + sin(t * 0.61 + x) * 5 + p * 9);
      ctx.globalAlpha = sin(PI * p) ** 2 * opacity;
      ctx.drawImage(image, curl * 72, 0, 72, 96, left, y - h + 13 - round(32 * p), w, h);
    }
    ctx.globalAlpha = 1;
  }

  function pool(world, image, t) {
    const { ctx } = world;
    ctx.drawImage(image, 0, 266);
    // Move thin slices of the reflected lights, keeping the shoreline still.
    for (let i = 0; i < 38; i++) {
      const y = 286 + i * 3;
      const drift = round(2 * sin(t * 1.3 + i * 3.1) + sin(t * 2.7 + i));
      if (drift) ctx.drawImage(image, 302, y - 266, 447, 2, 302 + drift, y, 447, 2);
    }
    for (let i = 0; i < 84; i++) {
      const glint = sin(i * 12.85 + t * (1.4 + i % 4)) ** 8;
      if (glint < 0.1) continue;
      const x = 399 + (i * 137) % 298;
      const color = Math.abs(x - 506) < 16 || x > 648 ? '#ffeda5' : '#cbffff';
      world.pixel(x + 3 * sin(t + i), 285 + (i * 37) % 91, i % 8 + 1, 1, color, glint * 0.8);
    }
  }

  function splash(world, x, y, age) {
    const p = Math.min(1, age / 0.76);
    if (p < 1) {
      ripple(world, x, y, 31 + p * 34, 1 - p);
      for (let i = 0; i < 12; i++) {
        const dx = (i % 2 ? 1 : -1) * (19 + p * (14 + i * 2));
        const h = (17 + (i * 19) % 23) * 4 * p * (1 - p);
        world.pixel(x + dx, y - h, 2, 3, '#cdffff', 1 - p * 0.76);
      }
    }
    // A little floating pixel heart in response to a pat.
    const u = x + 14 + sin(age * 4) * 4;
    const v = y - 54 - Math.sqrt(age) * 29;
    const a = Math.min(1, (1.8 - age) * 2);
    world.pixel(u - 5, v, 4, 2, '#ff7393', a);
    world.pixel(u + 1, v, 4, 2, '#ff7393', a);
    for (const [j, width] of [7, 7, 5, 3, 1].entries()) {
      world.pixel(u - width, v + 2 + 2 * j, width * 2, 2, '#ff527c', a);
    }
    world.pixel(u - 4, v + 2, 3, 2, '#ffeccb', a);
    world.star(u + 10, v + 4, 1, '#fff4b9', a);
  }

  const friends = [[549, 320], [611, 330]];

  function bathe(world, image, t, pats) {
    const { ctx } = world;
    friends.forEach(([x, y], k) => {
      const age = t - pats[k];
      const happy = age >= 0 && age < 1.8;
      const blink = (t + k * 2.1) % (k ? 4.3 : 6.2);
      const pose = happy ? 2 : Number(k ? blink > 0.25 : blink > 5.35);
      const height = happy ? 70 + round(2 * sin(age * 11)) : 66 + round(1.6 * sin(t * 1.7 + k * 3));
      const width = 34 - 5 * k;
      // A short broken, upside-down reflection and a moving waterline.
      ctx.globalAlpha = 0.2;
      for (let j = 0; j < 7; j++) {
        const left = x - 40 + round(4 * sin(t * 2 + j * 2.3));
        ctx.drawImage(image, pose * 80, k * 72 + height - 3 * j - 2, 80, 2, left, y + 2 * j, 80, 2);
      }
      ctx.globalAlpha = 1;
      const phase = (t * 0.48 + k * 0.47) % 1;
      ripple(world, x, y, width + 20 * phase, 0.75 * (1 - phase));
      ctx.drawImage(image, pose * 80, k * 72, 80, height, x - 40, y - height, 80, height);
      world.pixel(x - width, y, width * 2, 1, '#27647d', 0.85);
      world.pixel(x - width + 2, y, width - 7, 1, '#b5fff9');
      world.pixel(x + 6, y, width - 4, 1, '#ffebb6');
      ripple(world, x, y + 1, width + round(2 * sin(t * 2 + k)), 0.91);
      if (happy) splash(world, x, y, age);
    });
  }

  function bamboo(world, t) {
    for (let j = 0; j < 32; j++) {
      const x = 429 + 11 * Math.sqrt(j / 32);
      const bright = (j - Math.floor(t * 41)) % 9 === 0;
      world.pixel(x - 2, 283 + j, 5, 1, '#88d7e7', 0.72);
      world.pixel(x, 283 + j, 2, 1, bright ? '#fffbd9' : '#bcfff7', 0.86);
    }
    for (let i = 0; i < 3; i++) {
      const p = (t * 0.64 + i / 3) % 1;
      ripple(world, 440, 315, 5 + p * 32, 1 - p);
      world.pixel(440 + (i ? 8 : -7) * p, 315 - 9 * sin(p * PI), 2, 2, '#ddffff', 1 - p);
    }
  }

  bank.spring = {
    layers: 'sky ridge lodge water steam bathers bank', focus: 565, mobile: 0.56,
    draw(world, art, t, dx, dy) {
      const { ctx } = world;
      const bath = world.springBath ??= { pats: [-Infinity, -Infinity] };
      const tap = touch(world, bath, t, dx, dy);
      if (tap) {
        const k = tap.x < 583 ? 0 : 1;
        const [x, y] = friends[k];
        if (Math.abs(tap.x - x) <= 35 && tap.y > y - 62 && tap.y < y + 12) {
          bath.pats[k] = bath.pats[k] === tap.at ? -Infinity : tap.at;
        } else if (tap.x > 375 && tap.x < 710 && tap.y > 278 && tap.y < 393) bath.drop = tap;
      }
      ctx.save();
      ctx.drawImage(art.sky, 0, 0);
      world.starlight(t, 133);
      ctx.drawImage(art.ridge, -dx, -dy);
      world.pixel(0, -80, 800, 560, '#100e44', (world.night ?? 0) * 0.19);
      ctx.translate(-2 * dx, -2 * dy);
      ctx.drawImage(art.lodge, 0, 0);
      for (const x of [508, 681]) {
        world.star(x, 209, 2, '#fffcb7', 0.41 + sin(t * 2.5 + x) * 0.34);
      }
      pool(world, art.water, t);
      world.air.refract(world, t, [358, 293, 702, 392]);
      if (bath.drop) {
        const age = t - bath.drop.at;
        if (age >= 0 && age < 1.1) ripple(world, bath.drop.x, bath.drop.y, 6 + age * 34, 1 - age / 1.1);
      }
      for (const vent of vents) vapor(ctx, art.steam, t, ...vent);
      bathe(world, art.bathers, t, bath.pats);
      vapor(ctx, art.steam, t, 479, 382, 1, 0.24);
      vapor(ctx, art.steam, t, 594, 389, 2, 0.18);
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.bank, 0, 0);
      bamboo(world, t);
      ctx.restore();
    },
  };

  function transit(world, art, t) {
    const { ctx } = world;
    // Distant traffic follows the curved skyway below the transmission tower.
    for (let i = 0; i < 8; i++) {
      const p = 0.25 + 0.53 * ((t * (0.13 + 0.022 * (i % 3)) + i * 0.273) % 1);
      const x = 242 + 494 * p;
      const y = 140 + 45 * p + 180 * p * (1 - p);
      world.pixel(x - 6, y, 7, 1, '#ff3b9a', 0.73);
      world.pixel(x, y - 1, 2, 2, '#ffeccc');
    }
    ctx.drawImage(art.rail, 0, 250);
    const y = 215 + round(sin(t * 2.8));
    for (let x = round((t * 77 + 647) % 854) - 372; x < 800; x += 854) {
      ctx.drawImage(art.train, x, y);
      world.star(x + 337, y + 32, 2, '#cdffff', 0.85);
      for (let j = 0; j < 3; j++) {
        world.pixel(x + 59 + 91 * j, 263, 57, 1, '#81ffff', 0.74);
      }
    }
  }

  function broadcast(world, art, radio, t) {
    const { ctx } = world;
    const { program } = radio;
    const age = t - radio.changed;
    const color = ['#ff99ca', '#92fff5', '#ffda91'][program];
    ctx.globalAlpha = 0.91 + 0.09 * sin(4 * t);
    ctx.drawImage(art.beam, 486, 103);
    ctx.globalAlpha = 1;
    for (let i = 0; i < 24; i++) {
      const p = (i * 0.139 + t * 0.42) % 1;
      world.pixel(570 + sin(i * 19) * (8 + 42 * p), 269 - 72 * p, 1, 2, color, sin(p * PI));
    }
    const phase = program ? Math.floor(t * (program + 1)) % 2 : Number(t % 4.9 > 4.48);
    const y = 101 + round(sin(t * 1.52) * 3);
    if (!world.motion?.matches && age >= 0 && age < 0.37) {
      // A short, decaying horizontal displacement as the radio retunes.
      for (let j = 0; j < 136; j += 8) {
        const shift = round(11 * (1 - age / 0.37) * sin(36 * age + j));
        ctx.drawImage(art.shows, program * 168, phase * 136 + j, 168, 8, 486 + shift, y + j, 168, 8);
      }
    } else {
      ctx.drawImage(art.shows, program * 168, phase * 136, 168, 136, 486, y, 168, 136);
    }
    const scan = (t * 0.37) % 1;
    world.pixel(511, y + 17 + 98 * scan, 118, 1, color, 0.4 * sin(scan * PI));
    for (let j = 0; j < 13; j++) {
      const h = round(4 + 2 * sin(j * 0.93 + t * 5.7) + 2 * sin(j * 2.45 - t * 4));
      world.pixel(551 + 3 * j, 304 - h, 2, h, '#73ffeb');
      if (h >= 5) world.pixel(551 + 3 * j, 303 - h, 2, 1, color);
    }
    if (world.playing) {
      for (const x of [560, 578]) world.pixel(x + 2 * sin(t * 3), 319 + 2 * cos(t * 3), 1, 1, '#6e2652');
    }
  }

  bank.neon = {
    layers: 'sky towers rail train roof beam shows frame', focus: 570, mobile: 0.56,
    draw(world, art, t, dx, dy) {
      const { ctx } = world;
      const radio = world.neonRadio ??= { program: 0, changed: -Infinity };
      const tap = touch(world, radio, t, dx, dy);
      if (tap) {
        const { x, y } = tap;
        const projection = Math.abs(x - 570) < 84 && y > 105 && y < 231;
        const receiver = Math.abs(x - 570) < 74 && y > 264 && y < 350;
        const billboard = x > 672 && x < 730 && y > 94 && y < 226;
        if (projection || receiver || billboard) {
          radio.program = (radio.program + 1) % 3;
          radio.changed = tap.at;
        }
      }
      ctx.save();
      ctx.drawImage(art.sky, 0, 0);
      world.pixel(0, -80, 800, 560, '#0a0436', (world.night ?? 0) * 0.33);
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.towers, 0, 0);
      world.star(433, 38, 3, '#ffe8ec', 0.5 + 0.5 * sin(t * 3.3));
      world.star(400, 97, 1, '#aeffff', 0.5 + 0.5 * sin(t * 2));
      transit(world, art, t);
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.roof, 0, 0);
      world.pixel(481, 212, 3, 2, '#ffe3f2', Math.max(0, sin(t * 4)));
      world.pixel(686, 193 + (t * 13) % 17, 26, 1, '#ceffff', 0.37);
      broadcast(world, art, radio, t);
      ctx.drawImage(art.frame, -dx, -dy);
      ctx.restore();
    },
  };
})();
