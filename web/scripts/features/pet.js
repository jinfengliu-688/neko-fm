(() => {
  'use strict';

  const $ = id => document.getElementById(id);
  const saveKey = 'neko-fm:station-cat:v1';
  const clothes = [
    { id: 'sprout', name: '薄荷芽', cost: 0 },
    { id: 'bow', name: '蝴蝶结', cost: 0 },
    { id: 'flower', name: '小雏菊', cost: 5 },
    { id: 'beret', name: '贝雷帽', cost: 15 },
    { id: 'crown', name: '星星冠', cost: 30 },
  ];
  const maxBond = clothes[clothes.length - 1].cost;
  const ranks = ['新朋友', '小旅伴', '好搭档', '知心好友'];

  // Row in studio/pet.py, duration in ms, and a still for reduced motion.
  const clips = {
    idle: [0, 4300, 0], listen: [1, 1760, 4], sleep: [2, 4200, 5], stretch: [3, 2650, 8],
    chase: [4, 2450, 8], rain: [5, 3500, 5], fireflies: [6, 3400, 6], steam: [7, 3600, 7],
    neon: [8, 1920, 6], float: [9, 3200, 7], bubbles: [10, 3000, 8], read: [11, 4500, 5],
    pat: [12, 1650, 6], feed: [13, 2250, 2], arrive: [14, 2000, 7], breeze: [15, 3000, 4],
  };
  const visits = {
    sunset: ['breeze', '海风把我的胡须吹歪啦。'],
    cafe: ['rain', '听，雨点也在敲节拍。'],
    camp: ['fireflies', '有颗小星星飞到爪子上了！'],
    meadow: ['chase', '差一点就碰到蝴蝶啦！'],
    spring: ['steam', '泡暖了爪子，想打个盹。'],
    neon: ['neon', '那盏霓虹灯也在跟着摇。'],
    moon: ['float', '轻轻一跳，就能摸到星星。'],
    ocean: ['bubbles', '想寄一封信给那头鲸。'],
    library: ['read', '翻慢一点，我还没看完呢。'],
    bedroom: ['sleep', '枕头分你一半，晚安喵。'],
  };

  function cleanName(text) {
    return typeof text === 'string' ? Array.from(text.trim()).slice(0, 8).join('') : '';
  }

  function load() {
    let data;
    try { data = JSON.parse(localStorage.getItem(saveKey)); } catch { /* Session only. */ }
    const bond = Number.isInteger(data?.bond) ? Math.max(0, Math.min(data.bond, maxBond)) : 0;
    const worn = clothes.find(item => item.id === data?.worn && item.cost <= bond);
    return { name: cleanName(data?.name) || '小墨', bond, worn: worn?.id || '' };
  }

  class StationCat {
    constructor({ meow, open, notify }) {
      this.meow = meow;
      this.notify = notify;
      this.data = load();
      this.motion = matchMedia('(prefers-reduced-motion: reduce)');
      this.cat = $('cat');
      this.bubble = $('cat-says');
      this.sprites = [this.cat.querySelector('.kitten')];
      this.sprites[0].classList.add('pet-sprite');
      this.place = visits.sunset;
      this.pats = 0;
      this.refresh();
      this.pose('idle');

      this.bubble.classList.add('pet-talk');
      this.bubble.innerHTML = `<span></span><button type="button" aria-haspopup="dialog"
        aria-label="进入电台猫养成小窝">去小窝<svg class="icon" aria-hidden="true"><use href="#i-right"/></svg></button>`;
      this.cat.addEventListener('click', () => this.care('pat', true));
      this.bubble.querySelector('button').onclick = () => {
        // Give the dialog a persistent focus target to return to.
        this.cat.focus({ preventScroll: true });
        this.hideBubble();
        open();
      };
      this.bubble.onfocusin = this.bubble.onpointerenter = () => clearTimeout(this.dismiss);
      this.bubble.onfocusout = this.bubble.onpointerleave = () => this.dismissLater();
      this.motion.addEventListener('change', () => this.rest());
    }

    get name() { return this.data.name; }

    save() {
      try { localStorage.setItem(saveKey, JSON.stringify(this.data)); }
      catch {
        if (!this.sessionOnly) this.notify('无法保存，改动仅在本次收听时有效');
        this.sessionOnly = true;
      }
      this.refresh();
    }

    hideBubble() {
      clearTimeout(this.dismiss);
      this.bubble.classList.remove('seen');
    }

    dismissLater() {
      clearTimeout(this.dismiss);
      this.dismiss = setTimeout(() => {
        if (!this.bubble.contains(document.activeElement)) this.hideBubble();
      }, 5500);
    }

    say(text) {
      this.bubble.firstElementChild.textContent = text;
      this.bubble.classList.add('seen');
      this.dismissLater();
    }

    greeting() {
      if (this.night && !this.pats) return '夜深啦，听完这首就休息吧。';
      if (this.focus) return '我会轻轻地陪你专注。';
      return [this.place[1], `${this.name}蹭了蹭你的手。`, '划过天空，星星会唱歌。'][this.pats % 3];
    }

    pose(move) {
      this.move = move;
      const [row, duration, still] = clips[move];
      for (const sprite of this.sprites) {
        sprite.dataset.motion = move;
        sprite.style.setProperty('--pet-row', row);
        sprite.style.setProperty('--pet-speed', `${duration}ms`);
        sprite.style.setProperty('--pet-still', still);
        for (const animation of sprite.getAnimations()) animation.currentTime = 0;
      }
    }

    rest() {
      clearTimeout(this.ending);
      this.ending = null;
      this.nextVisit = performance.now() + 14000;
      let base = this.motion.matches && this.place !== visits.sunset ? this.place[0] : 'idle';
      if (this.night || this.place === visits.bedroom) base = 'sleep';
      if (this.playing) base = 'listen';
      if (this.focus) base = 'read';
      this.pose(base);
    }

    once(move) {
      clearTimeout(this.ending);
      this.pose(move);
      this.ending = setTimeout(() => this.rest(), clips[move][1]);
    }

    update({ scene, playing, hour, focus }) {
      const night = hour >= 23 || hour < 5;
      const first = this.scene === undefined;
      const newPlace = scene !== this.scene;
      const changed = newPlace || night !== this.night || playing !== this.playing || focus !== this.focus;
      if (changed) {
        const midnight = !first && !this.night && night;
        const wake = this.move === 'sleep' && !night && !playing;
        if (newPlace) this.hideBubble();
        if (newPlace || this.night !== night) this.pats = 0;
        this.scene = scene;
        this.place = visits[scene] || visits.sunset;
        this.night = night;
        this.playing = playing;
        this.focus = focus;
        this.visits = scene === 'sunset' ? 0 : 1;
        if (midnight && !focus && !document.hidden && !$('panel').open && this.cat.offsetWidth) {
          this.say(this.greeting());
        }
        // A track change or a focus timer tick must not interrupt a pat or meal.
        if (['pat', 'feed', 'arrive'].includes(this.move)) return;
        if (focus || this.motion.matches) this.rest();
        else if (newPlace && !(first && scene === 'sunset')) this.once(this.place[0]);
        else if (wake) this.once('stretch');
        else if (first && night && !playing) this.once('idle');
        else this.rest();
      } else if (!document.hidden && !this.ending && !focus && this.move !== 'sleep' &&
                 !this.motion.matches && performance.now() >= this.nextVisit) {
        this.once(this.visits++ % 3 === 0 ? 'stretch' : this.place[0]);
      }
    }

    grow(points, reply) {
      const before = this.data.bond;
      this.data.bond = Math.min(maxBond, before + points);
      if (before === this.data.bond) return reply;
      this.save();
      const prize = clothes.find(item => item.cost > before && item.cost <= this.data.bond);
      return prize ? `解锁了「${prize.name}」，戴上试试吧！` : reply;
    }

    care(action, outside = false) {
      const feeding = action === 'feed';
      const line = outside ? this.greeting() : feeding ? '小鱼干真香，连爪子也要舔干净。' : '呼噜噜，最喜欢你摸下巴啦。';
      const reply = this.grow(feeding ? 3 : 1, line);
      this.once(action);
      if (outside) {
        this.pats++;
        this.say(reply);
      } else $('pet-reply').textContent = reply;
      if (!feeding) this.meow();
    }

    arrive() {
      const reply = this.grow(5, '到站啦！一起伸个懒腰吧。');
      this.once('arrive');
      if ($('panel').open && !$('pet').hidden) $('pet-reply').textContent = reply;
      else if (!this.cat.offsetWidth || document.body.classList.contains('immersive')) this.notify(reply);
      else this.say(reply);
    }

    wear(item) {
      if (item && item.cost > this.data.bond) {
        $('pet-reply').textContent = `还差 ${item.cost - this.data.bond} 点亲密度，就能戴上${item.name}。`;
        return;
      }
      this.data.worn = item?.id || '';
      this.save();
      this.once('pat');
      $('pet-reply').textContent = item ? `戴好${item.name}，一起出发吧。` : '戴上耳机就准备好啦。';
    }

    refresh() {
      const { name, bond, worn } = this.data;
      this.cat.setAttribute('aria-label', `摸摸电台猫${name}，点气泡去小窝`);
      this.cat.title = `摸摸${name}，点气泡去小窝`;
      const accessory = worn ? new URL(`assets/pet/${worn}.png`, document.baseURI) : null;
      for (const sprite of this.sprites) {
        sprite.style.setProperty('--pet-wear', accessory ? `url("${accessory.href}")` : 'none');
      }
      if (!this.built) return;
      $('pet-name').textContent = name;
      $('pet-bond').value = bond;
      $('pet-score').textContent = `${bond} / ${maxBond}`;
      $('pet-pat').querySelector('small').textContent = bond === maxBond ? '' : '+1';
      $('pet-feed').querySelector('small').textContent = bond === maxBond ? '' : `+${Math.min(3, maxBond-bond)}`;
      $('pet-off').hidden = !worn;
      const next = clothes.find(item => item.cost > bond);
      const count = clothes.filter(item => item.cost <= bond).length;
      const level = 1 + clothes.filter(item => item.cost > 0 && item.cost <= bond).length;
      $('pet-level').textContent = `Lv.${level}`;
      $('pet-rank').textContent = ranks[level - 1];
      $('pet-count').textContent = `已解锁 ${count} / ${clothes.length}`;
      $('pet-tip').textContent = next ? `再攒 ${next.cost-bond} 点亲密度解锁${next.name}，专注到站可得 5 点。` :
        '配饰都集齐了！下一程也一起走吧。';
      clothes.forEach(({ id, name, cost }, index) => {
        const button = $('pet-items').children[index];
        button.setAttribute('aria-pressed', id === worn);
        button.setAttribute('aria-disabled', cost > bond);
        button.setAttribute('aria-label', cost > bond ? `${name}，亲密度 ${cost} 解锁` : name);
      });
    }

    build() {
      $('pet').innerHTML = `
        <div class="pet-window">
          <div class="pet-portrait" aria-hidden="true"><span class="pet-sprite"></span></div>
          <div class="pet-profile">
            <div class="pet-rank"><b id="pet-level"></b><span id="pet-rank"></span></div>
            <div class="pet-identity">
              <bdi id="pet-name"></bdi>
              <button type="button" id="pet-edit" aria-expanded="false" aria-controls="pet-rename">
                <i class="pet-icon" style="--tile:9"></i>改名</button>
            </div>
            <div class="pet-affinity"><i class="pet-icon" style="--tile:7"></i>亲密度<span id="pet-score"></span></div>
            <progress id="pet-bond" max="${maxBond}" aria-label="亲密度"></progress>
          </div>
        </div>
        <form id="pet-rename" hidden>
          <input id="pet-input" aria-label="电台猫名字" maxlength="8" placeholder="取个名字" autocomplete="off">
          <button type="submit">保存</button><button type="button" id="pet-cancel">取消</button>
        </form>
        <p id="pet-reply" role="status"></p>
        <div class="pet-actions">
          <button type="button" id="pet-pat"><i class="pet-icon" style="--tile:5"></i>摸摸<small></small></button>
          <button type="button" id="pet-feed"><i class="pet-icon" style="--tile:6"></i>喂小鱼<small></small></button>
        </div>
        <div class="pet-closet">
          <h3>小衣橱</h3><span id="pet-count"></span>
          <button type="button" id="pet-off">摘下配饰</button>
        </div>
        <div id="pet-items" role="group" aria-label="像素配饰"></div>
        <p id="pet-tip"></p>`;
      this.sprites.push($('pet').querySelector('.pet-sprite'));
      clothes.forEach((item, index) => {
        const button = document.createElement('button');
        button.type = 'button';
        button.innerHTML = `<i class="pet-icon" style="--tile:${index}"></i><span></span><i class="pet-lock pet-icon" style="--tile:8"></i>`;
        button.querySelector('span').textContent = item.name;
        button.onclick = () => this.wear(this.data.worn === item.id ? null : item);
        $('pet-items').append(button);
      });
      $('pet-pat').onclick = () => this.care('pat');
      $('pet-feed').onclick = () => this.care('feed');
      $('pet-off').onclick = () => {
        $('pet-items').querySelector('[aria-pressed="true"]').focus();
        this.wear(null);
      };

      const form = $('pet-rename'), input = $('pet-input'), edit = $('pet-edit');
      const editing = on => {
        form.hidden = !on;
        edit.setAttribute('aria-expanded', on);
        if (on) {
          input.value = this.name;
          input.focus();
          input.select();
        } else {
          $('pet-reply').textContent = this.greeting();
          edit.focus();
        }
      };
      edit.onclick = () => editing(form.hidden);
      $('pet-cancel').onclick = () => editing(false);
      form.onkeydown = event => {
        if (event.key !== 'Escape' || event.isComposing) return;
        event.preventDefault();
        editing(false);
      };
      form.onsubmit = event => {
        event.preventDefault();
        const name = cleanName(input.value);
        if (!name) {
          $('pet-reply').textContent = '名字要有一到八个字哦。';
          input.focus();
          return;
        }
        this.data.name = name;
        this.save();
        editing(false);
        $('pet-reply').textContent = `喵，我叫${name}！`;
      };
      this.built = true;
      this.pose(this.move);
    }

    render() {
      this.hideBubble();
      if (!this.built) this.build();
      if (!$('pet-rename').contains(document.activeElement)) {
        $('pet-rename').hidden = true;
        $('pet-edit').setAttribute('aria-expanded', 'false');
      }
      this.refresh();
      $('pet-reply').textContent = this.greeting();
    }
  }

  globalThis.StationCat = StationCat;
})();
