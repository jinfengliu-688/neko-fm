/* Only small snapshots, not audio/image binaries, belong in the journal.
   Delivery is based on the local clock and never sends a letter off device. */
class TravelJournal {
  constructor({ canvas, snapshot, restore, notify }) {
    Object.assign(this, { canvas, snapshot, restore, notify });
    this.mail = document.getElementById('mail');
    this.mixes = document.getElementById('mixes');
    this.letters = this.load('letters');
    this.presets = this.load('mixes');
    this.draft = '';
    this.nextDelivery = 0;
    this.tick();
    window.addEventListener('storage', event => {
      if (event.key === this.key('letters')) {
        this.letters = this.load('letters');
        this.tick(true);
      }
      if (event.key === this.key('mixes')) this.presets = this.load('mixes');
    });
  }

  key(kind) { return `neko-fm:${kind}:v2`; }

  load(kind) {
    try {
      const items = JSON.parse(localStorage.getItem(this.key(kind)));
      return Array.isArray(items) ? items.filter(row => row?.view && NEKO_STATIONS[row.view.scene]) : [];
    } catch { return []; }
  }

  commit(kind, rows) {
    try {
      localStorage.setItem(this.key(kind), JSON.stringify(rows));
    } catch {
      this.notify('无法写入本地存储，请检查空间和浏览器设置。');
      return false;
    }
    if (kind === 'letters') this.letters = rows;
    else this.presets = rows;
    this.tick(true);
    return true;
  }

  tick(force = false) {
    const now = Date.now();
    if (!force && now < this.nextDelivery) return;
    const due = this.letters.filter(row => !row.read && row.due <= now);
    const future = this.letters.filter(row => row.due > now);
    this.nextDelivery = Math.min(...future.map(row => row.due));
    document.getElementById('open-bag').classList.toggle('unread', !!due.length);
    document.getElementById('letter-count').textContent = due.length ? `${due.length} 封新来信 · 点击拆封 →`
      : future.length ? `${future.length} 封信正在路上 →` : '给未来的自己写一封信 →';
    if (!force && due.length && this.unread !== due.length) this.notify('时光邮局有新来信，去旅行箱看看吧。');
    this.unread = due.length;
    if (!force && !this.mail.hidden && this.mail.querySelector('.mail-list')) this.renderMail('inbox');
  }

  makeEntry() {
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 144;
    const ctx = canvas.getContext('2d');
    const src = this.canvas;
    const k = Math.max(canvas.width / src.width, canvas.height / src.height);
    ctx.drawImage(src, (canvas.width - src.width * k) / 2, (canvas.height - src.height * k) / 2, src.width * k, src.height * k);
    const entry = { sent: Date.now(), view: this.snapshot() };
    try { entry.photo = canvas.toDataURL('image/webp', 0.74); } catch { /* use the station cover */ }
    return entry;
  }

  stamp(date) {
    const d = new Date(date);
    const n = x => `${x}`.padStart(2, '0');
    return `${d.getFullYear()}-${n(d.getMonth() + 1)}-${n(d.getDate())} ${n(d.getHours())}:${n(d.getMinutes())}`;
  }

  describe(view) {
    return `${view.title} · ${view.time} · ${view.weather} / ${view.live ? '即时作曲' : view.track}`;
  }

  cover(entry) {
    const img = document.createElement('img');
    img.alt = '';
    img.src = entry.photo?.startsWith('data:image/') ? entry.photo : `assets/${NEKO_STATIONS[entry.view.scene].art}/preview.png`;
    return img;
  }

  remove(target, kind, row, repaint) {
    const button = document.createElement('button');
    button.className = 'link remove-entry';
    button.textContent = '删除';
    button.onclick = () => {
      if (!button.dataset.confirm) {
        button.dataset.confirm = 'yes';
        button.textContent = '确认删除';
        setTimeout(() => { delete button.dataset.confirm; button.textContent = '删除'; }, 3600);
        return;
      }
      const list = kind === 'letters' ? this.letters : this.presets;
      if (this.commit(kind, list.filter(item => item !== row))) repaint();
    };
    target.append(button);
  }

  renderMixes() {
    this.mixes.innerHTML = `
      <form class="save-mix">
        <input aria-label="搭配名称" maxlength="22" autocomplete="off" placeholder="给这份搭配起个名字">
        <button class="action">保存当前</button>
      </form>
      <p class="helper now-combo"></p>
      <div class="journal-list"></div>`;
    const form = this.mixes.querySelector('form');
    this.mixes.querySelector('.now-combo').textContent = this.describe(this.snapshot());
    form.onsubmit = event => {
      event.preventDefault();
      const entry = this.makeEntry();
      entry.label = form.querySelector('input').value.trim() || `${entry.view.title} · ${entry.view.time}`;
      if (this.commit('mixes', [entry, ...this.presets])) {
        this.renderMixes();
        this.notify('已保存风景、音乐、天气与混音');
      }
    };
    const list = this.mixes.querySelector('.journal-list');
    if (!this.presets.length) list.innerHTML = '<p class="empty">保存一次搭配，以后就能回到这一刻。</p>';
    for (const entry of this.presets) {
      const row = document.createElement('div');
      row.className = 'journal-row';
      row.innerHTML = '<button class="pick"><div><strong></strong><p></p></div></button>';
      const button = row.querySelector('button');
      button.prepend(this.cover(entry));
      button.querySelector('strong').textContent = entry.label;
      button.querySelector('p').textContent = this.describe(entry.view);
      button.onclick = () => this.restore(entry.view);
      this.remove(row, 'mixes', entry, () => this.renderMixes());
      list.append(row);
    }
  }

  renderMail(page = this.unread ? 'inbox' : 'write') {
    const composing = page === 'write';
    this.mail.innerHTML = `
      <div class="tab-pair grow">
        <button aria-pressed="${composing}">写给未来</button>
        <button aria-pressed="${!composing}">我的信箱 · ${this.letters.length}</button>
      </div>
      <p class="helper">只保存在当前浏览器，到期后在这里拆封。清除站点数据会删除信件。</p>`;
    const [write, inbox] = this.mail.querySelectorAll('button');
    write.onclick = () => this.renderMail('write');
    inbox.onclick = () => this.renderMail('inbox');
    if (composing) this.compose();
    else this.inbox();
  }

  compose() {
    const form = document.createElement('form');
    form.innerHTML = `
      <div class="letter-paper">
        <strong>给未来的我：</strong>
        <textarea aria-label="信件正文" maxlength="1600" placeholder="此刻的你，想对未来说些什么？" required></textarea>
        <p></p>
      </div>
      <label class="panel-row">送达时间<input type="datetime-local" required></label>
      <div class="time-marks">
        <button type="button">一分钟后</button><button type="button">明天</button>
        <button type="button">一周后</button><button type="button">明年</button>
      </div>
      <button class="action">封存这段时光</button>`;
    this.mail.append(form);
    const body = form.querySelector('textarea');
    const when = form.querySelector('input');
    body.value = this.draft;
    body.oninput = () => { this.draft = body.value; };
    form.querySelector('.letter-paper p').textContent = this.describe(this.snapshot());
    const local = date => this.stamp(date).replace(' ', 'T');
    when.min = local(Date.now() + 60000);
    const choices = form.querySelectorAll('.time-marks button');
    let shortcut = 1;
    const preset = index => {
      shortcut = index;
      choices.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
      if (index === null) return;
      const d = new Date();
      if (index === 0) d.setMinutes(d.getMinutes() + 1);
      if (index === 1 || index === 2) d.setDate(d.getDate() + (index === 1 ? 1 : 7));
      if (index === 3) d.setFullYear(d.getFullYear() + 1);
      when.value = local(d);
    };
    choices.forEach((button, i) => { button.onclick = () => preset(i); });
    when.oninput = () => preset(null);
    preset(1);
    form.onsubmit = e => {
      e.preventDefault();
      const due = shortcut === 0 ? Date.now() + 60_000 : new Date(when.value).getTime();
      if (!body.value.trim()) return this.notify('先写下一句话吧。');
      if (!(due > Date.now())) return this.notify('请选择未来的时间。');
      const entry = { ...this.makeEntry(), body: body.value.trim(), due, read: false };
      if (this.commit('letters', [entry, ...this.letters])) {
        this.draft = '';
        this.renderMail('inbox');
        this.notify('信已封好，到时请回到这台设备拆封。');
      }
    };
  }

  inbox() {
    const list = document.createElement('div');
    list.className = 'journal-list mail-list';
    this.mail.append(list);
    if (!this.letters.length) list.innerHTML = '<p class="empty">信箱里还没有信。</p>';
    for (const entry of this.letters) {
      const due = entry.due <= Date.now();
      const row = document.createElement('div');
      row.className = 'journal-row';
      row.innerHTML = '<button class="pick"><div><strong></strong><p></p></div></button>';
      const button = row.querySelector('.pick');
      button.prepend(this.cover(entry));
      button.querySelector('strong').textContent = `${entry.view.title} · ${due ? entry.read ? '重读' : '拆信' : '投递中'}`;
      button.querySelector('p').textContent = `${this.stamp(entry.due)} 送达`;
      button.disabled = !due;
      if (due) button.onclick = () => this.read(entry);
      this.remove(row, 'letters', entry, () => this.renderMail('inbox'));
      list.append(row);
    }
  }

  read(entry) {
    if (entry.due > Date.now()) return;
    entry.read = true;
    this.commit('letters', this.letters);
    this.mail.innerHTML = `
      <button class="link" id="inbox-back">← 返回信箱</button>
      <article class="letter-paper">
        <strong></strong><div></div><p></p>
      </article>
      <button class="action" id="restore-letter">重返寄信的那一刻</button>`;
    const article = this.mail.querySelector('article');
    article.prepend(this.cover(entry));
    article.querySelector('strong').textContent = `${this.stamp(entry.sent)} 寄出`;
    article.querySelector('div').textContent = entry.body;
    article.querySelector('p').textContent = this.describe(entry.view);
    this.mail.querySelector('#inbox-back').onclick = () => this.renderMail('inbox');
    this.mail.querySelector('#restore-letter').onclick = () => this.restore(entry.view);
  }
}
