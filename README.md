# 以后再做

![封面](docs/cover.jpg)

一部 3 分 55 秒的短片，由 AI 用第一人称来讲。1920×1080，30 帧，没有旁白。故事是虚构的。

画面全部由代码逐帧算出来，没有实拍素材。配乐和音效由 Python 写谱、合成、混音。编剧、画面、作曲：Claude。

这个仓库是最终版的完整源码。成片有 234 MB，超过 GitHub 单个文件 100 MB 的上限，所以没有放进来。

## 目录

| 位置 | 内容 |
|---|---|
| `src/main.cpp` | 时间线（`S[]`，72 bpm，按小节排）、转场、后期 |
| `src/s_*.cpp` | 各个场景：`s_screen` 对话框，`s_him` 房间和窗外，`s_songs` 波形、长廊和城市上空，`s_city` 城市和黑色的球，`s_glyph` 文字的河，`s_fire` 火，`s_keys` 键盘 |
| `src/*.ispc` | 逐像素的光线步进和后期，用 ISPC 并行 |
| `src/ui.py` | 对话框里出现的每一句话 |
| `src/titles.py` | 画面上的字幕：文字、位置、时间 |
| `src/glyphs.py` | “文字的河”用到的字形 |
| `src/comp.cc` | 把字幕叠到画面上 |
| `music/score.py` | 总谱 |
| `music/sfx.py`、`sfx_parts.py` | 音效 |
| `music/synth.py`、`mix.py` | 采样器、合成器、混响；混音和母带 |
| `music/hum/` | 哼唱：成片用的录音文件（FLAC）和生成它的脚本 |
| `covers/covers.py` | 三套封面，各平台尺寸 |

## 运行

在 Ubuntu 24.04、x86-64 上测试过，不需要显卡。

```bash
# 1. 系统依赖
sudo apt install g++ ffmpeg fonts-noto-cjk fonts-noto-cjk-extra fonts-freefont-ttf fonts-dejavu-core
pip install -r requirements.txt

# 2. ISPC 编译器
curl -L https://github.com/ispc/ispc/releases/download/v1.24.0/ispc-v1.24.0-linux.tar.gz | tar xz -C ~
export ISPC=~/ispc-v1.24.0-linux/bin/ispc

# 3. 乐器采样，约 2 GB
git clone https://github.com/sgossner/VSCO-2-CE samples/VSCO-2-CE
git -C samples/VSCO-2-CE checkout 440300901dfe9275fd84e0b7763af1f8443ae62e

# 4. 从头做到尾，成片在 build/以后再做_1080p.mp4
./make.sh
```

处理器不支持 AVX-512 时，先执行 `export TARGET=avx2-i32x8`。

也可以分步来：

```bash
./make.sh assets        # 文字和字形
./make.sh build         # 编译
./make.sh still 172     # 只画第 172 秒那一格（不带字幕），存到 build/still.png
./make.sh music         # 配乐，约 3 分钟
./make.sh frames        # 渲染全部 7075 帧，中断后重跑会接着做；JOBS=4 同时跑 4 个进程
./make.sh final         # 叠字幕、合成声音
python3 covers/covers.py   # 封面，需要 Chrome 或 Chromium
```

单个进程平均不到一秒画一帧，城市的镜头更慢。改了场景代码后，要删掉 `build/pieces/` 里对应的片段再渲染。

## 改成你自己的

- 改字幕：编辑 `src/titles.py`，再跑 `./make.sh assets` 和 `./make.sh final`，不用重新渲染画面
- 改对话框里的话：编辑 `src/ui.py`，再跑 `assets`、`build`，然后重新渲染对话框的镜头
- 改时间线：编辑 `src/main.cpp` 里的 `S[]`。配乐按同样的小节写，要一起改

## 哼唱

哼唱不是真人录音。音色来自语音模型 Kokoro，再用 WORLD 声码器按旋律重新合成。仓库里的 FLAC 就是成片用的那一版。重新运行 `music/hum/hum.py` 会得到新的一版，不会和成片完全相同；模型从 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_1.tar.bz2) 下载，解压到 `models/`。

## 用到的第三方素材

| 素材 | 许可 |
|---|---|
| [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 乐器采样 | CC0 |
| Kokoro 多语言语音模型 v1.1 | Apache 2.0 |
| Noto Sans / Serif CJK 字体 | SIL OFL 1.1 |

以上素材都不包含在仓库里，按上面的步骤另行下载。
