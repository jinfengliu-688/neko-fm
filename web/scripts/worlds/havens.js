/* Two more rooms for PixelWorld. All times, including taps, are in scene seconds. */
(() => {
  const bank = globalThis.NekoWorlds ??= {};
  const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
  const turn = Math.PI * 2;

  function pressed(world, state, t) {
    const tap = world.lastTap;
    if (!tap || tap.at > t) return null;
    // With reduced motion the scene clock may not advance between two taps.
    if (tap.at === state.seen && (tap === state.tap || !world.motion?.matches)) return null;
    state.tap = tap;
    state.seen = tap.at;
    return t - tap.at < 0.6 ? tap : null;
  }

  function halo(ctx, x, y, radius, color, opacity) {
    const light = ctx.createRadialGradient(x, y, 0, x, y, radius);
    light.addColorStop(0, color);
    light.addColorStop(1, `${color}00`);
    ctx.globalAlpha = opacity;
    ctx.fillStyle = light;
    ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
    ctx.globalAlpha = 1;
  }

  const books = [[563, 281, 64, 0], [390, 221, 52, -0.27], [697, 269, 44, 0.24]];
  const flames = [
    [540, 212], [546, 218], [584, 215], [609, 216], [452, 299], [459, 305], [659, 303],
    [516, 305], [524, 299], [531, 308], [541, 306], [585, 304], [594, 299], [601, 307],
  ];

  function folio(world, art, t, book, flight, fromShelf = false) {
    const { ctx } = world;
    let [x, y, size, angle] = book;
    const phase = t * 1.42 + x;
    const lift = Math.sin(Math.PI * flight);
    const wave = Math.sin(turn * flight);
    const drift = x < 565 ? 1 : -1;
    x += Math.cos(phase * 0.6) * (size === 64 ? 1 : 6) + drift * wave * 43;
    y += Math.sin(phase) * 4 - lift * 67;
    size = Math.round(size + lift * 21);
    angle += Math.sin(phase * 0.8) * 0.08 + wave * 0.33;
    const beat = (phase * 0.14) % 1;
    let frame = beat < 0.75 ? 4 : 5 + Math.floor((beat - 0.75) * 16);
    if (flight > 0) {
      frame = flight < 0.1 ? Math.floor(flight * 40) : 4 + Math.floor(flight * 30) % 5;
    }
    ctx.save();
    ctx.translate(Math.round(x), Math.round(y));
    ctx.rotate(angle);
    halo(ctx, 0, 0, size * 0.72, '#ffce43', 0.35 + lift * 0.34);
    if (fromShelf) ctx.globalAlpha = Math.min(1, (1 - flight) * 5);
    // Nine 64 × 48 cels: closed cover, opening boards, then turning pages.
    ctx.drawImage(art.folio, frame * 64, 0, 64, 48,
      -Math.round(size / 2), -Math.round(size * 0.375), size, Math.round(size * 0.75));
    ctx.restore();
    for (let i = 0; i < 9 + 18 * lift; i++) {
      const p = (t * 0.66 + i * 0.382) % 1;
      const u = x + Math.cos(i * 23 + p) * (16 + p * 12) - wave * p * 26;
      world.star(u, y - 3 - p * (38 + lift * 35), i % 3 ? 0 : 1, '#fff499', 1 - p);
    }
  }

  function fireflies(world, art, t, night) {
    const { ctx } = world;
    for (let i = 0; i < 96; i++) {
      const u = Math.round(i * 233 % 793 + Math.sin(t * 0.38 + i * 31) * 12);
      const v = Math.round(59 + i * 173 % 380 + Math.cos(t * 0.67 + i * 7) * 15);
      if (u > 441 && u < 682 && v > 115 && v < 327) continue;
      const light = (0.54 + 0.46 * Math.cos(t * (1 + i % 3 * 0.37) + i)) ** 2;
      if (light < 0.06) continue;
      ctx.globalAlpha = light;
      ctx.drawImage(art.firefly, u - 16, v - 16);
      world.pixel(u, v, i % 3 ? 1 : 2, 2, '#ffffa0', Math.min(1, light + 0.24 * night));
    }
  }

  bank.library = {
    layers: 'sky oak ferns canopy folio firefly',
    focus: 565,
    mobile: 0.56,
    draw(world, art, t, dx, dy) {
      const { ctx, night = 0 } = world;
      const state = world.havenLibrary ??= {};
      const tap = pressed(world, state, t);
      if (tap && tap.x > 343 && tap.x < 744 && tap.y > 84 && tap.y < 354) {
        const x = tap.x + dx;
        const y = tap.y + dy;
        state.index = books.findIndex(([u, v]) => Math.hypot(u - x, v - y) < 36);
        state.source = [x, y, 48, 0];
        state.at = tap.at;
      }
      const age = t - (state.at ?? -10);
      const flight = age >= 0 && age < 3.2 ? (world.motion?.matches ? 0.27 : (age + 0.01) / 3.21) : 0;
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(art.sky, 0, 0);
      for (let i = 0; i < 42; i++) {
        const glint = Math.max(0, Math.cos(t * 2 + i * 3.1));
        world.pixel(302 + i * 43 % 117, 314 + i * 13 % 87, 1 + i % 6, 1, '#fff1a6', glint * 0.66);
      }
      ctx.save();
      ctx.translate(-dx, -dy);
      ctx.drawImage(art.oak, 0, 0);
      halo(ctx, 563, 166, 55, '#ffb62c', 0.09 + night * 0.25 + 0.045 * Math.sin(t * 1.8));
      for (const [x, y] of flames) {
        const flicker = Math.sin(t * 8.1 + x) * Math.cos(t * 5.2 + y);
        const tip = Math.round(4 + flicker * 2);
        world.pixel(x, y - tip, 1, tip + 1, '#ffec5b', 0.96);
        world.pixel(x + Math.round(flicker), y - tip, 1, 3, '#ffffd8', 0.92);
        halo(ctx, x, y, 10 + tip, '#ffbd29', 0.33 + 0.13 * flicker + night * 0.12);
      }
      books.forEach((book, i) => folio(world, art, t, book, state.index === i ? flight : 0));
      if (flight && state.index === -1) folio(world, art, t, state.source, flight, true);
      ctx.restore();
      ctx.drawImage(art.ferns, -2 * dx, -2 * dy);
      if (world.y < 0) ctx.drawImage(art.canopy, -2 * dx, -96 - 2 * dy);
      world.motes(t, 54, '#fff4a0', 235);
      fireflies(world, art, t, night);
      ctx.restore();
    },
  };

  function mailFlight(world, art, state, t) {
    // The regular crossing passes the window once every 38 seconds. A tap
    // brings it immediately into view, including inside the portrait crop.
    const elapsed = t - state.departure;
    const manual = elapsed < 38 && state.route;
    const x = Math.round((manual ? state.route.x : 258) + (elapsed % 38) * 26);
    if (x > 758) return;
    const y = Math.round((manual ? state.route.y : 116) + Math.sin(elapsed * 0.86) * 4);
    for (let i = 0; i < 26; i++) {
      const p = (t * 0.73 + i * 0.618) % 1;
      const u = x + 4 - p * 68;
      const v = y + 21 + Math.sin(i + p * 6) * (2 + p * 7);
      world.star(u, v, i % 7 ? 0 : 1, '#fff9d7', (1 - p) * 0.95);
    }
    const blade = Math.round(2 + 7 * Math.abs(Math.sin(t * 15)));
    world.pixel(x + 4, y + 20 - blade, 1, blade * 2, '#793360');
    world.ctx.drawImage(art.ship, x, y);
    world.pixel(x + 46, y + 1, 1, 1, '#fff8a7', 0.58 + 0.42 * Math.sin(5 * t));
  }

  bank.bedroom = {
    layers: 'sky clouds ship room ceiling chime desk lamp bed',
    focus: 565,
    mobile: 0.56,
    draw(world, art, t, dx, dy) {
      const { ctx, night = 0 } = world;
      const state = world.havenBedroom ??= { lit: true, departure: t - 8 };
      const tap = pressed(world, state, t);
      if (tap) {
        if (tap.x >= 441 && tap.x <= 543 && tap.y >= 191 && tap.y <= 305) {
          state.lit = !state.lit;
        } else if (tap.x > 324 && tap.x < 747 && tap.y > 26 && tap.y < 266) {
          state.departure = tap.at;
          state.route = { x: clamp(tap.x - 91, 394, 560), y: clamp(tap.y - 23, 86, 144) };
        }
      }
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(art.sky, 0, 0);
      world.starlight(t, 161);
      mailFlight(world, art, state, t);
      ctx.drawImage(art.clouds, Math.round(Math.sin(t * 0.095) * 12) - dx, -dy);
      if (world.y < 0) ctx.drawImage(art.ceiling, -dx, -96 - dy);
      ctx.drawImage(art.room, -dx, -dy);
      ctx.save();
      ctx.translate(419 - dx, 75 - dy);
      const gust = t - state.departure;
      ctx.rotate(Math.sin(t * 1.21) * 0.055 + Math.sin(gust * 6) * Math.exp(-gust * 0.8) * 0.21);
      ctx.drawImage(art.chime, -17, 0);
      ctx.restore();
      ctx.translate(-2 * dx, -2 * dy);
      ctx.drawImage(art.desk, 0, 0);
      if (state.lit) {
        ctx.drawImage(art.lamp, 0, 0);
        halo(ctx, 475, 235, 41, '#ffcb55', 0.10 + night * 0.2 + 0.04 * Math.cos(t * 2));
      } else {
        world.pixel(513, 280, 2, 2, '#ffe29c', 0.67 + Math.cos(t * 2) * 0.32);
      }
      // Heat from the tea twists into two thin, fading ribbons.
      for (let i = 0; i < 33; i++) {
        const p = (i / 33 + t * 0.42) % 1;
        const x = 436 + i % 2 * 6 + Math.sin(t * 2 + p * 10) * (1 + p * 4);
        world.pixel(x, 261 - p * 31, 2, 2, '#fff1d8', (1 - p) * 0.56);
      }
      if (world.playing) {
        for (let i = 0; i < 22; i++) {
          const h = Math.round(2 + 8 * Math.abs(Math.sin(t * 3 + i * 0.7)));
          world.pixel(340 + i * 3, 254 - h, 2, h, '#fff4bb', 0.82);
        }
      }
      ctx.drawImage(art.bed, 0, 0);
      world.motes(t * 0.62, 28, '#fff4ce', 184);
      ctx.restore();
    },
  };
})();
