"""
100% Pure-Code HTML5 Canvas + Playwright 1080p Renderer for `pixel_canvas` Mode
(@一橙 25.4万赞《张桃芳》style — ZERO AI images, ZERO AI video models!).

Renders rich Bezier-shaded, articulated 2D characters & dynamic 2-3s rapid-fire scenes
onto a retro 448x252 pixel buffer blitted nearest-neighbor to 1920x1080 @ 30fps, paired
with crisp native 1080p Chinese subtitles, creative transitions (slash wipe, iris wipe,
blast flash, mosaic dissolve), and either Edge-TTS narration OR upbeat rhythmic BGM + SFX.
"""

from __future__ import annotations

import json
import math
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
ENGINE_HTML = SCRIPT_DIR / "pixel_canvas_engine.html"


def render_pixel_canvas_video(
    story: Dict[str, Any],
    timeline: List[Dict[str, Any]],
    wav_path: str,
    out_mp4: str,
    fps: int = 30,
    contact_sheet: str = "",
) -> None:
    """Drive pixel_canvas_engine.html in headless system Chrome/Edge and pipe frames straight to FFmpeg."""
    t0 = time.time()
    total_dur = float(timeline[-1]["end_s"])
    n_frames = int(math.ceil(total_dur * fps))
    Path(out_mp4).parent.mkdir(parents=True, exist_ok=True)

    # Pick 1 mid-frame per scene for optional contact sheet
    sheet_frames: Dict[int, int] = {}
    if contact_sheet:
        for idx, tm in enumerate(timeline):
            mid_f = min(n_frames - 1, max(0, int(round((float(tm["start_s"]) + float(tm["duration_s"]) * 0.58) * fps))))
            sheet_frames[mid_f] = idx

    captured_thumbs: Dict[int, Image.Image] = {}

    with tempfile.TemporaryDirectory() as tmpdir:
        ffmpeg_log = str(Path(tmpdir) / "ffmpeg.log")
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "image2pipe",
            "-vcodec",
            "mjpeg",
            "-r",
            str(fps),
            "-i",
            "-",
            "-i",
            wav_path,
            "-c:v",
            "libx264",
            "-vf",
            "scale=in_range=pc:out_range=tv,format=yuv420p",
            "-color_range",
            "tv",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-profile:a",
            "aac_low",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            out_mp4,
        ]

        with sync_playwright() as p:
            browser = None
            for ch in ("chrome", "msedge"):
                try:
                    browser = p.chromium.launch(
                        channel=ch,
                        headless=True,
                        args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist"],
                    )
                    break
                except Exception:
                    continue
            if browser is None:
                browser = p.chromium.launch(headless=True)

            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            page.goto(ENGINE_HTML.as_uri(), wait_until="load")
            page.evaluate("([s, tl]) => window.initStory(s, tl)", [story, timeline])

            with open(ffmpeg_log, "wb") as logf:
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
                assert proc.stdin is not None
                for fi in range(n_frames):
                    page.evaluate("([f, fps]) => window.renderFrame(f, fps)", [fi, fps])
                    jpg_bytes = page.screenshot(type="jpeg", quality=94)
                    proc.stdin.write(jpg_bytes)
                    if fi in sheet_frames:
                        from io import BytesIO
                        im = Image.open(BytesIO(jpg_bytes)).resize((480, 270), Image.LANCZOS)
                        captured_thumbs[sheet_frames[fi]] = im
                    if (fi + 1) % 150 == 0 or (fi + 1) == n_frames:
                        print(f"  [pixel-canvas] Frame {fi + 1}/{n_frames} ({time.time() - t0:.1f}s)", flush=True)

                proc.stdin.close()
                rc = proc.wait()
                if rc != 0:
                    raise RuntimeError(f"FFmpeg error (rc={rc}): {Path(ffmpeg_log).read_text(errors='ignore')}")
            browser.close()

    if contact_sheet and captured_thumbs:
        cols = 4
        rows = (len(timeline) + cols - 1) // cols
        canvas = Image.new("RGB", (cols * 480, rows * 270), (10, 12, 18))
        for idx in sorted(captured_thumbs.keys()):
            canvas.paste(captured_thumbs[idx], ((idx % cols) * 480, (idx // cols) * 270))
        Path(contact_sheet).parent.mkdir(parents=True, exist_ok=True)
        canvas.save(contact_sheet, quality=92)
        print(f"  Contact sheet saved: {contact_sheet}", flush=True)
