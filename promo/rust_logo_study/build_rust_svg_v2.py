"""
Study v2: Realistic fractured Voronoi rust-crust shedding off the ServiceNow O-mark.

Key upgrades over v1:
  - ZERO flat horizontal wipe line.
  - ZERO obvious hexagons.
  - True Voronoi tessellation (56 interlocking organic rust plates with micro-jagged
    brittle iron edges). Each plate is clipped in local space to the exact curved
    ServiceNow O-mark contour BEFORE its parent group animates, so every piece
    breaks cleanly off the logo itself, revealing the exact matching jagged patch
    of Wasabi green (#62D84E) underneath as it tumbles into transparent space.
  - Single CSS variable `--dur` controls 1s vs 2s timing cleanly.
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

# Rich oxidized iron tones (same approved color family, varied per fractured plate)
RUST_TONES = [
    "#5A1D0A",
    "#6F230D",
    "#7F2A10",
    "#8E3113",
    "#9E3815",
    "#A93F18",
    "#74260E",
    "#B5481C",
    "#63200B",
    "#882F12",
]

DUST_TONES = [
    "#7C2D12",
    "#9A3412",
    "#B45309",
    "#C2410C",
    "#4A1809",
]


def clip_poly_halfplane(
    poly: list[tuple[float, float]],
    ax: float,
    ay: float,
    bx: float,
    by: float,
) -> list[tuple[float, float]]:
    """Clip polygon to half-plane closer to (ax, ay) than (bx, by)."""
    if not poly:
        return []
    mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
    nx, ny = ax - bx, ay - by  # points toward A (inside)

    def inside(p: tuple[float, float]) -> float:
        return (p[0] - mx) * nx + (p[1] - my) * ny

    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        d1 = inside(p1)
        d2 = inside(p2)
        if d1 >= 0:
            if d2 >= 0:
                out.append(p2)
            else:
                t = d1 / (d1 - d2 + 1e-12)
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif d2 >= 0:
            t = d1 / (d1 - d2 + 1e-12)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def poly_centroid(poly: list[tuple[float, float]]) -> tuple[float, float]:
    if not poly:
        return (200.0, 150.0)
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    return (cx, cy)


def expand_poly(poly: list[tuple[float, float]], pad: float) -> list[tuple[float, float]]:
    """Expand slightly outward from centroid (0.45px) so adjacent plates have zero subpixel green leaks at t=0."""
    cx, cy = poly_centroid(poly)
    out = []
    for px, py in poly:
        dx, dy = px - cx, py - cy
        dist = math.hypot(dx, dy) + 1e-9
        out.append((px + (dx / dist) * pad, py + (dy / dist) * pad))
    return out


def crack_edge_poly(poly: list[tuple[float, float]], rng: random.Random) -> list[tuple[float, float]]:
    """Add subtle brittle-iron micro-fracture vertices along longer Voronoi edges."""
    out = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        out.append(p1)
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        length = math.hypot(dx, dy)
        if length > 16.0:
            # Deterministic midpoint jitter keyed by rounded undirected edge so neighbors share cracks!
            ekey = tuple(sorted([(round(p1[0], 1), round(p1[1], 1)), (round(p2[0], 1), round(p2[1], 1))]))
            erng = random.Random(hash(ekey) ^ 0x5A17)
            nx, ny = -dy / length, dx / length
            jitter = erng.uniform(-1.8, 1.8)
            mx = (p1[0] + p2[0]) * 0.5 + nx * jitter
            my = (p1[1] + p2[1]) * 0.5 + ny * jitter
            out.append((mx, my))
    return out


def build_voronoi_cells(rng: random.Random) -> list[tuple[float, float, list[tuple[float, float]]]]:
    """Generate ~58 organic, uneven Voronoi seeds covering the entire O-mark bounding box."""
    seeds: list[tuple[float, float]] = []

    # Ring-focused irregular seeds (inner + mid + outer band) so cracks follow the curved O-mark naturally
    ring_cx, ring_cy = 200.0, 150.0
    for band_r, count in [(56.0, 12), (78.0, 22), (102.0, 24)]:
        for i in range(count):
            ang = (2.0 * math.pi * i) / count + rng.uniform(-0.18, 0.18)
            r = band_r + rng.uniform(-10.0, 10.0)
            sx = ring_cx + math.cos(ang) * r
            sy = ring_cy + math.sin(ang) * r
            seeds.append((sx, sy))

    bbox = [(80.0, 34.0), (320.0, 34.0), (320.0, 254.0), (80.0, 254.0)]
    cells = []
    for i, (ax, ay) in enumerate(seeds):
        poly = list(bbox)
        for j, (bx, by) in enumerate(seeds):
            if i == j:
                continue
            poly = clip_poly_halfplane(poly, ax, ay, bx, by)
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        cx, cy = poly_centroid(poly)
        # Keep all cells covering the O-mark bounding box (clip-path crops them cleanly)
        jagged = crack_edge_poly(poly, rng)
        padded = expand_poly(jagged, 0.75)
        cells.append((cx, cy, padded))

    return cells


def build_svg(duration_s: float = 1.0) -> str:
    rng = random.Random(20261221)
    cells = build_voronoi_cells(rng)

    tiles_svg = []
    tiles_css = []

    for idx, (cx, cy, poly) in enumerate(cells):
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in poly)
        col = RUST_TONES[idx % len(RUST_TONES)]

        # Organic uneven peel front:
        # Bottom breaks first + subtle diagonal drift + per-plate randomness so NO straight line ever appears!
        y_from_bottom = max(0.0, min(1.0, (242.0 - cy) / 200.0))
        x_drift = ((cx - 200.0) / 115.0) * 0.08
        jitter = rng.uniform(-0.08, 0.11)
        delay_frac = max(0.02, min(0.56, 0.04 + y_from_bottom * 0.44 + x_drift + jitter))
        fall_dur_frac = min(0.97 - delay_frac, rng.uniform(0.38, 0.50))
        fall_dur_frac = max(0.26, fall_dur_frac)

        # Outward radial kick + downward gravity tumble
        rad_dx = (cx - 200.0) * rng.uniform(0.10, 0.28) + rng.uniform(-18.0, 18.0)
        dy = rng.uniform(145.0, 225.0)
        rot = rng.uniform(-85.0, 85.0)

        cls = f"vt-{idx}"
        # CRITICAL: clip-path="url(#sn-mark-clip)" is INSIDE the animated <g>, so each Voronoi plate
        # is cropped to the exact curved contour of the ServiceNow O-mark BEFORE it detaches & falls!
        tiles_svg.append(
            f'    <g class="vtile {cls}" style="transform-origin:{cx:.1f}px {cy:.1f}px">'
            f'<g clip-path="url(#sn-mark-clip)">'
            f'<polygon points="{pts_str}" fill="{col}" stroke="#340E04" stroke-width="0.9" stroke-linejoin="round" />'
            f'</g></g>'
        )
        tiles_css.append(
            f"  .{cls} {{\n"
            f"    --dx: {rad_dx:.1f}px; --dy: {dy:.1f}px; --rot: {rot:.1f}deg;\n"
            f"    animation: plateBreak calc(var(--dur) * {fall_dur_frac:.3f}) "
            f"cubic-bezier(0.55, 0.03, 0.85, 0.24) calc(var(--dur) * {delay_frac:.3f}) forwards;\n"
            f"  }}"
        )

    # 56 tiny brittle rust splinters & fine oxide dust specs bursting from the cracks
    dust_svg = []
    dust_css = []
    for i in range(56):
        cx, cy, _ = cells[i % len(cells)]
        px = cx + rng.uniform(-12.0, 12.0)
        py = cy + rng.uniform(-12.0, 12.0)
        y_from_bottom = max(0.0, min(1.0, (242.0 - py) / 200.0))
        delay_frac = max(0.02, min(0.60, 0.04 + y_from_bottom * 0.46 + rng.uniform(-0.05, 0.08)))
        fall_dur_frac = min(0.98 - delay_frac, rng.uniform(0.30, 0.44))
        fall_dur_frac = max(0.20, fall_dur_frac)

        dx = rng.uniform(-48.0, 48.0)
        dy = rng.uniform(115.0, 220.0)
        rot = rng.uniform(-220.0, 220.0)
        col = DUST_TONES[i % len(DUST_TONES)]
        # Elongated sharp splinter triangle/quad (NOT a hexagon!)
        w = rng.uniform(1.8, 5.2)
        h = rng.uniform(1.0, 2.8)
        pts = f"{px-w:.1f},{py:.1f} {px+w*0.4:.1f},{py-h:.1f} {px+w:.1f},{py+h*0.4:.1f} {px-w*0.3:.1f},{py+h:.1f}"

        cls = f"ds-{i}"
        dust_svg.append(
            f'    <polygon class="dust {cls}" points="{pts}" fill="{col}" '
            f'style="transform-origin:{px:.1f}px {py:.1f}px" />'
        )
        dust_css.append(
            f"  .{cls} {{\n"
            f"    --dx: {dx:.1f}px; --dy: {dy:.1f}px; --rot: {rot:.1f}deg;\n"
            f"    animation: dustFall calc(var(--dur) * {fall_dur_frac:.3f}) "
            f"cubic-bezier(0.45, 0.04, 0.82, 0.25) calc(var(--dur) * {delay_frac:.3f}) forwards;\n"
            f"  }}"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 420" width="800" height="840" role="img" aria-label="ServiceNow logo shedding fractured Voronoi rust crust">
  <title>ServiceNow Logo Rust Shed Study v2 (Voronoi Fracture)</title>
  <defs>
    <clipPath id="sn-mark-clip" clipPathUnits="userSpaceOnUse">
      <path d="{SN_PATH_D}" transform="{SN_TRANSFORM}" />
    </clipPath>

    <!-- Subtle procedural iron oxide pitting applied to the entire rust crust -->
    <filter id="oxide-grain" x="-4%" y="-4%" width="108%" height="108%">
      <feTurbulence type="fractalNoise" baseFrequency="0.13" numOctaves="3" seed="29" result="noise" />
      <feColorMatrix type="matrix" in="noise" result="grain" values="
        0.50 0    0    0 0.22
        0.18 0    0    0 0.04
        0.04 0    0    0 0.01
        0    0    0    0.45 0.42" />
      <feComposite in="grain" in2="SourceGraphic" operator="in" result="clipped" />
      <feBlend in="SourceGraphic" in2="clipped" mode="multiply" />
    </filter>

    <linearGradient id="sheen-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0.50" />
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.50" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </linearGradient>
  </defs>

  <style>
    :root {{
      /* Single timing knob: 1.00s default, change to 2.00s for slower cinematic reveal */
      --dur: {duration_s:.2f}s;
    }}

    .dust {{
      opacity: 0;
    }}

    .sheen-bar {{
      opacity: 0;
      animation: sheenSweep calc(var(--dur) * 0.34) ease-out calc(var(--dur) * 0.64) forwards;
    }}

    /* Plate cracks slightly (micro-shift), then detaches and accelerates downward */
    @keyframes plateBreak {{
      0%   {{ transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }}
      12%  {{ transform: translate(calc(var(--dx) * 0.04), 2.5px) rotate(calc(var(--rot) * 0.06)) scale(1.015); opacity: 1; }}
      74%  {{ opacity: 0.94; }}
      100% {{ transform: translate(var(--dx), var(--dy)) rotate(var(--rot)) scale(0.76); opacity: 0; }}
    }}

    @keyframes dustFall {{
      0%   {{ transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 0; }}
      14%  {{ opacity: 0.92; }}
      76%  {{ opacity: 0.78; }}
      100% {{ transform: translate(var(--dx), var(--dy)) rotate(var(--rot)) scale(0.4); opacity: 0; }}
    }}

    @keyframes sheenSweep {{
      0%   {{ transform: translateX(-250px); opacity: 0; }}
      25%  {{ opacity: 1; }}
      100% {{ transform: translateX(250px); opacity: 0; }}
    }}

{chr(10).join(tiles_css)}
{chr(10).join(dust_css)}
  </style>

  <!-- 1. Pure ServiceNow Wasabi Green Mark revealed piece by piece -->
  <path d="{SN_PATH_D}" transform="{SN_TRANSFORM}" fill="#62D84E" />

  <!-- 2. Clean diagonal sheen as the final rust plates fall away -->
  <g clip-path="url(#sn-mark-clip)">
    <rect class="sheen-bar" x="150" y="20" width="90" height="260" fill="url(#sheen-grad)" transform="skewX(-22)" />
  </g>

  <!-- 3. 58 interlocking Voronoi rust plates (exact O-mark contour, cracking & falling away) -->
  <g filter="url(#oxide-grain)">
{chr(10).join(tiles_svg)}
  </g>

  <!-- 4. Fine brittle rust splinters & oxide dust -->
  <g>
{chr(10).join(dust_svg)}
  </g>
</svg>
"""


def build_preview_v2_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>ServiceNow Rust-Shedding Logo Study v2 (Voronoi Fracture)</title>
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
  <h1>ServiceNow Logo Rust-Shedding Study v2 (Voronoi Fracture)</h1>
  <p>58 interlocking Voronoi crust plates break organically off the O-mark (no flat wipe, no hexagons). Toggle 1.0s vs 2.0s.</p>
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
      const file = cur === '1s' ? 'sn_logo_rust_shed_v2.svg' : 'sn_logo_rust_shed_v2_2s.svg';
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
  {''.join(f'<div class="frame" data-t="{t:.2f}">{svg_text}<div class="lbl">v2  t = {t:.2f}s ({int(t*100)}%)</div></div>' for t in times)}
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
    print("Rendered v2 contact sheet:", out_png)


def main() -> None:
    svg_1s = OUT_DIR / "sn_logo_rust_shed_v2.svg"
    svg_2s = OUT_DIR / "sn_logo_rust_shed_v2_2s.svg"
    preview = OUT_DIR / "preview_v2.html"
    sheet = OUT_DIR / "study_v2_contact_sheet.png"

    svg_1s.write_text(build_svg(1.0), encoding="utf-8")
    svg_2s.write_text(build_svg(2.0), encoding="utf-8")
    preview.write_text(build_preview_v2_html(), encoding="utf-8")
    print(f"Wrote {svg_1s.name} ({svg_1s.stat().st_size} bytes) and {svg_2s.name}")

    render_contact_sheet(svg_1s, sheet)


if __name__ == "__main__":
    main()
