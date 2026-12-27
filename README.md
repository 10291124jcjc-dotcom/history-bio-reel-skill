# History Bio Reel Skill (`history-bio-reel` v2.0)

> **100% Pure-Code Vibe-Coded Chinese Historical Biography Video Generator (`1920×1080 @ 30fps`) — ZERO AI images, ZERO AI video models!**
>
> Now fused with **TWO complete pure-code engines** in one CLI:
> 1. **`vector_chronicle` (`@每天懂三下` style)** — Ancient Chinese 2D vector puppets with lip-sync, burning golden life-tick bar (`你 X 岁 / 一生 Y 年`), silk scroll, battle map, bamboo slips, free Edge-TTS Chinese narration & pentatonic guzheng/xiao/war-drum score.
> 2. **`pixel_canvas` (`@一橙` 25.4 万赞《张桃芳》style · NEW in v2.0)** — 100% pure-code HTML5 Canvas 2D + Playwright retro-pixel animation (`448×252` pixel buffer → `4×` nearest-neighbor `1920×1080`), 16 rapid-fire animated scenes, real character movement (eyes, mouths, walking legs, rifle recoil, falling enemies, flying flatbreads, sewing sandbags, `火线报` slam), and 4 creative transitions (`slash_wipe`, `iris_wipe`, `blast_flash`, `mosaic_dissolve`).
>
> **纯代码本地生成历史人物传记中视频 Skill（v2.0 双画风融合版）** — 全程零生图、零视频模型费用、零画师成本，换一份 JSON 脚本 2 分钟直出 1080p 历史人物爆款中视频，一套工具同时覆盖「古风第二人称史传」与「像素矢量快切英雄传记」两条赛道。

<p align="center">
  <img src="docs/demo_zhang_taofang.gif" alt="Zhang Taofang Pure-Code Pixel Canvas Demo" width="440" />
  <img src="docs/demo_huo_qubing.gif" alt="Huo Qubing Vector Chronicle Demo" width="440" />
</p>

- **NEW `pixel_canvas` Flagship Demo (`《张桃芳：上甘岭的32天》`, 100% Pure HTML5 Canvas Code)**: [`docs/demo_zhang_taofang.mp4`](docs/demo_zhang_taofang.mp4)｜[`docs/preview_zhang_taofang_sheet.jpg`](docs/preview_zhang_taofang_sheet.jpg)
- **`vector_chronicle` Flagship Demo (`《霍去病：二十四岁的冠军侯》`)**: [`docs/demo_huo_qubing.mp4`](docs/demo_huo_qubing.mp4)｜[`docs/preview_contact_sheet.jpg`](docs/preview_contact_sheet.jpg)

---

## Included Story Presets / 内置 4 套完整传记预设

| Hero | Style | Preset JSON | Highlights / 看点 |
| :--- | :--- | :--- | :--- |
| **张桃芳** *(NEW v2.0)* | `pixel_canvas` | [`examples/zhang_taofang/story.json`](examples/zhang_taofang/story.json) | 100% 纯代码 HTML5 Canvas 16 幕快切：战壕扔罐头、三发零环大烧饼、班长训话、木屋论枪、撕床单缝沙袋、风雪端沙袋、结冰眉盯油灯、三敌兵齐跑中弹倒地、`9/7` 计分、`火线报 71`、4 种创意转场。 |
| **霍去病** | `vector_chronicle` | [`examples/huo_qubing/story.json`](examples/huo_qubing/story.json) | 封狼居胥战旗、平阳私生子、冠军侯宣纸诏书、河西走廊古地图行军箭头、匈奴未灭何以家为双人对话、司马迁竹简史评、二十四岁孤烛熄灭。 |
| **辛弃疾** | `vector_chronicle` | [`examples/xin_qiji/story.json`](examples/xin_qiji/story.json) | 五十骑闯五万金营、美芹十论、醉里挑灯看剑竹简、铅山临终三呼杀贼。 |
| **岳飞** | `vector_chronicle` | [`examples/yue_fei/story.json`](examples/yue_fei/story.json) | 朱仙镇四十五里、一日十二道金牌、风波亭孤烛熄灭、还我河山。 |

---

## Quick Start / 快速上手

### Option A: Use Directly as an Antigravity / Claude Code Skill

Install this repo into `.agents/skills/history-bio-reel`, then ask your coding agent to generate a new hero biography in either `pixel_canvas` (modern/wartime/rapid-fire retro-pixel) or `vector_chronicle` (ancient second-person chronicle) style.

### Option B: Run Locally via CLI

#### 1. Prerequisites
- Python 3.10+
- `ffmpeg` and `ffprobe` in `PATH`
- System Chrome / Edge (used automatically by Playwright for `pixel_canvas` mode; no Chromium download needed on Windows/macOS with Chrome/Edge installed)
- Chinese serif font (`NotoSerifSC-VF.ttf` / `simsun.ttc` / `msyhbd.ttc` on Windows; `Noto Serif CJK SC` on Linux/macOS)

```bash
pip install -r requirements.txt
```

#### 2. Render Any Historical Biography (`1920×1080 @ 30fps`)

```bash
# NEW v2.0: 100% Pure-Code HTML5 Canvas Retro-Pixel Biography (@一橙 style)
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/zhang_taofang/story.json \
  --output out/zhang_taofang.mp4 \
  --contact-sheet out/zhang_taofang_sheet.jpg

# Optional: Zero-voiceover mode with your own trending BGM track
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/zhang_taofang/story.json \
  --bgm path/to/your_bgm.mp3 \
  --output out/zhang_taofang_custom_bgm.mp4

# Ancient Second-Person Vector Chronicle (@每天懂三下 style)
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/huo_qubing/story.json \
  --output out/huo_qubing.mp4 \
  --contact-sheet out/huo_qubing_sheet.jpg
```

#### 3. Verify Codec, Pixel Format & Loudness

```bash
python .agents/skills/history-bio-reel/scripts/qa_verify.py out/zhang_taofang.mp4
```

---

## Visual Previews

### `pixel_canvas` Mode (16 Rapid-Fire Pure-Code Scenes)
![Zhang Taofang 16-Scene Pure-Code Contact Sheet](docs/preview_zhang_taofang_sheet.jpg)

### `vector_chronicle` Mode (8 Ancient Documentary Scenes)
![Huo Qubing 8-Scene Contact Sheet](docs/preview_contact_sheet.jpg)

---

## License

MIT License — free for personal and commercial use.
