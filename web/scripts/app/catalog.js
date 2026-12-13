/* Stable array order is the record number used by waves.js and existing likes. */
const NEKO_AUDIO = {
  sea: '海浪', rail: '车轮声', wind: '晚风', rain: '雨声', thunder: '远雷',
  cafe: '杯盏声', fire: '篝火', crickets: '虫鸣', birds: '鸟鸣', chimes: '风铃',
  water: '水底气泡', whale: '鲸歌', space: '宇宙电波', hum: '低频电流', stream: '溪流',
  snow: '落雪', city: '车流', pages: '翻书', room: '房间底噪', vinyl: '黑胶',
};

const NEKO_STATIONS = [
  {
    art: 'sunset', name: '落日列车', english: 'Sunset Express', frequency: '88.6', hour: 18,
    caption: '海风穿过车窗，晚霞落进耳机。', hint: '用时光滑杆看太阳落海，入夜后等一场烟花。',
    songs: [['Golden Hour', 'Lo-fi', 0], ['Coastline', 'Chillhop', 3]],
    sounds: ['sea', 'rail', 'wind'], levels: [90, 31, 24, 12],
  },
  {
    art: 'cafe', name: '雨夜咖啡', english: 'Midnight Café', frequency: '92.4', hour: 22, weather: 'rain',
    caption: '雨敲着窗，咖啡还冒着热气。', hint: '用手指擦去玻璃上的雾气，点咖啡杯看热气升起。',
    songs: [['Rain Check', 'Jazzhop', -2], ['After Hours', 'Lo-fi', 1]],
    sounds: ['rain', 'thunder', 'cafe'], levels: [88, 38, 13, 18],
  },
  {
    art: 'camp', name: '星河营地', english: 'Under the Stars', frequency: '96.8', hour: 23,
    caption: '山风翻过松林，银河倒映在湖心。', hint: '点篝火添柴，在天空画星座。这里会记住最近的 16 座星座。',
    songs: [['Polaris', 'Ambient', 5], ['Embers', 'Acoustic', -3]],
    sounds: ['fire', 'wind', 'crickets'], levels: [84, 35, 16, 22],
  },
  {
    art: 'meadow', name: '云上牧场', english: 'Cloud Meadow', frequency: '103.2', hour: 13,
    caption: '风车转了一圈，云也挪了个窝。', hint: '拂过草丛，点散蒲公英，带着小羊走一走。',
    songs: [['Paper Plane', 'Acoustic', 2], ['Picnic', 'Chillhop', -1]],
    sounds: ['wind', 'birds', 'chimes'], levels: [88, 21, 38, 20],
  },
  {
    art: 'ocean', name: '深海邮局', english: 'Ocean Post', frequency: '89.2', hour: 11,
    caption: '有一封信，正在穿过鲸鱼的梦。', hint: '轻触蓝鲸或水母，点红色邮筒给未来的自己寄信。',
    songs: [['Abyssal', 'Ambient', 2], ['Blue Post', 'Dream Pop', -2]],
    sounds: ['water', 'whale', 'sea'], levels: [85, 48, 34, 18],
  },
  {
    art: 'moon', name: '月球便利店', english: 'Moon Mart', frequency: '90.7', hour: 0,
    caption: '今夜的地球，挂在货架上方。', hint: '点亮招牌，推开店门，叫送货车送来一份惊喜。',
    songs: [['Moon Mart', 'Downtempo', 3], ['Earthrise', 'Ambient', -3]],
    sounds: ['space', 'hum', 'room'], levels: [87, 35, 20, 18],
  },
  {
    art: 'spring', name: '雪国温泉', english: 'Snow Springs', frequency: '93.1', hour: 18.5, weather: 'snow',
    caption: '雪落在屋檐，山泉暖了整个冬天。', hint: '点点水豚和小猫，看它们挥爪溅水。',
    songs: [['Snowfall', 'Piano', 5], ['Hot Spring', 'Acoustic', 0]],
    sounds: ['snow', 'stream', 'wind'], levels: [85, 37, 38, 14],
  },
  {
    art: 'neon', name: '赛博天台', english: 'Neon Rooftop', frequency: '97.5', hour: 21,
    caption: '在楼顶，等穿过霓虹的夜班车。', hint: '点触全息投影、灯牌或收音机，切换三种图案。',
    songs: [['Night Rail', 'Synthwave', -1], ['Neon Code', 'Electronic', 2]],
    sounds: ['city', 'rail', 'hum'], levels: [89, 36, 18, 17],
  },
  {
    art: 'library', name: '森林图书馆', english: 'Forest Library', frequency: '102.6', hour: 16,
    caption: '在树的年轮里，借一段旧时光。', hint: '轻触书本，让故事飞起来。',
    songs: [['Folklore', 'Acoustic', 1], ['Booklight', 'Jazzhop', -2]],
    sounds: ['pages', 'birds', 'wind'], levels: [86, 43, 28, 18],
  },
  {
    art: 'bedroom', name: '云端卧室', english: 'Cloud Bedroom', frequency: '105.3', hour: 17,
    caption: '云在窗外停泊，梦从这里起飞。', hint: '点亮台灯，轻触云海召来飞船。',
    songs: [['Cloud Nine', 'Dream Pop', 4], ['Pillow Talk', 'Piano', 0]],
    sounds: ['room', 'chimes', 'vinyl'], levels: [83, 19, 14, 23],
  },
];

const NEKO_TRACKS = NEKO_STATIONS.flatMap((station, scene) =>
  station.songs.map(([title, genre, key], j) => ({
    title, genre, key, scene, cover: `assets/${station.art}/${j}.png`,
  }))).map((track, id) => ({ ...track, id, ...RECORDS[id] }));

// On file: a relative PNG taints the canvas and a relative MP3 cannot be routed
// to a recorder. Load only the requested local bundle. HTTP uses plain assets.
const NekoAssets = (() => {
  const bundles = new Map();
  function local(name) {
    if (!bundles.has(name)) {
      const task = new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.onload = () => {
          const data = globalThis.nekoLocal[name];
          delete globalThis.nekoLocal[name];
          script.remove();
          resolve(data);
        };
        script.onerror = () => {
          bundles.delete(name);
          reject(new Error(`缺少本地素材 ${name}`));
        };
        script.src = `assets/local/${name}.js`;
        document.head.append(script);
      });
      bundles.set(name, task);
    }
    return bundles.get(name);
  }
  return {
    async image(folder, file) {
      const img = new Image();
      img.src = location.protocol === 'file:' ? (await local(folder))[file] : `assets/${folder}/${file}.png`;
      await img.decode();
      return img;
    },
    async song(id) {
      const name = `song-${id}`;
      const uri = await local(name);
      bundles.delete(name);
      return uri;
    },
  };
})();
