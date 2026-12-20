"""
Render a native 60fps 2048x2048 1:1 square promo MP4 for NowOxide:
  promo/nowoxide_promo_2048_60fps.mp4

Does NOT overwrite the existing 30fps promo/nowoxide_promo_2048.mp4.
Reuses all static assets from promo/build/ and renders true 60fps
Voronoi rust-shedding intro (90 frames = 1.50s) and 60fps morph (72 frames = 1.20s).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

import render_assets as ra
import build_promo_2048 as bp

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "build"
INTRO60_DIR = WORK / "intro_frames_60fps"
MORPH60_DIR = WORK / "morph_frames_60fps"
INTRO60_DIR.mkdir(parents=True, exist_ok=True)
MORPH60_DIR.mkdir(parents=True, exist_ok=True)

SIZE = 2048
FPS = 60
INTRO_ANIM_FRAMES = 90   # 1.50s @ 60fps
MORPH_FRAMES = 72        # 1.20s @ 60fps
BLEND_FRAMES = 12        # 0.20s @ 60fps

OUT_VIDEO_60 = ROOT / "nowoxide_promo_2048_60fps.mp4"


def render_60fps_sequences() -> None:
    fb = ra.b64_file(ra.FONT_BOLD)
    fr = ra.b64_file(ra.FONT_REG)
    rust_svg_text = ra.RUST_SVG_V2_PATH.read_text(encoding="utf-8")
    underlay_b64 = ra.prepare_act1_underlay()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=1)

        # 1. 90 native 60fps rust-shedding intro frames
        page.set_content(ra.build_rust_intro_html(fb, fr, rust_svg_text))
        page.evaluate("""() => {
          const anims = document.getElementById('mark-wrap').getAnimations({ subtree: true });
          anims.forEach(a => a.pause());
        }""")
        for i in range(INTRO_ANIM_FRAMES):
            t_ms = (i / float(INTRO_ANIM_FRAMES - 1)) * 1500.0
            page.evaluate(
                """(ms) => {
                  const anims = document.getElementById('mark-wrap').getAnimations({ subtree: true });
                  anims.forEach(a => { a.pause(); a.currentTime = ms; });
                }""",
                t_ms,
            )
            page.screenshot(path=str(INTRO60_DIR / f"i_{i:03d}.png"))
        print(f"Rendered {INTRO_ANIM_FRAMES} native 60fps rust-shedding intro frames.")

        # 2. 72 native 60fps vertical-to-horizontal morph frames
        for i in range(MORPH_FRAMES):
            t = (i + 1) / float(MORPH_FRAMES)
            page.set_content(ra.build_morph_html(fb, fr, underlay_b64, t))
            page.screenshot(path=str(MORPH60_DIR / f"f_{i:03d}.png"))
        print(f"Rendered {MORPH_FRAMES} native 60fps morph frames.")

        browser.close()


def encode_60fps() -> None:
    cards = {k: bp.render_card_png(k) for k in bp.CARD_TEXT}
    bars = {
        step: Image.open(bp.BARS_DIR / f"top_bar_active_{step}.png").convert("RGB")
        for step in (1, 2, 3)
    }

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT_VIDEO_60),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    total_frames = 0

    # 1. Voronoi rust-shedding ServiceNow logo intro @ 60fps:
    #    - 16 frames (0.27s) rusted hold
    #    - 90 frames (1.50s) Voronoi rust shedding
    #    - 40 frames (0.67s) clean Wasabi green hold + 16-frame blend into 3-box diagram
    intro_paths = sorted(INTRO60_DIR.glob("i_*.png"))
    assert len(intro_paths) == INTRO_ANIM_FRAMES
    first_intro_bytes = Image.open(intro_paths[0]).convert("RGB").tobytes()
    for _ in range(16):
        proc.stdin.write(first_intro_bytes)
        total_frames += 1

    last_intro_im = None
    for ip in intro_paths:
        iim = Image.open(ip).convert("RGB")
        proc.stdin.write(iim.tobytes())
        total_frames += 1
        last_intro_im = iim

    assert last_intro_im is not None
    last_intro_bytes = last_intro_im.tobytes()
    for _ in range(40):
        proc.stdin.write(last_intro_bytes)
        total_frames += 1

    vert_im = Image.open(WORK / "00_diagram.png").convert("RGB")
    for b in range(1, 17):
        proc.stdin.write(Image.blend(last_intro_im, vert_im, b / 17.0).tobytes())
        total_frames += 1

    # 2. Hold 3-box vertical diagram (2.6s = 156 frames)
    vert_bytes = vert_im.tobytes()
    for _ in range(156):
        proc.stdin.write(vert_bytes)
        total_frames += 1

    # 3. 72-frame native 60fps smooth morph (1.20s)
    morph_paths = sorted(MORPH60_DIR.glob("f_*.png"))
    assert len(morph_paths) == MORPH_FRAMES
    last_morph_im = None
    for mp in morph_paths:
        mim = Image.open(mp).convert("RGB")
        proc.stdin.write(mim.tobytes())
        total_frames += 1
        last_morph_im = mim

    # Pre-compose all 7 live + code frames
    composed = []
    for shot_path, dur_s, ckey, step in bp.TIMELINE:
        assert shot_path.exists(), f"Missing frame: {shot_path}"
        composed.append((bp.compose_frame(shot_path, bars[step], cards[ckey]), dur_s))

    # 4. 20-frame card fade-in on first live shot
    assert last_morph_im is not None
    first_live = composed[0][0]
    for b in range(1, 21):
        proc.stdin.write(Image.blend(last_morph_im, first_live, b / 21.0).tobytes())
        total_frames += 1

    # 5. All 7 frames with smooth 12-frame crossfades @ 60fps
    for idx, (cur_comp, dur_s) in enumerate(composed):
        is_last = idx == len(composed) - 1
        blend = 0 if is_last else BLEND_FRAMES
        hold_frames = max(30, int(round(dur_s * FPS)) - blend)
        cur_bytes = cur_comp.tobytes()
        for _ in range(hold_frames):
            proc.stdin.write(cur_bytes)
            total_frames += 1
        if not is_last:
            nxt_comp = composed[idx + 1][0]
            for b in range(1, blend + 1):
                proc.stdin.write(Image.blend(cur_comp, nxt_comp, b / (blend + 1)).tobytes())
                total_frames += 1

    # 6. Smooth 16-frame blend into bright Outro Card + 3.2s hold (192 frames)
    outro_im = Image.open(WORK / "99_outro.png").convert("RGB")
    last_live = composed[-1][0]
    for b in range(1, 17):
        proc.stdin.write(Image.blend(last_live, outro_im, b / 17.0).tobytes())
        total_frames += 1

    outro_bytes = outro_im.tobytes()
    for _ in range(192):
        proc.stdin.write(outro_bytes)
        total_frames += 1

    proc.stdin.close()
    assert proc.stderr is not None
    err = proc.stderr.read()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"60fps video encode failed: {err.decode('utf-8', 'ignore')}")

    final_dur = bp.probe_duration(OUT_VIDEO_60)
    size_mb = OUT_VIDEO_60.stat().st_size / (1024 * 1024)
    print(f"FINAL_VIDEO_60FPS: {OUT_VIDEO_60}")
    print(f"DURATION: {final_dur:.2f}s | FPS: {FPS} | FRAMES: {total_frames} | SIZE: {size_mb:.2f} MB | RES: {SIZE}x{SIZE}")


def main() -> None:
    render_60fps_sequences()
    encode_60fps()


if __name__ == "__main__":
    main()
