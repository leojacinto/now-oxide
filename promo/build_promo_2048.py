"""
Assemble the tight ~34s silent 2048x2048 1:1 square promo MP4 for NowOxide:
  - 0.0s - 1.8s: Clean ServiceNow Wasabi logo intro (zero Christmas theming)
  - 1.8s - 4.6s: 3-box vertical architecture diagram
  - 4.6s - 5.8s: 36-frame smooth morph into horizontal top tracker bar
  - 5.8s - 30.8s: 7 punchy full-bleed 1:1 frames (3 live Perelandra shots + 4 friendly code cards)
  - 30.8s - 34.0s: Bright outro hold card ("Repo in comments", zero fade to black)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SHOTS_DIR = ROOT / "live_shots"
WORK = ROOT / "build"
CODE_DIR = WORK / "code_cards"
INTRO_DIR = WORK / "intro_frames"
OV_DIR = WORK / "overlays"
MORPH_DIR = WORK / "morph_frames"
BARS_DIR = WORK / "top_bars"
OV_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/Library/Fonts/Managed")
FONT_BOLD = FONT_DIR / "ServiceNowSans-Bold_3316267867.ttf"
FONT_REG = FONT_DIR / "ServiceNowSans-Regular_3273201071.ttf"

SIZE = 2048
TOP_BAR_H = 168
FPS = 30
BLEND_FRAMES = 6

OUT_VIDEO = ROOT / "nowoxide_promo_2048.mp4"

# (source_path, duration_seconds, card_key, active_step_1_to_3)
TIMELINE = [
    # ACT I: What We Built (Live on Perelandra) - 11.5s
    (SHOTS_DIR / "01_live_home_sq.png",     4.0, "1a", 1),
    (SHOTS_DIR / "02_live_whatif_sq.png",   3.5, "1b", 1),
    (SHOTS_DIR / "03_live_bench_sq.png",    4.0, "1c", 1),

    # ACT II: How It Works (Approachable Backend Code) - 10.0s
    (CODE_DIR / "04_code_rust_core.png",    3.5, "2a", 2),
    (CODE_DIR / "05_code_wasm_inline.png",  3.2, "2b", 2),
    (CODE_DIR / "06_code_karuna_ssr.png",   3.3, "2c", 2),

    # ACT III: One Scoped ServiceNow App - 3.5s
    (CODE_DIR / "07_code_fluent_deploy.png", 3.5, "3a", 3),
]

CARD_TEXT = {
    "1a": (
        "ACT 01  •  LIVE ON SERVICENOW LUX",
        "Monte Carlo Change & SLA Impact Analysis",
        "Runs 2,000 trials in 6 ms inside Karuna V8 SSR + 10,000 live in browser",
    ),
    "1b": (
        "ACT 01  •  INSTANT CAB WHAT-IF",
        "Approve or Defer Real Change Requests Live",
        "Deterministic P50 / P95 / P99 SLA breach odds with zero LLM guesswork",
    ),
    "1c": (
        "ACT 01  •  50,000-TRIAL BENCHMARK",
        "JS Runs the UI, WASM Accelerates the Math",
        "45.9 ms in WASM vs 304.4 ms in pure JS (5.6x boost, exact checksum match)",
    ),
    "2a": (
        "ACT 02  •  SHARED RUST CORE",
        "Tight Integer & Float Monte Carlo Loop",
        "Hoists log thresholds out of the hot loop for clean, auditable speed",
    ),
    "2b": (
        "ACT 02  •  WASM-PACK + INLINE BUNDLE",
        "125 KB Binary Packed Straight Into Lux",
        "Zero external servers, zero MID server, zero external .wasm hosting",
    ),
    "2c": (
        "ACT 02  •  SERVICENOW KARUNA V8 SSR",
        "Compiled Rust Executes on the Server Too",
        "Lux static async loader() instantiates WASM in 3 ms before HTML ships",
    ),
    "3a": (
        "ACT 03  •  FLUENT + NOW-SDK DEPLOY",
        "One Scoped App Reading Real ITSM Tables",
        "Scoped tables, ACLs, Lux UI & Rust/WASM deployed via now-sdk install",
    ),
}


def render_card_png(key: str) -> Image.Image:
    badge, head, sub = CARD_TEXT[key]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_badge = ImageFont.truetype(str(FONT_BOLD), 34)
    f_head = ImageFont.truetype(str(FONT_BOLD), 54)
    f_sub = ImageFont.truetype(str(FONT_REG), 36)

    card_x0, card_y0 = 96, 1615
    card_x1, card_y1 = SIZE - 96, 1892

    draw.rounded_rectangle(
        [card_x0 + 8, card_y0 + 12, card_x1 + 8, card_y1 + 12],
        radius=20,
        fill=(0, 0, 0, 120),
    )
    draw.rounded_rectangle(
        [card_x0, card_y0, card_x1, card_y1],
        radius=20,
        fill=(3, 45, 66, 255),
        outline=(98, 216, 78, 255),
        width=4,
    )
    draw.rounded_rectangle(
        [card_x0 + 24, card_y0 + 32, card_x0 + 38, card_y1 - 32],
        radius=6,
        fill=(98, 216, 78, 255),
    )

    tx = card_x0 + 68
    draw.text((tx, card_y0 + 34), badge, font=f_badge, fill=(98, 216, 78, 255))
    draw.text((tx, card_y0 + 94), head, font=f_head, fill=(255, 255, 255, 255))
    draw.text((tx, card_y0 + 184), sub, font=f_sub, fill=(208, 228, 238, 255))

    out_png = OV_DIR / f"card_{key}.png"
    img.save(out_png)
    return img


def compose_frame(shot_path: Path, top_bar: Image.Image, card_rgba: Image.Image) -> Image.Image:
    im = Image.open(shot_path).convert("RGB")
    target_h = SIZE - TOP_BAR_H
    if im.size == (SIZE, target_h):
        body = im
    else:
        im = im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
        body = im.crop((0, 0, SIZE, target_h))
    canvas = Image.new("RGB", (SIZE, SIZE), (237, 236, 234))
    canvas.paste(top_bar, (0, 0))
    canvas.paste(body, (0, TOP_BAR_H))
    comp = canvas.convert("RGBA")
    comp.alpha_composite(card_rgba)
    return comp.convert("RGB")


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def main() -> None:
    cards = {k: render_card_png(k) for k in CARD_TEXT}
    bars = {
        step: Image.open(BARS_DIR / f"top_bar_active_{step}.png").convert("RGB")
        for step in (1, 2, 3)
    }

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT_VIDEO),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    total_frames = 0

    # 1. Voronoi rust-shedding ServiceNow logo intro:
    #    - 0.25s (8 frames) hold on fully rusted mark so viewer registers the rust
    #    - 1.50s (45 frames) Voronoi crust breaks & falls off revealing Wasabi green
    #    - 0.65s (20 frames) clean Wasabi green hold + 8-frame blend into 3-box diagram
    intro_paths = sorted(INTRO_DIR.glob("i_*.png"))
    assert len(intro_paths) == 45, f"Expected 45 intro frames, got {len(intro_paths)}"
    first_intro_bytes = Image.open(intro_paths[0]).convert("RGB").tobytes()
    for _ in range(8):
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
    for _ in range(20):
        proc.stdin.write(last_intro_bytes)
        total_frames += 1

    vert_im = Image.open(WORK / "00_diagram.png").convert("RGB")
    for b in range(1, 9):
        proc.stdin.write(Image.blend(last_intro_im, vert_im, b / 9.0).tobytes())
        total_frames += 1

    # 2. Hold 3-box vertical diagram (2.6s = 78 frames)
    vert_bytes = vert_im.tobytes()
    for _ in range(78):
        proc.stdin.write(vert_bytes)
        total_frames += 1

    # 3. 36-frame smooth morph (1.2s)
    morph_paths = sorted(MORPH_DIR.glob("f_*.png"))
    last_morph_im = None
    for mp in morph_paths:
        mim = Image.open(mp).convert("RGB")
        proc.stdin.write(mim.tobytes())
        total_frames += 1
        last_morph_im = mim

    # Pre-compose all 7 live + code frames
    composed = []
    for shot_path, dur_s, ckey, step in TIMELINE:
        assert shot_path.exists(), f"Missing frame: {shot_path}"
        composed.append((compose_frame(shot_path, bars[step], cards[ckey]), dur_s))

    # 4. 10-frame card fade-in on first live shot
    assert last_morph_im is not None
    first_live = composed[0][0]
    for b in range(1, 11):
        proc.stdin.write(Image.blend(last_morph_im, first_live, b / 11.0).tobytes())
        total_frames += 1

    # 5. All 7 Acts I, II, III frames with smooth 6-frame crossfades
    for idx, (cur_comp, dur_s) in enumerate(composed):
        is_last = idx == len(composed) - 1
        blend = 0 if is_last else BLEND_FRAMES
        hold_frames = max(15, int(round(dur_s * FPS)) - blend)
        cur_bytes = cur_comp.tobytes()
        for _ in range(hold_frames):
            proc.stdin.write(cur_bytes)
            total_frames += 1
        if not is_last:
            nxt_comp = composed[idx + 1][0]
            for b in range(1, blend + 1):
                proc.stdin.write(Image.blend(cur_comp, nxt_comp, b / (blend + 1)).tobytes())
                total_frames += 1

    # 6. Smooth 8-frame blend into bright Outro Card + 3.2s hold (zero fade to black)
    outro_im = Image.open(WORK / "99_outro.png").convert("RGB")
    last_live = composed[-1][0]
    for b in range(1, 9):
        proc.stdin.write(Image.blend(last_live, outro_im, b / 9.0).tobytes())
        total_frames += 1

    outro_bytes = outro_im.tobytes()
    for _ in range(96):
        proc.stdin.write(outro_bytes)
        total_frames += 1

    proc.stdin.close()
    assert proc.stderr is not None
    err = proc.stderr.read()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"Video encode failed: {err.decode('utf-8', 'ignore')}")

    final_dur = probe_duration(OUT_VIDEO)
    size_mb = OUT_VIDEO.stat().st_size / (1024 * 1024)
    print(f"FINAL_VIDEO: {OUT_VIDEO}")
    print(f"DURATION: {final_dur:.2f}s | FRAMES: {total_frames} | SIZE: {size_mb:.2f} MB | RES: {SIZE}x{SIZE}")

    # Extract 6 audit frames
    audit_dir = WORK / "audit"
    audit_dir.mkdir(exist_ok=True)
    for label, ts in [
        ("00_rust_intro_start", 0.1),
        ("00b_rust_intro_mid", 1.0),
        ("00c_rust_intro_clean", 2.1),
        ("01_vertical_diagram", 3.6),
        ("02_act1_live_home", 8.2),
        ("05_outro_end", max(0.1, final_dur - 0.5)),
    ]:
        out_jpg = audit_dir / f"{label}.jpg"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(OUT_VIDEO),
            "-frames:v", "1", "-q:v", "3", str(out_jpg),
        ], check=True, capture_output=True)
        print(f"AUDIT_FRAME: {out_jpg}")


if __name__ == "__main__":
    main()
