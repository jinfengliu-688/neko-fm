/* Two little outposts. Coordinates, including the tap targets, are in the
   800 × 480 scene; all textures are the local cutouts from studio/cosmic.py. */
(() => {
  'use strict';

  const bank = globalThis.NekoWorlds ??= {};
  const { sin, cos, round, PI } = Math;
  const clamp = x => Math.max(0, Math.min(1, x));
  const ease = x => (1 - cos(PI * clamp(x))) / 2;
  const age = (t, at) => at == null ? Infinity : Math.max(0, t - at);

  function newTap(world, state, t) {
    const tap = world.lastTap;
    if (!tap || tap === state.last || tap.at > t) return null;
    state.last = tap;
    if (t - tap.at > 6) return null;
    // A stationary clock still gets a representative frame of the response.
    return world.motion?.matches ? { ...tap, at: t - 0.9 } : tap;
  }

  function halo(ctx, x, y, radius, color, opacity) {
    if (opacity < 0.01) return;
    const light = ctx.createRadialGradient(x, y, 0, x, y, radius);
    light.addColorStop(0, color);
    light.addColorStop(1, `${color}00`);
    ctx.fillStyle = light;
    ctx.globalAlpha = clamp(opacity);
    ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
    ctx.globalAlpha = 1;
  }

  function bubble(world, x, y, r, alpha) {
    const ink = '#8aefff';
    if (r > 1) {
      world.pixel(x - r, y - 1, 1, 3, ink, alpha);
      world.pixel(x + r, y - 1, 1, 3, ink, alpha);
      world.pixel(x - 1, y - r, 3, 1, ink, alpha);
      world.pixel(x - 1, y + r, 3, 1, ink, alpha * 0.7);
      if (r === 3) {
        for (const u of [-2, 2]) {
          world.pixel(x + u, y - 2, 1, 1, ink, alpha);
          world.pixel(x + u, y + 2, 1, 1, ink, alpha);
        }
      }
    }
    world.pixel(x - 1, y - r + 1, r > 1 ? 2 : 1, 1, '#efffff', alpha);
  }

  function bubbles(world, t, x, y, height, count) {
    for (let i = 0; i < count; i++) {
      const p = (i * 0.618 + t * (13 + i % 5) / height) % 1;
      const u = x + sin(i * 14.4 + t) * (4 + p * 7) + p * 8;
      bubble(world, u, y - p * height, i % 3 + 1, (1 - p) ** 0.62 * 0.88);
    }
  }

  function shoal(world, t, start, y, speed, count, color) {
    const x = (start + t * Math.abs(speed)) % 1020 - 110;
    const dir = Math.sign(speed);
    for (let i = 0; i < count; i++) {
      const u = (dir > 0 ? x : 800 - x) - dir * i * 7 + sin(i * 16 + t) * 6;
      const v = y + sin(i * 11) * (6 + i * 0.6) + 6 * cos(t * 0.8 - i * 0.37);
      const tail = sin(t * 6 + i * 2) > 0 ? 1 : 2;
      world.pixel(u - 3, v, 7, 1, color, 0.92);
      world.pixel(u - 2, v - 1, 4, 3, color, 0.84);
      world.pixel(u - dir * 4, v - tail, 1, tail * 2 + 1, color, 0.93);
      world.pixel(u + dir, v - 1, 2, 1, '#fff6b6', 0.75);
    }
  }

  function drawWhale(world, image, t, x, y, size, since) {
    const { ctx } = world;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size, size);
    // A travelling wave grows towards the flukes. Keep the eye and jaw rigid.
    const kick = since < 3 ? 38 * sin(6.4 * since) * (1 - since / 3) : 0;
    for (let u = 0; u < 174; u += 3) {
      const bend = (1 - u / 174) ** 1.65;
      const shift = round((sin(t * 1.23 + u * 0.013) * 17 + kick) * bend);
      ctx.drawImage(image, u, 0, 3, 151, u, shift, 3, 151);
    }
    ctx.drawImage(image, 174, 0, 154, 151, 174, 0, 154, 151);
    for (const [u, v] of [[181, 55], [203, 77], [233, 58], [251, 68], [286, 55]]) {
      const a = Math.max(0, sin(u + t * 1.8)) ** 7;
      world.star(u, v, 2, '#eeffff', a);
    }
    if (since < 2.7) {
      for (let i = 0; i < 33; i++) {
        const p = clamp((since - (i % 8) * 0.07) / 2.1);
        const u = 54 + cos(i * 4) * (34 + p * 77);
        const v = 58 + sin(i * 4) * (26 + p * 44) - p * 72;
        bubble(world, u, v, 1 + i % 3, sin(p * PI));
      }
      halo(ctx, 233, 57, 72, '#79edff', (1 - since / 2.7) * 0.32);
    }
    ctx.restore();
  }

  const bells = [
    [389, 214, 1.1, 0], [346, 176, 0.55, 1], [316, 211, 0.38, 0],
    [647, 197, 0.53, 0], [696, 174, 0.91, 1], [108, 143, 0.78, 1],
    [257, 294, 0.57, 1], [140, 114, 0.41, 0],
  ];

  function jellyfish(world, image, state, t, tap, portrait) {
    const { ctx } = world;
    bells.forEach(([baseX, baseY, scale, color], i) => {
      const wave = t * 1.1 + i * 4.3;
      const x = round(baseX + sin(wave * 0.43) * 7) + (i === 0 && portrait ? 67 : 0);
      const y = round(baseY + sin(wave * 0.66) * 8);
      if (tap && Math.abs(tap.x - x) < 15 + 19 * scale &&
          Math.abs(tap.y - y - 11 * scale) < 16 + 27 * scale) state.bells[i] = tap.at;
      const since = age(t, state.bells[i]);
      const flash = clamp(1 - since / 3);
      const tint = color ? '#62fcff' : '#ffa3ef';
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(scale, scale);
      const width = round(88 + 5 * sin(wave) + 11 * flash);
      ctx.drawImage(image, 88 * color, 0, 88, 40, -round(width / 2), -28, width, 40);
      for (let v = 40; v < 104; v += 4) {
        const sway = round((v - 40) * 0.12 * sin(wave * 1.6 - v * 0.084));
        ctx.drawImage(image, 88 * color, v, 88, 4, sway - 44, v - 28, 88, 4);
      }
      halo(ctx, 0, 0, 35 + 17 * flash, tint, 0.08 + 0.12 * (world.night || 0) + 0.72 * flash);
      if (flash) {
        for (let j = 0; j < 14; j++) {
          const r = 24 + (1 - flash) * (22 + (j % 4) * 9);
          world.star(r * sin(j * 2.7), r * cos(j * 2.7) - since * 12, j % 2, tint, flash);
        }
      }
      ctx.restore();
    });
  }

  function letter(world, image, x, y, angle, alpha, since) {
    const { ctx } = world;
    const open = since < 2.8;
    ctx.save();
    ctx.translate(round(x), round(y));
    halo(ctx, 0, 0, open ? 26 : 15, '#ffbd74', alpha * (open ? 0.72 : 0.38));
    if (open) {
      const p = since / 2.8;
      const u = sin(p * PI * 2) * 4;
      const v = -14 - 33 * p;
      for (const [ox, oy, w] of [[-4, 0, 3], [1, 0, 3], [-4, 1, 8], [-3, 3, 6], [-2, 5, 4], [-1, 6, 2]]) {
        world.pixel(u + ox, v + oy, w, 2, '#ff839f', (1 - p) * alpha);
      }
      world.star(u - 7, v, 1, '#ffe893', (1 - p) * alpha);
      const stretch = 1 + 0.35 * sin(p * PI);
      ctx.scale(stretch, stretch);
    }
    ctx.rotate(angle);
    ctx.globalAlpha = alpha;
    ctx.drawImage(image, open ? 24 : 0, 0, 24, 24, -12, -15, 24, 24);
    ctx.restore();
  }

  const mailRoutes = [
    [463, 493, 183, 90, 19, 0.51], [326, 326, 136, 159, 27, 0.79], [687, 647, 167, 107, 23, 0.63],
  ];

  function incomingMail(t, portrait) {
    return mailRoutes.map(([base, mobile, top, length, period, phase], i) => {
      const p = (phase + t / period) % 1;
      const x = (portrait ? mobile : base) + 11 * sin(p * 10 + i);
      const y = top + length * p + 3 * cos(t * 1.04 + i);
      return { x, y, alpha: clamp(Math.min(p, 1 - p) * 7) };
    });
  }

  const atMailbox = (x, y) => x > 465 && x < 506 && y > 283 && y < 352;

  bank.ocean = {
    layers: 'sky whale jelly post mail reef',
    focus: 565,
    mobile: 0.56,
    tap(world, x, y) {
      if (atMailbox(x + round(world.pointer.x * 2), y + round(world.pointer.y * 2))) world.emit('mail');
    },
    draw(world, art, t, dx, dy) {
      const { ctx } = world;
      const state = world.cosmicOcean ??= { bells: [], letters: [] };
      const portrait = world.y < 0;
      // Leave room for the tip of the tail on narrow portrait crops.
      const left = portrait ? Math.max(338, (world.x ?? 431) + 6) : 338;
      const size = (666 - left) / 328;
      const x = round(left + sin(t * 0.14) * (portrait ? 5 : 11));
      const y = round(56 + (1 - size) * 148 + sin(t * 0.49) * 5);
      const mail = incomingMail(t, portrait);
      const event = newTap(world, state, t);
      let tap = event && { x: event.x + dx, y: event.y + dy, at: event.at };
      if (tap) {
        const index = mail.findIndex(m => m.alpha > 0.1 && Math.hypot(tap.x - m.x, tap.y - m.y) < 18);
        const u = (tap.x - x) / size, v = (tap.y - y) / size;
        if (index >= 0) {
          state.letters[index] = tap.at;
          tap = null;
        } else if (((u - 217) / 118) ** 2 + ((v - 78) / 49) ** 2 < 1 ||
            (u > -6 && u < 143 && v > -15 && v < 101) ||
            (u > 119 && u < 224 && v > 88 && v < 149)) {
          state.kick = tap.at;
          tap = null;
        }
      }
      ctx.save();
      ctx.drawImage(art.sky, 0, 0);
      // Extend the actual water column into the portrait header, so there
      // is only one surface instead of two sets of reflected wavelets.
      const surface = portrait ? world.y : 0;
      if (portrait) {
        ctx.drawImage(art.sky, 0, 0, 800, 145, 0, surface, 800, 145 - surface);
        for (let v = surface; v < 121; v += 3) {
          world.pixel(0, v, 800, 3, '#07174c', 0.38 * clamp((121 - v) / 129));
        }
      }
      for (let i = 0; i < 54; i++) {
        const brightness = Math.max(0, sin(t * 1.13 + i * 1.46)) ** 3;
        world.pixel((i * 107) % 800 + 6 * sin(t + i), surface + (i * 13) % 45, 3 + i % 12, 1,
          '#daffff', brightness * 0.57);
      }
      shoal(world, t, 590, 76, -11, 13, '#24789c');
      shoal(world, t, 522, 253, 13, 11, '#ffa66c');
      shoal(world, t, 181, 211, -15, 9, '#4ed4df');
      ctx.translate(-dx, -dy);
      bubbles(world, t, 418, 302, 183, 16);
      bubbles(world, t + 3, 616, 203, 116, 15);
      bubbles(world, t, 690, 274, 128, 10);
      bubbles(world, t + 4, 252, 325, 176, 14);
      drawWhale(world, art.whale, t, x, y, size, age(t, state.kick));
      ctx.drawImage(art.post, 0, 0);
      jellyfish(world, art.jelly, state, t, tap, portrait);
      mail.forEach((m, i) => {
        const tilt = sin(t * 0.8 + i * 4 - 1) * 0.34;
        letter(world, art.mail, m.x, m.y, tilt, m.alpha, age(t, state.letters[i]));
      });
      if (tap && (atMailbox(tap.x, tap.y) ||
          (tap.x > 501 && tap.x < 643 && tap.y > 217 && tap.y < 344))) state.post = tap.at;
      const since = age(t, state.post);
      const radiance = 0.2 + 0.06 * sin(t * 2) + 0.16 * (world.night || 0) + 0.4 * clamp(1 - since / 3);
      for (const u of [518, 582]) halo(ctx, u, 298, 29, '#ffcc55', radiance);
      halo(ctx, 550, 254, 23, '#fff18f', radiance);
      for (let i = 0; i < 4; i++) {
        const p = (since - i * 0.38) / 3;
        if (p < 0 || p > 1) continue;
        const u = 486 + (i % 2 ? 1 : -1) * (33 + 7 * i) * p;
        letter(world, art.mail, u, 305 - p * 123, sin(t * 2 + i) * 0.32,
          clamp((1 - p) * 4), p < 0.4 ? Infinity : 3 * p - 1.2);
      }
      ctx.drawImage(art.reef, -dx, -dy);
      world.motes(t, 54, '#8ffbef', 166);
      ctx.restore();
    },
  };

  // The globe is an orthographic 16 × 16 atlas. Integrate a tap as a smooth
  // extra quarter turn so the land never jumps back after the signal fades.
  function extraTurn(t, at) {
    return at == null ? 0 : 64 * ease((t - at) / 5);
  }

  function earth(world, image, t, state) {
    const { ctx } = world;
    const phase = t * 2.75 + state.offset + extraTurn(t, state.orbit);
    const frame = Math.floor(phase) % 256;
    const signal = clamp(1 - age(t, state.orbit) / 5);
    const angle = phase * PI / 55 + 2.7;
    const x = round(548 + 88 * cos(angle));
    const y = round(136 + 37 * sin(angle) - 25 * cos(angle));
    function satellite() {
      for (let i = 1; i < 39; i++) {
        const q = angle - i * 0.017;
        world.pixel(548 + 88 * cos(q), 136 + 37 * sin(q) - 25 * cos(q),
          1, 1, '#9eeeff', signal * (1 - i / 39));
      }
      world.pixel(x - 7, y, 15, 1, '#e1e6f6');
      for (const u of [-7, 3]) {
        world.pixel(x + u, y - 2, 5, 5, '#80c8fb');
        world.pixel(x + u, y - 1, 5, 3, '#2c5399');
        world.pixel(x + u + 2, y - 1, 1, 3, '#6b92d9');
      }
      world.pixel(x - 1, y - 2, 3, 5, '#ffb475');
      world.pixel(x - 1, y - 2, 3, 2, '#fff6cf');
      world.star(x, y - 3, 1, '#ffffe7', Math.max(0, sin(t * 3)) ** 8);
    }
    if (sin(angle) < 0) satellite();
    ctx.drawImage(image, (frame % 16) * 120, Math.floor(frame / 16) * 120, 120, 120, 488, 76, 120, 120);
    if (sin(angle) >= 0) satellite();
    halo(ctx, 507, 105, 30, '#81ecff', 0.1 + signal * 0.3);
    for (let i = 0; i < 4; i++) {
      const p = (age(t, state.orbit) - i * 0.47) / 2.3;
      if (p < 0 || p > 1) continue;
      const r = 6 + p * 55;
      for (let j = -16; j <= 16; j++) {
        const a = j * 0.04 + 0.48;
        world.pixel(625 - r * cos(a), 160 - r * sin(a), 2, 1, '#a6f9ff', (1 - p) * 0.68);
      }
    }
  }

  function lights(world, state, t) {
    const { ctx } = world;
    const color = ['#ffc454', '#50faff', '#ff77bd'][state.color];
    const flash = clamp(1 - age(t, state.light) / 4);
    const night = world.night || 0;
    const blink = Math.max(0, sin(t * 3.5)) ** 6;
    world.pixel(682, 128, 3, 3, '#ffecd2', blink);
    halo(ctx, 683, 130, 13, '#ff4067', blink * 0.67);
    halo(ctx, 451, 219, 27, color, 0.13 + flash * 0.45);
    halo(ctx, 629, 274, 19, color, 0.13 + 0.12 * sin(t * 2.2) + flash * 0.22);
    halo(ctx, 675, 284, 23, '#5bb6ff', 0.12 + 0.08 * cos(t * 2) + 0.14 * night);
    for (const x of [519, 578, 636]) {
      halo(ctx, x, 253, 42, color, 0.17 + night * 0.14 + flash * 0.32);
    }
    if (state.color || flash) {
      for (const y of [212, 240]) world.pixel(487, y, 185, 2, color, 0.93);
      world.pixel(432, 237, 39, 3, color, 0.9);
      for (let i = 0; i < 28; i++) {
        const a = 0.45 + 0.55 * sin(i * 0.71 - t * 5);
        world.pixel(489 + i * 6.6, 245, 3, 2, color, clamp(a));
      }
    }
    const p = age(t, state.can) / 2.25;
    if (p < 1) {
      const x = round(675 - 28 * p);
      const y = round(316 + 25 * ease(p * 4) - 7 * Math.abs(sin(PI * p * 3)) * (1 - p));
      halo(ctx, x, y, 17, '#fff7a7', 0.67 * (1 - p));
      world.pixel(x - 3, y - 5, 6, 10, '#aefcff', 1 - p);
      world.pixel(x - 3, y - 3, 6, 6, '#ec3653', 1 - p);
      world.star(x + 5, y - 6, 1, '#ffe775', 1 - p);
    }
  }

  function delivery(world, art, state, t) {
    const { ctx } = world;
    const ride = age(t, state.ride);
    const door = age(t, state.door);
    const opened = Math.max(ease(door / 0.55) - ease((door - 3.3) / 0.65),
      ease((ride - 1.22) / 0.58) - ease((ride - 3.76) / 0.64));
    const gap = round(opened * 18);
    ctx.drawImage(art.doors, 0, 0, 20, 66, 558 - gap, 259, 20, 66);
    ctx.drawImage(art.doors, 20, 0, 20, 66, 578 + gap, 259, 20, 66);
    world.pixel(576, 254, 4, 2, '#77ffb7', 0.24 + opened * 0.76);
    halo(ctx, 578, 308, 46, '#ffdd73', opened * 0.63);
    halo(ctx, 578, 346, 42, '#ffb455', opened * 0.44);
    ctx.drawImage(art.van, 352, 262);
    const flash = ride < 5.6 ? (sin(t * 12) + 1) / 2 : 0;
    halo(ctx, 464, 286, 13, '#ff6422', flash * 0.82);
    halo(ctx, 487, 318, 20, '#ffe799', flash * 0.71 + 0.14);
    world.pixel(462, 285, 6, 3, '#fff8b4', flash);
    // The dolly rolls up to the open doors, hands off its parcel and returns.
    const p = ease(ride / 2.2) - ease((ride - 3.2) / 2.2);
    const x = round(505 + p * 73);
    const y = round(347 + 6 * sin(p * PI) - 24 * ease((p - 0.7) / 0.3));
    world.pixel(x - 12, y - 1, 24, 2, '#361e41', 0.68);
    ctx.drawImage(art.bot, 0, 12, 20, 12, x - 10, y - 12, 20, 12);
    const transfer = ease((ride - 2.17) / 0.71);
    const reload = ease((ride - 5.31) / 0.37);
    ctx.globalAlpha = 1 - transfer + reload;
    ctx.drawImage(art.bot, 0, 0, 20, 12, x - 10, y - 24 - round((transfer - reload) * 16), 20, 12);
    ctx.globalAlpha = 1;
    if (ride > 2.25 && ride < 3.8) {
      world.star(578, 281, 3, '#fffbd2', sin((ride - 2.25) * PI / 1.55));
    }
  }

  bank.moon = {
    layers: 'sky earth ground shop doors van bot rocks',
    focus: 565,
    mobile: 0.56,
    draw(world, art, t, dx, dy) {
      const { ctx } = world;
      const state = world.cosmicMoon ??= { color: 0, offset: 0 };
      const tap = newTap(world, state, t);
      if (tap) {
        const x = tap.x + 2 * dx, y = tap.y + 2 * dy;
        if (Math.hypot(tap.x - 548, tap.y - 136) < 69 ||
            (x > 610 && x < 706 && y > 120 && y < 205)) {
          state.offset += extraTurn(tap.at, state.orbit);
          state.orbit = tap.at;
        } else if (x > 366 && x < 524 && y > 267 && y < 359) {
          state.ride = tap.at;
        } else if (x > 542 && x < 614 && y > 247 && y < 351) {
          state.door = tap.at;
        } else if (x > 655 && x < 700 && y > 258 && y < 332) {
          state.can = tap.at;
        } else if (x > 423 && x < 730 && y > 191 && y < 341) {
          state.color = (state.color + 1) % 3;
          state.light = tap.at;
        }
      }
      ctx.save();
      ctx.drawImage(art.sky, 0, 0);
      world.starlight(t, 219);
      earth(world, art.earth, t, state);
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.ground, 0, 0);
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.shop, 0, 0);
      lights(world, state, t);
      delivery(world, art, state, t);
      ctx.drawImage(art.rocks, -dx, -dy);
      ctx.restore();
    },
  };
})();
