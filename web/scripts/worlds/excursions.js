/* Details that live in scene coordinates, shared by the desktop and phone crops. */
const Excursions = (() => {
  const { sin, cos, floor, round, abs, min, max } = Math;
  const clamp = x => min(1, max(0, x));
  const near = (p, x, y, distance) => Math.hypot(p.x - x, p.y - y) <= distance;
  const flowers = [[312, 345], [418, 343], [484, 336], [561, 361], [651, 317], [718, 294]];

  function tap(w, point) {
    if (w.name === 'camp' && near(point, 512, 340, 38)) {
      w.fire = min(1, w.fire + 0.48);
      w.emit('fire');
    }
    if (w.name === 'cafe' && (near(point, 526, 334, 30) || near(point, 508, 155, 25) || near(point, 703, 155, 25))) {
      w.brewed = w.time;
    }
    if (w.name === 'meadow') {
      const index = flowers.findIndex(([x, y]) => near(point, x, y, 26));
      if (index >= 0) w.blown[index] = w.time;
    }
  }

  function campSky(w, art, t) {
    const { ctx } = w;
    // Rotate slowly around the pole. The moon and terrain stay put.
    ctx.drawImage(art.sky, 0, 0);
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, -80, 800, 290);
    ctx.clip();
    ctx.translate(541, 95);
    ctx.rotate(t * 0.009 + w.seed);
    for (let i = 0; i < 452; i++) {
      const [x, y, r] = w.seeds[i];
      w.pixel(1100 * x - 550, 760 * y - 380, 1, 1, '#e1f6ff', 0.54 + 0.36 * sin(t * r + i));
    }
    ctx.restore();
    w.starlight(t, 205);
    ctx.save();
    ctx.translate(-1, -1);
    for (const path of w.skyBook) {
      const area = path.map(({ u, v }) => [w.x + u * w.canvas.width, w.y + v * w.canvas.height]);
      ctx.strokeStyle = '#fff3b98c';
      ctx.lineWidth = 0.65;
      ctx.beginPath();
      for (const [x, y] of area) {
        ctx.lineTo(x, y);
        w.star(x, y, 1, '#ffe8a3', 0.84 + 0.15 * sin(x + t));
      }
      ctx.stroke();
    }
    ctx.restore();
    if (!w.air.lens?.gl) {
      for (let i = 0; i < 178; i++) {
        const x = 252 + i * 3;
        const y = 184 - i * 0.76 + 17 * sin(t * 0.46 + i / 13);
        const curtain = ctx.createLinearGradient(0, y - 72, 0, y);
        curtain.addColorStop(0, '#2beaf900');
        curtain.addColorStop(1, `rgba(59,255,231,${0.078 + 0.04 * sin(i + t)})`);
        ctx.fillStyle = curtain;
        ctx.fillRect(x, y - 72, 3, 73);
      }
    }
  }

  function bistro(w, t) {
    const { ctx } = w;
    const ink = '#141432';
    // A café table in front of the shop. Steam curls when the cup is touched.
    ctx.save();
    ctx.translate(526, 348);
    w.pixel(-2, -4, 5, 23, ink);
    w.pixel(-12, 17, 25, 3, ink);
    w.pixel(-24, -4, 48, 5, ink);
    w.pixel(-24, -5, 48, 2, '#df644f');
    w.pixel(-15, -7, 30, 2, '#ffce96');
    w.pixel(-11, -20, 21, 12, '#ffe4a9');
    w.pixel(-8, -9, 15, 2, '#ff9962');
    w.pixel(-11, -20, 21, 2, '#ffe8d2');
    w.pixel(-8, -19, 15, 2, '#682039');
    w.pixel(10, -18, 6, 2, '#ffdcac');
    w.pixel(15, -17, 2, 5, '#ffdcac');
    w.pixel(10, -12, 6, 2, '#ffdcac');
    w.pixel(-10, -15, 3, 7, '#cf754c');
    w.pixel(-2, -15, 2, 3, '#d33a49');
    w.pixel(1, -15, 2, 3, '#d33a49');
    w.pixel(-1, -14, 3, 4, '#d33a49');
    const heat = clamp(1 - (t - w.brewed) / 6);
    for (let i = -1; i < 2; i++) {
      for (let j = 0; j < 35; j++) {
        const fade = clamp(1 - j / (13 + heat * 24));
        const x = i * 6 + 2 * sin(t * 2 + i + j * 0.24) + 0.1 * j;
        w.pixel(x, -23 - j, 2, 2, '#ffe1c4', (0.16 + 0.52 * heat) * fade);
      }
    }
    ctx.restore();
    const phase = (t + 4) % 32;
    if (phase < 8) return;
    const ride = floor((t + 4) / 32) % 2;
    const progress = (phase - 8) / (ride ? 12 : 23);
    const x = round(ride ? progress * 900 - 45 : 845 - progress * 900);
    ctx.save();
    ctx.translate(x, 368 + round(sin(t * 6)));
    if (ride) {
      ctx.lineWidth = 2;
      ctx.strokeStyle = ink;
      for (const u of [-13, 13]) {
        ctx.beginPath();
        ctx.arc(u, -8, 9, 0, 2 * Math.PI);
        ctx.stroke();
      }
      ctx.beginPath();
      ctx.moveTo(-13, -9);
      ctx.lineTo(-5, -20);
      ctx.lineTo(7, -20);
      ctx.lineTo(13, -9);
      ctx.moveTo(-13, -9);
      ctx.lineTo(0, -8);
      ctx.lineTo(9, -24);
      ctx.stroke();
      w.pixel(15, -20, 3, 2, '#fff7a2');
    }
    const y = ride ? -47 : -39;
    w.pixel(-5, y, 9, 10, ink);
    w.pixel(-7, y + 10, 13, 19, ink);
    w.pixel(-8, y + 11, 2, 14, '#bd5270');
    if (!ride) {
      w.pixel(5, -57, 1, 38, ink);
      for (let j = 0; j < 13; j++) {
        const half = round(Math.sqrt(1 - ((13 - j) / 13) ** 2) * 21);
        w.pixel(4 - half, j - 51, half * 2, 1, '#aa3060');
        w.pixel(4 - half, j - 51, half, 1, '#ee4566');
      }
      w.pixel(-15, -38, 39, 2, ink);
    }
    for (const sign of [-1, 1]) {
      for (let j = 0; j < 11; j++) {
        const step = sign * j * 0.53 * sin(t * (ride ? 9 : 5));
        w.pixel(step - 2, y + 29 + j, 4, 2, ink);
      }
    }
    ctx.restore();
  }

  function field(w, t) {
    const { ctx, cursor } = w;
    // A drifting strip of cloud shadow travels across the pasture.
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 284, 800, 131);
    ctx.clip();
    const x = (t * 10 + 321) % 1300 - 250;
    const cloud = ctx.createLinearGradient(x - 175, 0, x + 175, 0);
    cloud.addColorStop(0, '#16265700');
    cloud.addColorStop(0.51, '#16265749');
    cloud.addColorStop(1, '#16265700');
    ctx.fillStyle = cloud;
    ctx.fillRect(0, 285, 800, 140);
    ctx.restore();

    if (cursor && !w.motion.matches) {
      const goal = max(293, min(719, cursor.x));
      w.flock += max(-1.35, min(1.35, (goal - w.flock) * 0.046));
    }
    const side = (cursor?.x ?? 0) < w.flock ? -1 : 1;
    for (let i = 0; i < 3; i++) {
      const u = round(w.flock + i * 25);
      const v = 336 - floor((u - 405) * 0.09 + i * 2 + sin(i * 24 + t * 5));
      w.pixel(u - 5, v, 2, 6, '#3b3247');
      w.pixel(u + 3, v, 2, 7, '#3b3247');
      w.pixel(u - 7, v - 4, 15, 7, '#fce2aa');
      w.pixel(u - 5, v - 7, 10, 8, '#fffeec');
      w.pixel(u - 8, v - 4, 16, 3, '#ffffe2');
      w.pixel(u + side * 7 - 2, v - 4, 5, 6, '#47334c');
      w.pixel(u + side * 8, v - 3, 1, 1, '#fff4c5');
    }
  }

  function grass(w, t) {
    const { cursor, ctx } = w;
    const wind = (x, y) => {
      if (!cursor || w.motion.matches) return 0;
      const d = Math.hypot(x - cursor.x, y - cursor.y);
      return Math.sign(x - cursor.x) * 18 * clamp(1 - d / 70) * clamp(1 - (t - cursor.at) / 1.62);
    };
    for (let i = 0; i < 380; i++) {
      const [r, a, b] = w.seeds[i];
      const x = r * 800;
      const y = 392 - abs(462 - x) * 0.226 + a * 42;
      const bend = wind(x, y) + sin(t * 1.35 + a * 14) * 3;
      const h = 5 + b * 18;
      ctx.strokeStyle = ['#183854', '#22614b', '#509947', '#1a7855'][i % 4];
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.quadraticCurveTo(x, y - h / 2, x + bend, y - h + abs(bend) / 3);
      ctx.stroke();
      if (i % 7 === 0) w.pixel(x + bend, y - h + abs(bend) / 3, 3, 2, '#ffed89');
    }
    flowers.forEach(([x, y], index) => {
      const seconds = t - (w.blown[index] ?? -100);
      const u = x + wind(x, y) * 0.53 + 2 * sin(t + index);
      ctx.strokeStyle = '#4e7839';
      ctx.beginPath();
      ctx.moveTo(x, y + 38);
      ctx.lineTo(u, y);
      ctx.stroke();
      w.pixel(u - 2, y, 5, 3, '#fcbc46');
      for (let i = 0; i < 25; i++) {
        const [r, a, b] = w.seeds[i + 100];
        const h = seconds < 7 ? seconds : 0;
        const px = u + sin(i * 2.4) * 8 * r + h * (9 + 30 * a);
        const py = y + cos(i * 2.4) * 8 * r - h * (4 + b * 19) + sin(h * 3 + r) * h;
        const alpha = min(1, (7 - h) * 0.65);
        w.pixel(px - 1, py, 3, 1, '#fffbe9', alpha);
        w.pixel(px, py - 1, 1, 3, '#fffbe9', alpha);
      }
    });
  }

  function ride(w, art, t, dx, dy) {
    const { trip, ctx, rideArt } = w;
    const index = trip?.index || 0;
    if (!index || !rideArt) {
      CoastalSky.draw(w, art, t, dx, dy);
    } else {
      const picture = rideArt[['', 'fields', 'valley', 'tunnel', 'town'][index]];
      if (index === 3) {
        const offset = floor(w.tripClock * 112) % 800;
        for (const x of [offset - 800, offset]) ctx.drawImage(picture, x, -76, 800, 556);
      } else {
        if (w.y < 0) {
          ctx.save();
          ctx.scale(1, -1);
          ctx.drawImage(picture, 0, 0);
          ctx.restore();
        }
        ctx.drawImage(picture, 0, 0);
        if (index === 1) w.gulls(t * 0.67, 142);
        if (index === 2 || index === 4) w.starlight(t, 133);
        if (index === 2) w.water(t, 280, '#ffda8f');
      }
    }
    if (index !== 3) ctx.drawImage(art.line, -dx, -dy);
    if (trip) {
      const time = w.tripClock;
      const advance = trip.progress >= 0.94 ? (trip.progress - 0.94) / 0.06 : 0;
      const head = w.trainStart - round(5 * sin(time * 0.17) + advance * 104);
      ctx.drawImage(art.train, head, 260 - dy);
      const scroll = trip.progress === 1 ? 0 : floor(time * 75) % 100;
      for (const x of [scroll - 800, scroll]) ctx.drawImage(art.bridge, x, 330 - dy);
      if (index !== 3) ctx.drawImage(art.grass, -2 * dx, -2 * dy);
      return;
    }
    const trainX = round(w.trainStart - w.travel) - dx;
    ctx.drawImage(art.train, trainX, 260 - dy);
    for (const offset of [8, 33]) {
      w.pixel(trainX + offset - 5, 316 - dy, 11, 1, '#ffcb67', 0.46 + 0.28 * sin(t * 2));
    }
    ctx.drawImage(art.bridge, -dx, 330 - dy);
    if (w.y >= 0) ctx.drawImage(art.pole, -2 * dx, -2 * dy);
    ctx.drawImage(art.grass, -round(w.pointer.x * 6), -2 * dy);
    w.motes(t, 58, '#ffdb7f', 274);
  }
  return { tap, campSky, bistro, field, grass, ride };
})();
