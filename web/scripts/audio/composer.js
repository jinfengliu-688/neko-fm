/* A rolling, bar-at-a-time score. The audio clock plays the notes; the JS timer
   only refills the score. The owning sound layer cancels both on a retune. */
const NekoComposer = (() => {
  'use strict';

  // Bass and four inner voices, voiced close enough for common tones to carry
  // across chords. The lead and the sky instrument share the same transposition.
  const harmony = {
    C: [36, 52, 55, 59, 62], // Cmaj9
    D: [38, 53, 57, 60, 64], // Dm9
    E: [40, 52, 55, 59, 62], // Em7
    F: [41, 52, 55, 57, 60], // Fmaj9
    G: [43, 53, 57, 59, 62], // G9
    A: [33, 52, 55, 57, 60], // Am7
    S: [31, 50, 53, 57, 60], // G9sus4
    L: [36, 50, 52, 55, 57], // C6/9
    B: [35, 50, 53, 57, 59], // Bø7
  };

  // Each theme has a bank of half-phrases and two two-bar melodic cells.
  // Digits are diatonic degrees, dots let notes breathe, one slot = an eighth.
  const themes = {
    sunset: {
      bpm: 77, swing: .064, lead: 'nylon', room: .27, echo: .13,
      changes: ['FECADGCL', 'FGEADSGC', 'AFCEFDGC'],
      cells: ['3..5.6..', '.5.3..2.', '5.6..8.7', '6..5.3..'],
    },
    cafe: {
      bpm: 73, swing: .143, lead: 'tine', room: .21, echo: .055,
      changes: ['DGCEADGL', 'FBEADGCC', 'EADGFESC'],
      cells: ['.3.4..6.', '7..5.2..', '.6..5.32', '3.2..1..'],
    },
    camp: {
      bpm: 68, swing: .012, lead: 'reed', room: .37, echo: .14,
      changes: ['AFCLDEAC', 'CFAGFDSC', 'FCEADGCL'],
      cells: ['3..5.6', '5..2..', '6.8.7.', '5...3.'],
    },
    meadow: {
      bpm: 95, swing: .025, lead: 'felt', room: .23, echo: .06,
      changes: ['LFCGADGC', 'CFEDGCLC', 'FAEADSGL'],
      cells: ['5.32.1', '2.3.5.', '8..7.6', '3.5.6.'],
    },
    ocean: {
      bpm: 56, swing: 0, lead: 'reed', room: .49, echo: .21,
      changes: ['AAFEFDSS', 'DDAFEASL', 'FALEDFCA'],
      cells: ['3....5..', '..6...3.', '.8....7.', '5.......'],
    },
    moon: {
      bpm: 72, swing: .018, lead: 'glass', room: .4, echo: .26,
      changes: ['LEAFDSSL', 'FGEACFDS', 'CDEAFDGL'],
      cells: ['3..5..2...', '..3...7..6', '8....7..5.', '6..3......'],
    },
    spring: {
      bpm: 63, swing: 0, lead: 'cedar', room: .36, echo: .1,
      changes: ['DALFDASC', 'FLDACFSL', 'ALFCDSCL'],
      cells: ['.2...3.5', '6...5...', '8..6.5..', '..3.2...'],
    },
    neon: {
      bpm: 96, swing: .032, lead: 'synth', room: .19, echo: .16,
      changes: ['AFGCDEAA', 'EFGAFCGS', 'FGEADGCA'],
      cells: ['.6.3.5.6', '8..7..5.', '3.5..6.8', '.7.5.3..'],
    },
    library: {
      bpm: 83, swing: .041, lead: 'wood', room: .22, echo: .045,
      changes: ['LDGCEADG', 'FBEADGCL', 'CDESFDGC'],
      cells: ['3..2.3.5', '.6.5..3.', '2.3.4..6', '.8..7.5.'],
    },
    bedroom: {
      bpm: 60, swing: .016, lead: 'felt', room: .34, echo: .09,
      changes: ['CLAFEASC', 'FAEDGFCL', 'CADLFDGC'],
      cells: ['3...2.', '1..3..', '6..5.3', '2.....'],
    },
  };

  // Harmonic series, amplitude envelope (seconds), optional unison beating
  // in cents or a short, independently decaying inharmonic attack.
  const voices = {
    bass:  { harmonics: [1, .4, .21, .1, .08], attack: .017, decay: .69, tail: .32, bend: 15 },
    pad:   { harmonics: [1, .41, .22, .15, .08, .04], attack: .56, decay: .14, tail: 1.9, width: 6 },
    felt:  { harmonics: [1, .52, .21, .12, .09, .05, .03], attack: .015, decay: .85, tail: .85, width: 2.5 },
    tine:  { harmonics: [1, .08, .24, .035, .08], attack: .011, decay: .99, tail: .67, hit: [4.03, .21] },
    nylon: { harmonics: [1, .66, .34, .07, -.07, -.15, -.09], attack: .009, decay: 1.38, tail: .44, width: 1.8 },
    reed:  { harmonics: [1, .27, .11, .058], attack: .18, decay: .28, tail: .56, bend: -29, width: 3 },
    glass: { harmonics: [1, .19, .035, .086], attack: .069, decay: .67, tail: 1.15, hit: [5.48, .106] },
    cedar: { harmonics: [1, .31, -.18, -.25, -.09, .09, .13], attack: .013, decay: 1.13, tail: .59, bend: -16 },
    wood:  { harmonics: [1, .055, .024, .08], attack: .007, decay: 2.2, tail: .36, hit: [3.98, .33] },
    synth: { harmonics: [1, .45, .29, .19, .16, .115, .09, .07], attack: .046, decay: .56, tail: .36, width: 8, bend: -18 },
    pulse: { harmonics: [1, 0, .32, 0, .14, 0, .061], attack: .01, decay: 2.9, tail: .21 },
  };

  function randomStream(seed) {
    let state = seed | 0;
    return () => {
      state = (state + 0x6d2b79f5) | 0;
      let x = Math.imul(state ^ (state >>> 15), 1 | state);
      x ^= x + Math.imul(x ^ (x >>> 7), 61 | x);
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Share immutable instruments across station changes. This random stream
  // is independent of the score, even the first time the kit is constructed.
  const banks = new WeakMap();
  function instruments(ctx) {
    if (banks.has(ctx)) return banks.get(ctx);
    const random = randomStream(9531);
    const waves = {};
    for (const [name, voice] of Object.entries(voices)) {
      const partials = new Float32Array([0, ...voice.harmonics]);
      waves[name] = ctx.createPeriodicWave(new Float32Array(partials.length), partials);
    }
    const kit = {};
    for (const name of ['kick', 'rim', 'brush', 'hat']) {
      const buffer = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * .61), ctx.sampleRate);
      const data = buffer.getChannelData(0);
      let last = 0;
      for (let i = 0; i < data.length; i++) {
        const t = i / ctx.sampleRate;
        const noise = random() * 2 - 1;
        const air = noise - last;
        last = noise;
        if (name === 'kick') {
          data[i] = Math.sin(2 * Math.PI * (48 * t + 2.2 * (1 - Math.exp(-37 * t)))) * Math.exp(-11 * t);
        } else if (name === 'rim') {
          data[i] = (.42 * noise + .52 * Math.sin(2 * Math.PI * 184 * t)) * Math.exp(-22 * t);
        } else if (name === 'brush') {
          data[i] = (.48 * air + .28 * noise) * 31 * t * Math.exp(-19 * t);
        } else {
          data[i] = .53 * air * Math.exp(-49 * t);
        }
        data[i] *= Math.min(1, t * 650);
      }
      kit[name] = buffer;
    }
    const room = ctx.createBuffer(2, Math.ceil(ctx.sampleRate * 2.8), ctx.sampleRate);
    for (let side = 0; side < 2; side++) {
      const data = room.getChannelData(side);
      let energy = 0;
      for (let i = Math.floor(ctx.sampleRate * .021); i < data.length; i++) {
        const t = i / ctx.sampleRate;
        data[i] = (random() * 2 - 1) * Math.exp(-2.72 * t) * (1 - Math.exp(-45 * (t - .021)));
        energy += data[i] ** 2;
      }
      const gain = 1 / Math.sqrt(energy);
      for (let i = 0; i < data.length; i++) data[i] *= gain;
    }
    const bank = { waves, kit, room };
    banks.set(ctx, bank);
    return bank;
  }

  class Composer {
    constructor(layer, theme, key, seed) {
      this.layer = layer;
      this.ctx = layer.bus.context;
      this.theme = theme;
      this.style = themes[theme] || themes.sunset;
      this.key = key;
      this.seed = seed;
      this.random = randomStream(seed);
      this.beat = 60 / (this.style.bpm + this.random() * 3 - 1.5);
      this.meter = this.style.cells[0].length / 2;
      this.bank = instruments(this.ctx);
      this.space();
      this.bar = 0;
      this.next = this.ctx.currentTime + .048;
      layer.every(240, () => this.schedule());
    }

    // Only pitched instruments send to the room. Feed-forward taps cannot
    // sustain themselves after all their sources have been stopped.
    space() {
      const { ctx, layer, style } = this;
      this.keys = ctx.createGain();
      this.keys.connect(layer.bus);
      const send = ctx.createBiquadFilter();
      send.type = 'lowpass';
      send.frequency.value = 3300;
      this.keys.connect(send);
      const room = ctx.createConvolver();
      room.normalize = false;
      room.buffer = this.bank.room;
      const wet = ctx.createGain();
      wet.gain.value = style.room;
      send.connect(room).connect(wet).connect(layer.bus);
      for (const repeat of [1, 2]) {
        const tap = ctx.createDelay(2);
        tap.delayTime.value = this.beat * .75 * repeat;
        const gain = ctx.createGain();
        gain.gain.value = style.echo / repeat;
        const pan = ctx.createStereoPanner();
        pan.pan.value = repeat === 1 ? .48 : -.53;
        send.connect(tap).connect(gain).connect(pan).connect(layer.bus);
      }
    }

    pick(list) {
      return list[Math.floor(this.random() * list.length)];
    }

    time(at) {
      const swing = this.style.swing * (1 - Math.abs(2 * (at % 1) - 1));
      return this.next + (at + swing) * this.pulse + this.random() * .014;
    }

    note(name, pitch, at, beats, volume, position = 0) {
      const { ctx, bank } = this;
      const voice = voices[name];
      const t = this.time(at);
      const f = 440 * 2 ** ((pitch + this.key - 69) / 12);
      const gate = beats * this.pulse;
      const attack = Math.min(voice.attack, gate * .55);
      const duration = gate + voice.tail;
      const level = volume * this.expression * (.9 + this.random() * .17) * (voice.width ? .56 : 1);
      const env = ctx.createGain();
      env.gain.setValueAtTime(0, t);
      env.gain.linearRampToValueAtTime(level, t + attack);
      env.gain.exponentialRampToValueAtTime(level * Math.exp(-voice.decay * (gate - attack)), t + gate);
      env.gain.exponentialRampToValueAtTime(.00001, t + duration);

      const shade = ctx.createBiquadFilter();
      shade.type = 'lowpass';
      shade.Q.value = .48;
      shade.frequency.setValueAtTime(f * (name === 'pad' ? 1.5 : 7.5), t);
      shade.frequency.exponentialRampToValueAtTime(f * (name === 'pad' ? 4 : 1.8), t + attack + gate * .63);
      const pan = ctx.createStereoPanner();
      pan.pan.value = position;
      shade.connect(env).connect(pan).connect(name === 'bass' ? this.layer.bus : this.keys);

      const drift = this.random() * 3 - 1.5;
      const unison = voice.width ? [-voice.width / 2, voice.width / 2] : [0];
      for (const cents of unison) {
        const osc = ctx.createOscillator();
        osc.setPeriodicWave(bank.waves[name]);
        osc.frequency.value = f;
        osc.detune.setValueAtTime(cents + drift + (voice.bend || 0), t);
        osc.detune.linearRampToValueAtTime(cents + drift, t + attack + .038);
        osc.detune.linearRampToValueAtTime(cents - drift, t + duration);
        osc.connect(shade);
        this.layer.start(osc, t, duration);
      }
      if (voice.hit) {
        const strike = ctx.createOscillator();
        strike.frequency.value = f * voice.hit[0];
        const impact = ctx.createGain();
        impact.gain.setValueAtTime(voice.hit[1], t);
        impact.gain.exponentialRampToValueAtTime(.0001, t + .42);
        strike.connect(impact).connect(shade);
        this.layer.start(strike, t, .42);
      }
    }

    drum(name, at, volume) {
      const source = this.ctx.createBufferSource();
      source.buffer = this.bank.kit[name];
      source.playbackRate.value = .96 + this.random() * .08;
      const gain = this.ctx.createGain();
      gain.gain.value = volume * this.expression * (.86 + this.random() * .21);
      const pan = this.ctx.createStereoPanner();
      pan.pan.value = { kick: 0, rim: -.12, brush: .24, hat: -.29 }[name];
      source.connect(gain).connect(pan).connect(this.layer.bus);
      this.layer.start(source, this.time(at));
    }

    // Eight-bar question/answer, varied repeat, contrasting break, reprise.
    // Remember the motif across 32 bars but compose a new cadence each time.
    phrase(section) {
      const { changes } = this.style;
      if (section === 0) {
        this.head = this.pick([0, 2]);
        this.shift = this.pick([-1, 0, 0, 1]);
        this.verse = this.pick(changes);
      }
      const start = section === 2 ? this.pick(changes) : this.verse;
      this.changes = start.slice(0, 4) + this.pick(changes).slice(4);
      const head = section === 2 ? 2 - this.head : this.head;
      this.pairs = [head, 2 - head, head, this.pick([0, 2])];
      this.shifts = [this.shift, this.pick([-2, 0, 1]), this.shift + this.pick([0, 1, 2]), 0];
    }

    melody(chord, bar, section) {
      const { style, meter } = this;
      const pair = Math.floor(bar / 2);
      const cell = style.cells[this.pairs[pair] + bar % 2];
      const scale = [0, 2, 4, 5, 7, 9, 11];
      const starts = [];
      for (let j = 0; j < cell.length; j++) {
        if (cell[j] === '.' || (bar % 4 === 3 && j >= cell.length - 2)) continue;
        if (starts.length && this.random() < (section === 2 ? .42 : .09)) continue;
        starts.push(j);
      }
      for (let i = 0; i < starts.length; i++) {
        const j = starts[i];
        const degree = Math.max(0, Number(cell[j]) - 1 + this.shifts[pair]);
        let pitch = 60 + scale[degree % 7] + Math.floor(degree / 7) * 12;
        const cadence = bar % 4 === 3 && i === starts.length - 1;
        // Resolve accents onto chord tones; unaccented steps can pass freely.
        if (!i || j % 2 === 0 || cadence) {
          const choices = cadence ? [chord[0], chord[0] + 7] : chord;
          const near = choices.map(p => p + 12 * Math.round((pitch - p) / 12));
          pitch = near.reduce((a, b) => Math.abs(a - pitch) <= Math.abs(b - pitch) ? a : b);
        }
        const next = (starts[i + 1] ?? cell.length) / 2;
        const hold = (next - j / 2) * (cadence ? .66 : .94);
        const at = j / 2;
        const level = (j % 2 ? .159 : .184) * (style.lead === 'wood' ? 1.28 : 1);
        if (j > 0 && this.random() < .12) {
          this.note(style.lead, pitch - 2, at - .105, .12, .056, .11);
        }
        this.note(style.lead, pitch, at, hold, level, .09);
        if (section === 1 && i === 0 && bar % 2 === 0) {
          this.note('glass', pitch + 12, at + .035, Math.min(hold, 1.45), .038, -.35);
        }
      }
      if (section === 3 && bar % 2 === 1 && bar !== 7) {
        this.note('reed', chord[2], meter / 2, meter * .53, .063, -.4);
      }
    }

    arrange(chord, bar, section) {
      const [root, ...keys] = chord;
      const fifth = chord === harmony.B ? 6 : 7;
      const light = (section === 2 && bar < 4) || bar === 7;
      const alternate = bar % 2 === 1;
      // Raise one inner voice for the answer without crowding the top note.
      if (section % 2 && bar >= 4 && keys[3] - keys[0] <= 10) keys.push(keys.shift() + 12);
      const note = this.note.bind(this);
      const bass = (at, length, level, step = 0) => note('bass', root + step, at, length, level);
      const roll = (name, order, at, gap, length, level) => {
        order.forEach((voice, i) => note(name, keys[voice], at + gap * i, length, level, (voice - 1.5) * .31));
      };
      const pad = level => roll('pad', [0, 2, 3], 0, .065, this.meter + .27, level);
      const hits = (name, offsets, level) => {
        if (!light) for (const offset of offsets) this.drum(name, offset, level);
      };
      switch (this.theme) {
        case 'cafe': { // Brushed swing, walking into the following root.
          bass(0, 1.68, .25);
          bass(2, 1.37, .19, fifth);
          if (alternate && !light) {
            const next = harmony[this.changes[bar + 1]][0];
            note('bass', next + (root > next ? 1 : -1), 3.5, .39, .127);
          }
          roll('felt', [0, 1, 2, 3], alternate ? .5 : 0, .019, 1.45, .104);
          if (!light) roll('felt', [0, 1, 3], alternate ? 2 : 2.5, .013, .85, .078);
          hits('kick', [0, 2], .134);
          hits('brush', [1, 3], .149);
          hits('hat', [0, 1, 1.5, 2, 3, 3.5], .041);
          break;
        }
        case 'camp': // Six eighth notes under a long, breathy line.
          bass(0, 1.59, .187);
          bass(1.5, 1.34, .142, fifth);
          pad(.046);
          roll('nylon', alternate ? [0, 2, 1, 3, 2, 1] : [0, 1, 3, 2, 1, 2], 0, .5, 1.36, .128);
          if (bar === 3 || bar === 6) note('glass', keys[2] + 12, 2.5, 1.85, .071, -.49);
          break;
        case 'meadow': // A three-beat strum and an answering woodwind.
          bass(0, 1.78, .218);
          roll('nylon', [0, 1, 2], 1, .032, .86, .123);
          roll('nylon', [3, 2, 1], 2, .026, .87, .095);
          if (alternate || light) roll('reed', [1, 3], 0, .27, 2.59, .062);
          hits('kick', [0], .126);
          hits('brush', [1, 2], .095);
          break;
        case 'ocean':
          note('pad', root, 0, 4.38, .161);
          pad(.081);
          roll('glass', alternate ? [3, 2, 0] : [0, 2, 3], .34, 1.13, 2.38, .095);
          break;
        case 'moon': // Five beats grouped 3 + 2.
          pad(.067);
          bass(0, 2.76, .199);
          bass(3, 1.85, .147, 12);
          roll('tine', [0, 3, 2], 0, 1.5, 1.85, .115);
          if (!light) roll('pulse', [1, 3], 3.5, .75, .64, .074);
          hits('kick', [0, 3], .118);
          break;
        case 'spring':
          note('pad', root, 0, 4.26, .121);
          note('nylon', root + 12, 0, 3.68, .227, -.24);
          pad(.062);
          roll('cedar', alternate ? [0, 2, 1, 3] : [0, 1, 3, 2], 0, .75, 1.69, .132);
          note('reed', keys[2], 1.5, 2.47, .106, .34);
          if (!light) note('wood', keys[0], 3.25, .59, .127, -.4);
          break;
        case 'neon':
          pad(.044);
          for (const [at, step] of [[0, 0], [.75, 12], [2, 0], [3.5, fifth]]) {
            bass(at, .54, step ? .159 : .204, step);
          }
          roll('pulse', alternate ? [0, 2, 3, 1, 0, 2, 3] : [1, 3, 2, 0, 1, 3, 2], .5, .5, .46, .124);
          hits('kick', alternate ? [0, 1.75, 2.5] : [0, 2], .24);
          hits('rim', [1, 3], .155);
          hits('hat', [.5, 1.5, 2.5, 3.5], .063);
          break;
        case 'library':
          bass(0, 1.79, .209);
          bass(2, 1.63, .174, fifth);
          for (const at of (alternate ? [.5, 2, 3.5] : [0, 1.5, 3])) {
            roll('nylon', [0, 1, 2, 3], at, .015, .78, .107);
          }
          hits('rim', alternate ? [1, 2] : [0, 1.5, 3], .088);
          hits('brush', [.5, 1.5, 2.5, 3.5], .078);
          break;
        case 'bedroom':
          note('felt', root, 0, 3.23, .228, -.17);
          roll('felt', [0, 2, 1], .55, .72, 2.07, .119);
          pad(.048);
          if (alternate && !light) note('glass', keys[3] + 12, 2.5, 2.25, .054, .44);
          break;
        default: // Sunset: a laid-back backbeat and off-beat electric keys.
          bass(0, light ? 3.67 : 2.35, .241);
          if (!light) bass(2.5, 1.26, .166, this.pick([0, fifth, 12]));
          roll('tine', [0, 1, 2, 3], 0, .019, 2.84, .099);
          if (!light) roll('tine', [1, 2, 3], alternate ? 1.5 : 2.5, .012, .95, .068);
          pad(.039);
          hits('kick', alternate ? [0, 1.5, 2.5] : [0, 2.5], .235);
          hits('rim', [1.02, 3.02], .147);
          hits('hat', [.5, 1.5, 2, 2.5, 3.5], .054);
      }
    }

    schedule() {
      const now = this.ctx.currentTime;
      // Don't dump missed beats into a single frame after a sleeping tab wakes.
      if (this.next < now) this.next = now + .035;
      while (this.next < now + 1.45) {
        const section = Math.floor(this.bar / 8) % 4;
        const bar = this.bar % 8;
        if (!bar) this.phrase(section);
        this.expression = [.97, 1.05, .85, 1][section] * (.93 + .12 * Math.sin(bar * Math.PI / 7));
        this.pulse = this.beat * (1 + (bar === 7 ? .029 : 0) + .006 * Math.sin(this.bar * 1.63));
        const chord = harmony[this.changes[bar]];
        this.arrange(chord, bar, section);
        this.melody(chord, bar, section);
        this.next += this.meter * this.pulse;
        this.bar++;
      }
    }
  }
  return Composer;
})();
