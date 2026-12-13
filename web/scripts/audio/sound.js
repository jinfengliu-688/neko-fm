/* Own the sources of one fader, including notes scheduled in the future.
   Transients leave the set on their own, even during an all-night session. */
class SoundLayer {
  constructor(target, type, level = 0) {
    this.type = type;
    this.bus = target.context.createGain();
    this.bus.connect(target);
    this.bus.gain.value = this.level = level;
    this.sources = new Set();
  }

  start(source, time = this.bus.context.currentTime, duration, offset = 0) {
    this.sources.add(source);
    source.onended = () => {
      this.sources.delete(source);
      source.disconnect();
    };
    source.start(time, offset);
    if (duration) source.stop(time + duration);
  }

  every(ms, tick) {
    tick();
    this.timer = setInterval(() => {
      if (this.bus.context.state === 'running') tick();
    }, ms);
  }

  fade(level, easing = .07) {
    if (this.level === level) return;
    this.level = level;
    this.bus.gain.setTargetAtTime(level, this.bus.context.currentTime, easing);
  }

  stop() {
    clearInterval(this.timer);
    const now = this.bus.context.currentTime;
    // Shorten even an in-progress, slower fade to zero before disconnecting.
    this.level = 0;
    this.bus.gain.setTargetAtTime(0, now, .026);
    for (const source of this.sources) source.stop(now + .23);
    setTimeout(() => this.bus.disconnect(), 260);
  }
}

/* The seekable player also works without Web Audio. In live mode the composer
   replaces only its fader; the environment, gestures and recording stay put. */
class Soundscape {
  constructor(player) {
    this.player = player;
    this.layers = [];
    this.volume = 0.72;
    this.mix = [1, 0, 0, 0];
    this.playing = false;
    this.music = false;
    this.live = false;
  }

  // Only called from a user gesture. No network requests or autoplay on page load.
  unlock() {
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return;
    if (!this.ctx) {
      const ctx = this.ctx = new Context();
      this.output = ctx.createGain();
      this.output.gain.value = this.volume;
      // A transparent centre with soft shoulders for coincident peaks at full mix.
      this.master = ctx.createWaveShaper();
      this.master.curve = Float32Array.from({ length: 2049 }, (_, i) => {
        const x = i / 1024 - 1;
        return Math.abs(x) <= .75 ? x : Math.sign(x) * (.75 + .25 * Math.tanh(4 * (Math.abs(x) - .75)));
      });
      this.output.connect(this.master).connect(ctx.destination);
      this.fx = new SoundLayer(this.output, 'gestures', 1);
      this.ambience = ctx.createBiquadFilter();
      this.ambience.type = 'highpass';
      this.ambience.frequency.value = 31;
      this.ambience.connect(this.output);
      if (location.protocol !== 'file:') this.routePlayer();
      this.sync();
    }
    if (this.ctx.state !== 'running') this.ctx.resume().catch(() => {});
  }

  // A media element can only be attached once. Local files must stay on the
  // direct path until the caller has substituted a safe data: or blob: URL.
  routePlayer() {
    if (this.music) return;
    this.playerLayer = new SoundLayer(this.output, 'player', this.live ? 0 : this.mix[0]);
    this.source = this.ctx.createMediaElementSource(this.player);
    this.source.connect(this.playerLayer.bus);
    this.player.volume = 1;
    this.music = true;
  }

  captureStream() {
    this.unlock();
    if (!this.ctx?.createMediaStreamDestination) return null;
    if (!this.music && /^(blob|data):/.test(this.player.src || this.player.currentSrc)) this.routePlayer();
    if (!this.tap) {
      this.tap = this.ctx.createMediaStreamDestination();
      this.master.connect(this.tap);
    }
    // Only the clone belongs to the recorder. Stopping it cannot end another
    // export, the original destination track or the speaker connection.
    return this.tap.stream.clone();
  }

  update(station, mix, volume, playing, options = {}) {
    if (this.ctx && this.volume !== volume) {
      this.output.gain.setTargetAtTime(volume, this.ctx.currentTime, .025);
    }
    this.volume = volume;
    this.mix = mix;
    this.station = station;
    this.playing = playing;
    this.live = !!options.live;
    this.theme = options.theme || station.art;
    this.key = options.key | 0;
    this.seed = options.seed | 0;
    this.fire = options.fire ?? 0;
    this.raining = options.weather === 'rain';
    this.intensity = options.intensity ?? .65;
    if (!this.music) {
      const level = this.live ? 0 : volume * mix[0];
      if (this.player.volume !== level) this.player.volume = level;
    }
    if (this.ctx) this.sync();
  }

  sync() {
    const { station, playing, mix, theme, key, seed } = this;
    this.playerLayer?.fade(this.live ? 0 : mix[0], .035);
    const live = playing && this.live;
    const previous = this.composer;
    if (previous && (!live || previous.theme !== theme || previous.key !== key || previous.seed !== seed)) {
      previous.layer.stop();
      this.composer = null;
    }
    if (live && !this.composer) {
      this.composer = new NekoComposer(new SoundLayer(this.output, 'live'), theme, key, seed);
    }
    this.composer?.layer.fade(mix[0], .043);

    const sounds = playing ? station.sounds : [];
    while (this.layers.length > sounds.length) this.layers.pop().stop();
    sounds.forEach(([type], i) => {
      if (this.layers[i]?.type !== type) {
        this.layers[i]?.stop();
        this.layers[i] = this.layer(type);
      }
      let level = mix[i + 1];
      if (type === 'fire') level *= 1 + this.fire * .72;
      if (type === 'rain' && this.raining) level *= this.intensity * 1.55;
      this.layers[i].fade(level);
    });
    // Explicit rain faders always win, including a deliberate zero. Weather
    // adds a quiet independent shower only where there is no such fader.
    const shower = playing && this.raining && !this.layers.some(layer => layer.type === 'rain');
    if (shower) {
      this.shower ??= this.layer('rain');
      this.shower.fade(.36 * this.intensity);
    } else if (this.shower) {
      this.shower.stop();
      this.shower = null;
    }
  }

  noiseSource(target, filter, frequency, gain) {
    const ctx = this.ctx;
    if (!this.noise) {
      this.noise = ctx.createBuffer(2, ctx.sampleRate * 7, ctx.sampleRate);
      for (let i = 0; i < 2; i++) {
        const data = this.noise.getChannelData(i);
        for (let j = 0; j < data.length; j++) data[j] = Math.random() * 2 - 1;
      }
    }
    const source = ctx.createBufferSource();
    source.buffer = this.noise;
    source.loop = true;
    const band = ctx.createBiquadFilter();
    band.type = filter;
    band.frequency.value = frequency;
    band.Q.value = 0.72;
    const level = ctx.createGain();
    level.gain.value = gain;
    source.connect(band).connect(level).connect(target);
    return { source, level, band };
  }

  tone(layer, frequency, to, gain, duration, delay = 0, wave = 'sine', attack = .015, pan = 0) {
    const ctx = this.ctx;
    const t = ctx.currentTime + delay;
    const osc = ctx.createOscillator();
    const env = ctx.createGain();
    osc.type = wave;
    osc.frequency.setValueAtTime(frequency, t);
    osc.frequency.exponentialRampToValueAtTime(to, t + duration * 0.68);
    env.gain.setValueAtTime(0, t);
    env.gain.linearRampToValueAtTime(gain, t + attack);
    env.gain.exponentialRampToValueAtTime(0.00001, t + duration);
    const stereo = ctx.createStereoPanner();
    stereo.pan.value = pan;
    osc.connect(env).connect(stereo).connect(layer.bus);
    layer.start(osc, t, duration + .01);
  }

  layer(type) {
    const ctx = this.ctx;
    const layer = new SoundLayer(this.ambience, type);
    const tone = (...args) => this.tone(layer, ...args);
    const side = () => Math.random() * 1.38 - .69;
    const breathe = (level, rate, depth) => {
      const mod = ctx.createOscillator();
      const amount = ctx.createGain();
      mod.frequency.value = rate;
      amount.gain.value = level.gain.value * depth;
      mod.connect(amount).connect(level.gain);
      layer.start(mod);
    };
    const bed = (filter, freq, amplitude, rate, depth) => {
      const { source, level } = this.noiseSource(layer.bus, filter, freq, amplitude);
      breathe(level, rate, depth);
      source.playbackRate.value = .94 + Math.random() * .12;
      layer.start(source, ctx.currentTime, 0, Math.random() * 6);
    };
    const drone = (freq, amplitude, rate) => {
      const osc = ctx.createOscillator();
      const level = ctx.createGain();
      osc.frequency.value = freq;
      level.gain.value = amplitude;
      osc.connect(level).connect(layer.bus);
      breathe(level, rate, .24);
      layer.start(osc);
    };
    const burst = (freq, gain, duration, offset = 0, attack = .005, to = freq, pan = 0) => {
      const stereo = ctx.createStereoPanner();
      stereo.connect(layer.bus);
      const { source, level, band } = this.noiseSource(stereo, 'bandpass', freq, 0);
      const t = ctx.currentTime + offset;
      band.frequency.setValueAtTime(freq, t);
      band.frequency.exponentialRampToValueAtTime(to, t + duration);
      stereo.pan.setValueAtTime(pan, t);
      if (type === 'city') stereo.pan.linearRampToValueAtTime(-pan, t + duration * .72);
      level.gain.setValueAtTime(0, t);
      level.gain.linearRampToValueAtTime(gain, t + attack);
      level.gain.exponentialRampToValueAtTime(.00001, t + duration);
      layer.start(source, t, duration + .01, Math.random() * 6);
    };
    const repeat = (interval, chance, fn) => {
      let first = true;
      layer.every(interval, () => {
        if (first || (layer.level && Math.random() < chance)) fn();
        first = false;
      });
    };
    switch (type) {
      case 'sea':
        bed('bandpass', 460, 0.36, 0.126, 0.76);
        bed('lowpass', 1900, 0.116, 0.119, 0.87);
        bed('lowpass', 240, 0.36, 0.087, 0.55);
        break;
      case 'wind':
        bed('lowpass', 340, 0.64, 0.113, 0.61);
        bed('bandpass', 1120, 0.128, 0.203, 0.76);
        break;
      case 'rail':
        bed('lowpass', 167, 0.65, 1.39, 0.18);
        repeat(1450, 1, () => {
          for (const t of [0, 0.14, 0.71, 0.85]) {
            burst(320, 0.62, 0.28, t);
            tone(109, 61, 0.09, 0.29, t);
          }
        });
        break;
      case 'rain':
        bed('highpass', 1530, .062, .081, .12);
        bed('bandpass', 1040, .28, .147, .28);
        bed('lowpass', 460, .29, .067, .36);
        repeat(107, .83, () => {
          const f = 940 + Math.random() * 2600;
          burst(f, .131, .19, Math.random() * .095, .005, f * .56, side());
          if (this.raining && Math.random() < this.intensity) burst(720, .18, .23, .06, .01, 440, side());
        });
        break;
      case 'thunder':
        repeat(9400, .74, () => {
          burst(127, 2.02, 6.7, .2, .37, 61);
          burst(164, 1.36, 4.6, 1.13, .45, 97, side());
          burst(84, 1.82, 7, 1.87, 1.06, 49);
        });
        break;
      case 'cafe':
        bed('bandpass', 380, 0.39, 0.32, 0.35);
        repeat(3100, 0.8, () => {
          const f = 930 + Math.random() * 380;
          const pan = side();
          tone(f, f, .078, .54, 0, 'sine', .002, pan);
          tone(f * 1.7, f * 1.7, .064, .43, .128, 'sine', .003, pan);
          burst(1230, .19, .53, .18, .008, 760, pan);
        });
        break;
      case 'fire':
        bed('lowpass', 292, .62, .43, .23);
        bed('bandpass', 1950, .083, 1.07, .46);
        repeat(96, .61, () => {
          const pan = side();
          burst(1050 + Math.random() * 3000, .13 + Math.random() * .32, .084, 0, .001, 790, pan);
          burst(590, .37, .128, .023, .002, 390, pan);
          if (Math.random() < this.fire) burst(3300, .28, .071, .055, .001, 1630, -pan);
        });
        break;
      case 'crickets':
        repeat(1230, 0.83, () => {
          const f = 3320 + Math.random() * 532;
          const pan = side();
          for (let n = 0; n < 7; n++) tone(f, f + 41, .033, .114, n * .089, 'sine', .014, pan);
        });
        break;
      case 'birds':
        repeat(2790, 0.93, () => {
          const f = 1380 + Math.random() * 440;
          const pan = side();
          tone(f, f * 1.57, .073, .38, 0, 'sine', .089, pan);
          tone(f * 1.3, f, .08, .27, .21, 'sine', .06, pan);
          tone(f, f * 1.25, .063, .28, .39, 'sine', .061, pan);
        });
        break;
      case 'chimes':
        repeat(1940, .76, () => {
          const f = [659, 784, 880, 1047, 1175][Math.floor(Math.random() * 5)] * 2 ** (this.key / 12);
          const pan = side();
          tone(f, f, .094, 2.68, 0, 'sine', .012, pan);
          tone(f * 2.01, f * 2, .032, 1.94, .01, 'sine', .01, pan);
        });
        break;
      case 'water':
        bed('lowpass', 291, .55, .126, .36);
        bed('bandpass', 610, .195, .27, .43);
        repeat(760, .73, () => {
          const f = 205 + Math.random() * 275;
          const pan = side();
          for (let i = 0; i < 3; i++) {
            const pitch = f * (1 + i * .31);
            tone(pitch, pitch * 1.87, .114 / (i + 1), .22, i * .126, 'sine', .013, pan);
          }
        });
        break;
      case 'whale':
        bed('bandpass', 123, .29, .068, .72);
        repeat(10600, .82, () => {
          const f = 118 + Math.random() * 48;
          const pan = side();
          tone(f, f * 1.67, .155, 5.8, 0, 'sine', 1.45, pan);
          tone(f * 2, f * 3.34, .047, 5.8, 0, 'sine', 1.58, pan);
          tone(f * 1.41, f * .8, .102, 6.4, 2.35, 'sine', 1.72, -pan);
          tone(f * 1.4, f * .81, .041, 6.8, 2.96, 'sine', 1.81, pan);
        });
        break;
      case 'space':
        bed('bandpass', 630, .168, .084, .67);
        bed('highpass', 4550, .018, .13, .59);
        repeat(4750, .83, () => {
          const f = 130.813 * 2 ** (this.key / 12);
          const pan = side();
          tone(f, f * 1.004, .079, 6.8, 0, 'sine', 1.4, pan);
          tone(f * 1.5, f * 1.49, .066, 6.2, .16, 'sine', 1.55, -pan);
          tone(f * 6, f * 4, .028, 2.9, .75, 'sine', .53, pan);
        });
        break;
      case 'hum':
        drone(50, .068, .115);
        drone(100.16, .039, .081);
        drone(149.9, .016, .19);
        bed('lowpass', 390, .168, .105, .17);
        break;
      case 'stream':
        bed('bandpass', 1280, .233, .217, .29);
        bed('bandpass', 437, .37, .52, .37);
        bed('highpass', 3670, .033, .37, .25);
        repeat(213, .81, () => {
          const f = 490 + Math.random() * 1030;
          const pan = side();
          burst(f, .18, .41, 0, .052, f * 1.62, pan);
          tone(f, f * 1.19, .027, .187, .038, 'sine', .018, pan);
        });
        break;
      case 'snow':
        bed('lowpass', 770, .32, .091, .45);
        bed('bandpass', 2770, .087, .173, .51);
        repeat(410, .72, () => {
          const pan = side();
          burst(3510, .066, .18, 0, .032, 2750, pan);
          burst(1350, .104, .25, .097, .047, 550, pan);
        });
        break;
      case 'city':
        bed('lowpass', 213, .53, .126, .24);
        bed('bandpass', 962, .131, .16, .42);
        repeat(3620, .81, () => {
          const pan = Math.random() < .5 ? -.78 : .78;
          burst(976, .316, 4.7, 0, 1.33, 272, pan);
          burst(193, .51, 4.4, .11, 1.46, 112, pan);
        });
        break;
      case 'pages':
        repeat(5780, .71, () => {
          const pan = side();
          burst(780, .42, .52, 0, .063, 2150, pan);
          burst(2940, .169, .78, .072, .196, 980, -pan);
          burst(1690, .179, .32, .36, .02, 550, -pan);
          burst(319, .56, .28, .48, .008, 135);
        });
        break;
      case 'room':
        bed('lowpass', 480, .35, .054, .13);
        bed('bandpass', 1240, .075, .12, .24);
        bed('highpass', 3020, .012, .087, .15);
        break;
      case 'vinyl':
        bed('bandpass', 2100, .115, .56, .13);
        bed('lowpass', 163, .24, .559, .33);
        repeat(153, .54, () => {
          const f = 1120 + Math.random() * 2940;
          burst(f, .14 + Math.random() * .32, .023 + Math.random() * .036, Math.random() * .14, .001, 670, side());
        });
    }
    return layer;
  }

  // Playing the sky uses the pentatonic scale of the current recording.
  pluck(position, key, echo) {
    this.unlock();
    if (!this.ctx || !this.volume) return;
    const steps = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24];
    const semitone = steps[Math.max(0, Math.min(10, Math.floor(position * 11)))] + key;
    const f = 261.626 * 2 ** (semitone / 12);
    const pan = Math.max(-.65, Math.min(.65, (position - .5) * 1.3));
    this.tone(this.fx, f, f, echo ? .064 : .13, 1.86, 0, 'sine', .015, pan);
    this.tone(this.fx, f * 2.004, f * 2, echo ? .025 : .032, 1.08, 0, 'sine', .015, pan);
    if (!echo) this.tone(this.fx, f, f, .026, 1.38, .32, 'sine', .015, -pan);
  }

  meow() {
    this.unlock();
    if (!this.ctx || !this.volume) return;
    this.tone(this.fx, 550, 853, .1, .32, 0, 'triangle', .12);
    this.tone(this.fx, 788, 372, .088, .47, .15, 'triangle', .059);
  }
}
