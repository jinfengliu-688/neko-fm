/* Low-resolution post-processing. The painter and all input still work with
   WebGL disabled; this pass adds optical effects to the existing pixels. */
class PixelLens {
  constructor() {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl', {
      alpha: false, antialias: false, depth: false, powerPreference: 'low-power',
    });
    if (!gl) return;
    const program = gl.createProgram();
    const shader = (type, source) => {
      const unit = gl.createShader(type);
      gl.shaderSource(unit, source);
      gl.compileShader(unit);
      if (!gl.getShaderParameter(unit, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(unit));
      gl.attachShader(program, unit);
      gl.deleteShader(unit);
    };
    shader(gl.VERTEX_SHADER, `
      attribute vec2 corner;
      varying vec2 uv;
      void main() {
        uv = vec2(.5 + .5 * corner.x, .5 - .5 * corner.y);
        gl_Position = vec4(corner, 0., 1.);
      }`);
    shader(gl.FRAGMENT_SHADER, `
      precision highp float;
      varying vec2 uv;
      uniform sampler2D scene;
      uniform vec2 size, origin;
      uniform vec4 water;
      uniform float t, rain, camp, heat, underwater, lamps;

      float hash(vec2 p) {
        vec3 v = fract(p.xyx * vec3(.1031, .0973, .1011));
        v += dot(v, v.yzx + 33.33);
        return fract((v.x + v.y) * v.z);
      }
      void main() {
        vec2 p = uv * size + origin;
        vec2 offset = vec2(0.);
        if (water.w > 0.) {
          vec2 shore = min(p - water.xy, water.zw - p);
          vec2 fade = smoothstep(vec2(0.), vec2(20., 10.), shore);
          offset.x += 1.1 * sin(p.y * .81 + sin(.09 * p.x) + t * 1.5) * fade.x * fade.y;
        }
        if (underwater > .5) offset.x += .68 * sin(t * .87 + p.y * .046 + p.x * .012);
        float sparkle = 0.;
        if (rain > .01) {
          // A bead refracts a different patch of the scene as it picks up speed.
          vec2 cell = p / vec2(34., 65.);
          cell.y -= t * .75 + .12 * sin(t * 3.4 + floor(cell.x));
          vec2 tile = floor(cell);
          float id = hash(tile);
          vec2 d = (fract(cell) - .5 - .63 * (vec2(hash(tile + 9.), id) - .5)) * vec2(8., 11.);
          float r = length(d);
          float lens = (1. - smoothstep(.32, .83, r)) * step(id, rain);
          offset += 6. * d * lens;
          sparkle = lens * smoothstep(.2, .52, r) * (.24 - d.y * .54);
        }
        vec3 col = texture2D(scene, uv + offset / size).rgb;
        if (camp > .5) {
          float wave = sin(p.x * .018 + t * .21) + .34 * sin(p.x * .04 - t * .34);
          float h = (p.y - 119. - wave * 30. + (p.x - 472.) * .19) / 44.;
          float veil = exp(-h*h*1.3) * (.6 + .36 * sin(p.x * .08 + t * .47));
          col += vec3(.014,.16,.128) * veil * smoothstep(190.,470.,p.x);
          vec2 f = (p - vec2(512.,341.)) / vec2(53.,47.);
          col += vec3(.31,.132,.013) * heat * exp(-dot(f,f)) * (.9 + .1 * sin(16.*t));
        }
        col += vec3(1.,.55,.25) * lamps * max(0.,col.r - .69) * col.r * .24;
        gl_FragColor = vec4(col + sparkle * vec3(.62,.8,1.), 1.);
      }`);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const input = gl.getAttribLocation(program, 'corner');
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(input);
    gl.vertexAttribPointer(input, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    for (const n of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, n, gl.NEAREST);
    for (const n of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, n, gl.CLAMP_TO_EDGE);
    const keys = 'size origin t rain camp heat water underwater lamps'.split(' ');
    this.u = Object.fromEntries(keys.map(key => [key, gl.getUniformLocation(program, key)]));
    this.gl = gl;
    canvas.addEventListener('webglcontextlost', () => { this.gl = null; });
  }

  apply(world, t, water) {
    const { gl, u } = this;
    if (!gl || world.trip) return;
    const { name, canvas, ctx, weather, intensity } = world;
    if (!water && weather !== 'rain' && name !== 'ocean') return;
    if (gl.canvas.width !== canvas.width || gl.canvas.height !== canvas.height) {
      gl.canvas.width = canvas.width;
      gl.canvas.height = canvas.height;
      gl.viewport(0, 0, canvas.width, canvas.height);
    }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.uniform2f(u.size, canvas.width, canvas.height);
    gl.uniform2f(u.origin, world.x, world.y);
    gl.uniform1f(u.t, t);
    gl.uniform1f(u.rain, !water && weather === 'rain' ? intensity : 0);
    if (water) gl.uniform4fv(u.water, water);
    else gl.uniform4f(u.water, 0, 0, 0, 0);
    gl.uniform1f(u.camp, water && name === 'camp' ? 1 : 0);
    gl.uniform1f(u.heat, world.fire);
    gl.uniform1f(u.underwater, name === 'ocean' ? 1 : 0);
    gl.uniform1f(u.lamps, water && weather === 'rain' ? 0 : world.night);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    ctx.save();
    ctx.resetTransform();
    ctx.drawImage(gl.canvas, 0, 0);
    ctx.restore();
  }
}

class Atmosphere {
  constructor() {
    this.wipes = [];
    this.glass = document.createElement('canvas');
    this.glass.width = 800;
    this.glass.height = 560;
    this.fog = this.glass.getContext('2d');
    try { this.lens = new PixelLens(); } catch { this.lens = null; }
  }

  // Apply reflections as soon as the water is painted, before adding the
  // train, bathers or other foreground layers. Rain sits over the final image.
  refract(world, t, water) {
    try { this.lens?.apply(world, t, water); } catch { this.lens = null; }
  }

  wipe(x, y, t, first) {
    this.wipes.push({ x, y, t, first });
    if (this.wipes.length > 180) this.wipes.shift();
  }

  glassPane(world, t) {
    const c = this.fog;
    c.clearRect(0, 0, 800, 560);
    const fog = c.createRadialGradient(541, 323, 15, 540, 318, 303);
    fog.addColorStop(0, '#a6d9ff0d');
    fog.addColorStop(0.6, '#a9d4ff24');
    fog.addColorStop(1, '#9cc7f745');
    c.fillStyle = fog;
    c.fillRect(0, 0, 800, 560);
    const count = 172 * world.intensity;
    for (let i = 0; i < count; i++) {
      const [a, b, k] = world.seeds[i];
      const y = Math.floor((b * 600 + t * (k * k * 21 + 4)) % 600);
      const x = Math.floor(a * 800 + Math.cos(b * 68 + y / 41) * 1.5);
      c.fillStyle = '#18234466';
      c.fillRect(x - 1, y - 1, 3, 4);
      c.fillStyle = '#d2e4ff99';
      c.fillRect(x - 1, y - 1, 2, 1);
      c.fillStyle = '#abdaff33';
      c.fillRect(x, y - 13 * k, 1, 13 * k);
    }
    c.save();
    c.globalCompositeOperation = 'destination-out';
    c.lineCap = 'round';
    this.wipes = this.wipes.filter(p => t - p.t < 9);
    for (let i = 0; i < this.wipes.length; i++) {
      const p = this.wipes[i];
      const prev = i && !p.first ? this.wipes[i - 1] : p;
      c.lineWidth = 38 * Math.min(1, (9 + p.t - t) / 4);
      c.beginPath();
      c.moveTo(prev.x, prev.y + 80);
      c.lineTo(p.x + 0.1, p.y + 80);
      c.stroke();
    }
    c.restore();
    world.ctx.globalAlpha = 0.52 + world.intensity * 0.48;
    world.ctx.drawImage(this.glass, 0, -80);
    world.ctx.globalAlpha = 1;
  }

  apply(world, t) {
    const { weather, intensity, ctx, name, seeds } = world;
    if (world.trip) return;
    this.refract(world, t);
    ctx.save();
    ctx.translate(-world.x, -world.y);
    // Keep each illustrator's native palette at its starting hour. A local
    // change of clock still warms a dawn and cools the late hours indoors.
    if (name !== 'sunset') {
      const delta = world.night - world.nativeNight;
      if (delta > 0) world.pixel(0, -80, 800, 560, '#0c1043', delta * 0.51);
      if (delta < 0) {
        ctx.globalCompositeOperation = 'screen';
        world.pixel(0, -80, 800, 560, '#c4d5f6', -delta * 0.21);
        ctx.globalCompositeOperation = 'source-over';
      }
      const dusk = Math.max(0, 1 - Math.abs(Math.abs(world.hour - 12) - 6) / 1.8);
      if (dusk) world.pixel(0, -80, 800, 560, '#ff6c38', dusk * 0.13);
      if (world.seed) {
        const hue = world.seed % 360;
        ctx.globalCompositeOperation = 'soft-light';
        world.pixel(0, -80, 800, 560, `hsl(${hue} 81% 62%)`, 0.32);
        ctx.globalCompositeOperation = 'source-over';
        world.motes(t * 0.7, 43, `hsl(${hue} 100% 83%)`, 100);
      }
    }
    if (weather === 'rain') {
      world.pixel(0, -80, 800, 560, '#122045', intensity * 0.26);
      for (let i = 0; i < intensity * seeds.length; i++) {
        const [x, y, r] = seeds[i];
        const v = (y * 578 + t * (146 + r * 182 + intensity * 103)) % 578 - 90;
        const u = (x * 870 - v * 0.108 + 30) % 829;
        const len = Math.ceil(2 + r * 8 * intensity);
        world.pixel(u, v, 1, len, '#c6e5ff', 0.14 + r * 0.34);
        if (r > 0.68) world.pixel(u - 1, v + len, 1, 4, '#ccdfff', r * 0.28);
      }
      if (name === 'cafe') this.glassPane(world, t);
      if (intensity > 0.83 && !world.motion.matches) {
        const flash = Math.exp(-(((t % 16.7) - 9.3) ** 2) * 7);
        world.pixel(0, -80, 800, 560, '#e0eeff', 0.23 * flash);
      }
    }
    if (weather === 'snow') {
      for (let i = 0; i < intensity * 450; i++) {
        const [a, b, n] = seeds[i];
        const x = (a * 830 + 9 * t + 8 * Math.sin(t * 0.8 + n * 37)) % 830 - 15;
        const y = (b * 581 + t * (9 + n * 31)) % 581 - 90;
        const size = n < 0.76 ? 1 : 2;
        world.pixel(x, y, size, size, '#effaff', 0.42 + n * 0.55);
        if (n > 0.95) world.star(x, y, 1, '#dff9ff', 0.49);
      }
    }
    if (weather === 'mist') {
      for (let i = 0; i < 12; i++) {
        const [u, v] = seeds[i];
        const x = (u * 1300 + t * (5 + v * 7)) % 1300 - 220;
        const y = 100 + i * 25 + 20 * Math.sin(t / 5 + i);
        ctx.save();
        ctx.translate(x, y);
        ctx.scale(1, 0.36);
        const g = ctx.createRadialGradient(0, 0, 5, 0, 0, 330);
        g.addColorStop(0, `rgba(218,225,248,${intensity * 0.49})`);
        g.addColorStop(1, '#dae1f800');
        ctx.fillStyle = g;
        ctx.fillRect(-332, -332, 664, 664);
        ctx.restore();
      }
    }
    if (weather === 'stars') {
      nightSky(world, t);
      for (let i = 0; i < 15 * intensity; i++) {
        const [u, v, r] = seeds[i];
        const phase = (t * 0.32 + r * 8) % 1;
        const x = u * 890 - phase * 164 + 36;
        const y = v * 192 - 26 + phase * 114;
        const a = Math.sin(phase * Math.PI);
        world.star(x, y, 1, '#ffffdc', a);
        for (let j = 0; j < 57; j++) world.pixel(x + j, y - j * 0.69, 1, 1, '#ffdbaf', a * (1 - j / 57));
      }
    }
    ctx.restore();

    function nightSky(w, time) {
      w.pixel(0, -80, 800, 560, '#14104f', 0.17 * intensity);
      w.starlight(time, 224);
    }
  }
}
