class SceneClock {
  static skies = {
    clear: '晴朗', rain: '雨幕', snow: '飘雪', mist: '薄雾', stars: '流星',
  };

  constructor(world, changed) {
    this.world = world;
    this.changed = changed;
    this.records = new Map();
    const el = id => document.getElementById(id);
    this.panel = el('climate');
    this.time = el('day-time');
    this.rate = el('rate');
    this.intensity = el('strength');
    this.seed = el('seed');
    this.tool = el('sky-clock');
    this.buttons = [];
    for (const [id, name] of Object.entries(SceneClock.skies)) {
      const b = document.createElement('button');
      b.dataset.weather = id;
      b.innerHTML = `<svg class="icon"><use href="#i-${id}"/></svg>${name}`;
      b.onclick = () => this.set({ weather: id });
      this.buttons.push(b);
      el('weathers').append(b);
    }
    this.time.oninput = () => this.set({ hour: this.time.valueAsNumber / 60, rate: '0' });
    this.rate.onchange = () => this.set({ rate: this.rate.value });
    this.intensity.oninput = () => this.set({ intensity: this.intensity.valueAsNumber / 100 });
    this.seed.onchange = () => this.set({ seed: Math.max(0, Math.min(999999, this.seed.valueAsNumber | 0)) });
    this.panel.querySelectorAll('[data-hour]').forEach(b => {
      b.onclick = () => this.set({ rate: '0', hour: Number(b.dataset.hour) });
    });
    el('roll-seed').onclick = () => this.set({ seed: 1 + Math.floor(Math.random() * 999999) });
    el('climate-reset').onclick = () => this.set(this.initial(this.station));
    el('clear-stars').onclick = () => {
      this.world.skyBook = [];
      this.world.emit('stars');
      this.render();
    };
  }

  initial(station) {
    return { weather: station.weather || 'clear', hour: station.hour, intensity: 0.63, seed: 0, rate: '1', anchor: Date.now() };
  }

  select(station, saved) {
    this.station = station;
    const local = this.records.get(station.art);
    this.value = saved ? { ...this.initial(station), ...saved, rate: '0', anchor: Date.now() } : local || this.initial(station);
    this.records.set(station.art, this.value);
    this.tick();
  }

  get hour() {
    const v = this.value;
    if (v.rate === 'local') {
      const now = new Date();
      return now.getHours() + now.getMinutes() / 60 + now.getSeconds() / 3600;
    }
    return ((v.hour + (Date.now() - v.anchor) * Number(v.rate) / 3600000) % 24 + 24) % 24;
  }

  get state() {
    const { seed, weather, intensity } = this.value;
    return { hour: this.hour, seed, weather, intensity };
  }

  set(attrs) {
    Object.assign(this.value, { hour: this.hour, anchor: Date.now() }, attrs);
    this.tick();
    this.render();
    this.changed();
  }

  tick() {
    const condition = this.state;
    if (this.world.trip) {
      condition.hour = 18 + this.world.trip.progress * 5.8;
      condition.weather = 'clear';
    }
    this.world.conditions({ ...condition, baseHour: this.station.hour });
    const { hour, weather } = condition;
    // Converting a slider minute to fractional hours and back can land just
    // below the original integer. Keep the thumb and the label in sync.
    const minute = Math.floor(hour * 60 + 1e-7) % 1440;
    const n = x => `${x}`.padStart(2, '0');
    this.label = `${n(Math.floor(minute / 60))}:${n(minute % 60)}`;
    const symbol = hour < 5 || hour > 19.5 ? 'night' : Math.abs(hour - 12) > 4.5 ? 'dusk' : 'clear';
    this.tool.querySelector('use').setAttribute('href', `#i-${weather === 'clear' ? symbol : weather}`);
    this.tool.querySelector('time').textContent = this.label;
    if (!this.panel.hidden) {
      this.time.value = minute;
      document.getElementById('time-value').textContent = this.label;
    }
  }

  render() {
    const { weather, intensity, rate, seed } = this.value;
    this.rate.value = rate;
    this.intensity.value = Math.round(intensity * 100);
    this.intensity.style.setProperty('--progress', `${this.intensity.value}%`);
    this.intensity.nextElementSibling.textContent = `${this.intensity.value}%`;
    this.intensity.parentElement.hidden = weather === 'clear';
    this.seed.value = seed;
    this.buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.weather === weather)));
    document.getElementById('clear-stars').hidden = this.station.art !== 'camp' || !this.world.skyBook.length;
    document.getElementById('world-hint').textContent = this.station.art === 'sunset'
      ? '换个种子，生成另一片山城和星空。拖动时刻可停在最喜欢的那一秒。' : this.station.hint;
    this.tick();
  }
}
