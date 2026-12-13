(() => {
  'use strict';

  const stations = NEKO_STATIONS;
  const tracks = NEKO_TRACKS;

  const $ = id => document.getElementById(id);
  const all = selector => document.querySelectorAll(selector);
  const icon = name => `<svg class="icon" aria-hidden="true"><use href="#i-${name}"/></svg>`;
  const setIcon = (button, name) => button.querySelector('use').setAttribute('href', `#i-${name}`);
  const label = (button, text, hint = text) => {
    button.setAttribute('aria-label', text);
    button.title = hint;
  };
  const clock = seconds => {
    const n = Math.max(0, Math.round(seconds));
    return `${String(Math.floor(n / 60)).padStart(2, '0')}:${String(n % 60).padStart(2, '0')}`;
  };
  const audio = $('audio');
  const sound = new Soundscape(audio);
  const panel = $('panel');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const world = new PixelWorld($('world'), (x, echo) => sound.pluck(x, tracks[current].key, echo), effect => {
    if (effect === 'fire') {
      applyMix();
      notify('添了一根柴，火光更暖了');
    } else if (effect === 'stars') {
      if (persist()) notify(world.skyBook.length ? '星座已留在星河营地' : '已收起星座');
    } else if (effect === 'trail') {
      persist();
    } else if (effect === 'mail') {
      openPanel('mail');
    }
  });
  const sky = new SceneClock(world, applyMix);

  const storeKey = 'neko-fm:preferences:v1';
  let stored;
  try {
    stored = JSON.parse(localStorage.getItem(storeKey)) || {};
  } catch { stored = {}; }
  const validLevel = n => Number.isFinite(n) && n >= 0 && n <= 100;
  const likes = new Set(Array.isArray(stored.likes) ? stored.likes.filter(id => tracks[id]) : []);
  const levels = stations.map((station, index) => {
    const mix = stored.mixes?.[index];
    return Array.isArray(mix) && mix.length === 4 && mix.every(validLevel) ? mix : [...station.levels];
  });
  const voices = stations.map((station, i) => station.sounds.map((type, j) => {
    const key = stored.voices?.[i]?.[j];
    return Object.hasOwn(NEKO_AUDIO, key) ? key : type;
  }));
  const sceneLikes = new Set(Array.isArray(stored.sceneLikes) ? stored.sceneLikes : []);
  world.skyBook = Array.isArray(stored.stars) ? stored.stars.slice(-16) : [];
  world.lastTrail = stored.trail || [];
  let pinned = !!stored.pinned;
  let live = false;
  let liveSince = null;
  let liveElapsed = 0;
  let loadingSong;
  let sourceVersion = 0;
  const playing = () => live ? liveSince !== null : !audio.paused && !audio.ended;
  const uptime = () => liveElapsed + (liveSince === null ? 0 : (performance.now() - liveSince) / 1000);
  let volume = validLevel(stored.volume) ? stored.volume : 72;
  let muted = false;
  let fade = 1;
  let current = 0;
  let scene = -1;
  let mode = 0;
  let savedOnly = false;
  let playingSaved = false;
  let timer = null;
  let endTimer;
  let request = 0;

  function persist() {
    try {
      localStorage.setItem(storeKey, JSON.stringify({
        likes: [...likes], mixes: levels, voices, volume, pinned, sceneLikes: [...sceneLikes],
        stars: world.skyBook, trail: world.lastTrail,
      }));
      return true;
    } catch {
      notify('浏览器未允许存储，改动只在本次收听有效。');
      return false;
    }
  }

  function message(element, text, duration = 2200) {
    element.textContent = text;
    element.classList.add('seen');
    clearTimeout(element.dismiss);
    element.dismiss = setTimeout(() => element.classList.remove('seen'), duration);
  }
  const notify = text => message(panel.open ? $('panel-notice') : $('notice'), text);
  const pet = new StationCat({ meow: () => sound.meow(), notify, open: () => openPanel('pet') });
  const updatePet = () => pet.update({
    scene: stations[scene].art, playing: playing(), hour: world.hour, focus: !!journey.ride && !journey.ride.arrived,
  });
  const journal = new TravelJournal({ canvas: world.canvas, snapshot, restore, notify });
  const journey = new FocusJourney({
    world, snapshot, notify, clock,
    begin(before, resumed) {
      stopTimer();
      if (panel.open) panel.close();
      drawScene(0);
      if (resumed) tune(before.trackId, false);
      else if (!playing()) play();
      applyMix();
    },
    finish(before) {
      panel.close();
      drawScene(before.scene);
      applyMix();
    },
    onArrival() {
      pet.arrive();
      if (!panel.open && !document.hidden) openPanel('trip');
      else notify('星见站到了，车票已放进旅行箱。');
    },
  });
  const captures = new Souvenirs({
    canvas: world.canvas, snapshot, notify, audioStream: recordingStream,
    animate(enabled) {
      world.recording = enabled;
      world.setCovered(!enabled && panel.open);
    },
  });

  function snapshot() {
    const station = stations[scene];
    return {
      title: $('station-name').textContent, english: $('station-en').textContent,
      frequency: station.frequency, time: sky.label, track: tracks[current].title, catName: pet.name,
      weather: SceneClock.skies[world.weather], seed: world.seed, trail: world.lastTrail,
      scene, trackId: current, live, position: pendingSeek ?? audio.currentTime,
      climate: { ...sky.state, hour: world.hour, weather: world.weather },
      levels: levels[scene].slice(), voices: voices[scene].slice(),
      stars: world.skyBook, fire: world.fire, stage: world.trip?.index,
      tripProgress: world.trip?.progress, tripClock: world.trip ? world.tripClock : undefined,
    };
  }

  async function restore(view) {
    if (journey.ride) return notify('请先结束正在进行的专注旅程。');
    if (!tracks[view.trackId] || !stations[view.scene]) return notify('这份搭配的音源不可用。');
    sound.unlock();
    const stop = FocusJourney.stops[view.stage];
    if (stop) {
      try { world.rideArt = await world.load('ride'); }
      catch { return notify('暂时无法载入沿途风景，请联网重试。'); }
    }
    panel.close();
    pause();
    stopTimer();
    if (stop) {
      world.tripClock = view.tripClock ?? 0;
      world.trip = { index: view.stage, paused: true, progress: view.tripProgress ?? stop[2], memory: true };
    } else world.trip = null;
    world.fire = view.fire || 0;
    world.lastTrail = view.trail || [];
    if (view.stars?.length && view.scene === 2) {
      const unique = new Map([...world.skyBook, ...view.stars].map(path => [JSON.stringify(path), path]));
      world.skyBook = Array.from(unique.values()).slice(-16);
    }
    pinned = true;
    playingSaved = savedOnly = false;
    levels[view.scene] = [...view.levels];
    voices[view.scene] = [...view.voices];
    drawScene(view.scene, view.climate);
    if (stop) FocusJourney.showStop(view.stage, world.trip.progress === 1);
    live = !!view.live;
    liveElapsed = 0;
    tune(view.trackId, false);
    const restoreRequest = request;
    if (loadingSong) await loadingSong;
    if (request !== restoreRequest) return;
    seekTo(view.position || 0);
    persist();
    await play();
    notify('已还原这段时光，画面与音乐可以独立切换。');
  }

  async function recordingStream() {
    if (muted || !volume || !levels[scene].some(v => v)) throw new Error('请先打开音量，或调高一个混音声部。');
    sound.unlock();
    if (location.protocol === 'file:' && !live && !sound.music) {
      const id = current;
      const data = await NekoAssets.song(id);
      if (current !== id || !panel.open) throw new Error('音源已变更，请重新录制。');
      const time = audio.currentTime;
      audio.src = data;
      audio.currentTime = time;
    }
    if (!playing()) await play();
    if (!playing()) throw new Error('请先播放音乐再试。');
    return sound.captureStream();
  }

  // Some basic static servers ignore Range and report a seekable interval of
  // zero. Only on those hosts, keep a local Blob of the current song.
  let download, objectURL, pendingSeek;
  function seekTo(position) {
    if (download || !audio.readyState) pendingSeek = position;
    else audio.currentTime = position;
  }
  async function ensureSeekable() {
    if (download) return;
    if (!/^https?:/.test(audio.currentSrc) || (audio.seekable.length && audio.seekable.end(0) > 0)) {
      if (pendingSeek != null) audio.currentTime = pendingSeek;
      pendingSeek = null;
      return;
    }
    const task = new AbortController();
    download = task;
    try {
      const response = await fetch(audio.currentSrc, { signal: task.signal });
      if (!response.ok) return;
      const bytes = await response.blob();
      if (task.signal.aborted) return;
      const position = pendingSeek ?? audio.currentTime;
      const resume = !audio.paused;
      objectURL = URL.createObjectURL(bytes);
      audio.src = objectURL;
      audio.currentTime = position;
      if (resume) play();
    } catch (error) {
      if (error.name !== 'AbortError') notify('当前音源仅支持顺序收听');
    } finally {
      if (download === task) download = pendingSeek = null;
    }
  }
  audio.addEventListener('loadedmetadata', ensureSeekable);
  if (audio.readyState) ensureSeekable();

  // All paths into a track (queue, scene, media keys and auto-advance) go through tune().
  function drawScene(index, saved) {
    const firstPaint = scene === -1;
    scene = index;
    const station = stations[scene];
    sky.select(station, saved);
    document.body.dataset.scene = station.art;
    document.body.classList.toggle('long-name', station.name.length > 4);
    document.title = `Neko FM · ${station.name}`;
    $('station-name').textContent = station.name;
    $('frequency').textContent = `FM ${station.frequency}`;
    $('station-en').textContent = station.english;
    $('station-caption').textContent = station.caption;
    $('scene-count').textContent = `${String(scene + 1).padStart(2, '0')} / ${stations.length}`;
    $('scene-tip').textContent = `${station.name}：${station.hint}`;
    pet.hideBubble();
    updatePet();
    updatePin();
    all('[data-scene-index]').forEach(button => {
      button.setAttribute('aria-current', String(Number(button.dataset.sceneIndex) === scene));
    });
    if (!firstPaint && !reducedMotion.matches) {
      document.querySelector('.station-text').animate(
        [{ opacity: 0, transform: 'translateY(9px)' }, { opacity: 1, transform: 'translateY(0)' }],
        { duration: 410, easing: 'ease-out' },
      );
    }
    world.select(station.art).catch(() => notify('风景加载失败，请检查本地资源或网络。'));
  }

  function tune(id, playNow) {
    const track = tracks[id];
    const changed = id !== current;
    current = id;
    if (scene < 0 || (scene !== track.scene && !pinned && !journey.ride)) drawScene(track.scene);
    if (changed) {
      request++;
      const revision = ++sourceVersion;
      download?.abort();
      if (objectURL) URL.revokeObjectURL(objectURL);
      download = objectURL = pendingSeek = null;
      liveElapsed = 0;
      liveSince = null;
      loadingSong = null;
      if (location.protocol === 'file:' && sound.music) {
        // A captured <audio> stays attached to Web Audio for its entire life.
        audio.pause();
        audio.removeAttribute('src');
        audio.load();
        loadingSong = NekoAssets.song(id).then(uri => {
          if (sourceVersion === revision) audio.src = uri;
        }).catch(() => notify('此曲目的离线音源不可用。'));
      } else audio.src = `assets/music/${id}.mp3`;
    }
    $('artwork').src = track.cover;
    $('track-name').textContent = track.title;
    $('genre-value').textContent = live ? 'LIVE · 即时作曲' : track.genre;
    $('duration').textContent = live ? 'LIVE' : clock(track.seconds);
    document.body.classList.toggle('live', live);
    $('seek').disabled = live;
    $('seek').max = track.seconds;
    displayLike($('like'), current);
    drawWaveform();
    if ('mediaSession' in navigator && window.MediaMetadata) {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: track.title, artist: 'Neko FM', album: stations[scene].name,
        artwork: location.protocol === 'file:' ? [] : [{ src: track.cover, type: 'image/png', sizes: '128x128' }],
      });
    }
    if (panel.open && ['mix', 'queue', 'timer'].includes(panel.dataset.page)) renderPanel();
    if (playNow) play();
    else pause();
  }

  function changeScene(index) {
    if (journey.ride) return openPanel('trip');
    const next = (index + stations.length) % stations.length;
    if (next === scene && !world.trip) return;
    world.trip = null;
    if (pinned) {
      drawScene(next);
      applyMix();
      return;
    }
    playingSaved = savedOnly = false;
    tune(tracks.find(track => track.scene === next).id, playing());
  }

  function skip(delta, automatic = false) {
    const list = tracks.filter(t => !playingSaved || likes.has(t.id));
    const position = list.findIndex(t => t.id === current);
    let step = delta;
    if (automatic && mode === 1) step = 0;
    if (mode === 2 && list.length > 1) step = 1 + Math.floor(Math.random() * (list.length - 1));
    const next = list[(position + step + list.length) % list.length];
    if (next.id === current) audio.currentTime = 0;
    tune(next.id, true);
  }

  async function play() {
    const id = ++request;
    try {
      sound.unlock();
      if (live) {
        if (!sound.ctx) throw new Error('Web Audio unavailable');
        if (liveSince === null) liveSince = performance.now();
        playback();
        return;
      }
      if (loadingSong) await loadingSong;
      if (id !== request) return;
      await audio.play();
    } catch (error) {
      if (id !== request || error.name === 'AbortError') return;
      playback();
      notify('暂时无法播放，请再试一次');
    }
  }
  function pause() {
    request++;
    if (liveSince !== null) {
      liveElapsed = uptime();
      liveSince = null;
    }
    audio.pause();
    playback();
  }
  function toggle() {
    if (playing()) pause();
    else play();
  }
  function applyMix() {
    const values = levels[scene].map(n => n / 100);
    const station = { art: stations[scene].art, sounds: voices[scene].map(key => [key, NEKO_AUDIO[key]]) };
    sound.update(station, values, muted ? 0 : fade * volume / 100, playing(), {
      live, key: tracks[current].key, theme: stations[tracks[current].scene].art,
      seed: world.seed, fire: world.fire, weather: world.weather, intensity: world.intensity,
    });
  }
  function playback() {
    const on = playing();
    world.playing = on;
    document.body.classList.toggle('playing', on);
    const text = on ? '暂停' : '播放';
    setIcon($('play'), on ? 'pause' : 'play');
    label($('play'), text, `${text} (空格)`);
    setIcon($('listen'), on ? 'pause' : 'play');
    $('listen').querySelector('span').textContent = on ? '暂停播放' : '播放试听';
    if ('mediaSession' in navigator) navigator.mediaSession.playbackState = on ? 'playing' : 'paused';
    updatePet();
    applyMix();
  }
  audio.addEventListener('play', playback);
  audio.addEventListener('pause', playback);
  audio.addEventListener('ended', () => {
    if (live || !audio.ended) return;
    if (timer?.minutes === 'end') expire();
    else skip(1, true);
  });
  $('play').onclick = $('listen').onclick = toggle;
  $('next').onclick = () => skip(1);
  $('previous').onclick = () => skip(-1);
  $('scene-next').onclick = () => changeScene(scene + 1);
  $('scene-prev').onclick = () => changeScene(scene - 1);

  function updatePin() {
    all('[data-lock]').forEach(button => {
      button.disabled = !!journey.ride;
      button.setAttribute('aria-pressed', String(pinned || !!journey.ride));
      button.innerHTML = `${icon('pin')}${journey.ride ? '旅程已锁景' : pinned ? '已锁定画面' : '锁定画面'}`;
    });
    $('scene-help').textContent = pinned ? '已分离画面与音乐：切换场景不会换歌，切歌也不会换景。'
      : '选场景时会换上它的音乐。想自由搭配？先锁定画面。';
    $('queue-description').textContent = pinned || journey.ride ? '换歌不换景' : '换歌时跟随场景';
  }
  all('[data-lock]').forEach(button => {
    button.onclick = () => {
      if (journey.ride) return;
      pinned = !pinned;
      if (!pinned && world.trip?.memory) {
        world.trip = null;
        drawScene(scene);
      }
      updatePin();
      persist();
    };
  });

  stations.forEach((station, index) => {
    const dot = document.createElement('button');
    dot.type = 'button';
    dot.dataset.sceneIndex = index;
    label(dot, station.name);
    dot.onclick = () => changeScene(index);
    $('station-dots').append(dot);
  });
  function gallery(favorites) {
    $('all-scenes').setAttribute('aria-pressed', String(!favorites));
    $('loved-scenes').setAttribute('aria-pressed', String(favorites));
    $('scene-grid').replaceChildren();
    stations.forEach((station, index) => {
      if (favorites && !sceneLikes.has(index)) return;
      sceneCard(station, index);
    });
    if (!$('scene-grid').childElementCount) {
      $('scene-grid').innerHTML = '<p class="empty">点亮场景右上角的爱心，收藏喜欢的风景。</p>';
    }
    updatePin();
  }
  function sceneCard(station, index) {
    const wrap = document.createElement('div');
    wrap.className = 'card-wrap';
    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'scene-card';
    card.dataset.sceneIndex = index;
    card.setAttribute('aria-current', String(index === scene));
    card.innerHTML = `<img src="assets/${station.art}/preview.png" alt="">
      <div><p>FM ${station.frequency}</p><strong>${station.name}</strong></div>${icon('check')}`;
    card.onclick = () => { changeScene(index); panel.close(); };
    const favorite = document.createElement('button');
    favorite.className = 'round favorite';
    favorite.innerHTML = icon('heart');
    const refresh = () => {
      favorite.setAttribute('aria-pressed', String(sceneLikes.has(index)));
      label(favorite, `${sceneLikes.has(index) ? '取消收藏' : '收藏'}${station.name}`);
    };
    refresh();
    favorite.onclick = () => {
      if (sceneLikes.has(index)) sceneLikes.delete(index);
      else sceneLikes.add(index);
      persist();
      refresh();
      if ($('loved-scenes').getAttribute('aria-pressed') === 'true') gallery(true);
    };
    wrap.append(card, favorite);
    $('scene-grid').append(wrap);
  }
  $('all-scenes').onclick = () => gallery(false);
  $('loved-scenes').onclick = () => gallery(true);

  // Match the actual song envelope to the available width, not the viewport width.
  const bars = document.querySelector('.bars');
  const seek = $('seek');
  let hoverFraction = -1;
  function drawWaveform() {
    const samples = tracks[current].wave;
    const count = Math.max(12, Math.min(samples.length, Math.floor(bars.clientWidth / (innerWidth <= 970 ? 4 : 5.6))));
    const fragment = document.createDocumentFragment();
    for (let i = 0; i < count; i++) {
      const bar = document.createElement('i');
      const height = samples[Math.floor(i / count * samples.length)];
      bar.style.height = `${7 + height * 0.78}%`;
      fragment.append(bar);
    }
    bars.replaceChildren(fragment);
    progress();
  }
  function progress() {
    if (live) {
      $('elapsed').textContent = clock(uptime());
      return;
    }
    const seconds = tracks[current].seconds;
    const now = Math.min(seconds, pendingSeek ?? audio.currentTime);
    const fraction = now / seconds;
    $('elapsed').textContent = clock(now);
    seek.value = now;
    seek.setAttribute('aria-valuetext', `${clock(now)} / ${clock(seconds)}`);
    const count = bars.children.length;
    for (let i = 0; i < count; i++) {
      const position = i / count;
      const item = bars.children[i];
      item.classList.toggle('past', position <= fraction);
      item.classList.toggle('preview', position > fraction && position <= hoverFraction);
    }
  }
  new ResizeObserver(drawWaveform).observe(bars);
  audio.addEventListener('timeupdate', progress);
  seek.oninput = () => {
    seekTo(Number(seek.value));
    progress();
    if (timer?.minutes === 'end') tickTimer();
  };
  seek.onpointermove = event => {
    const rect = seek.getBoundingClientRect();
    hoverFraction = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
    $('seek-hint').style.left = `${hoverFraction * 100}%`;
    $('seek-hint').textContent = clock(hoverFraction * tracks[current].seconds);
    progress();
  };
  seek.onpointerleave = () => {
    hoverFraction = -1;
    progress();
  };

  function showVolume() {
    const value = muted ? 0 : volume;
    for (const input of [$('volume'), $('master')]) {
      input.style.setProperty('--progress', `${value}%`);
      input.value = value;
    }
    $('master-value').textContent = `${value}%`;
    const text = value ? '静音' : '取消静音';
    label($('mute'), text, `${text} (M)`);
    setIcon($('mute'), value ? 'volume' : 'mute');
    applyMix();
  }
  function toggleMute() {
    muted = volume === 0 ? false : !muted;
    if (volume === 0) volume = 72;
    showVolume();
    persist();
  }
  $('mute').onclick = toggleMute;
  $('master').oninput = $('volume').oninput = event => {
    muted = false;
    volume = Number(event.target.value);
    showVolume();
    persist();
  };
  function setMusicSource(useLive) {
    if (live === useLive) return;
    sound.unlock();
    if (useLive && !sound.ctx) return notify('当前浏览器暂不支持即时作曲。');
    const resume = playing();
    pause();
    if (timer?.minutes === 'end') stopTimer();
    live = useLive;
    liveElapsed = 0;
    tune(current, resume);
  }
  $('live-mode').onclick = () => setMusicSource(true);
  $('disc-mode').onclick = () => setMusicSource(false);
  function renderMix() {
    const station = stations[scene];
    $('live-mode').setAttribute('aria-pressed', String(live));
    $('disc-mode').setAttribute('aria-pressed', String(!live));
    $('live-explain').hidden = !live;
    updatePin();
    $('mix-station').textContent = `${station.name}  ·  FM ${station.frequency}`;
    $('channels').replaceChildren();
    ['音乐', ...voices[scene]].forEach((name, i) => {
      const row = document.createElement('div');
      row.className = 'channel';
      row.innerHTML = `<label for="level-${i}">音乐</label>
        <input class="fader" id="level-${i}" type="range" min="0" max="100">
        <output for="level-${i}"></output>`;
      const input = row.querySelector('input');
      if (i > 0) {
        const select = document.createElement('select');
        select.setAttribute('aria-label', `环境音 ${i}`);
        Object.entries(NEKO_AUDIO).forEach(([key, text]) => select.add(new Option(text, key)));
        select.value = name;
        row.firstElementChild.replaceWith(select);
        input.setAttribute('aria-label', `${NEKO_AUDIO[name]}音量`);
        select.onchange = () => {
          voices[scene][i - 1] = select.value;
          input.setAttribute('aria-label', `${NEKO_AUDIO[select.value]}音量`);
          applyMix();
          persist();
        };
      }
      input.value = levels[scene][i];
      const reflect = () => {
        input.style.setProperty('--progress', `${input.value}%`);
        row.querySelector('output').textContent = `${input.value}%`;
      };
      reflect();
      input.oninput = () => {
        levels[scene][i] = Number(input.value);
        reflect();
        applyMix();
        persist();
      };
      $('channels').append(row);
    });
  }
  $('reset-mix').onclick = () => {
    levels[scene] = [...stations[scene].levels];
    voices[scene] = [...stations[scene].sounds];
    renderMix();
    applyMix();
    persist();
  };

  function displayLike(button, id) {
    button.setAttribute('aria-pressed', String(likes.has(id)));
    label(button, `${likes.has(id) ? '取消收藏' : '收藏'} ${tracks[id].title}`);
  }
  function like(id) {
    if (likes.has(id)) likes.delete(id);
    else likes.add(id);
    if (!likes.size) playingSaved = false;
    displayLike($('like'), current);
    if (panel.open) renderQueue();
    else notify(likes.has(id) ? '已加入我的收藏' : '已取消收藏');
    persist();
  }
  $('like').onclick = () => like(current);
  function renderQueue() {
    updatePin();
    $('all').setAttribute('aria-pressed', String(!savedOnly));
    $('saved').setAttribute('aria-pressed', String(savedOnly));
    $('play-mode').innerHTML = `${icon(mode === 2 ? 'shuffle' : 'repeat')}${['列表循环', '单曲循环', '随机播放'][mode]}`;
    $('track-list').replaceChildren();
    for (const t of tracks) {
      if (savedOnly && !likes.has(t.id)) continue;
      const row = document.createElement('div');
      row.className = `row${current === t.id ? ' active' : ''}`;
      row.innerHTML = `<button type="button" class="pick" aria-label="播放 ${t.title}">
          <img src="${t.cover}" alt="">
          <div><strong>${t.title}</strong><p>${stations[t.scene].name} · ${t.genre}</p></div>
          <span class="time">${clock(t.seconds)}</span>
        </button>
        <button type="button" class="round favorite">${icon('heart')}</button>`;
      row.querySelector('.pick').onclick = () => {
        playingSaved = savedOnly;
        panel.close();
        if (live) {
          pause();
          live = false;
        }
        tune(t.id, true);
      };
      const heart = row.querySelector('.favorite');
      displayLike(heart, t.id);
      heart.onclick = () => like(t.id);
      $('track-list').append(row);
    }
    if (!$('track-list').childElementCount) {
      $('track-list').innerHTML = '<p class="empty">点亮歌曲旁的爱心，把喜欢的旋律留在这里。</p>';
    }
  }
  $('all').onclick = () => { savedOnly = false; renderQueue(); };
  $('saved').onclick = () => { savedOnly = true; renderQueue(); };
  $('play-mode').onclick = () => { mode = (mode + 1) % 3; renderQueue(); };

  // Timers use wall-clock deadlines, so background-tab throttling does not add time.
  function stopTimer() {
    clearInterval(endTimer);
    timer = null;
    fade = 1;
    $('timer-label').textContent = '专注';
    $('timer-label').parentElement.classList.remove('on');
    applyMix();
  }
  function expire() {
    pause();
    stopTimer();
    if (panel.open && panel.dataset.page === 'timer') renderTimer();
    notify('定时结束，已暂停播放');
  }
  function tickTimer() {
    if (!timer) return;
    const untilEnd = timer.minutes === 'end';
    const left = untilEnd ? (audio.duration || tracks[current].seconds) - audio.currentTime
      : (timer.deadline - Date.now()) / 1000;
    // The audio element's ended event owns the track boundary. Avoid advancing
    // twice if the deadline and the final media event land in the same frame.
    if (!untilEnd && left <= 0) {
      expire();
      return;
    }
    const time = clock(Math.ceil(left));
    $('timer-label').textContent = $('clock').textContent = time;
    const amount = Math.max(0, Math.min(1, left / 7));
    if (amount !== fade) {
      fade = amount;
      applyMix();
    }
  }
  function renderTimer() {
    $('clock').textContent = timer ? $('timer-label').textContent : '00:00';
    $('timer-tip').textContent = timer ? '倒计时结束时，声音将渐渐淡出。' : '选择收听时长，到时自动淡出并暂停。';
    $('cancel-timer').hidden = !timer;
    all('[data-minutes]').forEach(button => {
      button.disabled = live && button.dataset.minutes === 'end';
      button.setAttribute('aria-pressed', String(button.dataset.minutes === timer?.minutes));
    });
  }
  all('[data-minutes]').forEach(button => {
    button.onclick = () => {
      stopTimer();
      const minutes = button.dataset.minutes;
      timer = { minutes, deadline: Date.now() + Number(minutes) * 60000 };
      $('timer-label').parentElement.classList.add('on');
      panel.close();
      if (!playing()) play();
      tickTimer();
      endTimer = setInterval(tickTimer, 500);
      notify(minutes === 'end' ? '本曲结束后暂停' : `将在 ${minutes} 分钟后暂停`);
    };
  });
  $('cancel-timer').onclick = () => {
    stopTimer();
    panel.close();
    notify('已取消定时');
  };

  const titles = {
    scenes: '切换场景', mix: '混音台', timer: '专注与定时', queue: '播放列表', info: '关于 Neko FM',
    climate: '时光与天气', bag: '旅行箱', pet: '猫咪小窝', mail: '时光邮局', mixes: '我的搭配',
    souvenirs: '带走风景', trip: '专注旅程', tickets: '车票收藏', install: '安装与离线',
  };
  const stack = [];
  function renderPanel() {
    const name = panel.dataset.page;
    $('panel-heading').textContent = titles[name];
    $('back').hidden = !stack.length;
    all('.panel-body').forEach(section => { section.hidden = section.id !== name; });
    if (name === 'scenes') gallery(false);
    if (name === 'climate') sky.render();
    if (name === 'mix') renderMix();
    if (name === 'timer') renderTimer();
    if (name === 'queue') renderQueue();
    if (name === 'pet') pet.render();
    if (name === 'mail') journal.renderMail();
    if (name === 'mixes') journal.renderMixes();
    if (name === 'trip') journey.render();
    if (name === 'tickets') journey.collection();
    if (name === 'souvenirs') captures.render();
    if (name === 'install') OfflineApp.render();
    if (name === 'bag') journal.tick(true);
  }
  function openPanel(name, back = false) {
    if (journey.ride && ['scenes', 'timer', 'climate'].includes(name)) name = 'trip';
    if (!panel.open) stack.length = 0;
    else if (!back) stack.push(panel.dataset.page);
    if (panel.dataset.page === 'souvenirs') captures.close();
    if (name === 'climate' && world.trip?.memory) {
      world.trip = null;
      drawScene(scene);
    }
    panel.dataset.page = name;
    panel.scrollTop = 0;
    $('panel-notice').classList.remove('seen');
    pet.hideBubble();
    renderPanel();
    if (!panel.open) panel.showModal();
    else $('close').focus({ preventScroll: true });
    document.body.classList.toggle('adjusting', name === 'climate');
    world.setCovered(name !== 'climate');
  }
  document.addEventListener('click', e => {
    const button = e.target.closest('[data-open]');
    if (button) openPanel(button.dataset.open);
  });
  $('back').onclick = () => openPanel(stack.pop(), true);
  panel.addEventListener('close', () => {
    if (panel.open) return;
    if (panel.dataset.page === 'souvenirs') captures.close();
    document.body.classList.remove('adjusting');
    world.setCovered(false);
  });
  $('close').onclick = () => panel.close();
  panel.addEventListener('click', event => {
    if (event.target !== panel) return;
    const r = panel.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) {
      panel.close();
    }
  });

  function immerse(hide) {
    document.body.classList.toggle('immersive', hide);
    $('wake').hidden = !hide;
  }
  $('hide-interface').onclick = () => { panel.close(); immerse(true); };
  $('wake').onclick = () => immerse(false);
  async function fullscreen() {
    if (document.fullscreenElement) {
      await document.exitFullscreen();
    } else if (document.fullscreenEnabled) {
      try {
        await document.documentElement.requestFullscreen();
      } catch { immerse(true); }
    } else immerse(true);
  }
  $('fullscreen').onclick = fullscreen;
  document.addEventListener('fullscreenchange', () => {
    const active = !!document.fullscreenElement;
    const text = active ? '退出全屏' : '全屏';
    label($('fullscreen'), text, `${text} (F)`);
    setIcon($('fullscreen'), active ? 'shrink' : 'expand');
    if (!active) immerse(false);
  });
  // Space should activate a keyboard-focused button, but not repeat the last
  // button the listener happened to click with a mouse.
  let pointerFocus = false;
  document.addEventListener('pointerdown', () => { pointerFocus = true; });
  document.addEventListener('keydown', event => {
    if (event.key === 'Tab') pointerFocus = false;
    if (panel.open || event.altKey || event.metaKey || event.ctrlKey || event.repeat) return;
    if (event.target instanceof HTMLInputElement && event.key.startsWith('Arrow')) return;
    if (/^[1-9]$/.test(event.key)) {
      const n = Number(event.key);
      world.ring((n - 0.5) / 11, 0.24 + Math.cos(n) * 0.08);
      return;
    }
    switch (event.key.toLowerCase()) {
      case ' ':
        if (!pointerFocus && event.target instanceof HTMLButtonElement) return;
        event.preventDefault();
        toggle();
        break;
      case 'arrowleft': changeScene(scene - 1); break;
      case 'arrowright': changeScene(scene + 1); break;
      case 'm': toggleMute(); break;
      case 'f': fullscreen(); break;
      case 'h': immerse($('wake').hidden); break;
      case 'escape': immerse(false); break;
    }
  });
  function tick() {
    journey.tick();
    journal.tick();
    if (document.hidden) return;
    sky.tick();
    updatePet();
    if (live) progress();
    if (world.fire) {
      world.fire = Math.max(0, world.fire - 0.005);
      applyMix();
    }
  }
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) { tickTimer(); tick(); }
  });
  if ('mediaSession' in navigator) {
    for (const [action, handler] of Object.entries({
      play, pause, previoustrack: () => skip(-1), nexttrack: () => skip(1),
    })) {
      try { navigator.mediaSession.setActionHandler(action, handler); } catch { /* Not available on every OS. */ }
    }
  }

  tune(0, false);
  showVolume();
  journey.resume();
  setInterval(tick, 500);
})();
