"""
Generate a standalone, transparent animated SVG study of the ServiceNow O-mark
encrusted in oxidized iron rust that cracks, flakes off under gravity, and reveals
the crisp Wasabi green (#62D84E) ServiceNow logo underneath.

Timing is driven by a single CSS variable `--dur` (default 1s; change to 2s
for a 2-second reveal with zero other edits). Also outputs a 2s variant, an
interactive preview.html, and a 5-frame visual contact sheet via Playwright.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT_DIR = Path(__file__).resolve().parent

SN_PATH_D = (
    "M102.59,6.26C98.5,6.24 95.11,9.59 95.08,13.69C95.06,15.86 95.97,17.83 "
    "97.43,19.21C97.96,19.71 98.78,19.76 99.36,19.31C100.21,18.65 101.3,18.25 "
    "102.56,18.25C103.81,18.25 104.91,18.65 105.76,19.31C106.34,19.76 "
    "107.16,19.7 107.7,19.2C109.14,17.83 110.03,15.9 110.03,13.76C110.01,9.63 "
    "106.69,6.28 102.59,6.26M102.54,17.5C100.32,17.5 98.81,15.83 98.81,13.77"
    "C98.81,11.7 100.33,10.01 102.54,10.01C104.76,10.01 106.27,11.71 "
    "106.27,13.77C106.28,15.83 104.76,17.5 102.54,17.5"
)

SCALE = 14.8
TX = 200.0 - 102.555 * SCALE
TY = 142.0 - 13.01 * SCALE
SN_TRANSFORM = f"matrix({SCALE:.3f},0,0,{SCALE:.3f},{TX:.3f},{TY:.3f})"

RUST_SHARDS = [
    "#5C1E0B",
    "#7A2810",
    "#8E3012",
    "#A63B17",
    "#B8471C",
    "#9A3412",
    "#C25120",
]

DUST_PALETTE = [
    "#7C2D12",
    "#9A3412",
    "#B45309",
    "#C2410C",
    "#EA580C",
    "#4A1809",
]


def jagged_poly(cx: float, cy: float, rx: float, ry: float, sides: int, rng: random.Random) -> str:
    pts = []
    for i in range(sides):
        ang = (2.0 * math.pi * i) / sides + rng.uniform(-0.22, 0.22)
        rad_x = rx * rng.uniform(0.72, 1.25)
        rad_y = ry * rng.uniform(0.72, 1.25)
        px = cx + math.cos(ang) * rad_x
        py = cy + math.sin(ang) * rad_y
        pts.append(f"{px:.1f},{py:.1f}")
    return " ".join(pts)


def build_svg(duration_s: float = 1.0) -> str:
    rng = random.Random(20261220)
    ring_cx, ring_cy = 200.0, 150.0

    # Generate 24 crisp rust flakes positioned strictly INSIDE the O-ring band (r=68..88)
    # They start invisible at t=0 (merged into the crisp rust coat) and detach/pop off
    # right as the bottom-to-top peel line crosses their y-coordinate!
    shards = []
    shard_css = []

    for idx in range(26):
        deg = (idx * 360.0 / 26.0) + rng.uniform(-6.0, 6.0)
        if 76 <= deg <= 104:
            continue
        rad = math.radians(deg)
        r = rng.uniform(66.0, 88.0)
        cx = ring_cx + math.cos(rad) * r
        cy = ring_cy + math.sin(rad) * r

        # Peel wave sweeps from y=242 (bottom) to y=42 (top) between 5% and 68% of --dur
        y_from_bottom = max(0.0, min(1.0, (242.0 - cy) / 200.0))
        delay_frac = 0.05 + y_from_bottom * 0.56 + rng.uniform(-0.02, 0.03)
        delay_frac = max(0.03, delay_frac)
        fall_dur_frac = min(0.96 - delay_frac, rng.uniform(0.36, 0.48))
        fall_dur_frac = max(0.24, fall_dur_frac)

        dx = rng.uniform(-44.0, 44.0)
        dy = rng.uniform(135.0, 210.0)
        rot = rng.uniform(-110.0, 110.0)
        col = RUST_SHARDS[idx % len(RUST_SHARDS)]
        pts = jagged_poly(cx, cy, rng.uniform(11.0, 19.0), rng.uniform(8.0, 14.0), 6, rng)

        cls = f"sh-{idx}"
        shards.append(
            f'    <polygon class="shard {cls}" points="{pts}" fill="{col}" '
            f'stroke="#3B1105" stroke-width="0.9" style="transform-origin:{cx:.1f}px {cy:.1f}px"/>'
        )
        shard_css.append(
            f"  .{cls} {{\n"
            f"    --dx: {dx:.1f}px; --dy: {dy:.1f}px; --rot: {rot:.1f}deg;\n"
            f"    animation: shardDetach calc(var(--dur) * {fall_dur_frac:.3f}) "
            f"cubic-bezier(0.50, 0.04, 0.84, 0.24) calc(var(--dur) * {delay_frac:.3f}) forwards;\n"
            f"  }}"
        )

    # 48 fine oxide dust / rust specks bursting off the peel line
    flakes = []
    flake_css = []
    for i in range(48):
        deg = rng.uniform(0, 360)
        if 76 <= deg <= 104:
            deg = (deg + 150) % 360
        rad = math.radians(deg)
        r = rng.uniform(60.0, 94.0)
        cx = ring_cx + math.cos(rad) * r
        cy = ring_cy + math.sin(rad) * r

        y_from_bottom = max(0.0, min(1.0, (242.0 - cy) / 200.0))
        delay_frac = 0.04 + y_from_bottom * 0.56 + rng.uniform(-0.02, 0.05)
        delay_frac = max(0.02, delay_frac)
        fall_dur_frac = min(0.97 - delay_frac, rng.uniform(0.32, 0.46))
        fall_dur_frac = max(0.22, fall_dur_frac)

        dx = rng.uniform(-58.0, 58.0)
        dy = rng.uniform(120.0, 215.0)
        rot = rng.uniform(-180.0, 180.0)
        col = DUST_PALETTE[i % len(DUST_PALETTE)]
        pts = jagged_poly(cx, cy, rng.uniform(2.5, 6.5), rng.uniform(2.0, 5.0), 5, rng)

        cls = f"fl-{i}"
        flakes.append(
            f'    <polygon class="flake {cls}" points="{pts}" fill="{col}" '
            f'style="transform-origin:{cx:.1f}px {cy:.1f}px"/>'
        )
        flake_css.append(
            f"  .{cls} {{\n"
            f"    --dx: {dx:.1f}px; --dy: {dy:.1f}px; --rot: {rot:.1f}deg;\n"
            f"    animation: flakeFall calc(var(--dur) * {fall_dur_frac:.3f}) "
            f"cubic-bezier(0.46, 0.05, 0.82, 0.25) calc(var(--dur) * {delay_frac:.3f}) forwards;\n"
            f"  }}"
        )

    # Subtle internal mottled rust blotches clipped strictly inside the O-mark
    blotches = []
    for j in range(18):
        deg = (j * 360.0 / 18.0) + rng.uniform(-8, 8)
        rad = math.radians(deg)
        r = rng.uniform(62.0, 92.0)
        bx = ring_cx + math.cos(rad) * r
        by = ring_cy + math.sin(rad) * r
        brx = rng.uniform(14.0, 30.0)
        bry = rng.uniform(10.0, 24.0)
        bcol = RUST_SHARDS[j % len(RUST_SHARDS)]
        blotches.append(
            f'      <ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{brx:.1f}" ry="{bry:.1f}" '
            f'fill="{bcol}" opacity="{rng.uniform(0.35, 0.72):.2f}" />'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 420" width="800" height="840" role="img" aria-label="ServiceNow logo shedding rust animation">
  <title>ServiceNow Logo Rust Shed Study</title>
  <defs>
    <clipPath id="sn-mark-clip" clipPathUnits="userSpaceOnUse">
      <path d="{SN_PATH_D}" transform="{SN_TRANSFORM}" />
    </clipPath>

    <linearGradient id="rust-base-grad" x1="10%" y1="0%" x2="90%" y2="100%">
      <stop offset="0%" stop-color="#A63B17" />
      <stop offset="32%" stop-color="#7C2D12" />
      <stop offset="68%" stop-color="#5C1E0B" />
      <stop offset="100%" stop-color="#B8471C" />
    </linearGradient>

    <filter id="rust-texture" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.11" numOctaves="4" seed="14" result="noise" />
      <feColorMatrix type="matrix" in="noise" result="rustNoise" values="
        0.55 0    0    0 0.20
        0.20 0    0    0 0.04
        0.05 0    0    0 0.01
        0    0    0    0.58 0.35" />
      <feComposite in="rustNoise" in2="SourceGraphic" operator="in" result="clippedNoise" />
      <feBlend in="SourceGraphic" in2="clippedNoise" mode="multiply" />
    </filter>

    <linearGradient id="sheen-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0.52" />
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.52" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
  </defs>

  <style>
    :root {{
      /* Change --dur between 1s and 2s to retime the entire animation cleanly */
      --dur: {duration_s:.2f}s;
    }}

    .rust-coat {{
      clip-path: inset(0% 0% 0% 0%);
      animation: rustPeel calc(var(--dur) * 0.66) cubic-bezier(0.38, 0.02, 0.25, 1) calc(var(--dur) * 0.05) forwards;
    }}

    .shard {{
      opacity: 0;
    }}

    .flake {{
      opacity: 0;
    }}

    .sheen-bar {{
      opacity: 0;
      animation: sheenSweep calc(var(--dur) * 0.36) ease-out calc(var(--dur) * 0.60) forwards;
    }}

    @keyframes rustPeel {{
      0%   {{ clip-path: inset(0% 0% 0% 0%); opacity: 1; }}
      88%  {{ clip-path: inset(0% 0% 94% 0%); opacity: 1; }}
      100% {{ clip-path: inset(0% 0% 100% 0%); opacity: 0; }}
    }}

    @keyframes shardDetach {{
      0%   {{ transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 0; }}
      10%  {{ transform: translate(calc(var(--dx) * 0.05), 4px) rotate(calc(var(--rot) * 0.08)) scale(1.04); opacity: 0.98; }}
      72%  {{ opacity: 0.92; }}
      100% {{ transform: translate(var(--dx), var(--dy)) rotate(var(--rot)) scale(0.65); opacity: 0; }}
    }}

    @keyframes flakeFall {{
      0%   {{ transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 0; }}
      12%  {{ opacity: 0.95; }}
      75%  {{ opacity: 0.82; }}
      100% {{ transform: translate(var(--dx), var(--dy)) rotate(var(--rot)) scale(0.45); opacity: 0; }}
    }}

    @keyframes sheenSweep {{
      0%   {{ transform: translateX(-250px); opacity: 0; }}
      25%  {{ opacity: 1; }}
      100% {{ transform: translateX(250px); opacity: 0; }}
    }}

{chr(10).join(shard_css)}
{chr(10).join(flake_css)}
  </style>

  <!-- 1. Crisp ServiceNow Wasabi Green Mark underneath -->
  <path d="{SN_PATH_D}" transform="{SN_TRANSFORM}" fill="#62D84E" />

  <!-- 2. Clean diagonal sheen sweep as rust finishes shedding -->
  <g clip-path="url(#sn-mark-clip)">
    <rect class="sheen-bar" x="150" y="20" width="90" height="260" fill="url(#sheen-grad)" transform="skewX(-22)" />
  </g>

  <!-- 3. Exact-silhouette oxidized rust coat (peels bottom-to-top via CSS clip-path: inset) -->
  <g class="rust-coat">
    <g clip-path="url(#sn-mark-clip)" filter="url(#rust-texture)">
      <path d="{SN_PATH_D}" transform="{SN_TRANSFORM}" fill="url(#rust-base-grad)" />
{chr(10).join(blotches)}
      <!-- Subtle corrosion crack lines inside the rust crust -->
      <path d="M110,165 L138,152 L152,174 M252,170 L276,155 L294,172 M156,74 L178,94 L204,78 M224,72 L248,96"
            fill="none" stroke="#360F04" stroke-width="2.2" stroke-linecap="round" opacity="0.68" />
    </g>
  </g>

  <!-- 4. Falling jagged rust shards detaching along the peel wave -->
  <g>
{chr(10).join(shards)}
  </g>

  <!-- 5. Fine rust powder & oxide flakes tumbling into transparent space -->
  <g>
{chr(10).join(flakes)}
  </g>
</svg>
"""


def build_preview_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>ServiceNow Rust-Shedding Logo Study</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #14171a; color: #f1f5f9;
    min-height: 100vh; display: flex; flex-direction: column; align-items: center;
    padding: 28px;
  }
  h1 { font-size: 20px; font-weight: 700; margin-bottom: 6px; }
  p { font-size: 13px; color: #94a3b8; margin-bottom: 18px; }
  .bar { display: flex; gap: 10px; margin-bottom: 22px; flex-wrap: wrap; }
  button {
    padding: 8px 14px; border-radius: 5px; border: 1px solid #334155;
    background: #1e293b; color: #f8fafc; font-size: 13px; font-weight: 600; cursor: pointer;
  }
  button.active { background: #62D84E; color: #032D42; border-color: #62D84E; }
  .grid { display: grid; grid-template-columns: repeat(3, 300px); gap: 18px; }
  .stage {
    width: 300px; height: 320px; border-radius: 10px; border: 1px solid #334155;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    position: relative; overflow: hidden;
  }
  .stage.cream { background: #edecea; }
  .stage.navy  { background: #032D42; }
  .stage.check {
    background-color: #e2e8f0;
    background-image: linear-gradient(45deg, #cbd5e1 25%, transparent 25%),
      linear-gradient(-45deg, #cbd5e1 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #cbd5e1 75%),
      linear-gradient(-45deg, transparent 75%, #cbd5e1 75%);
    background-size: 20px 20px;
    background-position: 0 0, 0 10px, 10px -10px, -10px 0px;
  }
  .stage img { width: 280px; height: 294px; }
  .cap {
    position: absolute; bottom: 8px; font-size: 11px; font-weight: 600;
    letter-spacing: 0.05em; text-transform: uppercase; opacity: 0.7;
  }
  .cream .cap, .check .cap { color: #0f172a; }
  .navy .cap { color: #cbd5e1; }
</style>
</head>
<body>
  <h1>ServiceNow Logo Rust-Shedding Study (Transparent Animated SVG)</h1>
  <p>Standalone SVG controlled by a single CSS variable (--dur: 1s or 2s). Shown on Cream, ServiceNow Navy, and Transparent Checkerboard.</p>
  <div class="bar">
    <button id="b1" class="active" onclick="loadDur('1s')">1.0s Reveal</button>
    <button id="b2" onclick="loadDur('2s')">2.0s Reveal</button>
    <button onclick="replay()">Replay</button>
  </div>
  <div class="grid">
    <div class="stage cream"><img id="s1" /><div class="cap">Warm Cream (#edecea)</div></div>
    <div class="stage navy"><img id="s2" /><div class="cap">ServiceNow Navy (#032D42)</div></div>
    <div class="stage check"><img id="s3" /><div class="cap">Transparent Alpha</div></div>
  </div>
  <script>
    let cur = '1s';
    function loadDur(d) {
      cur = d;
      document.getElementById('b1').className = d === '1s' ? 'active' : '';
      document.getElementById('b2').className = d === '2s' ? 'active' : '';
      replay();
    }
    function replay() {
      const file = cur === '1s' ? 'sn_logo_rust_shed.svg' : 'sn_logo_rust_shed_2s.svg';
      const q = file + '?t=' + Date.now();
      document.getElementById('s1').src = q;
      document.getElementById('s2').src = q;
      document.getElementById('s3').src = q;
    }
    replay();
  </script>
</body>
</html>"""


def render_contact_sheet(svg_1s_path: Path, out_png: Path) -> None:
    svg_text = svg_1s_path.read_text(encoding="utf-8")
    times = [0.00, 0.25, 0.50, 0.75, 1.00]
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1650px; height: 420px; background: #edecea;
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    display: flex; align-items: center; justify-content: space-evenly; padding: 18px;
  }}
  .frame {{
    width: 306px; height: 380px; background: #ffffff;
    border: 1px solid #d5d3cd; border-radius: 10px;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    padding: 10px;
  }}
  .frame svg {{ width: 280px; height: 294px; }}
  .lbl {{ font-size: 14px; font-weight: 700; color: #032D42; }}
</style>
</head>
<body>
  {''.join(f'<div class="frame" data-t="{t:.2f}">{svg_text}<div class="lbl">t = {t:.2f}s ({int(t*100)}%)</div></div>' for t in times)}
  <script>
    document.querySelectorAll('.frame').forEach(el => {{
      const tMs = parseFloat(el.dataset.t) * 1000;
      const anims = el.getAnimations({{ subtree: true }});
      anims.forEach(a => {{
        a.pause();
        a.currentTime = tMs;
      }});
    }});
  </script>
</body></html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1650, "height": 420}, device_scale_factor=2)
        page.set_content(html)
        page.wait_for_timeout(150)
        page.screenshot(path=str(out_png))
        browser.close()
    print("Rendered contact sheet:", out_png)


def main() -> None:
    svg_1s = OUT_DIR / "sn_logo_rust_shed.svg"
    svg_2s = OUT_DIR / "sn_logo_rust_shed_2s.svg"
    preview = OUT_DIR / "preview.html"
    sheet = OUT_DIR / "study_contact_sheet.png"

    svg_1s.write_text(build_svg(1.0), encoding="utf-8")
    svg_2s.write_text(build_svg(2.0), encoding="utf-8")
    preview.write_text(build_preview_html(), encoding="utf-8")
    print(f"Wrote {svg_1s.name} ({svg_1s.stat().st_size} bytes) and {svg_2s.name}")

    render_contact_sheet(svg_1s, sheet)


if __name__ == "__main__":
    main()
