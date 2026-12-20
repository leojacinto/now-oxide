"""
Render warm cream (#edecea) 2048x2048 visual assets for the NowOxide square promo:
  - Clean ServiceNow Wasabi logo intro (zero Christmas theming)
  - 3-box vertical architecture diagram (zero pills, zero em dashes)
  - 36-frame vertical-to-horizontal morph into the 2048x168 top tracker bar
  - 3 pixel-matched 2048x168 horizontal top tracker bars (active step 1, 2, 3)
  - 4 approachable, syntax-highlighted backend code cards (2048x1880)
  - Bright outro hold card with "Repo in comments" (zero fade to black)
"""

from __future__ import annotations

import base64
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SHOTS_DIR = ROOT / "live_shots"
LOGO_PNG_PATH = Path(
    "/Users/leo.francia/WorkflowDataFabric-TypeE/public/virtual-on/servicenow-mark-wasabi.png"
)
RUST_SVG_V2_PATH = ROOT / "rust_logo_study" / "sn_logo_rust_shed_v2.svg"

FONT_DIR = Path("/Library/Fonts/Managed")
FONT_BOLD = FONT_DIR / "ServiceNowSans-Bold_3316267867.ttf"
FONT_REG = FONT_DIR / "ServiceNowSans-Regular_3273201071.ttf"

ACT1_FIRST = SHOTS_DIR / "01_live_home_sq.png"

WORK = ROOT / "build"
INTRO_DIR = WORK / "intro_frames"
MORPH_DIR = WORK / "morph_frames"
BARS_DIR = WORK / "top_bars"
CODE_DIR = WORK / "code_cards"
for d in (INTRO_DIR, MORPH_DIR, BARS_DIR, CODE_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT_LOGO_PNG = WORK / "00a_logo.png"
OUT_VERTICAL_PNG = WORK / "00_diagram.png"
OUT_OUTRO_PNG = WORK / "99_outro.png"

TOP_BAR_H = 168
SIZE = 2048
INTRO_ANIM_FRAMES = 45  # 1.50s @ 30fps of Voronoi rust shedding
MORPH_FRAMES = 36


def b64_file(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode("ascii")


def prepare_act1_underlay() -> str:
    im = Image.open(ACT1_FIRST).convert("RGB")
    if im.size != (SIZE, SIZE):
        im = im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    cropped = im.crop((0, 0, SIZE, SIZE - TOP_BAR_H))
    out_p = WORK / "act1_underlay_1880.jpg"
    cropped.save(out_p, quality=95)
    return b64_file(out_p)


def font_css(fb: str, fr: str) -> str:
    return f"""
  @font-face {{
    font-family: 'SNBold';
    src: url(data:font/ttf;base64,{fb}) format('truetype');
    font-weight: 700;
  }}
  @font-face {{
    font-family: 'SNReg';
    src: url(data:font/ttf;base64,{fr}) format('truetype');
    font-weight: 400;
  }}
"""


def build_rust_intro_html(fb: str, fr: str, rust_svg_text: str) -> str:
    # Override --dur to 1.50s so 45 frames @ 30fps maps cleanly 0.00s -> 1.50s
    svg_15 = rust_svg_text.replace("--dur: 1.00s;", "--dur: 1.50s;")
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8" />
<style>
{font_css(fb, fr)}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2048px; height: 2048px; overflow: hidden;
    background: radial-gradient(circle at 50% 42%, #f4f3f0 0%, #edecea 58%, #e3e2de 100%);
    color: #16191c; font-family: 'SNReg', sans-serif;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    position: relative;
  }}
  .ring {{ position: absolute; inset: 0; pointer-events: none; }}
  .mark-wrap {{
    width: 820px; height: 860px; margin-bottom: -140px; margin-top: -40px;
    display: flex; align-items: center; justify-content: center;
    z-index: 2;
  }}
  .mark-wrap svg {{
    width: 820px; height: 860px;
    filter: drop-shadow(0 16px 32px rgba(22, 25, 28, 0.08));
  }}
  .eyebrow {{
    font-family: 'SNBold'; font-size: 36px; letter-spacing: 3.5px;
    color: #1f8f77; text-transform: uppercase; margin-bottom: 24px; z-index: 3;
  }}
  .title {{
    font-family: 'SNBold'; font-size: 98px; line-height: 1.1;
    letter-spacing: -2px; color: #032D42;
    text-align: center; max-width: 1680px; margin-bottom: 36px; z-index: 3;
  }}
  .sub {{
    font-family: 'SNReg'; font-size: 44px; color: #55595c;
    text-align: center; z-index: 3;
  }}
  .sub .dot {{ color: #62D84E; margin: 0 22px; font-family: 'SNBold'; }}
</style>
</head>
<body>
  <svg class="ring" width="2048" height="2048" viewBox="0 0 2048 2048">
    <circle cx="1024" cy="960" r="760" fill="none" stroke="#16191c" stroke-opacity="0.06" stroke-width="2"/>
    <circle cx="1024" cy="960" r="560" fill="none" stroke="#1f8f77" stroke-opacity="0.10" stroke-width="2" stroke-dasharray="10 14"/>
  </svg>
  <div class="mark-wrap" id="mark-wrap">{svg_15}</div>
  <div class="eyebrow">COMMUNITY EXPERIMENT</div>
  <div class="title">NowOxide: Rust/WASM Inside ServiceNow</div>
  <div class="sub">
    Monte Carlo Change &amp; SLA Impact<span class="dot">&bull;</span>Runs in Karuna V8 SSR<span class="dot">&bull;</span>Zero External Server
  </div>
</body>
</html>"""


STEPS = [
    ("01", "WHAT WAS BUILT", "Live Monte Carlo in Lux", "50,000 weekend trials on live INCs & CHGs in 45.9 ms (5.6x boost)", "#1f8f77"),
    ("02", "HOW IT WORKS", "Rust Core to 125 KB WASM", "Pure Rust compiled with wasm-pack, inlined into Karuna V8 SSR", "#c2410c"),
    ("03", "ONE SCOPED APP", "Fluent + now-sdk install", "Tables, ACLs, Lux UI & WASM shipped as x_snc_lf_nowoxide", "#032D42"),
]


def build_morph_html(fb: str, fr: str, underlay_b64: str, t: float) -> str:
    # t = 0.0 -> full vertical 3-box diagram; t = 1.0 -> 2048x168 horizontal top bar over live UI
    e = t * t * (3 - 2 * t)

    # Vertical box rects: x=244, w=1560, h=300, y=[520, 910, 1300]
    # Horizontal bar rects: w=616, h=116, y=26, x=[64, 716, 1368]
    v_rects = [(244, 520, 1560, 290), (244, 900, 1560, 290), (244, 1280, 1560, 290)]
    h_rects = [(64, 26, 616, 116), (716, 26, 616, 116), (1368, 26, 616, 116)]

    boxes_html = []
    for i, (num, tag, title, desc, col) in enumerate(STEPS):
        vx, vy, vw, vh = v_rects[i]
        hx, hy, hw, hh = h_rects[i]
        x = vx + (hx - vx) * e
        y = vy + (hy - vy) * e
        w = vw + (hw - vw) * e
        h = vh + (hh - vh) * e
        title_sz = 56 + (30 - 56) * e
        tag_sz = 28 + (20 - 28) * e
        desc_op = max(0.0, 1.0 - e * 2.2)
        pad_l = 64 + (38 - 64) * e
        pad_r = 42 + (18 - 42) * e
        rad = 34 + (20 - 34) * e
        bar_w = 13 + (8 - 13) * e
        bar_inset_x = 28 + (16 - 28) * e
        bar_inset_y = 34 + (18 - 34) * e
        boxes_html.append(f"""
        <div style="
          position:absolute; left:{x:.1f}px; top:{y:.1f}px; width:{w:.1f}px; height:{h:.1f}px;
          background:#ffffff; border:3px solid #d5d4cf;
          border-radius:{rad:.1f}px; padding:18px {pad_r:.1f}px 18px {pad_l:.1f}px;
          display:flex; flex-direction:column; justify-content:center;
          box-shadow:0 18px 42px rgba(22,25,28,0.09);
          overflow:hidden;
        ">
          <div style="
            position:absolute; left:{bar_inset_x:.1f}px; top:{bar_inset_y:.1f}px; bottom:{bar_inset_y:.1f}px;
            width:{bar_w:.1f}px; border-radius:6px; background:{col};
          "></div>
          <div style="font-family:'SNBold'; font-size:{tag_sz:.1f}px; letter-spacing:2px; color:{col}; margin-bottom:{6*(1-e)+2:.1f}px;">
            ACT {num} &bull; {tag}
          </div>
          <div style="font-family:'SNBold'; font-size:{title_sz:.1f}px; color:#032D42; line-height:1.15; white-space:nowrap;">
            {title}
          </div>
          <div style="font-family:'SNReg'; font-size:34px; color:#55595c; margin-top:10px; opacity:{desc_op:.2f}; height:{46*desc_op:.1f}px; overflow:hidden;">
            {desc}
          </div>
        </div>""")

    hdr_op = max(0.0, 1.0 - e * 2.5)
    underlay_op = max(0.0, (e - 0.35) / 0.65)
    bg_h = 2048 + (TOP_BAR_H - 2048) * e

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8" />
<style>
{font_css(fb, fr)}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2048px; height: 2048px; overflow: hidden;
    background: #edecea; position: relative; font-family: 'SNReg', sans-serif;
  }}
</style>
</head>
<body>
  <img src="data:image/jpeg;base64,{underlay_b64}" style="
    position:absolute; left:0; top:{TOP_BAR_H}px; width:2048px; height:{SIZE - TOP_BAR_H}px;
    opacity:{underlay_op:.3f};
  " />
  <div style="
    position:absolute; left:0; top:0; width:2048px; height:{bg_h:.1f}px;
    background:#edecea; border-bottom:2px solid #d5d3cd;
  "></div>
  <div style="
    position:absolute; left:0; top:165px; width:2048px; text-align:center;
    opacity:{hdr_op:.3f};
  ">
    <div style="font-family:'SNBold'; font-size:34px; letter-spacing:3px; color:#1f8f77; margin-bottom:16px;">
      ARCHITECTURE AT A GLANCE
    </div>
    <div style="font-family:'SNBold'; font-size:82px; color:#032D42; letter-spacing:-1.5px;">
      How Rust Runs Inside ServiceNow
    </div>
  </div>
  {''.join(boxes_html)}
</body>
</html>"""


def build_top_bar_html(fb: str, fr: str, active_step: int) -> str:
    h_rects = [(64, 26, 616, 116), (716, 26, 616, 116), (1368, 26, 616, 116)]
    boxes = []
    for i, (num, tag, title, _desc, col) in enumerate(STEPS):
        step_num = i + 1
        x, y, w, h = h_rects[i]
        is_active = (step_num == active_step)
        bg = "#032d42" if is_active else "#e8e7e3"
        t_col = "#62d84e" if is_active else "#788088"
        m_col = "#ffffff" if is_active else "#55595c"
        b_style = "3px solid #1f8f77" if is_active else "2px solid #d5d4cf"
        shadow = "0 10px 26px rgba(3,45,66,0.22)" if is_active else "none"
        bar_col = "#62d84e" if is_active else "#b5b8b4"
        boxes.append(f"""
        <div style="
          position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px;
          background:{bg}; border:{b_style};
          border-radius:20px; padding:14px 18px 14px 38px;
          display:flex; flex-direction:column; justify-content:center;
          box-shadow:{shadow};
          opacity:{1.0 if is_active else 0.62};
        ">
          <div style="
            position:absolute; left:16px; top:18px; bottom:18px;
            width:8px; border-radius:6px; background:{bar_col};
          "></div>
          <div style="font-family:'SNBold'; font-size:20px; letter-spacing:2px; color:{t_col}; margin-bottom:4px;">
            ACT {num} &bull; {tag}
          </div>
          <div style="font-family:'SNBold'; font-size:30px; color:{m_col}; white-space:nowrap;">
            {title}
          </div>
        </div>""")
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" />
<style>{font_css(fb, fr)} * {{ box-sizing:border-box; margin:0; padding:0; }} html,body {{ width:2048px; height:{TOP_BAR_H}px; background:linear-gradient(180deg, #f3f2ef 0%, #edecea 100%); border-bottom:3px solid #1f8f77; box-shadow:0 8px 24px rgba(22,25,28,0.10); position:relative; overflow:hidden; }}</style>
</head><body>{''.join(boxes)}</body></html>"""


CODE_CARDS = [
    (
        "04_code_rust_core.png",
        "rust/crates/montecarlo-core/src/lib.rs",
        "Pure Rust Monte Carlo Loop (Zero External Deps)",
        """<span class="kw">for</span> _ <span class="kw">in</span> <span class="num">0</span>..trials {
    <span class="cm">// Roll change-induced failures + engineer capacity pressure</span>
    <span class="kw">let</span> overload = (est_demand - capacity_hours).<span class="fn">max</span>(<span class="num">0.0</span>);
    <span class="kw">let</span> pressure = <span class="num">1.0</span> + (overload / capacity_hours) * <span class="num">1.35</span>;

    <span class="cm">// Pre-compute SLA breach thresholds once per trial</span>
    <span class="kw">let</span> z_p1 = (p1_sla.<span class="fn">ln</span>() - pressure.<span class="fn">ln</span>() - <span class="num">0.75</span>) / <span class="num">0.58</span>;
    <span class="kw">let</span> z_p2 = (p2_sla.<span class="fn">ln</span>() - pressure.<span class="fn">ln</span>() - <span class="num">1.48</span>) / <span class="num">0.52</span>;

    <span class="kw">for</span> _ <span class="kw">in</span> <span class="num">0</span>..p1_count {
        <span class="kw">if</span> rng.<span class="fn">next_normal</span>() > z_p1 { p1_breaches += <span class="num">1</span>; }
    }
}""",
        "Deterministic Mulberry32 PRNG + fast normal sampler: 50,000 trials in 45.9 ms (5.6x compute boost)."
    ),
    (
        "05_code_wasm_inline.png",
        "scripts/inline-wasm.mjs",
        "Compile Rust to 125 KB WASM & Pack Inside Lux",
        """<span class="cm"># 1. Compile Rust crate to WebAssembly (opt-level = 3)</span>
<span class="fn">wasm-pack</span> build rust/crates/montecarlo-wasm --target web --release

<span class="cm"># 2. Inline 125.2 KB .wasm into a Lux ESM module (zero external fetch)</span>
<span class="fn">node</span> scripts/inline-wasm.mjs

<span class="cm">// Generated synchronous initializer (works in Karuna V8 SSR + Browser)</span>
<span class="kw">export function</span> <span class="fn">ensureWasmReadySync</span>() {
  <span class="kw">const</span> bytes = <span class="fn">decodeBase64</span>(WASM_BASE64);
  <span class="kw">const</span> mod = <span class="kw">new</span> WebAssembly.<span class="fn">Module</span>(bytes);
  <span class="fn">initSync</span>({ module: mod });
}""",
        "No S3 bucket, no CORS headaches, no MID server. The compiled binary ships inside x_snc_lf_nowoxide."
    ),
    (
        "06_code_karuna_ssr.png",
        "src/lux/pages/home/page.js",
        "Run Rust Server-Side Inside ServiceNow Karuna V8",
        """<span class="cm">// Executes on the ServiceNow server BEFORE HTML reaches the browser</span>
<span class="kw">static async</span> <span class="fn">loader</span>(ctx) {
  <span class="kw">const</span> ssrTelemetry = <span class="fn">runSsrMonteCarloProbe</span>(<span class="num">2000</span>, isServer);
  <span class="kw">return</span> {
    basePath: ctx?.basePath || <span class="str">''</span>,
    ssrTelemetry
  };
}

<span class="cm">// Live Perelandra SSR result:</span>
<span class="cm">// Init: 3 ms | 2,000 trials: 6 ms | P95 Breaches: 10 | Checksum: 6.54</span>""",
        "ServiceNow Lux SSR runs in a V8 isolate, so compiled Rust executes natively on the platform."
    ),
    (
        "07_code_fluent_deploy.png",
        "src/fluent/tables.now.ts  +  now-sdk install",
        "Ship Tables, ACLs, Lux UI & WASM in One Scoped App",
        """<span class="kw">export const</span> x_snc_lf_nowoxide_benchmark_run = <span class="fn">Table</span>({
  name: <span class="str">'x_snc_lf_nowoxide_benchmark_run'</span>,
  label: <span class="str">'NowOxide Benchmark Run'</span>,
  schema: {
    run_label: <span class="fn">StringColumn</span>({ maxLength: <span class="num">120</span> }),
    wasm_ms:   <span class="fn">DecimalColumn</span>({ label: <span class="str">'Rust/WASM (ms)'</span> }),
    js_ms:     <span class="fn">DecimalColumn</span>({ label: <span class="str">'JavaScript (ms)'</span> }),
    speedup_x: <span class="fn">DecimalColumn</span>({ label: <span class="str">'Speedup (x)'</span> }),
  },
});

<span class="cm">$ npm run build &amp;&amp; npm run deploy</span>
<span class="str">[now-sdk] Installation completed: /aiux/nowoxide/home</span>""",
        "One scoped ServiceNow app (x_snc_lf_nowoxide) reading live OOTB incident, change_request & task_sla."
    ),
]


def build_code_card_html(fb: str, fr: str, filepath: str, heading: str, code_html: str, note: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8" />
<style>
{font_css(fb, fr)}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2048px; height: {SIZE - TOP_BAR_H}px; overflow: hidden;
    background: #edecea; font-family: 'SNReg', sans-serif;
  }}
  body {{
    padding: 84px 96px 340px;
    display: flex; flex-direction: column; justify-content: flex-start;
  }}
  .top-head {{
    margin-bottom: 36px;
  }}
  .file-label {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 30px; color: #1f8f77; font-weight: 700; margin-bottom: 12px;
  }}
  .heading {{
    font-family: 'SNBold'; font-size: 62px; color: #032D42; letter-spacing: -1px;
  }}
  .editor {{
    background: #0f172a; border: 2px solid #334155; border-radius: 18px;
    overflow: hidden; box-shadow: 0 20px 44px rgba(15, 23, 42, 0.16);
  }}
  .editor-bar {{
    background: #1e293b; padding: 20px 30px; display: flex; align-items: center; gap: 14px;
    border-bottom: 1px solid #334155;
  }}
  .dot {{ width: 16px; height: 16px; border-radius: 999px; display: inline-block; }}
  .bar-name {{
    margin-left: 16px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 26px; color: #cbd5e1;
  }}
  pre {{
    padding: 44px 48px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 34px; line-height: 1.55; color: #f8fafc; white-space: pre-wrap;
  }}
  .kw {{ color: #fb923c; font-weight: 700; }}
  .fn {{ color: #38bdf8; }}
  .str {{ color: #62D84E; }}
  .num {{ color: #facc15; }}
  .cm {{ color: #94a3b8; }}
  .note {{
    margin-top: 32px; font-family: 'SNReg'; font-size: 36px; color: #334155;
    border-left: 6px solid #1f8f77; padding-left: 24px; line-height: 1.35;
  }}
</style>
</head>
<body>
  <div class="top-head">
    <div class="file-label">{filepath}</div>
    <div class="heading">{heading}</div>
  </div>
  <div class="editor">
    <div class="editor-bar">
      <span class="dot" style="background:#ef4444"></span>
      <span class="dot" style="background:#f59e0b"></span>
      <span class="dot" style="background:#22c55e"></span>
      <span class="bar-name">{filepath}</span>
    </div>
    <pre>{code_html}</pre>
  </div>
  <div class="note">{note}</div>
</body>
</html>"""


def build_outro_html(fb: str, fr: str, logo_b64: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8" />
<style>
{font_css(fb, fr)}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2048px; height: 2048px; overflow: hidden;
    background: radial-gradient(circle at 50% 44%, #f4f3f0 0%, #edecea 58%, #e3e2de 100%);
    color: #16191c; font-family: 'SNReg', sans-serif;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    position: relative;
  }}
  .ring {{ position: absolute; inset: 0; pointer-events: none; }}
  .mark {{
    width: 380px; height: auto; margin-bottom: 68px; z-index: 2;
    filter: drop-shadow(0 14px 28px rgba(22, 25, 28, 0.10));
  }}
  .title {{
    font-family: 'SNBold'; font-size: 90px; line-height: 1.12;
    letter-spacing: -1.5px; color: #032D42; text-align: center;
    max-width: 1640px; margin-bottom: 32px; z-index: 2;
  }}
  .stats {{
    font-family: 'SNBold'; font-size: 42px; color: #1f8f77;
    text-align: center; margin-bottom: 64px; z-index: 2;
  }}
  .stats .dot {{ color: #62D84E; margin: 0 22px; }}
  .cta {{
    position: relative;
    background: #032d42; color: #ffffff; border: 3px solid #1f8f77;
    border-radius: 24px; padding: 34px 72px 48px; text-align: center; z-index: 2;
    box-shadow: 0 10px 26px rgba(3, 45, 66, 0.22);
  }}
  .cta-bar {{
    position: absolute; left: 36px; right: 36px; bottom: 16px;
    height: 9px; border-radius: 6px; background: #62d84e;
  }}
  .cta-main {{
    font-family: 'SNBold'; font-size: 62px; color: #ffffff; letter-spacing: -0.5px;
  }}
  .cta-sub {{
    font-family: 'SNReg'; font-size: 34px; color: #b8d8e6; margin-top: 10px;
  }}
</style>
</head>
<body>
  <svg class="ring" width="2048" height="2048" viewBox="0 0 2048 2048">
    <circle cx="1024" cy="960" r="780" fill="none" stroke="#16191c" stroke-opacity="0.06" stroke-width="2"/>
  </svg>
  <img class="mark" src="data:image/png;base64,{logo_b64}" alt="ServiceNow" />
  <div class="title">NowOxide: Rust/WASM Inside ServiceNow</div>
  <div class="stats">
    50,000 Trials in 45.9 ms<span class="dot">&bull;</span>6 ms Server-Side SSR<span class="dot">&bull;</span>Zero External Compute
  </div>
  <div class="cta">
    <div class="cta-main">Repo in comments</div>
    <div class="cta-sub">Rust + wasm-pack + ServiceNow Lux (AIUX) + Fluent</div>
    <div class="cta-bar"></div>
  </div>
</body>
</html>"""


def main() -> None:
    fb = b64_file(FONT_BOLD)
    fr = b64_file(FONT_REG)
    logo_b64 = b64_file(LOGO_PNG_PATH)
    rust_svg_text = RUST_SVG_V2_PATH.read_text(encoding="utf-8")
    underlay_b64 = prepare_act1_underlay()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=1)

        # 1. Animated Voronoi rust-shedding ServiceNow logo intro (45 frames = 1.50s @ 30fps)
        page.set_content(build_rust_intro_html(fb, fr, rust_svg_text))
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
            out_f = INTRO_DIR / f"i_{i:02d}.png"
            page.screenshot(path=str(out_f))
        # Save final clean revealed logo frame as 00a_logo.png
        (INTRO_DIR / f"i_{INTRO_ANIM_FRAMES - 1:02d}.png").replace(OUT_LOGO_PNG)
        # Keep i_44.png as a copy too so intro_frames has full 00..44 sequence
        Image.open(OUT_LOGO_PNG).save(INTRO_DIR / f"i_{INTRO_ANIM_FRAMES - 1:02d}.png")
        print(f"Rendered {INTRO_ANIM_FRAMES} rust-shedding intro frames + {OUT_LOGO_PNG.name}")

        # 2. Vertical 3-box diagram (t = 0.0)
        page.set_content(build_morph_html(fb, fr, underlay_b64, 0.0))
        page.screenshot(path=str(OUT_VERTICAL_PNG))
        print("Rendered:", OUT_VERTICAL_PNG)

        # 3. 36-frame smooth morph
        for i in range(MORPH_FRAMES):
            t = (i + 1) / float(MORPH_FRAMES)
            page.set_content(build_morph_html(fb, fr, underlay_b64, t))
            page.screenshot(path=str(MORPH_DIR / f"f_{i:02d}.png"))
        print(f"Rendered {MORPH_FRAMES} morph frames.")

        # 4. Outro card
        page.set_content(build_outro_html(fb, fr, logo_b64))
        page.screenshot(path=str(OUT_OUTRO_PNG))
        print("Rendered:", OUT_OUTRO_PNG)

        # 5. 3 horizontal top tracker bars (2048x168)
        page.set_viewport_size({"width": SIZE, "height": TOP_BAR_H})
        for step in (1, 2, 3):
            page.set_content(build_top_bar_html(fb, fr, step))
            page.screenshot(path=str(BARS_DIR / f"top_bar_active_{step}.png"))
        print("Rendered 3 top tracker bars.")

        # 6. 4 backend code cards (2048x1880)
        page.set_viewport_size({"width": SIZE, "height": SIZE - TOP_BAR_H})
        for fname, filepath, heading, code_html, note in CODE_CARDS:
            page.set_content(build_code_card_html(fb, fr, filepath, heading, code_html, note))
            out_p = CODE_DIR / fname
            page.screenshot(path=str(out_p))
            print("Rendered code card:", out_p)

        browser.close()


if __name__ == "__main__":
    main()
