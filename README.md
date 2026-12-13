# Neko FM 2.0 · 平行时光

用现代浏览器打开 [web/index.html](web/index.html)，按播放键即可收听。10 个像素世界、20 首原创曲目和 20 种环境声都在本地，无需安装依赖、登录或连接第三方服务。

下一版：[Neko FM 3.0 · 未知频率 — 开发规划](docs/ROADMAP.md)，包含首发范围、开发顺序和验收清单。

![落日列车中的星轨回放](docs/images/preview.png)

## 第一趟旅行

1. 在「落日列车」点时钟，选择「黄昏」再切到「加速 360 倍」。约 20 秒后，太阳会沉入海平面。也可以拖动滑杆定格一刻，选择晴朗、雨幕、飘雪、薄雾或流星。改变世界种子能重新生成海岸的山城和星空。
2. 打开「场景 → 锁定画面」，切换到月球便利店。点封面选一首《Rain Check》，再到「混音」中将三条环境声换成雨声、翻书和黑胶。想听不断变化的旋律，可以切换到「即时作曲」。点击「保存搭配」给它取个名字。
3. 打开「专注 → 专注旅程」，先试 1 分钟。列车会从落日海岸经过金色田野、月下河谷和穿山隧道，抵达星见站时自动收下一张带有猫咪名字的票。去「旅行箱 → 车票收藏」下载 PNG。旅程支持 1–180 分钟、暂停和刷新续程；浏览器可能要求你刷新后手动恢复播放。

![十个可互动的像素世界](docs/images/worlds.png)

## 场景里的小机关

- 点按画面弹奏单音，横向位置决定音高。慢慢划出至少三颗星再松手，流星会按原来的节奏回放。在「星河营地」上半片天空作画，最近 16 座星座会保留在本浏览器里，点时钟可收起。点篝火还能添柴。
- 在雨夜咖啡擦开玻璃水雾、点热咖啡；在云上牧场拂过草丛、吹散蒲公英。海岸偶尔有鲸鱼跃出水面，入夜后可以等一场烟花。
- 点深海邮局的红色邮筒写信，点月球便利店的门和送货车，摸摸雪国温泉里的水豚，切换赛博天台的投影。在森林图书馆让书飞起来，去云端卧室点亮台灯、召来飞船。
- 点播放器上的猫咪，再点气泡里的「去小窝」，可以改名、喂食和换装。摸猫、喂小鱼、专注到站都会增加亲密度，逐步解锁配饰。
- 点击左上角标志查看当前场景提示和快捷键。`空格` 播放/暂停，`←` `→` 换场景，`1`–`9` 弹奏，`M` 静音，`F` 全屏，`H` 只看风景，`Esc` 关闭面板或返回。

## 留下这一刻

- **旅行箱 → 时光邮局**：写给未来的自己，可选「一分钟后」试寄。按设备时间到期后，回到这里拆封，点「重返寄信的那一刻」即可恢复风景、时刻、种子、天气、音乐和混音。即时作曲会按保存的主题重新演奏。旅程中的回忆会显示当时的站点，不会重启计时。
- **旅行箱 → 带走风景**：横屏或竖屏 4K PNG（3840 × 2160 / 2160 × 3840）、4/6 秒往返循环 GIF、6/12 秒有声短片、印有最近一次星轨和自定义寄语的明信片。画面不含控制栏。短片使用浏览器支持的 WebM 或 MP4 格式，只录电台混音，不用麦克风；请在录制期间保持页面可见。

信件、收藏、搭配、旅程、车票和猫咪资料只保存在当前浏览器的本地存储中。不会发邮件，也不会同步到其他设备。直接打开文件和通过不同网址访问通常使用不同存储；清除站点数据或退出隐私窗口可能丢失记录。珍贵的文字请另存一份。

## 项目目录

- [web/](web/)：可独立运行的静态网站。`index.html`、`app.webmanifest` 和 `sw.js` 一起放在站点根目录，保证安装和离线缓存覆盖整个站点。
  - [scripts/app/](web/scripts/app/)：曲库、播放器、界面控制与安装入口。
  - [scripts/audio/](web/scripts/audio/)：即时作曲、混音、环境声与录制音轨。
  - [scripts/engine/](web/scripts/engine/)：画布、时钟、天气和 WebGL。
  - [scripts/worlds/](web/scripts/worlds/)：各个世界的分层绘制、沿途风景和交互细节。
  - [scripts/features/](web/scripts/features/)：猫咪、时光邮局、搭配、专注旅程和媒体导出。
  - [styles/](web/styles/) 与 [assets/](web/assets/)：界面样式、分场景图层、字体、音乐和离线素材。
- [studio/](studio/)：素材源文件与构建脚本，输出路径统一由 [project.py](studio/project.py) 定义。
- [docs/](docs/)：开发规划与 [预览截图](docs/images/)。

## 安装、离线与部署

直接打开 `web/index.html` 就能离线使用。若想安装为应用，在本文件所在的 `neko-fm/` 目录运行：

```sh
python3 -m http.server 5173 --bind 127.0.0.1 --directory web
```

访问 <http://127.0.0.1:5173/>。远程工作区需转发 5173 端口。若以前通过 HTTP 使用，继续使用相同的协议、主机和端口以访问原本地记录。直接打开文件时，浏览器可能按文件路径隔离存储。

- 在支持 PWA 的浏览器里，通过 HTTPS 或 localhost 访问，打开「旅行箱 → 安装与离线」。首次加载缓存界面、画面和第一首歌，其余歌曲在播放时陆续缓存。也可选择「保存完整离线包」（总计约 45 MiB），完成后就能在原地址断网重载并收听全曲库。
- 静态部署只需发布 `web/` 里面的内容，保留相对路径。HTTP 部署可排除 `web/assets/local/`；直接打开文件时请保留它，以便读取画布和录制音轨。
- 建议服务器支持 HTTP Range，便于拖动播放进度。没有 WebGL 时自动使用 Canvas 2D；没有录制接口时仍可导出图片和 GIF。

## 重新制作素材

运行网站不需要重新生成素材。下列命令均在 `neko-fm/` 目录执行，建议使用独立的 Python 3.12 环境。

- **像素画**：安装 `numpy scipy pillow`。按需运行 `python studio/脚本名.py`。`sunset`、`daycycle`、`cafe`、`landscapes` 负责最初四个世界与昼夜图层；`cosmic`、`districts`、`havens` 负责新世界；`ride` 负责列车沿途，`mascot` 和 `pet` 负责电台猫及装饰。公共绘图函数见 `studio/pixels.py`。
- **音乐**：安装上述依赖及带 `libmp3lame` 的 FFmpeg，运行 `python studio/records.py`，由音符和合成器生成 20 首立体声 MP3 与 `web/assets/music/waves.js` 波形。加上 `--append` 可保留最初 8 首，只重新合成后 12 首。浏览器内的即时作曲与环境声分别见 [composer.js](web/scripts/audio/composer.js) 和 [sound.js](web/scripts/audio/sound.js)。
- **字体**：安装 `fonttools brotli`，从 Fontsource 安装 `@fontsource-variable/noto-sans-sc`、`@fontsource-variable/space-grotesk`、`@fontsource/fusion-pixel-12px-proportional-sc` 和 `@fontsource/pixelify-sans`。修改中文文案后运行 `python studio/fonts.py /路径/node_modules`，新增像素标题时同步更新脚本的 `titles`。授权文件随字体保存在 `web/assets/fonts/`。
- **发布前**：修改站点代码或素材后，运行 `python studio/build.py`（需要 Pillow），更新安装图标、`web/assets/local/` 和 `web/assets/offline-index.js` 的资源清单与缓存版本。只修改文档或预览图无需重建。
