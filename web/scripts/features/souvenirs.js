(() => {
  'use strict';

  const formats = {
    wall: ['4K 壁纸', '下载 4K 壁纸', '<rect x="2" y="4" width="20" height="16" rx="3"/><circle cx="16.5" cy="9" r="1.5"/><path d="m3 17 6-6 5 5 3-3 5 5"/>'],
    gif: ['动态壁纸', '录制循环 GIF', '<path d="M20.5 10a8.6 8.6 0 0 0-15-3L3 10m0-5v5h5m-4.5 4a8.6 8.6 0 0 0 15 3l2.5-3m0 5v-5h-5"/>'],
    video: ['音乐短片', '录制音乐短片', '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="M13 14V8l4 1"/><ellipse cx="11" cy="14.6" rx="2" ry="1.6"/>'],
    card: ['星轨明信片', '下载星轨明信片', '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M14 9h5m-5 4h3M8 8l1.1 3L12 12l-2.9 1L8 16l-1.1-3L4 12l2.9-1Z"/>'],
  };
  const icon = path => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${path}</svg>`;
  const downloadIcon = icon('<path d="M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>');
  const recordIcon = icon('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4" fill="currentColor" stroke="none"/>');
  const choices = (name, items) => items.map(([value, label]) =>
    `<button type="button" name="${name}" value="${value}">${label}</button>`).join('');
  const greeting = '今晚的星光，分你一半。';
  const template = `
    <fieldset class="sv-modes" data-sv="modes" aria-label="导出类型">
      ${choices('mode', Object.entries(formats).map(([key, [label, , path]]) => [key, icon(path) + label]))}
    </fieldset>
    <div class="sv-layout">
      <div class="sv-print">
        <div class="sv-stage" data-sv="stage">
          <canvas data-sv="preview" role="img"></canvas>
        </div>
        <div class="sv-caption"><strong data-sv="scene"></strong><span data-sv="spec"></span></div>
      </div>
      <div class="sv-editor">
        <fieldset data-sv="settings" aria-label="导出设置">
          <div data-mode="wall">
            <div class="sv-line">
              <span>画面方向</span>
              <div class="sv-choice">${choices('aspect', [['wide', '横屏 16:9'], ['tall', '竖屏 9:16']])}</div>
            </div>
            <label class="sv-line sv-framing" data-sv="framing">
              <span data-sv="axis"></span>
              <input class="fader" data-sv="crop" type="range" min="0" max="100" value="50">
            </label>
          </div>
          <div class="sv-line" data-mode="gif">
            <span>往返循环</span>
            <div class="sv-choice">${choices('loop', [['4', '4 秒'], ['6', '6 秒']])}</div>
          </div>
          <div class="sv-line" data-mode="video">
            <span>短片时长</span>
            <div class="sv-choice">${choices('duration', [['6', '6 秒'], ['12', '12 秒']])}</div>
          </div>
          <label class="sv-letter" data-mode="card">
            <span class="sv-line">写一句话 <small data-sv="count"></small></span>
            <input data-sv="message" type="text" maxlength="32" autocomplete="off" placeholder="${greeting}">
          </label>
        </fieldset>
        <p class="sv-note" data-sv="note" role="status"></p>
        <button type="button" class="action" data-sv="start"></button>
        <div class="sv-progress" data-sv="busy" hidden>
          <progress data-sv="progress" max="1" aria-label="导出进度"></progress>
          <button type="button" class="action secondary" data-sv="cancel">取消</button>
        </div>
        <div class="sv-result" data-sv="result" hidden>
          <button type="button" data-sv="again">重新制作</button>
          <a data-sv="open" target="_blank" rel="noopener">预览另存</a>
          <a class="action" data-sv="save" download>${downloadIcon}再次下载</a>
        </div>
      </div>
    </div>`;

  function dimensions(mode, aspect, { width, height }) {
    if (mode === 'wall') return aspect === 'tall' ? [2160, 3840] : [3840, 2160];
    if (mode === 'card') return [1800, width <= height ? 1200 : Math.round(1692 * height / width) + 394];
    if (mode === 'gif') {
      const scale = Math.min(1, 800 / Math.max(width, height));
      return [Math.round(width * scale), Math.round(height * scale)];
    }
    // Use the full view, with even dimensions for 4:2:0 video encoders.
    const scale = Math.min(1920 / Math.max(width, height), 1080 / Math.min(width, height));
    return [2 * Math.round(width * scale / 2), 2 * Math.round(height * scale / 2)];
  }

  function cover(target, source, position = 0.5) {
    const ctx = target.getContext('2d');
    const scale = Math.max(target.width / source.width, target.height / source.height);
    const w = source.width * scale, h = source.height * scale;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(source, (target.width - w) * position, (target.height - h) * position, w, h);
  }

  // A postcard keeps the entire image: a caption strip on wide views, a
  // writing area beside the photograph on narrow views. No trail is cropped.
  const ink = '#282845', paper = '#fff1d3', coral = '#ba534c';
  const textFace = 'Space, "PingFang SC", "Microsoft YaHei", NekoText, sans-serif';

  function drawTrail(ctx, { trail, seed }, w, h) {
    const path = trail?.length ? trail : [0.28, 0.22, 0.31, 0.19, 0.24, 0.14, 0.2].map((v, i) => ({
      u: 0.13 + i * 0.12, v: v + ((seed >>> (i * 4)) & 15) / 200,
    }));
    const unit = Math.max(3, Math.round(Math.min(w, h) / 210));
    const points = path.map(p => [Math.round(p.u * (w - 1)), Math.round(p.v * (h - 1))]);
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, w, h);
    ctx.clip();
    ctx.lineWidth = unit;
    ctx.setLineDash([unit * 1.5, unit * 1.5]);
    ctx.strokeStyle = '#fff4b6';
    ctx.shadowColor = ink;
    ctx.shadowOffsetY = unit * 0.6;
    ctx.beginPath();
    for (const [x, y] of points) ctx.lineTo(x, y);
    ctx.stroke();
    ctx.shadowColor = 'transparent';
    points.forEach(([x, y], index) => {
      const size = index % 3 ? 3 : 4;
      const glow = ctx.createRadialGradient(x, y, 0, x, y, unit * 10);
      glow.addColorStop(0, '#ffcc69ca');
      glow.addColorStop(1, '#ffbd4a00');
      ctx.fillStyle = glow;
      ctx.fillRect(x - unit * 10, y - unit * 10, unit * 20, unit * 20);
      for (let dy = -size; dy <= size; dy++) {
        const dx = !dy ? size - 1 : Math.abs(dy) === 1 ? 1 : 0;
        ctx.fillStyle = '#87475a';
        ctx.fillRect(x - (dx + 1) * unit, y + dy * unit, (dx * 2 + 2) * unit, unit);
        ctx.fillStyle = Math.abs(dy) > 1 ? '#ffda7b' : '#fffde4';
        ctx.fillRect(x - (dx + 0.5) * unit, y + (dy - 0.5) * unit, (dx * 2 + 1) * unit, unit);
      }
    });
    ctx.restore();
  }

  function drawStamp(ctx, x, y) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(0.08);
    ctx.fillStyle = ink;
    ctx.fillRect(-100, -112, 200, 224);
    ctx.fillStyle = paper;
    for (let i = -90; i <= 90; i += 18) {
      for (const side of [-1, 1]) {
        ctx.fillRect(i - 4, 112 * side - 5, 8, 10);
        ctx.fillRect(100 * side - 5, i - 4, 10, 8);
      }
    }
    ctx.fillStyle = '#ffb574';
    ctx.fillRect(-85, -96, 170, 151);
    const cat = [
      '..##.........##..',
      '..#o#.......#o#..',
      '..#po#######op#..',
      '..#ooowwwwwooo#..',
      '.#ooowwwwwwwooo#.',
      '.#www#wwwww#www#.',
      '##www#wwwww#www##',
      '.#wppwwwpwwwppw#.',
      '##wwww#www#wwww##',
      '..#wwww###wwww#..',
      '...###########...',
    ];
    const palette = { '#': ink, o: '#e18248', p: '#ef8683', w: '#fffbe8' };
    cat.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) {
        if (row[i] === '.') continue;
        ctx.fillStyle = palette[row[i]];
        ctx.fillRect(i * 9 - 76, j * 9 - 69, 9, 9);
      }
    });
    ctx.font = '700 27px Pixel, monospace';
    ctx.fillStyle = paper;
    ctx.textAlign = 'center';
    ctx.fillText('STAR MAIL', 0, 78, 160);
    ctx.restore();
  }

  function postcard(target, source, info, message) {
    const ctx = target.getContext('2d');
    const side = source.width <= source.height;
    const w = side ? Math.round(1092 * source.width / source.height) : 1692;
    const h = side ? 1092 : target.height - 394;
    ctx.save();
    ctx.fillStyle = paper;
    ctx.fillRect(0, 0, target.width, target.height);
    for (let x = 0; x < target.width; x += 56) {
      ctx.fillStyle = x % 112 ? '#52618c' : '#de795e';
      for (const y of [0, target.height - 14]) {
        ctx.fillRect(x, y + 7, 31, 7);
        ctx.fillRect(x + 7, y, 31, 7);
      }
    }
    ctx.save();
    ctx.translate(54, 54);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(source, 0, 0, w, h);
    drawTrail(ctx, info, w, h);
    ctx.restore();

    ctx.textBaseline = 'middle';
    const x = side ? w + 121 : 64, y = side ? 0 : h + 54;
    const room = (side ? 1736 : 1440) - x;
    const line = (value, font, left, top, max, color = ink) => {
      ctx.font = font;
      ctx.fillStyle = color;
      ctx.fillText(value, left, top, max);
    };
    drawStamp(ctx, 1617, y + (side ? 182 : 162));
    const freq = String(info.frequency).replace(/^FM\s*/i, '');
    line('Neko FM', `700 ${side ? 54 : 40}px Pixel, monospace`, x, y + (side ? 137 : 274), 180, coral);
    const titleFont = `${side ? 89 : 71}px NekoType, ${textFace}`;
    const titleY = y + (side ? 367 : 74);
    line(info.title, titleFont, x + 3, titleY + 4, room, '#ffca81');
    line(info.title, titleFont, x, titleY, room);
    const offset = side ? 0 : ctx.measureText(info.title).width + 35;
    line(info.english.toUpperCase(), `700 32px ${textFace}`, x + offset, titleY + (side ? 80 : 3), room - offset, coral);

    let size = side ? 58 : 53;
    let lines;
    do {
      ctx.font = `500 ${size}px ${textFace}`;
      lines = [''];
      for (const char of message) {
        const i = lines.length - 1;
        if (ctx.measureText(lines[i] + char).width > room) lines.push(char);
        else lines[i] += char;
      }
      if (lines.length <= (side ? 4 : 1)) break;
      size -= 2;
    } while (size > 34);
    ctx.fillStyle = ink;
    lines.forEach((text, i) => ctx.fillText(text, x, y + (side ? 666 : 166) + (i - (lines.length - 1) / 2) * size * 1.4, room));

    ctx.fillStyle = '#ba8879';
    for (let i = x; i < x + room; i += 20) ctx.fillRect(i, y + (side ? 900 : 219), 10, 3);
    const music = `FM ${freq}   /   ${info.track}`;
    const time = `${info.time}   ·   ${info.weather}   /   ${info.catName}`;
    if (side) {
      line(music, `700 38px ${textFace}`, x, 988, room);
      line(time, `500 33px ${textFace}`, x, 1070, room, '#765969');
    } else {
      line(music, `700 31px ${textFace}`, x + 211, y + 274, 568);
      line(time, `500 31px ${textFace}`, x + 824, y + 274, room - 824, '#765969');
    }
    ctx.restore();
  }

  // Local GIF89a encoder. Share one palette across the loop so that stationary
  // pixels don't flicker. Keep 15-bit color keys, not an RGBA copy of each frame.
  function sample(ctx, histogram) {
    const { width, height } = ctx.canvas;
    const data = ctx.getImageData(0, 0, width, height).data;
    const pixels = new Uint16Array(width * height);
    for (let i = 0, j = 0; i < data.length; i += 4, j++) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      const key = ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3);
      pixels[j] = key;
      histogram[key * 4]++;
      histogram[key * 4 + 1] += r;
      histogram[key * 4 + 2] += g;
      histogram[key * 4 + 3] += b;
    }
    return pixels;
  }

  function gifPalette(histogram) {
    const colors = [];
    for (let i = 0; i < histogram.length; i += 4) {
      const count = histogram[i];
      if (count) colors.push({ key: i / 4, count, rgb: [1, 2, 3].map(k => histogram[i + k] / count) });
    }
    // Weighted median cut: split the busiest, widest color range first.
    function box(items) {
      const min = [255, 255, 255], max = [0, 0, 0];
      let count = 0;
      for (const color of items) {
        count += color.count;
        for (let i = 0; i < 3; i++) {
          min[i] = Math.min(min[i], color.rgb[i]);
          max[i] = Math.max(max[i], color.rgb[i]);
        }
      }
      const spans = max.map((v, i) => v - min[i]);
      const widest = Math.max(...spans);
      return { items, count, axis: spans.indexOf(widest), score: widest * Math.sqrt(count) };
    }
    const boxes = [box(colors)];
    while (boxes.length < 256) {
      const chosen = boxes.reduce((a, b) => a.score > b.score ? a : b);
      if (!chosen.score) break;
      const { items, axis, count } = chosen;
      items.sort((a, b) => a.rgb[axis] - b.rgb[axis]);
      let cut = 1, sum = items[0].count;
      while (sum < count / 2 && cut < items.length - 1) sum += items[cut++].count;
      boxes.splice(boxes.indexOf(chosen), 1, box(items.slice(0, cut)), box(items.slice(cut)));
    }
    const palette = new Uint8Array(768), indices = new Uint8Array(32768);
    boxes.forEach(({ items, count }, i) => {
      for (let c = 0; c < 3; c++) {
        palette[i * 3 + c] = Math.round(items.reduce((n, p) => n + p.rgb[c] * p.count, 0) / count);
      }
      for (const color of items) indices[color.key] = i;
    });
    return { palette, indices };
  }

  function gifLzw(pixels, indices) {
    // LSB-first codes packed directly into GIF's length-prefixed sub-blocks.
    const out = new Uint8Array(2 * pixels.length + 16);
    out[0] = 8;
    let pos = 2, block = 1, bits = 0, used = 0, size = 9, next = 258;
    const table = new Map();
    function byte(value) {
      out[pos++] = value;
      if (pos - block === 256) {
        out[block] = 255;
        block = pos++;
      }
    }
    function emit(code) {
      bits |= code << used;
      used += size;
      while (used >= 8) {
        byte(bits);
        bits >>>= 8;
        used -= 8;
      }
      // The decoder adds the corresponding entry one code later.
      if (next === (1 << size) && size < 12) size++;
    }
    emit(256);
    let prefix = indices[pixels[0]];
    for (let i = 1; i < pixels.length; i++) {
      const color = indices[pixels[i]];
      const pair = prefix * 256 + color;
      const found = table.get(pair);
      if (found !== undefined) {
        prefix = found;
        continue;
      }
      emit(prefix);
      if (next < 4096) table.set(pair, next++);
      else {
        emit(256);
        table.clear();
        size = 9;
        next = 258;
      }
      prefix = color;
    }
    emit(prefix);
    emit(257);
    if (used) byte(bits);
    out[block] = pos - block - 1;
    if (out[block]) out[pos++] = 0;
    return out.slice(0, pos);
  }

  function pause(signal, ms = 0) {
    return new Promise((resolve, reject) => {
      const cancel = () => { clearTimeout(id); reject(signal.reason); };
      const id = setTimeout(() => {
        signal.removeEventListener('abort', cancel);
        resolve();
      }, ms);
      signal.addEventListener('abort', cancel, { once: true });
    });
  }

  async function loopGif(signal, target, source, seconds, progress) {
    const { width: w, height: h } = target;
    const ctx = target.getContext('2d');
    const frames = [], histogram = new Float64Array(32768 * 4);
    const count = seconds * 5 + 1;
    const start = performance.now();
    for (let i = 0; i < count; i++) {
      if (i) await pause(signal, start + i * 100 - performance.now());
      cover(target, source);
      frames.push(sample(ctx, histogram));
      progress(`采集画面 · ${i + 1} / ${count} 帧`, (i + 1) / (2 * count));
    }
    const { palette, indices } = gifPalette(histogram);
    const parts = ['GIF89a', Uint8Array.of(w, w >> 8, h, h >> 8, 0xf7, 0, 0), palette,
      Uint8Array.of(0x21, 0xff, 11), 'NETSCAPE2.0', Uint8Array.of(3, 1, 0, 0, 0)];
    const header = Uint8Array.of(0x21, 0xf9, 4, 4, 10, 0, 0, 0, 0x2c, 0, 0, 0, 0, w, w >> 8, h, h >> 8, 0);
    for (let i = 0; i < count; i++) {
      await pause(signal);
      frames[i] = gifLzw(frames[i], indices);
      parts.push(header, frames[i]);
      progress(`编码 GIF · ${i + 1} / ${count} 帧`, (count + i + 1) / (2 * count));
    }
    // Reuse the compressed frames; neither turning point is duplicated.
    for (let i = count - 2; i > 0; i--) parts.push(header, frames[i]);
    parts.push(Uint8Array.of(0x3b));
    return new Blob(parts, { type: 'image/gif' });
  }

  function movieType(canvas) {
    if (!globalThis.MediaRecorder || !canvas.captureStream) return null;
    if (!MediaRecorder.isTypeSupported) return '';
    return ['video/webm;codecs=vp8,opus', 'video/webm;codecs=vp9,opus', 'video/mp4', 'video/webm']
      .find(type => MediaRecorder.isTypeSupported(type)) ?? null;
  }

  function recordVideo(signal, target, source, audio, mimeType, seconds, progress) {
    const stream = target.captureStream(24);
    signal.addEventListener('abort', () => stream.getVideoTracks().forEach(t => t.stop()), { once: true });
    stream.addTrack(audio);
    const recorder = new MediaRecorder(stream, { mimeType, videoBitsPerSecond: 7000000, audioBitsPerSecond: 160000 });
    return new Promise((resolve, reject) => {
      const chunks = [];
      let timer, complete = false;
      const timeout = setTimeout(() => reject(new Error('封装超时，请重试或缩短录制时间。')), seconds * 1000 + 6000);
      signal.addEventListener('abort', () => {
        clearInterval(timer);
        clearTimeout(timeout);
        if (recorder.state !== 'inactive') recorder.stop();
        reject(signal.reason);
      }, { once: true });
      recorder.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
      recorder.onerror = () => reject(new Error('录制失败，请重试或换用新版浏览器。'));
      recorder.onstop = () => {
        if (!complete || !chunks.length) reject(new Error('录制中断，请重新录制。'));
        else resolve(new Blob(chunks, { type: recorder.mimeType || chunks[0].type || mimeType }));
      };
      recorder.start();
      const start = performance.now();
      const tick = () => {
        if (audio.readyState !== 'live' || !audio.enabled) {
          reject(new Error('音乐已中断，请恢复播放后重试。'));
          return;
        }
        const elapsed = (performance.now() - start) / 1000;
        if (elapsed >= seconds) {
          clearInterval(timer);
          complete = true;
          progress('正在合成音乐与画面…');
          if (recorder.state !== 'inactive') recorder.stop();
          return;
        }
        try { cover(target, source); } catch (error) { reject(error); return; }
        progress(`正在录制 · ${Math.floor(elapsed)} / ${seconds} 秒`, elapsed / seconds);
      };
      timer = setInterval(tick, 1000 / 24);
      tick();
    });
  }

  class Souvenirs {
    constructor({ canvas, snapshot, audioStream, animate, notify }) {
      Object.assign(this, { canvas, snapshot, audioStream, animate, notify });
      this.options = { mode: 'wall', loop: '4', duration: '6' };
      this.message = '';
    }

    render() {
      if (this.job) return;
      this.close();
      this.root = document.getElementById('souvenirs');
      this.root.innerHTML = template;
      const ui = this.ui = {};
      this.root.querySelectorAll('[data-sv]').forEach(el => { ui[el.dataset.sv] = el; });
      ui.preview.getContext('2d', { alpha: false, willReadFrequently: true });
      this.mime = this.audioStream ? movieType(ui.preview) : null;
      this.options.aspect = this.canvas.width < this.canvas.height ? 'tall' : 'wide';
      this.selectors = this.root.querySelectorAll('button[name]');
      this.selectors.forEach(button => {
        button.onclick = () => {
          if (this.options[button.name] === button.value) return;
          this.options[button.name] = button.value;
          if (button.name === 'aspect') ui.crop.value = 50;
          this.update();
        };
      });
      ui.message.value = this.message;
      ui.message.oninput = () => { this.message = ui.message.value; this.update(); };
      ui.crop.oninput = ui.again.onclick = () => this.update();
      ui.start.onclick = () => this.create();
      ui.cancel.onclick = () => this.cancel('已取消导出。');
      this.update();
      this.resize = new MutationObserver(() => { if (!this.job && !this.url) this.update(); });
      this.resize.observe(this.canvas, { attributes: true, attributeFilter: ['width', 'height'] });
    }

    update() {
      this.release();
      const { mode, aspect, loop } = this.options;
      const { ui, canvas } = this;
      const info = this.info = this.snapshot();
      this.selectors.forEach(b => b.setAttribute('aria-pressed', String(this.options[b.name] === b.value)));
      this.root.querySelectorAll('[data-mode]').forEach(el => { el.hidden = el.dataset.mode !== mode; });
      const [width, height] = this.size = dimensions(mode, aspect, canvas);
      const movie = this.mime?.includes('mp4') ? 'MP4' : 'WebM';
      const type = { wall: 'PNG', card: 'PNG', gif: 'GIF', video: this.mime === null ? '不支持录制' : movie }[mode];
      ui.spec.textContent = `${type} · ${width} × ${height}`;
      ui.scene.textContent = `${info.title} · ${info.time}`;
      ui.preview.setAttribute('aria-label', `${info.title} · ${formats[mode][0]}预览`);
      const ratio = mode === 'wall' ? 4 : 1;
      if (ui.preview.width !== width / ratio) ui.preview.width = width / ratio;
      if (ui.preview.height !== height / ratio) ui.preview.height = height / ratio;
      ui.stage.classList.toggle('sv-tall', width < height);
      ui.stage.classList.toggle('sv-card', mode === 'card');
      const horizontal = canvas.width / canvas.height > width / height;
      ui.framing.hidden = Math.abs(canvas.width / canvas.height / (width / height) - 1) < 0.02;
      ui.axis.textContent = horizontal ? '左右取景' : '上下取景';
      ui.crop.style.setProperty('--progress', `${ui.crop.value}%`);
      ui.count.textContent = `${this.message.length} / 32`;
      this.paint();
      if (mode === 'card' && document.fonts?.status === 'loading') {
        document.fonts.ready.then(() => {
          if (this.ui === ui && this.options.mode === 'card' && !this.job && !this.url) this.paint();
        });
      }

      const moving = mode === 'gif' || mode === 'video';
      ui.start.innerHTML = (moving ? recordIcon : downloadIcon) + formats[mode][1];
      ui.start.disabled = false;
      ui.start.hidden = false;
      ui.note.textContent = {
        wall: '按预览等比取景，保留清晰的像素边缘。',
        gif: `采集 ${loop / 2} 秒画面，正放再倒放，无缝循环。请保持页面可见。`,
        video: `录入《${info.track}》，不使用麦克风。请保持页面可见。`,
        card: info.trail?.length ? `已印入你画下的 ${info.trail.length} 颗星。留空将使用默认寄语。`
          : '已配上电台星座。先在天空划出星轨，就能印上自己的轨迹。',
      }[mode];
      if (mode === 'video' && this.mime === null) {
        ui.note.textContent = '此浏览器不支持带声录制。请换用新版 Chrome 或 Safari，或选择动态壁纸。';
        ui.start.disabled = true;
      } else if ((!moving && !ui.preview.toBlob) || !URL.createObjectURL) {
        ui.note.textContent = '当前浏览器无法保存此格式，请使用新版浏览器。';
        ui.start.disabled = true;
      }
    }

    paint() {
      if (this.options.mode === 'card') {
        postcard(this.ui.preview, this.canvas, this.info, this.message.trim() || greeting);
      } else {
        cover(this.ui.preview, this.canvas, this.options.mode === 'wall' ? this.ui.crop.value / 100 : 0.5);
      }
    }

    async png(signal) {
      const { ui, options } = this;
      const wall = options.mode === 'wall';
      this.progress(wall ? '正在生成 4K 壁纸…' : '正在印制星轨明信片…');
      if (!wall) await document.fonts?.ready;
      if (signal.aborted) return;
      const output = wall ? document.createElement('canvas') : ui.preview;
      if (wall) {
        [output.width, output.height] = this.size;
        signal.addEventListener('abort', () => { output.width = 0; }, { once: true });
        cover(output, this.canvas, ui.crop.value / 100);
      } else this.paint();
      return new Promise(resolve => output.toBlob(resolve, 'image/png'));
    }

    async motion(signal) {
      const { preview } = this.ui;
      const { mode, loop, duration } = this.options;
      let audio;
      if (mode === 'video') {
        this.progress('正在准备电台音轨…');
        // Request only the radio's Web Audio mix, in the initiating click.
        const timeout = setTimeout(() => this.cancel('音轨准备超时，请先播放音乐再试。'), 12000);
        signal.addEventListener('abort', () => clearTimeout(timeout), { once: true });
        const stream = await this.audioStream();
        clearTimeout(timeout);
        const release = () => stream?.getTracks().forEach(t => t.stop());
        if (signal.aborted) { release(); return; }
        signal.addEventListener('abort', release, { once: true });
        audio = stream?.getAudioTracks().find(t => t.readyState === 'live' && t.enabled);
        if (!audio) throw new Error('没有可用的音乐音轨，请先播放音乐再试。');
      }
      signal.addEventListener('abort', () => this.animate(false), { once: true });
      this.animate(true);
      const progress = (text, value) => this.progress(text, value);
      if (mode === 'gif') return loopGif(signal, preview, this.canvas, Number(loop), progress);
      return recordVideo(signal, preview, this.canvas, audio, this.mime, Number(duration), progress);
    }

    progress(text, value) {
      const { note, progress } = this.ui;
      if (note.textContent !== text) note.textContent = text;
      if (value === undefined) progress.removeAttribute('value');
      else progress.value = value;
    }

    async create() {
      if (this.job) return;
      const { ui } = this;
      const job = this.job = new AbortController();
      const { signal } = job;
      ui.modes.disabled = ui.settings.disabled = true;
      ui.start.hidden = true;
      ui.busy.hidden = false;
      const moving = ['gif', 'video'].includes(this.options.mode);
      if (moving) {
        document.addEventListener('visibilitychange', () => {
          if (document.hidden) this.cancel('页面已切到后台，录制已取消。');
        }, { signal });
      }
      try {
        const blob = await (moving ? this.motion(signal) : this.png(signal));
        if (signal.aborted) return;
        if (!blob?.size) throw new Error('生成失败，请释放一些设备内存再试。');
        this.publish(blob);
      } catch (error) {
        if (signal.aborted) return;
        this.release();
        ui.note.textContent = error?.name === 'SecurityError' ? '浏览器不允许读取此画面，请更换场景或浏览器再试。'
          : /[\u4e00-\u9fff]/.test(error?.message) ? error.message : '导出失败，请确认音乐和画面已就绪，或换用新版浏览器。';
      } finally {
        if (this.job === job) this.finish();
      }
    }

    publish(blob) {
      const { ui, options, info } = this;
      const ext = blob.type.startsWith('video/') ? (blob.type.includes('mp4') ? 'mp4' : 'webm') : blob.type.slice(6);
      const file = `NekoFM-${info.title}-${formats[options.mode][0]}-${this.size.join('x')}.${ext}`;
      const url = this.url = URL.createObjectURL(blob);
      const download = 'download' in ui.save;
      ui.save.href = ui.open.href = url;
      ui.save.download = file.replace(/[\\/:*?"<>|]/g, '-');
      ui.save.hidden = !download;
      ui.result.hidden = false;
      if (options.mode === 'video' || options.mode === 'gif') {
        const video = options.mode === 'video';
        this.media = document.createElement(video ? 'video' : 'img');
        if (video) Object.assign(this.media, { controls: true, playsInline: true, preload: 'metadata' });
        else this.media.alt = `${info.title} · 循环动图`;
        this.media.src = url;
        ui.preview.hidden = true;
        ui.stage.append(this.media);
      }
      const size = blob.size < 1048576 ? `${Math.ceil(blob.size / 1024)} KB` : `${(blob.size / 1048576).toFixed(1)} MB`;
      ui.note.textContent = `已生成 ${ext.toUpperCase()} · ${size}。${download ? '若未下载，' : ''}可点「预览另存」。`;
      if (download) ui.save.click();
      this.notify?.(`${formats[options.mode][0]}已生成`);
    }

    finish() {
      const { ui, job } = this;
      this.job = null;
      job.abort();
      ui.modes.disabled = ui.settings.disabled = false;
      ui.busy.hidden = true;
      ui.start.hidden = !!this.url;
    }

    cancel(text) {
      if (!this.job) return;
      this.finish();
      this.update();
      this.ui.note.textContent = text;
    }

    release() {
      if (!this.url) return;
      if (this.media) {
        this.media.pause?.();
        this.media.removeAttribute('src');
        this.media.load?.();
        this.media.remove();
        this.media = null;
      }
      URL.revokeObjectURL(this.url);
      this.url = null;
      this.ui.save.removeAttribute('href');
      this.ui.open.removeAttribute('href');
      this.ui.result.hidden = true;
      this.ui.preview.hidden = false;
    }

    close() {
      if (!this.ui) return;
      this.resize?.disconnect();
      if (this.job) this.finish();
      this.release();
      this.ui.preview.width = 0;
      this.root.replaceChildren();
      this.ui = this.root = this.info = this.selectors = this.resize = null;
    }
  }

  globalThis.Souvenirs = Souvenirs;
})();
