"""
Historical Biography Audio Engine:
  1. Per-scene Chinese narration synthesis via free Edge-TTS (zh-CN-YunjianNeural)
     with exact scene duration measurement & 30fps speech envelope for puppet lip-sync.
  2. Pure-NumPy/SciPy procedural Chinese Pentatonic Historical Ambient Score:
     - Deep resonant Chinese war drum (大鼓) heartbeat
     - D-minor pentatonic plucked guzheng (古筝) arpeggios
     - Lonely sustained bamboo xiao (洞箫) breathy drone
     - Subtle scene-transition whoosh / parchment / war-drum accents
     - Automatic smooth sidechain ducking under the narrator voice
  3. Clean mastering to ~-15.5 dBFS RMS, Peak <= -1.5 dBFS.
"""

from __future__ import annotations

import asyncio
import json
import math
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 44100


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def _decode_audio_to_mono_f32(path: str, sr: int = SR) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).copy()


def _trim_silence(wav: np.ndarray, sr: int = SR, thresh: float = 0.008) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if idx.size == 0:
        return wav
    pad = int(0.06 * sr)
    s = max(0, int(idx[0]) - pad)
    e = min(wav.size, int(idx[-1]) + pad)
    return wav[s:e]


async def _synth_edge_tts_scene(text: str, voice: str, rate: str, pitch: str, out_mp3: str) -> None:
    import edge_tts

    last_err: Exception | None = None
    for attempt in range(5):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await comm.save(out_mp3)
            if Path(out_mp3).exists() and Path(out_mp3).stat().st_size > 1500:
                return
        except Exception as exc:
            last_err = exc
        await asyncio.sleep(0.45 * (attempt + 1))
    raise RuntimeError(f"Edge-TTS failed after 5 retries for '{text[:24]}': {last_err}")


def generate_tts_tracks(story: Dict[str, Any], tts_dir: str) -> Dict[str, Any]:
    """Synthesize per-scene narration MP3s via Edge-TTS and return exact scene timeline."""
    out_dir = Path(tts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    voice = story.get("tts_voice", "zh-CN-YunjianNeural")
    rate = story.get("tts_rate", "-6%")
    pitch = story.get("tts_pitch", "-2Hz")
    scenes = story["scenes"]

    async def _run_all() -> None:
        for i, sc in enumerate(scenes):
            mp3_path = out_dir / f"scene_{i:02d}.mp3"
            # Strip inline highlight markup {gold:...} / {red:...} for spoken narration
            spoken = sc.get("narration") or sc["subtitle"]
            spoken = spoken.replace("{gold:", "").replace("{red:", "").replace("}", "")
            await _synth_edge_tts_scene(spoken, voice, rate, pitch, str(mp3_path))

    asyncio.run(_run_all())

    timeline = []
    cur_t = 0.45  # brief atmospheric intro breath
    for i, sc in enumerate(scenes):
        mp3_path = str(out_dir / f"scene_{i:02d}.mp3")
        mono = _trim_silence(_decode_audio_to_mono_f32(mp3_path, SR), SR)
        speech_dur = mono.size / float(SR)
        pad_after = float(sc.get("pause_after", 0.72))
        min_dur = float(sc.get("min_duration", 4.5))
        scene_dur = max(min_dur, speech_dur + pad_after + 0.25)
        timeline.append(
            {
                "index": i,
                "mp3": mp3_path,
                "start_s": round(cur_t, 4),
                "speech_start_s": round(cur_t + 0.18, 4),
                "speech_dur_s": round(speech_dur, 4),
                "duration_s": round(scene_dur, 4),
                "end_s": round(cur_t + scene_dur, 4),
            }
        )
        cur_t += scene_dur

    total_dur = round(cur_t + 1.4, 3)  # gentle cinematic tail
    meta = {"total_duration_s": total_dur, "scenes": timeline}
    (out_dir / "timeline.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def _synth_chinese_bgm(duration_s: float, scene_starts: List[float], seed: int = 77) -> np.ndarray:
    """Synthesize pure-code D-minor pentatonic guzheng + xiao drone + war-drum historical score."""
    n = int(round(duration_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    bgm = np.zeros((n, 2), dtype=np.float64)

    # 1. Lonely dark cinematic xiao / erhu modal string pad (D2, A2, D3, F3, A3)
    # Slow chord progression cycling every ~16 seconds: Dm -> Bb -> C -> Am -> Dm
    chords = [
        [38, 45, 50, 53, 57],  # Dm
        [34, 41, 46, 50, 53],  # Bb
        [36, 43, 48, 52, 55],  # C
        [33, 40, 45, 48, 52],  # Am
    ]
    chord_len = 16.0
    n_blocks = int(math.ceil(duration_s / chord_len)) + 1
    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)

    for bi in range(n_blocks):
        ch = chords[bi % len(chords)]
        t0 = bi * chord_len
        t1 = (bi + 1) * chord_len
        env = np.clip((t - (t0 - 1.5)) / 3.0, 0.0, 1.0) * np.clip(((t1 + 1.5) - t) / 3.0, 0.0, 1.0)
        env = 0.5 - 0.5 * np.cos(env * math.pi)
        for ni, m in enumerate(ch):
            hz = midi_to_hz(m)
            # Subtle breathy vibrato for xiao / bowed string soul
            vib = 1.0 + 0.0028 * np.sin(2.0 * math.pi * (4.2 + 0.3 * ni) * t)
            ph = 2.0 * math.pi * hz * np.cumsum(vib) / SR
            wave_v = 0.72 * np.sin(ph) + 0.20 * np.sin(2.0 * ph + 0.4) + 0.08 * np.sin(3.0 * ph)
            w = 0.14 if ni == 0 else (0.09 if ni < 3 else 0.055)
            pad_l += env * wave_v * w * (0.85 if ni % 2 == 0 else 1.05)
            pad_r += env * wave_v * w * (1.05 if ni % 2 == 0 else 0.85)

    # Low-pass warm dark orchestral sheen
    sos_lp = butter(3, 1250.0 / (0.5 * SR), btype="low", output="sos")
    bgm[:, 0] += sosfiltfilt(sos_lp, pad_l)
    bgm[:, 1] += sosfiltfilt(sos_lp, pad_r)

    # 2. Delicate D-minor pentatonic plucked Guzheng (古筝) notes
    penta = [50, 53, 55, 57, 60, 62, 65, 67, 69, 72]  # D3..C5
    step_s = 1.45
    n_notes = int(duration_s / step_s)
    g_len = int(2.6 * SR)
    tg = np.arange(g_len, dtype=np.float64) / SR
    motif = [0, 3, 5, 4, 2, 3, 7, 5, 6, 4, 3, 1]

    for k in range(n_notes):
        if k % 4 == 3 and rng.random() < 0.45:
            continue
        idx = int(round((k * step_s + 0.25) * SR))
        if idx >= n:
            break
        m = penta[motif[k % len(motif)] % len(penta)]
        f = midi_to_hz(m)
        # Plucked string harmonics with rapid upper harmonic decay
        atk = np.minimum(1.0, tg / 0.008)
        d1 = np.exp(-tg / 0.78)
        d2 = np.exp(-tg / 0.32)
        d3 = np.exp(-tg / 0.14)
        pl = atk * (
            0.65 * d1 * np.sin(2.0 * math.pi * f * tg)
            + 0.24 * d2 * np.sin(2.0 * math.pi * 2.0 * f * tg)
            + 0.11 * d3 * np.sin(2.0 * math.pi * 3.0 * f * tg)
        )
        vel = 0.085 * (0.8 + 0.35 * rng.random())
        pan = 0.25 + 0.50 * ((k % 3) / 2.0)
        end = min(n, idx + g_len)
        seg = pl[: end - idx] * vel
        bgm[idx:end, 0] += seg * (1.0 - pan)
        bgm[idx:end, 1] += seg * pan

    # 3. Deep Chinese War Drum (大鼓) low-end cinematic pulse on scene transitions & every ~5.8s
    drum_times = sorted(set([round(x, 2) for x in scene_starts] + [round(k * 5.8, 2) for k in range(int(duration_s / 5.8))]))
    d_len = int(1.25 * SR)
    td = np.arange(d_len, dtype=np.float64) / SR
    for dt in drum_times:
        idx = int(round(dt * SR))
        if idx >= n:
            continue
        # Pitch-dropping membrane thud (105Hz -> 48Hz) + filtered leather transient
        f_inst = 48.0 + 58.0 * np.exp(-td / 0.065)
        ph = 2.0 * math.pi * np.cumsum(f_inst) / SR
        body = np.exp(-td / 0.34) * np.sin(ph) * np.minimum(1.0, td / 0.006)
        skin = np.exp(-td / 0.045) * rng.standard_normal(d_len) * 0.12
        hit = (body * 0.24 + skin)
        end = min(n, idx + d_len)
        bgm[idx:end, 0] += hit[: end - idx]
        bgm[idx:end, 1] += hit[: end - idx]

    # 4. Subtle stereo room reverb via multi-tap roll
    rev = np.zeros_like(bgm)
    for dt_r, gl, gr in ((0.083, 0.22, 0.16), (0.193, 0.15, 0.20), (0.379, 0.12, 0.09), (0.641, 0.08, 0.10)):
        sh = int(round(dt_r * SR))
        if sh < n:
            rev[sh:, 0] += bgm[:-sh, 0] * gl + bgm[:-sh, 1] * (gr * 0.5)
            rev[sh:, 1] += bgm[:-sh, 1] * gr + bgm[:-sh, 0] * (gl * 0.5)
    bgm = bgm * 0.78 + rev * 0.42

    # Gentle fade-in and fade-out
    fi = min(n, int(1.2 * SR))
    fo = min(n, int(2.4 * SR))
    bgm[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    bgm[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return bgm


def build_silent_bgm_timeline(story: Dict[str, Any], out_dir: str) -> Dict[str, Any]:
    """Build exact beat-synced scene timeline for zero-voiceover silent_bgm mode (@一橙 style)."""
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    timeline = []
    cur_t = 0.0
    for i, sc in enumerate(story["scenes"]):
        dur = float(sc.get("duration", 4.8))
        timeline.append(
            {
                "index": i,
                "mp3": "",
                "start_s": round(cur_t, 4),
                "speech_start_s": round(cur_t, 4),
                "speech_dur_s": 0.0,
                "duration_s": round(dur, 4),
                "end_s": round(cur_t + dur, 4),
                "sfx": sc.get("sfx", ""),
            }
        )
        cur_t += dur
    total_dur = round(cur_t, 3)
    meta = {"total_duration_s": total_dur, "audio_mode": "silent_bgm", "scenes": timeline}
    (Path(out_dir) / "timeline.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def _synth_epic_anthem_bgm(duration_s: float, scene_events: List[Dict[str, Any]], bpm: float = 104.0, seed: int = 1948) -> np.ndarray:
    """
    Cinematic Orchestral War-Drum + Low Strings/Cello Ostinato + Brass Swell + Battle SFX
    for zero-voiceover pixel_epic biographies (ZERO cheesy 8-bit beep loops!).
    Creators can also pass `--bgm custom_track.mp3` to use any external anthem.
    """
    n = int(round(duration_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    mix = np.zeros((n, 2), dtype=np.float64)

    beat_s = 60.0 / bpm
    step_s = beat_s / 2.0  # 8th-note cello ostinato grid
    n_steps = int(math.ceil(duration_s / step_s))

    # 1. Deep Hans-Zimmer-style cinematic war-drum / taiko hit (warm sub + filtered leather thump)
    k_len = int(0.65 * SR)
    tk = np.arange(k_len, dtype=np.float64) / SR
    f_k = 42.0 + 72.0 * np.exp(-tk / 0.045)
    taiko_body = np.sin(2.0 * math.pi * np.cumsum(f_k) / SR) * np.exp(-tk / 0.24) * np.minimum(1.0, tk / 0.005)
    sos_t = butter(2, 420.0 / (0.5 * SR), btype="low", output="sos")
    taiko_skin = sosfiltfilt(sos_t, rng.standard_normal(k_len)) * np.exp(-tk / 0.055) * 0.45
    taiko = taiko_body + taiko_skin

    # Rim / orchestral snare accent
    s_len = int(0.28 * SR)
    ts = np.arange(s_len, dtype=np.float64) / SR
    sos_sn = butter(2, [500.0 / (0.5 * SR), 3200.0 / (0.5 * SR)], btype="band", output="sos")
    snare = sosfiltfilt(sos_sn, rng.standard_normal(s_len)) * np.exp(-ts / 0.08) * 0.35

    # 2. Warm dark orchestral string pad (Dm -> Bb -> F -> C progression, low-pass filtered at 1100 Hz)
    chords = [
        [38, 45, 50, 53, 57],  # Dm
        [34, 41, 46, 50, 53],  # Bb
        [41, 48, 53, 57, 60],  # F
        [36, 43, 48, 52, 55],  # C
    ]
    bar_s = beat_s * 4.0
    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)
    n_bars = int(math.ceil(duration_s / bar_s)) + 1
    for bi in range(n_bars):
        ch = chords[(bi // 2) % len(chords)]
        t0 = bi * bar_s
        t1 = (bi + 1) * bar_s
        env = np.clip((t - (t0 - 0.5)) / 1.0, 0.0, 1.0) * np.clip(((t1 + 0.5) - t) / 1.0, 0.0, 1.0)
        env = 0.5 - 0.5 * np.cos(env * math.pi)
        for ni, m in enumerate(ch):
            hz = midi_to_hz(m)
            vib = 1.0 + 0.0022 * np.sin(2.0 * math.pi * (4.6 + 0.25 * ni) * t)
            ph1 = 2.0 * math.pi * hz * np.cumsum(vib) / SR
            ph2 = 2.0 * math.pi * (hz * 1.003) * np.cumsum(vib) / SR
            bow = 0.65 * np.sin(ph1) + 0.25 * np.sin(2.0 * ph2) + 0.10 * np.sin(3.0 * ph1)
            w = 0.16 if ni == 0 else (0.10 if ni < 3 else 0.065)
            pad_l += env * bow * w * (0.90 if ni % 2 == 0 else 1.10)
            pad_r += env * bow * w * (1.10 if ni % 2 == 0 else 0.90)
    sos_pad = butter(3, 1050.0 / (0.5 * SR), btype="low", output="sos")
    mix[:, 0] += sosfiltfilt(sos_pad, pad_l)
    mix[:, 1] += sosfiltfilt(sos_pad, pad_r)

    # 3. Driving rhythmic low cello/contrabass 8th-note ostinato + war-drum pulse
    roots = [38, 34, 41, 36]
    c_len = int(step_s * 1.35 * SR)
    tc = np.arange(c_len, dtype=np.float64) / SR
    for st in range(n_steps):
        idx = int(round(st * step_s * SR))
        if idx >= n:
            break
        pos = st % 8
        bar = (st // 8)
        prog_i = (bar // 2) % len(roots)
        # War drum hits on 0, 3, 4 (and rolling fill on bar 3 beat 7)
        if pos in (0, 3, 4) or (bar % 4 == 3 and pos in (6, 7)):
            end = min(n, idx + k_len)
            g = 0.62 if pos == 0 else (0.48 if pos == 4 else 0.34)
            mix[idx:end, 0] += taiko[: end - idx] * g
            mix[idx:end, 1] += taiko[: end - idx] * g
        if pos in (2, 6):
            end = min(n, idx + s_len)
            mix[idx:end, 0] += snare[: end - idx] * 0.30
            mix[idx:end, 1] += snare[: end - idx] * 0.34

        # Bowed low cello ostinato (D2/A2 pulse, warm low-end drive)
        note_m = roots[prog_i] + (7 if pos in (3, 7) else 0)
        fc = midi_to_hz(note_m)
        env_c = np.minimum(1.0, tc / 0.015) * np.exp(-tc / 0.22)
        cello = env_c * (0.68 * np.sin(2.0 * math.pi * fc * tc) + 0.24 * np.sin(4.0 * math.pi * fc * tc) + 0.08 * np.sin(6.0 * math.pi * fc * tc))
        accent = 0.24 if pos in (0, 3, 6) else 0.16
        end = min(n, idx + c_len)
        mix[idx:end, 0] += cello[: end - idx] * accent * 0.95
        mix[idx:end, 1] += cello[: end - idx] * accent * 1.05

    # 4. Expressive slow cinematic Chinese brass/erhu horn motif (long sustained emotional notes!)
    motif = [
        (0.0, 62, 2.2), (2.2, 65, 1.0), (3.2, 64, 1.4), (4.6, 62, 2.4),
        (7.5, 69, 2.0), (9.5, 67, 1.2), (10.7, 65, 1.6), (12.3, 62, 2.6),
    ]
    phrase_s = 16.0
    n_ph = int(math.ceil(duration_s / phrase_s))
    lead_l = np.zeros(n, dtype=np.float64)
    lead_r = np.zeros(n, dtype=np.float64)
    for pi in range(n_ph):
        for off_s, nm, ndur in motif:
            t_start = pi * phrase_s + off_s + 0.6
            if t_start >= duration_s - 0.5:
                break
            idx = int(round(t_start * SR))
            mlen = int(min(ndur, duration_s - t_start) * SR)
            if mlen < 400:
                continue
            tm = np.arange(mlen, dtype=np.float64) / SR
            fm = midi_to_hz(nm)
            vib = 1.0 + 0.0045 * np.sin(2.0 * math.pi * 4.8 * tm) * np.minimum(1.0, tm / 0.45)
            ph = 2.0 * math.pi * fm * np.cumsum(vib) / SR
            env_m = np.minimum(1.0, tm / 0.22) * np.clip((ndur - tm) / 0.35, 0.0, 1.0)
            tone = env_m * (0.65 * np.sin(ph) + 0.25 * np.sin(2.0 * ph) + 0.10 * np.sin(3.0 * ph)) * 0.18
            lead_l[idx : idx + mlen] += tone * 0.92
            lead_r[idx : idx + mlen] += tone * 1.08
    sos_lead = butter(3, 1850.0 / (0.5 * SR), btype="low", output="sos")
    mix[:, 0] += sosfiltfilt(sos_lead, lead_l)
    mix[:, 1] += sosfiltfilt(sos_lead, lead_r)

    # 5. Subtle scene-synced war-drum boom / distant explosion / muted steel clash SFX
    for ev in scene_events:
        sfx = ev.get("sfx", "")
        if not sfx:
            continue
        idx = int(round((float(ev["start_s"]) + 0.12) * SR))
        if idx >= n:
            continue
        if sfx == "clash":
            cl_len = int(0.45 * SR)
            tcf = np.arange(cl_len, dtype=np.float64) / SR
            ring = (np.sin(2.0 * math.pi * 2350.0 * tcf) * np.exp(-tcf / 0.13) + 0.5 * np.sin(2.0 * math.pi * 3680.0 * tcf) * np.exp(-tcf / 0.09)) * 0.16
            end = min(n, idx + cl_len)
            mix[idx:end, 0] += ring[: end - idx]
            mix[idx:end, 1] += ring[: end - idx]
        elif sfx == "explosion":
            ex_len = int(0.95 * SR)
            te = np.arange(ex_len, dtype=np.float64) / SR
            sos_ex = butter(2, 180.0 / (0.5 * SR), btype="low", output="sos")
            boom = sosfiltfilt(sos_ex, rng.standard_normal(ex_len)) * np.exp(-te / 0.32) * 1.6
            end = min(n, idx + ex_len)
            mix[idx:end, 0] += boom[: end - idx] * 0.38
            mix[idx:end, 1] += boom[: end - idx] * 0.38

    # Lush concert-hall stereo reverb + smooth fades
    rev = np.zeros_like(mix)
    for dt_r, gl, gr in ((0.078, 0.22, 0.15), (0.185, 0.15, 0.20), (0.36, 0.11, 0.09)):
        sh = int(round(dt_r * SR))
        if sh < n:
            rev[sh:, 0] += mix[:-sh, 0] * gl + mix[:-sh, 1] * (gr * 0.5)
            rev[sh:, 1] += mix[:-sh, 1] * gr + mix[:-sh, 0] * (gl * 0.5)
    mix = mix * 0.78 + rev * 0.42

    fi = min(n, int(0.6 * SR))
    fo = min(n, int(1.8 * SR))
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return mix


def mix_silent_bgm(
    timeline_meta: Dict[str, Any],
    out_wav: str,
    fps: int = 30,
    custom_bgm_path: str = "",
) -> Tuple[np.ndarray, Dict[str, float]]:
    """Build full stereo WAV for zero-voiceover silent_bgm mode (procedural anthem OR custom MP3/WAV)."""
    total_dur = float(timeline_meta["total_duration_s"])
    n_samples = int(round(total_dur * SR))

    if custom_bgm_path and Path(custom_bgm_path).exists():
        cmd = ["ffmpeg", "-v", "error", "-i", custom_bgm_path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
        raw = subprocess.check_output(cmd)
        src = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
        # Loop cleanly if shorter than video, or trim if longer
        if src.shape[0] < n_samples:
            reps = int(math.ceil(n_samples / float(src.shape[0])))
            mix = np.tile(src, (reps, 1))[:n_samples].copy()
        else:
            mix = src[:n_samples].copy()
        fo = min(n_samples, int(1.6 * SR))
        mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    else:
        mix = _synth_epic_anthem_bgm(total_dur, timeline_meta["scenes"])

    # Clean HPF at 30 Hz + master to -14.5 dBFS RMS with Peak <= -1.2 dBFS
    sos_hp = butter(2, 30.0 / (0.5 * SR), btype="high", output="sos")
    mix[:, 0] = sosfiltfilt(sos_hp, mix[:, 0])
    mix[:, 1] = sosfiltfilt(sos_hp, mix[:, 1])

    cur_rms = float(np.sqrt(np.mean(mix * mix)) + 1e-12)
    target_rms = 10.0 ** (-14.5 / 20.0)
    mix *= target_rms / cur_rms

    peak_lim = 10.0 ** (-1.2 / 20.0)
    if float(np.max(np.abs(mix))) > peak_lim:
        mix = peak_lim * np.tanh(mix / peak_lim)

    final_rms = 20.0 * math.log10(float(np.sqrt(np.mean(mix * mix)) + 1e-12))
    final_peak = 20.0 * math.log10(float(np.max(np.abs(mix)) + 1e-12))

    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    n_frames = int(math.ceil(total_dur * fps))
    return np.zeros(n_frames, dtype=np.float32), {"rms_db": round(final_rms, 2), "peak_db": round(final_peak, 2)}


def mix_narration_and_bgm(
    timeline_meta: Dict[str, Any],
    out_wav: str,
    fps: int = 30,
) -> Tuple[np.ndarray, Dict[str, float]]:
    """Mix Edge-TTS scene narrations with ducked Chinese historical score & return 30fps speech envelope."""
    total_dur = float(timeline_meta["total_duration_s"])
    n_samples = int(round(total_dur * SR))
    voice_bus = np.zeros(n_samples, dtype=np.float64)

    scene_starts = [float(sc["start_s"]) for sc in timeline_meta["scenes"]]
    for sc in timeline_meta["scenes"]:
        mono = _trim_silence(_decode_audio_to_mono_f32(sc["mp3"], SR), SR).astype(np.float64)
        # Normalize each spoken line consistently
        rms_v = float(np.sqrt(np.mean(mono * mono)) + 1e-9)
        mono = mono * (0.145 / rms_v)
        idx = int(round(float(sc["speech_start_s"]) * SR))
        end = min(n_samples, idx + mono.size)
        if end > idx:
            voice_bus[idx:end] += mono[: end - idx]

    # Build smooth 30fps speech envelope for puppet lip-sync AND BGM sidechain ducking
    n_frames = int(math.ceil(total_dur * fps))
    spf = SR / float(fps)
    speech_env = np.zeros(n_frames, dtype=np.float32)
    for f in range(n_frames):
        s0 = int(round(f * spf))
        s1 = min(n_samples, int(round((f + 1) * spf)))
        if s1 > s0:
            speech_env[f] = float(np.sqrt(np.mean(voice_bus[s0:s1] ** 2)))
    # Normalize lip-sync envelope to [0, 1]
    max_e = float(np.percentile(speech_env, 95)) + 1e-6
    speech_env = np.clip(speech_env / max_e, 0.0, 1.0)

    # Synthesize Chinese historical BGM and apply smooth sidechain ducking under voice
    bgm = _synth_chinese_bgm(total_dur, scene_starts)
    bgm_rms = float(np.sqrt(np.mean(bgm * bgm)) + 1e-9)
    bgm = bgm * (0.068 / bgm_rms)  # tasteful background level

    # Sample-level smooth voice presence detector for ducking
    win = int(0.18 * SR)
    abs_v = np.abs(voice_bus)
    kernel = np.ones(win, dtype=np.float64) / win
    v_smooth = np.convolve(abs_v, kernel, mode="same")
    duck = 1.0 - 0.56 * np.clip(v_smooth / 0.035, 0.0, 1.0)

    mix = np.zeros((n_samples, 2), dtype=np.float64)
    mix[:, 0] = voice_bus + bgm[:, 0] * duck
    mix[:, 1] = voice_bus + bgm[:, 1] * duck

    # Clean HPF at 30 Hz
    sos_hp = butter(2, 30.0 / (0.5 * SR), btype="high", output="sos")
    mix[:, 0] = sosfiltfilt(sos_hp, mix[:, 0])
    mix[:, 1] = sosfiltfilt(sos_hp, mix[:, 1])

    # Master to -15.5 dBFS RMS with soft peak safety <= -1.5 dBFS
    cur_rms = float(np.sqrt(np.mean(mix * mix)) + 1e-12)
    target_rms = 10.0 ** (-15.5 / 20.0)
    mix *= target_rms / cur_rms

    peak_lim = 10.0 ** (-1.5 / 20.0)
    if float(np.max(np.abs(mix))) > peak_lim:
        mix = peak_lim * np.tanh(mix / peak_lim)

    final_rms = 20.0 * math.log10(float(np.sqrt(np.mean(mix * mix)) + 1e-12))
    final_peak = 20.0 * math.log10(float(np.max(np.abs(mix)) + 1e-12))

    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    return speech_env, {"rms_db": round(final_rms, 2), "peak_db": round(final_peak, 2)}
