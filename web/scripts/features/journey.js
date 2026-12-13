/* A trip has its own wall-clock timeline, independent of the music transport. */
class FocusJourney {
  static stops = [
    ['落日海岸', 'Sunset Coast', 0, '列车沿着海岸线，驶向最后一缕阳光。'],
    ['金色田野', 'Golden Fields', 0.19, '稻浪一层一层，追着车窗往前跑。'],
    ['月下河谷', 'Moon Valley', 0.5, '循着瀑布的声音，山谷里亮起了月光。'],
    ['穿山隧道', 'Mountain Tunnel', 0.76, '灯光掠过窗沿，山的那一边就是星光。'],
    ['星见站', 'Hoshimi Station', 0.86, '远处的灯火越来越近，下一站，星见站。'],
  ];

  static showStop(index, arrived) {
    const [name, english, , caption] = FocusJourney.stops[index];
    document.title = `Neko FM · ${name}`;
    document.getElementById('station-name').textContent = name;
    document.getElementById('station-en').textContent = english;
    document.getElementById('frequency').textContent = `EXP. 0${index + 1}`;
    document.getElementById('station-caption').textContent = arrived ? '列车已到站，车票上留着你专注的时光。' : caption;
  }

  constructor({ world, snapshot, notify, begin, finish, onArrival, clock }) {
    Object.assign(this, { world, snapshot, notify, begin, finish, onArrival, clock });
    this.root = document.getElementById('trip');
    this.ticketBox = document.getElementById('tickets');
    this.minutes = 25;
    this.badge = document.getElementById('timer-label');
    this.display = document.getElementById('ride-clock');
    this.pauseBtn = document.getElementById('ride-pause');
    this.pauseBtn.onclick = () => this.toggle();
    this.tickets = this.load('tickets') || [];
  }

  load(kind) {
    try { return JSON.parse(localStorage.getItem(`neko-fm:${kind}:v2`)); }
    catch { return null; }
  }

  save() {
    try {
      localStorage.setItem('neko-fm:tickets:v2', JSON.stringify(this.tickets));
      localStorage.setItem('neko-fm:ride:v2', JSON.stringify(this.ride || null));
    } catch { this.notify('本次旅程仅在当前页面保留，请及时下载车票。'); }
  }

  async resume() {
    const ride = this.load('ride');
    if (!ride?.id || !(ride.length > 0) || !NEKO_STATIONS[ride.before?.scene]) return;
    await this.start(ride);
  }

  async start(saved) {
    if (this.ride || this.loading) return;
    this.loading = true;
    const start = this.root.querySelector('#start-ride');
    if (start) start.disabled = true;
    try {
      this.world.rideArt = await this.world.load('ride');
      await this.world.load('sunset');
    } catch {
      this.notify('沿途画面尚未准备好，请联网重试。');
      return;
    } finally {
      this.loading = false;
      if (start) start.disabled = false;
    }
    const before = saved?.before || this.snapshot();
    const length = this.minutes * 60000;
    const number = Math.random().toString(36).slice(2, 8).toUpperCase();
    this.ride = saved || {
      id: 'NF-' + number, length, before,
      deadline: Date.now() + length, paused: false, arrived: false,
    };
    this.world.tripClock = 0;
    this.world.trip = { index: 0, progress: 0 };
    this.stage = -1;
    this.begin(before, !!saved);
    document.body.classList.add('travelling');
    document.getElementById('riding').hidden = false;
    this.tick();
    this.save();
  }

  toggle() {
    const ride = this.ride;
    if (!ride || ride.arrived) return;
    if (ride.paused) ride.deadline = Date.now() + ride.remaining;
    else ride.remaining = Math.max(0, ride.deadline - Date.now());
    ride.paused = !ride.paused;
    this.save();
    this.tick();
    if (!this.root.hidden) this.render();
  }

  stop() {
    if (!this.ride) return;
    const { before } = this.ride;
    this.ride = null;
    this.world.transition();
    this.world.trip = null;
    this.save();
    document.body.classList.remove('travelling');
    document.getElementById('riding').hidden = true;
    this.badge.parentElement.classList.remove('on');
    this.badge.textContent = '专注';
    this.finish(before);
  }

  tick() {
    const ride = this.ride;
    if (!ride) return;
    const left = ride.paused ? ride.remaining : Math.max(0, ride.deadline - Date.now());
    const p = ride.arrived ? 1 : 1 - Math.min(1, left / ride.length);
    const index = FocusJourney.stops.filter(([, , at]) => p >= at).length - 1;
    const changed = this.stage !== index;
    if (changed && this.stage >= 0) this.world.transition();
    this.stage = index;
    this.world.trip = { index, progress: p, paused: ride.paused };
    const justArrived = !ride.arrived && p === 1;
    if (justArrived) {
      ride.arrived = true;
      const ticket = {
        id: ride.id, minutes: ride.length / 60000, at: ride.deadline, cat: this.snapshot().catName,
      };
      this.tickets = [ticket, ...this.tickets.filter(t => t.id !== ticket.id)];
      this.save();
    }
    if (changed || justArrived) FocusJourney.showStop(index, ride.arrived);
    const text = ride.arrived ? '已到站' : this.clock(Math.ceil(left / 1000));
    this.badge.textContent = text;
    this.badge.parentElement.classList.toggle('on', !ride.arrived);
    this.display.querySelector('time').textContent = text;
    this.display.querySelector('span').textContent = ride.arrived ? '领取车票' : ride.paused ? '已暂停' : `${index + 1} / 5`;
    this.display.style.setProperty('--route', `${p * 100}%`);
    this.pauseBtn.hidden = ride.arrived;
    this.pauseBtn.querySelector('use').setAttribute('href', ride.paused ? '#i-play' : '#i-pause');
    this.pauseBtn.setAttribute('aria-label', ride.paused ? '继续旅程' : '暂停旅程');
    if (!this.root.hidden) {
      const time = this.root.querySelector('time');
      if (time) time.textContent = text;
      this.root.querySelectorAll('[data-stop]').forEach((mark, i) => {
        mark.classList.toggle('passed', i <= index);
        mark.setAttribute('aria-current', String(i === index));
      });
    }
    if (justArrived) {
      if (!this.root.hidden && this.root.closest('dialog[open]')) this.render();
      this.onArrival();
    }
  }

  route() {
    return `<div class="route">${FocusJourney.stops.map(([name], i) =>
      `<span data-stop="${i}">${name}</span>`).join('')}</div>`;
  }

  render() {
    const box = this.root;
    const ride = this.ride;
    if (ride?.arrived) {
      box.innerHTML = '<p class="gold">欢迎抵达星见站，辛苦了。</p><div class="ticket-detail"></div><button class="action" id="leave-train">返回电台</button>';
      this.ticket(box.querySelector('.ticket-detail'), this.tickets.find(t => t.id === ride.id));
      box.querySelector('#leave-train').onclick = () => this.stop();
      return;
    }
    if (ride) {
      box.innerHTML = `<time class="focus-time"></time>${this.route()}
        <p class="helper">专注计时独立运行。你可以关闭此面板、自由听歌，或暂停旅程稍作休息。</p>
        <button class="action" id="resume-ride">${ride.paused ? '继续旅程' : '暂停旅程'}</button>
        <button class="link center-link" id="stop-ride">提前下车</button>`;
      box.querySelector('#resume-ride').onclick = () => this.toggle();
      const leave = box.querySelector('#stop-ride');
      leave.onclick = () => {
        if (leave.dataset.confirm) return this.stop();
        leave.dataset.confirm = 'yes';
        leave.textContent = '本次不会出票，再点一次确认下车';
        setTimeout(() => { delete leave.dataset.confirm; leave.textContent = '提前下车'; }, 4000);
      };
      this.tick();
      return;
    }
    box.innerHTML = `
      <div class="banner ticket-banner"><span>FOCUS EXPRESS</span><strong>落日海岸 → 星见站</strong></div>
      ${this.route()}
      <div class="time-marks" id="trip-length">
        ${[1, 15, 25, 45].map(n => `<button data-length="${n}">${n} 分钟</button>`).join('')}
      </div>
      <form>
        <label class="panel-row">专注时长（分钟）<input id="ride-length" type="number" min="1" max="180" step="1" required value="${this.minutes}"></label>
        <p class="helper">出发后会替换定时关闭。沿途经过五处风景，抵达时获得一张专属像素车票。</p>
        <button class="action" id="start-ride">出发</button>
      </form>`;
    const input = box.querySelector('input');
    const update = () => {
      if (input.validity.valid) this.minutes = Number(input.value);
      box.querySelectorAll('[data-length]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.length === input.value)));
    };
    input.oninput = update;
    box.querySelectorAll('[data-length]').forEach(b => {
      b.onclick = () => { input.value = b.dataset.length; update(); };
    });
    update();
    box.querySelector('form').onsubmit = event => { event.preventDefault(); update(); this.start(); };
  }

  async ticket(root, data) {
    if (!data) return;
    const canvas = document.createElement('canvas');
    canvas.width = 1500;
    canvas.height = 750;
    const c = canvas.getContext('2d');
    c.imageSmoothingEnabled = false;
    root.replaceChildren(canvas);
    c.fillStyle = '#fff0c9';
    c.fillRect(0, 0, 1500, 750);
    try {
      const art = await NekoAssets.image('ride', 'town');
      c.drawImage(art, 0, 48, 800, 251, 0, 0, 1180, 370);
    } catch { c.fillStyle = '#302850'; c.fillRect(0, 0, 1180, 370); }
    await document.fonts.ready;
    const text = (value, x, y, size, ink = '#252141', font = 'Space, NekoText', width = 1100) => {
      c.fillStyle = ink;
      c.font = `500 ${size}px ${font}, sans-serif`;
      c.fillText(value, x, y, width);
    };
    text('Neko FM', 52, 105, 77, '#ffdf85', 'Pixel');
    text('F O C U S   E X P R E S S', 55, 164, 27, '#ffffff');
    text('落日海岸', 52, 521, 87, '#1e2040', 'NekoType');
    text('星见站', 794, 521, 87, '#1e2040', 'NekoType');
    c.fillStyle = '#d96637';
    c.fillRect(469, 475, 243, 10);
    for (let i = 0; i < 5; i++) c.fillRect(680 + i * 10, 441 + i * 8, 10, 80 - i * 16);
    text(new Date(data.at).toLocaleString('zh-CN', { hour12: false }), 56, 648, 40);
    text(`同行：${data.cat}`, 760, 648, 39, '#633947', 'Space, NekoText', 394);
    c.fillStyle = '#f6c35d';
    c.fillRect(1180, 0, 320, 750);
    for (let y = 0; y < 750; y += 30) {
      c.fillStyle = '#1c1a39';
      c.fillRect(1176, y, 8, 16);
    }
    text('专注时间', 1234, 118, 49);
    text(`${data.minutes}`, 1233, 278, 126, '#28213e', 'Space', 234);
    text(data.minutes === 1 ? 'MINUTE' : 'MINUTES', 1235, 330, 33);
    text(data.id, 1235, 649, 34, '#28213e', 'Space', 222);
    for (let x = 0; x < 44; x++) {
      c.fillStyle = '#1c1a39';
      c.fillRect(1235 + x * 5, 437, 1 + data.id.charCodeAt(x % data.id.length) % 4, 135);
    }
    const link = document.createElement('a');
    link.download = `NekoFM-${data.id}.png`;
    link.href = canvas.toDataURL('image/png');
    link.className = 'link gold center-link';
    link.textContent = '下载专属车票 PNG';
    root.append(link);
  }

  collection() {
    const box = this.ticketBox;
    box.replaceChildren();
    if (!this.tickets.length) {
      box.innerHTML = '<p class="empty">完成一次专注旅程，领取第一张车票。</p><button data-open="trip" class="action">去乘车</button>';
      return;
    }
    const detail = document.createElement('div');
    detail.className = 'ticket-detail';
    box.append(detail);
    const select = document.createElement('select');
    select.setAttribute('aria-label', '选择车票');
    for (const item of this.tickets) {
      select.add(new Option(`${new Date(item.at).toLocaleDateString('zh-CN')} · ${item.minutes} 分钟 · ${item.id}`));
    }
    select.onchange = () => this.ticket(detail, this.tickets[select.selectedIndex]);
    box.prepend(select);
    select.onchange();
  }
}
