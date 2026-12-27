# Scene Templates & Character Puppet Schema (v2.0)

## 1. Story JSON Top-Level Fields
- `title`: Video title string.
- `hero`: Protagonist name.
- `lifespan`: Total years of life (integer; used for top-right `"一生 Y 年"` scale in `vector_chronicle`).
- `style`: `"vector_chronicle"` *(default)* | `"pixel_canvas"` *(100% pure-code HTML5 Canvas 2D retro-pixel style)*.
- `audio_mode`: `"narrated"` *(default, Edge-TTS + ducked BGM)* | `"silent_bgm"` *(zero voiceover, pure subtitle + procedural epic score or `--bgm` custom track)*.
- `tts_voice`: Edge-TTS voice ID (default `"zh-CN-YunjianNeural"`; alternatives: `"zh-CN-YunxiNeural"`, `"zh-CN-YunyangNeural"`).
- `tts_rate`: Speech rate (default `"-5%"` for `vector_chronicle`, `"+12%"` for rapid-fire `pixel_canvas`).
- `scenes`: Ordered array of scene objects.

---

## 2. Style A — `vector_chronicle` (`@每天懂三下` Ancient Chronicle Mode)

### Per-Scene Common Fields
- `type`: One of the 8 templates below.
- `year` / `location` / `age`: Top-left era/location and top-right animated life-tick bar age.
- `subtitle`: Bottom-center serif subtitle; supports `{gold:...}` and `{red:...}` inline accents.
- `narration`: Spoken Chinese text for Edge-TTS.
- `citation`: Authentic historical chronicle shown bottom-right (`《史记》`, `《汉书》`, etc.).
- `pause_after`: Breathing pause after speech in seconds (default `0.75`).

### 8 `vector_chronicle` Scene Templates
| Type | Visual Elements | Extra Fields |
| :--- | :--- | :--- |
| `flag_pass` | Mountain pass cliffs, gate plaque, twin fluttering war flags, wind/rain, back hero | `header`, `plaque`, `flags`, `character` |
| `candle_portrait` | Warm curtain backdrop, wooden desk, flickering candle, expressive portrait | `header`, `subheader`, `character` |
| `scroll_edict` | Character on left, flickering candle, unrolling antique vertical scroll + red seal | `header`, `scroll_lines`, `seal`, `character` |
| `dialogue_edict` | Two characters facing inward + floating imperial decree scroll | `header`, `scroll_lines`, `left_character`, `right_character` |
| `battle_map` | Antique parchment map with progressive glowing marching arrow | `header`, `waypoints` (`[{name, x, y, major?, target?}]`) |
| `bamboo_slips` | Tied vertical wooden bamboo slips sliding in sequentially right-to-left | `historian`, `slips` |
| `candle_extinguish` | Dark memorial backdrop, solitary candle flickering out into rising smoke | `header` |
| `hero_finale` | Sunset mountain ridge, twin outer banners, close-up hero portrait, vertical motto | `flags`, `motto`, `hero_name`, `character` |

---

## 3. Style B — `pixel_canvas` (`@一橙` 100% Pure-Code HTML5 Canvas Retro-Pixel Mode)

Renders smooth Bezier-shaded articulated 2D characters & scenes on a `448×252` offscreen pixel buffer blitted `4×` nearest-neighbor to `1920×1080 @ 30fps`, with native-1080p dark translucent info cards and bold Chinese subtitles. **Zero external images required.**

### Per-Scene Fields
- `type`: One of the 16 reusable animated Canvas templates below.
- `transition` *(optional)*: `"slash_wipe"` | `"iris_wipe"` | `"blast_flash"` | `"mosaic_dissolve"` (clean 0.42s creative transition from previous scene).
- `card_lines` *(optional)*: Array of 2–3 strings rendered in a sharp top-left dark translucent info box with golden left bar (ideal for cold-open hooks).
- `card_gold_first` *(optional)*: `true` highlights the first card line in gold.
- `subtitle`: Bottom-center crisp 1080p serif subtitle (`{gold:...}` / `{red:...}`).
- `narration`: Spoken Chinese text (used when `audio_mode: "narrated"`).
- `duration`: Fixed duration in seconds (used when `audio_mode: "silent_bgm"`).
- `min_duration` / `pause_after`: Minimum duration and pause after narration (`2.6`–`3.5s` recommended for rapid-fire pacing).

### 16 `pixel_canvas` Scene Templates
| Type | Animated Action in Pure Code | Extra Fields |
| :--- | :--- | :--- |
| `trench_helmets` | 3 steel-helmeted enemies bobbing behind sandbags tossing a flying tin can | `card_lines` |
| `sniper_reveal` | Hero rises behind foreground Mosin-Nagant rifle across moonlit snowy ridge | `card_lines` |
| `flatbread_mock` | Twin shooting targets + 3 spinning golden sesame flatbreads (`大烧饼`) | — |
| `squad_scold` | Bearded squad leader gesturing & talking angrily while sheepish hero winces | — |
| `cabin_talk` | Warm timber cabin + moonlit window, hero & bespectacled armorer discussing rifle | — |
| `tear_cloth` | Hero gripping and ripping white bedsheet cloth strips down the middle | — |
| `sew_sandbag` | Close-up hands pulling needle & white thread stitching burlap sandbag | — |
| `sandbag_train` | Hero standing in blowing snowstorm holding 2 heavy swaying burlap sandbags | — |
| `oil_lamp_focus` | Extreme close-up of frosted eyebrows & eyes tracking flickering oil lamp flame | — |
| `bullseye_burst` | Rifle muzzle flash + spinning golden target rings shattering while officers gawk | — |
| `march_signpost` | Full-body hero striding briskly across golden dawn snow past wooden signpost `7` | — |
| `trench_artillery` | Billowing artillery smoke + trench camera tremor as hero ducks | — |
| `three_enemies_lead` | 3 enemies jogging in sync → tracer bullet zips across → #2 enemy tips backward | — |
| `thumb_tally` | Hero raises thumb to gauge distance while `9 / 7` golden tally dots light up | — |
| `newspaper_shock` | Frontline newspaper (`火线报 · 71`) spins & slams beside shocked commander | `paper_title`, `paper_num` |
| `hero_finale` | Golden dawn over snowy ridge, hero saluting with slung rifle | — |
