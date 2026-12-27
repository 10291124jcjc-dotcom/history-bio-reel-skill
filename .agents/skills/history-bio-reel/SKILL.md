---
name: history-bio-reel
description: 100% Pure-Code Vibe-Coded Chinese Historical Biography Video Generator (1920x1080 @ 30fps, ZERO AI images, ZERO AI video models). Supports TWO full pure-code visual styles inside one unified CLI — (1) `vector_chronicle` (@每天懂三下 style: ancient Chinese 2D vector puppets with lip-sync, burning golden life-tick bar, silk scroll, battle map, bamboo slips) and (2) `pixel_canvas` (@一橙 25.4万赞《张桃芳》style: HTML5 Canvas 2D Bezier-shaded articulated retro-pixel characters rendered at 448x252 -> 4x 1080p with 16 rapid-fire animated scenes, 4 signature transitions including slash wipe, iris wipe, blast flash & mosaic dissolve, plus Edge-TTS Chinese narration or custom BGM).
---

# History Bio Reel Skill (`history-bio-reel` v2.0)

Produce `1920×1080 @ 30fps` historical biography mid-form videos (`16:9` Douyin Zhongshipin / Bilibili / YouTube format) using **100% pure local code** — zero AI image generation, zero video-API spend, zero illustrator fees, and deterministic historical accuracy.

## Two Built-In Pure-Code Visual Styles

| Style (`"style"`) | Reference Benchmark | Engine | Best For |
| :--- | :--- | :--- | :--- |
| **`vector_chronicle`** *(default)* | `@每天懂三下` (155 posts, 1.04M likes) | Python PIL 2× supersampled 2D vector puppets + burning golden `"你 X 岁 / 一生 Y 年"` life bar | Ancient dynasty second-person biographies (Han, Three Kingdoms, Tang, Song, Ming) |
| **`pixel_canvas`** *(NEW in v2.0)* | `@一橙`《张桃芳》(25.4万赞, `#万物皆可vibe`) | HTML5 Canvas 2D + Playwright headless Chrome (`448×252` retro pixel buffer → `4×` nearest-neighbor `1920×1080`) + native 1080p cards/subtitles | Modern / wartime / folk hero rapid-fire comic-pixel biographies with expressive eyes, real walking/shooting/falling physics, and 4 signature transitions |

## Core Architecture
1. **Ancient Vector Chronicle Engine** (`scripts/history_puppets.py`, `scripts/history_scenes.py`):
   - Modular 2D ancient Chinese characters (`general`, `general_back`, `emperor`, `scholar`, `youth`) with blinking, breathing, cape flutter, and speech-driven lip-sync across 8 documentary templates (`flag_pass`, `candle_portrait`, `scroll_edict`, `dialogue_edict`, `battle_map`, `bamboo_slips`, `candle_extinguish`, `hero_finale`).
2. **Retro Pixel-Canvas Engine** (`scripts/pixel_canvas_engine.html`, `scripts/render_pixel_canvas.py`):
   - 100% pure-code HTML5 Canvas 2D articulated characters (`hero`, `leader`, `armorer`, `enemy`) with quilted padded coats, rosy cold-weather cheeks, blinking/tracking eyes, animated talking mouths, walking legs, Mosin-Nagant rifles, sandbags, oil lamps, newspapers, and 16 rapid-fire scenes (`trench_helmets`, `sniper_reveal`, `flatbread_mock`, `squad_scold`, `cabin_talk`, `tear_cloth`, `sew_sandbag`, `sandbag_train`, `oil_lamp_focus`, `bullseye_burst`, `march_signpost`, `trench_artillery`, `three_enemies_lead`, `thumb_tally`, `newspaper_shock`, `hero_finale`).
   - 4 creative scene transitions: `slash_wipe`, `iris_wipe`, `blast_flash`, `mosaic_dissolve`.
3. **Dual-Mode Audio Engine** (`scripts/history_audio.py`):
   - `"audio_mode": "narrated"` *(default)*: Free `edge-tts` (`zh-CN-YunjianNeural`) with automatic retry + ducked procedural pentatonic guzheng/xiao/war-drum score.
   - `"audio_mode": "silent_bgm"`: Zero-voiceover beat-synced subtitle storytelling with procedural orchestral war-drum/cello score OR any external track via `--bgm custom.mp3`.
4. **Unified CLI Renderer & Automated QA** (`scripts/render_history.py`, `scripts/qa_verify.py`):
   - Single command renders either style to `1920×1080 @ 30fps` strict `H.264 High yuv420p (tv) + AAC-LC 48kHz`, exports contact sheets & README GIFs, and verifies codec, resolution, and loudness (`-24` to `-10 dBFS`).

## Production SOP

### Step 1: Author or Customize a `story.json`
See [references/scene_and_character_schema.md](references/scene_and_character_schema.md) for all fields across both `vector_chronicle` and `pixel_canvas` styles.

### Step 2: Render 1080p Video
```bash
# Style 1: Ancient Vector Chronicle (@每天懂三下)
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/huo_qubing/story.json \
  --output out/huo_qubing.mp4 \
  --contact-sheet out/huo_qubing_sheet.jpg

# Style 2: 100% Pure-Code Retro Pixel Canvas (@一橙 张桃芳)
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/zhang_taofang/story.json \
  --output out/zhang_taofang.mp4 \
  --contact-sheet out/zhang_taofang_sheet.jpg

# Optional: Silent-BGM mode with your own trending track
python .agents/skills/history-bio-reel/scripts/render_history.py \
  --story examples/zhang_taofang/story.json \
  --bgm path/to/bgm.mp3 \
  --output out/zhang_taofang_bgm.mp4
```

### Step 3: Automated & Visual QA
```bash
python .agents/skills/history-bio-reel/scripts/qa_verify.py out/zhang_taofang.mp4
```
Inspect the generated contact sheet JPG to confirm zero text overlap, crisp `{gold:...}` / `{red:...}` keyword accents, and clean transitions.
