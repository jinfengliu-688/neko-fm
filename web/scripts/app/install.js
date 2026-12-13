const OfflineApp = (() => {
  const el = id => document.getElementById(id);
  const install = el('pwa-install');
  const download = el('offline-save');
  const progress = el('offline-progress');
  const status = el('offline-status');
  const supported = location.protocol !== 'file:' && isSecureContext && 'serviceWorker' in navigator;
  let prompt, ready, saving = false;
  if (supported) {
    ready = navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' })
      .then(() => navigator.serviceWorker.ready).catch(() => null);
  }
  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    prompt = event;
    install.hidden = false;
  });
  window.addEventListener('appinstalled', () => {
    install.hidden = true;
    el('install-status').textContent = '已安装 Neko FM。';
  });
  install.onclick = async () => {
    if (!prompt) return;
    const event = prompt;
    prompt = null;
    install.hidden = true;
    await event.prompt();
  };

  async function check(store) {
    if (!supported || saving) return;
    saving = store;
    download.disabled = true;
    status.textContent = store ? '正在保存电台曲库…' : '正在检查离线资源…';
    let ended = false;
    const timeout = setTimeout(() => {
      ended = true;
      saving = download.disabled = false;
      progress.hidden = true;
      status.textContent = '离线服务未就绪，请检查网络后重试。';
    }, store ? 180000 : 30000);
    const registration = await ready;
    if (ended || !registration?.active) return;
    const pipe = new MessageChannel();
    pipe.port1.onmessage = event => {
      if (ended) return pipe.port1.close();
      const { done, total, finished, bytes } = event.data;
      progress.max = total;
      progress.value = done;
      progress.hidden = !store || finished;
      status.textContent = `已保存 ${done} / ${total} 首曲目`;
      if (!finished) return;
      clearTimeout(timeout);
      saving = false;
      download.disabled = done === total;
      download.textContent = done === total ? '已保存完整离线包' : `保存完整离线包 · ${(bytes / 1048576).toFixed(1)} MB`;
      status.textContent = done === total ? '十个世界和所有曲目已就绪，断网也能在此地址打开。'
        : `画面已就绪，已保存 ${done} / ${total} 首歌。${store ? '请检查网络和可用空间，然后重试。' : ''}`;
      pipe.port1.close();
    };
    registration.active.postMessage(store ? 'store' : 'status', [pipe.port2]);
  }
  download.onclick = () => check(true);
  return {
    render() {
      let instructions = '在浏览器菜单中选择“安装应用”或“添加到主屏幕”。在 iPhone 上，请使用 Safari 的分享菜单。';
      if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) instructions = '正在以独立应用模式收听。';
      if (!supported) {
        instructions = location.protocol === 'file:'
          ? '本地文件已支持离线播放。若要安装到桌面，请通过 localhost 或 HTTPS 打开电台。'
          : '请在支持安装的浏览器中通过 HTTPS 或 localhost 访问。';
      }
      el('install-status').textContent = instructions;
      download.hidden = !supported;
      if (supported) check(false);
    },
  };
})();
