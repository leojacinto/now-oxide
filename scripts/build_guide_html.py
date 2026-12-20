#!/usr/bin/env python3
"""
Build src/server/guide/guide.html for the public ServiceNow UI Page:
  /x_snc_lf_nowoxide_guide.do

Follows the x_snc_itsm_flightd_lab.do pattern:
  - <j:jelly trim="false"> so whitespace around <strong>, <em>, <code> is always preserved
  - All screenshots compressed to WebP and inlined as base64 data URIs (100% public, no login)
  - Embedded v2 Voronoi rust-shedding ServiceNow mark in the hero with Replay button
  - Warm cream (#edecea) + ServiceNow Sans typography, sticky sidebar nav, click-to-zoom, Copy buttons
"""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHOTS_DIR = ROOT / "screenshots"
RUST_SVG_PATH = ROOT / "promo" / "rust_logo_study" / "sn_logo_rust_shed_v2.svg"
OUT_HTML = ROOT / "src" / "server" / "guide" / "guide.html"
OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

SHOTS = [
    ("mc_home", SHOTS_DIR / "01_mc_home_live_perelandra.png"),
    ("mc_whatif", SHOTS_DIR / "02_mc_approve_all_whatif.png"),
    ("mc_bench", SHOTS_DIR / "03_mc_50k_benchmark_5.6x.png"),
]


def png_to_webp_data_uri(path: Path, max_w: int = 1360, quality: int = 84) -> str:
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        new_h = int(round(im.height * (max_w / float(im.width))))
        im = im.resize((max_w, new_h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return "data:image/webp;base64," + b64


def js_safe_json(obj: object) -> str:
    """Serialize to JSON with <, >, & escaped as \\uXXXX so XML/Jelly never reflows inline tags."""
    s = json.dumps(obj, ensure_ascii=False)
    return s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def main() -> None:
    shots_map = {k: png_to_webp_data_uri(p) for k, p in SHOTS}
    rust_svg_b64 = base64.b64encode(RUST_SVG_PATH.read_bytes()).decode("ascii")
    rust_svg_uri = "data:image/svg+xml;base64," + rust_svg_b64

    shots_json = js_safe_json(shots_map)

    hero_sub_html = (
        'A standalone ServiceNow Lux (AIUX) and Fluent application that runs '
        '<strong>50,000 simulated weekend change windows</strong> in compiled '
        'Rust/WebAssembly against live <code>incident</code>, '
        '<code>change_request</code>, and <code>task_sla</code> records.'
    )

    guide_foot_html = (
        'Community Experiment &#8226; Scope: <code>x_snc_lf_nowoxide</code> &#8226; '
        'Built with Rust, wasm-pack, ServiceNow Fluent, and Lux (AIUX).'
    )

    guide_body_html = """
      <p><strong>NowOxide</strong> (<code>x_snc_lf_nowoxide</code>) explores a practical question: can compiled <strong>Rust</strong> run natively inside ServiceNow without external servers, containers, or MID servers? By compiling Rust to a <code>125.2 KB</code> WebAssembly binary and packaging it inside a Lux application, the engine executes in <em>two places inside ServiceNow</em>:</p>
      <ul>
        <li><strong>On the ServiceNow server during page load:</strong> inside Lux/Karuna's server-side V8 isolate (<code>static async loader()</code>), before HTML reaches the browser.</li>
        <li><strong>In the browser on every interaction:</strong> whenever a user toggles <strong>Approve</strong> or <strong>Defer</strong> on a live <code>change_request</code> or adjusts the on-call headcount slider.</li>
      </ul>

      <div class="note">
        <p><strong>Note on scope:</strong> This companion page is public and self-contained. All screenshots and SVG animations are embedded inline so they render cleanly without logging in.</p>
      </div>

      <h2 id="why-rust">2. Why Rust/WASM for Monte Carlo Change and SLA Impact?</h2>
      <p>Out-of-the-box ServiceNow reports look backward at incidents and breaches that already happened. Before a Change Advisory Board (CAB) approves a weekend window, teams often want a forward-looking probability: <em>if these 10 specific changes go ahead with the current incident backlog and on-call headcount, what are the odds of breaching P1, P2, and P3 SLAs?</em></p>
      <ul>
        <li><strong>50,000 trials is not 50,000 changes:</strong> A typical weekend has 5 to 20 Change Requests. Running 50,000 Monte Carlo trials replays <em>that same 10-change weekend 50,000 different ways</em> (rolling random incident arrivals, change regressions, and resolution times) so P95 and P99 tail-risk odds converge cleanly instead of jumping around.</li>
        <li><strong>JS runs the UI; WASM accelerates the math:</strong> ServiceNow's V8 runtime executes both JavaScript (Lit components, REST fetches, D3 charts) and WebAssembly side by side. Moving the tight 50,000-trial loop to Rust/WASM delivers a <strong>5.6x to 6.6x compute boost</strong> with zero external infrastructure.</li>
        <li><strong>Deterministic and auditable:</strong> Unlike asking an LLM to guess risk percentages, the same inputs and seed always produce the exact same P50, P90, P95, and P99 numbers with a verifiable checksum.</li>
      </ul>

      <h2 id="walkthrough">3. Live App Walkthrough</h2>

      <h3>Live Perelandra Forecast and Karuna V8 SSR Strip</h3>
      <p>Opening <code>/aiux/nowoxide/home</code> loads live open <code>incident</code>, active <code>change_request</code>, and <code>task_sla</code> records from ServiceNow. Directly below the controls bar, the green-bordered strip confirms that <strong>ServiceNow Karuna V8 Isolate (SSR)</strong> initialized the Rust/WASM binary in <strong>3 ms</strong> and completed a 2,000-trial server-side forecast in <strong>6 ms</strong>.</p>
      <figure class="shot">
        <img data-shot="mc_home" alt="NowOxide live Monte Carlo Change and SLA Impact page on Perelandra" />
        <figcaption>Live Lux UI on Perelandra: Karuna V8 SSR telemetry strip, 4 KPI cards, D3 SLA breach histogram (P50, P95, P99), and real Perelandra change_request queue. Click any screenshot to zoom.</figcaption>
      </figure>

      <h3>Instant CAB What-If Analysis</h3>
      <p>Clicking <strong>Approve All</strong> or toggling individual <code>CHG*</code> checkboxes re-runs 10,000 Monte Carlo trials immediately in the browser. Zero P1 Breach Probability, Expected SLA Breaches, and P95 Tail Risk update live with zero server round-trips and zero LLM token cost.</p>
      <figure class="shot">
        <img data-shot="mc_whatif" alt="Live what-if update after clicking Approve All on Perelandra change queue" />
        <figcaption>After approving all 10 live changes, Zero P1 Breach Probability drops to 27.2% and P95 shifts from 10 to 11 breaches in real time.</figcaption>
      </figure>

      <h3>50,000-Trial Head-to-Head Benchmark</h3>
      <p>The <strong>JS vs WASM Benchmark</strong> route runs identical Mulberry32 PRNG, 12-uniform normal, and Poisson math in both pure JavaScript and Rust/WASM on the same change queue, verifies exact checksum parity (<code>6.45</code>), and saves the run to the scoped table <code>x_snc_lf_nowoxide_benchmark_run</code>.</p>
      <figure class="shot">
        <img data-shot="mc_bench" alt="50,000-trial Rust/WASM vs JavaScript benchmark on Perelandra showing 5.6x speedup" />
        <figcaption>50,000 trials on Perelandra: 304.40 ms in pure JS vs. 54.40 ms in Rust/WASM (45.90 ms native linear memory) with exact checksum match.</figcaption>
      </figure>

      <h2 id="architecture">4. How It Is Built (4 Layers)</h2>

      <h3>Layer 1: Pure Rust Math Engine</h3>
      <p><code>rust/crates/montecarlo-core/src/lib.rs</code> holds the stochastic simulation with zero external runtime dependencies. Hoisting <code>ln(sla / pressure)</code> out of the hot loop and using a 12-uniform Irwin-Hall normal sampler eliminates millions of software-emulated trig calls.</p>
      <div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>for _ in 0..trials {
    let overload = (est_demand - capacity_hours).max(0.0);
    let pressure = 1.0 + (overload / capacity_hours) * 1.35;

    // Pre-compute SLA breach thresholds once per trial
    let z_p1 = (p1_sla.ln() - pressure.ln() - 0.75) / 0.58;
    let z_p2 = (p2_sla.ln() - pressure.ln() - 1.48) / 0.52;

    for _ in 0..p1_count {
        if rng.next_normal() &gt; z_p1 { p1_breaches += 1; }
    }
}</code></pre></div>

      <h3>Layer 2: WebAssembly Compilation and Inline Packaging</h3>
      <p><code>wasm-pack</code> compiles <code>montecarlo-wasm</code> with <code>opt-level = 3</code> and LTO into a <code>125.2 KB</code> binary. A small Node script (<code>scripts/inline-wasm.mjs</code>) Base64-inlines those bytes into <code>src/lux/wasm/montecarlo-wasm-inline.js</code> with a pure-JS decoder so Lux bundles it cleanly without external <code>.wasm</code> fetches or MIME configuration.</p>
      <div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>wasm-pack build rust/crates/montecarlo-wasm --target web --release --out-dir ../../pkg-mc
node scripts/inline-wasm.mjs</code></pre></div>

      <h3>Layer 3: Server-Side Execution in ServiceNow Karuna V8 SSR</h3>
      <p>Inside <code>src/lux/pages/home/page.js</code>, <code>static async loader(ctx)</code> calls <code>ensureWasmReadySync()</code> inside ServiceNow's server-side V8 isolate and returns the pre-computed telemetry in <code>this.loaderData.ssrTelemetry</code>.</p>
      <div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>static async loader(ctx) {
  const ssrTelemetry = runSsrMonteCarloProbe(2000, isServer);
  return {
    basePath: ctx?.basePath || '',
    ssrTelemetry
  };
}</code></pre></div>

      <h3>Layer 4: ServiceNow Fluent and Lux UI</h3>
      <p>Scoped tables and ACLs live in <code>src/fluent/tables.now.ts</code>, and this public companion guide is declared in <code>src/fluent/guide-page.now.ts</code> alongside a <code>sys_public</code> record. One <code>npm run build &amp;&amp; npm run deploy</code> command ships everything into scope <code>x_snc_lf_nowoxide</code>.</p>

      <h2 id="benchmarks">5. Verified Measurements on Perelandra</h2>
      <div class="tablewrap">
        <table>
          <thead>
            <tr>
              <th>Workload</th>
              <th>Runtime</th>
              <th>Time</th>
              <th>Result / Parity</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>WASM init (125.2 KB)</td>
              <td>ServiceNow Karuna V8 SSR</td>
              <td><strong>3 ms</strong></td>
              <td>Zero external fetch</td>
            </tr>
            <tr>
              <td>2,000 Monte Carlo trials</td>
              <td>ServiceNow Karuna V8 SSR</td>
              <td><strong>6 ms</strong></td>
              <td>P95 = 10 breaches (Checksum 6.54)</td>
            </tr>
            <tr>
              <td>50,000 trials (Pure JS)</td>
              <td>Browser V8</td>
              <td>304.40 ms</td>
              <td>Baseline (Checksum 6.45)</td>
            </tr>
            <tr>
              <td>50,000 trials (Rust/WASM JSON)</td>
              <td>Browser WASM</td>
              <td><strong>54.40 ms</strong></td>
              <td><strong>5.60x</strong> boost (MATCH)</td>
            </tr>
            <tr>
              <td>50,000 trials (Rust/WASM Native)</td>
              <td>Browser WASM Linear Mem</td>
              <td><strong>45.90 ms</strong></td>
              <td><strong>6.63x</strong> boost (MATCH)</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2 id="run-locally">6. Clone and Deploy</h2>
      <p>The full source code (Rust workspace, Lux UI, Fluent metadata, and square promo scripts) is available on GitHub at <a href="https://github.com/leojacinto/now-oxide" target="_blank" rel="noopener noreferrer">github.com/leojacinto/now-oxide</a>.</p>
      <div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>git clone https://github.com/leojacinto/now-oxide.git
cd now-oxide
npm install
cargo test --manifest-path rust/Cargo.toml -p montecarlo-core
npm run build:wasm
npm run build &amp;&amp; npm run deploy</code></pre></div>
"""

    hero_sub_json = js_safe_json(hero_sub_html)
    guide_body_json = js_safe_json(guide_body_html)
    guide_foot_json = js_safe_json(guide_foot_html)

    html = f"""<?xml version="1.0" encoding="utf-8" ?>
<j:jelly trim="false" xmlns:j="jelly:core" xmlns:g="glide">
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>NowOxide: Rust/WASM Inside ServiceNow</title>
<link rel="icon" href="data:," />
<style>
:root{{--bg:#edecea;--nav:#efeeeb;--active:#e3e2de;--ink:#16191c;--ink2:#55595c;--ink3:#767a7e;--line:#d9d8d3;--card:#ffffff;--dark:#0b1417;--accent:#1f8f77;--navy:#032D42;--wasabi:#62D84E;}}
*{{box-sizing:border-box;}}
html{{scroll-behavior:smooth;}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:"ServiceNow Sans",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-size:16px;line-height:1.62;}}
.guide-top{{position:fixed;top:0;left:0;right:0;height:56px;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 20px;background:var(--bg);border-bottom:1px solid var(--line);z-index:5;}}
.guide-top-left{{display:flex;align-items:center;gap:12px;}}
.guide-brand{{font-size:15px;font-weight:700;color:var(--navy);}}
.guide-menu{{display:none;border:0;background:transparent;font-size:22px;cursor:pointer;color:var(--ink);}}
.guide-repo-link{{font-size:13.5px;font-weight:600;color:var(--navy);text-decoration:none;border:1px solid var(--line);background:var(--card);padding:6px 12px;border-radius:6px;}}
.guide-repo-link:hover{{background:#f7f7f5;}}
.guide-side{{position:fixed;top:56px;left:0;bottom:0;width:280px;background:var(--nav);border-right:1px solid var(--line);padding:16px 10px 32px;overflow-y:auto;}}
.guide-nav-item{{display:block;padding:8px 12px;margin-bottom:4px;border-radius:6px;color:var(--ink2);font-size:14px;font-weight:500;text-decoration:none;}}
.guide-nav-item:hover{{background:#e8e7e3;color:var(--ink);}}
.guide-nav-item.active{{background:var(--active);color:var(--ink);font-weight:700;}}
main{{margin-left:280px;padding:88px 40px 80px;}}
.guide-wrap{{max-width:840px;margin:0 auto;}}
.hero{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:28px 32px;margin-bottom:28px;display:flex;align-items:center;gap:28px;flex-wrap:wrap;}}
.hero-mark{{width:168px;flex:none;display:flex;flex-direction:column;align-items:center;gap:8px;}}
.hero-mark img{{width:158px;height:166px;display:block;}}
.replay-btn{{font-family:inherit;font-size:12px;font-weight:600;color:var(--navy);background:#f4f3f0;border:1px solid var(--line);border-radius:4px;padding:4px 10px;cursor:pointer;}}
.replay-btn:hover{{background:#e8e7e3;}}
.hero-copy{{flex:1;min-width:260px;}}
.eyebrow{{font-size:12px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:var(--accent);margin-bottom:8px;}}
.guide-title{{font-size:36px;line-height:1.15;margin:0 0 10px;letter-spacing:-0.5px;color:var(--navy);}}
.guide-sub{{color:var(--ink2);font-size:16.5px;margin:0 0 16px;}}
.hero-stats{{display:flex;flex-wrap:wrap;gap:18px;font-size:13.5px;font-weight:600;color:var(--navy);}}
.guide-body h2{{font-size:26px;line-height:1.25;margin:48px 0 12px;letter-spacing:-0.3px;color:var(--navy);scroll-margin-top:76px;}}
.guide-body h3{{font-size:19px;margin:28px 0 8px;color:var(--ink);scroll-margin-top:76px;}}
.guide-body p{{margin:0 0 14px;}}
.guide-body a{{color:#0b5cad;}}
.guide-body code{{background:#e3e2de;border-radius:4px;padding:1px 5px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:0.88em;}}
.guide-body pre{{background:var(--dark);color:#e8eef0;border-radius:10px;padding:16px 18px;overflow-x:auto;line-height:1.5;margin:0;padding-top:38px;}}
.guide-body pre code{{background:transparent;padding:0;color:inherit;font-size:13.5px;}}
.pre-wrap{{position:relative;margin:14px 0 18px;}}
.copy-btn{{position:absolute;top:8px;right:10px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.1);color:#e8eef0;font:inherit;font-size:12px;font-weight:600;padding:4px 10px;border-radius:5px;cursor:pointer;}}
.copy-btn:hover{{background:rgba(255,255,255,.2);}}
.note{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:0 8px 8px 0;padding:14px 18px;margin:18px 0;}}
.note p{{margin:0;}}
figure.shot{{margin:16px 0 24px;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgba(11,20,23,.06);}}
figure.shot img{{display:block;width:100%;height:auto;cursor:zoom-in;}}
figure.shot figcaption{{padding:10px 14px;font-size:13.5px;color:var(--ink2);background:#f7f7f5;border-top:1px solid var(--line);}}
.tablewrap{{overflow-x:auto;margin:16px 0 22px;}}
table{{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14.5px;}}
th,td{{padding:10px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;}}
th{{background:#e3e2de;font-weight:700;color:var(--navy);}}
ul,ol{{padding-left:24px;margin:0 0 16px;}}
li{{margin:6px 0;}}
.guide-foot{{margin-top:56px;padding-top:20px;border-top:1px solid var(--line);color:var(--ink3);font-size:13.5px;}}
.lab-zoom{{position:fixed;inset:0;background:rgba(11,20,23,.88);display:flex;align-items:center;justify-content:center;z-index:20;cursor:zoom-out;}}
.lab-zoom img{{max-width:94vw;max-height:94vh;border-radius:8px;}}
@media (max-width:900px){{
  .guide-side{{transform:translateX(-100%);transition:transform .2s;z-index:10;}}
  body.navopen .guide-side{{transform:none;}}
  main{{margin-left:0;padding:80px 16px 64px;}}
  .guide-menu{{display:block;}}
  .guide-title{{font-size:28px;}}
}}
</style>
</head>
<body>
<header class="guide-top">
  <div class="guide-top-left">
    <button type="button" class="guide-menu" id="menuBtn" aria-label="Toggle navigation">&#9776;</button>
    <span class="guide-brand">NowOxide Companion Guide</span>
  </div>
  <a class="guide-repo-link" href="https://github.com/leojacinto/now-oxide" target="_blank" rel="noopener noreferrer">GitHub Repository</a>
</header>

<nav class="guide-side" id="sideNav" aria-label="Guide sections">
  <a class="guide-nav-item active" href="#overview">1. Overview</a>
  <a class="guide-nav-item" href="#why-rust">2. Why Rust/WASM Here</a>
  <a class="guide-nav-item" href="#walkthrough">3. Live App Walkthrough</a>
  <a class="guide-nav-item" href="#architecture">4. How It Is Built</a>
  <a class="guide-nav-item" href="#benchmarks">5. Verified Benchmarks</a>
  <a class="guide-nav-item" href="#run-locally">6. Clone and Deploy</a>
</nav>

<main>
  <div class="guide-wrap">
    <section class="hero" id="overview">
      <div class="hero-mark">
        <img id="rustLogoImg" src="{rust_svg_uri}" alt="ServiceNow logo shedding oxidized rust" />
        <button type="button" class="replay-btn" id="replayLogo">Replay rust reveal</button>
      </div>
      <div class="hero-copy">
        <div class="eyebrow">Community Experiment</div>
        <h1 class="guide-title">NowOxide: Rust/WASM Inside ServiceNow</h1>
        <p class="guide-sub" id="heroSub"></p>
        <div class="hero-stats">
          <span>50,000 trials in 45.9 ms</span>
          <span>6 ms server-side Karuna V8 SSR</span>
          <span>Zero external compute</span>
        </div>
      </div>
    </section>

    <article class="guide-body" id="guideBody"></article>

    <footer class="guide-foot" id="guideFoot"></footer>
  </div>
</main>

<script>
(function () {{
  var SHOTS = {shots_json};
  var RUST_SVG = "{rust_svg_uri}";
  var HERO_SUB_HTML = {hero_sub_json};
  var GUIDE_BODY_HTML = {guide_body_json};
  var GUIDE_FOOT_HTML = {guide_foot_json};

  var heroSubEl = document.getElementById('heroSub');
  if (heroSubEl) heroSubEl.innerHTML = HERO_SUB_HTML;
  var bodyEl = document.getElementById('guideBody');
  if (bodyEl) bodyEl.innerHTML = GUIDE_BODY_HTML;
  var footEl = document.getElementById('guideFoot');
  if (footEl) footEl.innerHTML = GUIDE_FOOT_HTML;

  document.querySelectorAll('img[data-shot]').forEach(function (img) {{
    var k = img.getAttribute('data-shot');
    if (SHOTS[k]) img.src = SHOTS[k];
  }});

  var replayBtn = document.getElementById('replayLogo');
  var logoImg = document.getElementById('rustLogoImg');
  if (replayBtn) {{
    if (logoImg) {{
      replayBtn.addEventListener('click', function () {{
        logoImg.src = '';
        setTimeout(function () {{ logoImg.src = RUST_SVG; }}, 20);
      }});
    }}
  }}

  bodyEl.addEventListener('click', function (e) {{
    var img = e.target.closest('figure.shot img');
    if (img) {{
      if (img.src) {{
        var ov = document.createElement('div');
        ov.className = 'lab-zoom';
        ov.setAttribute('role', 'dialog');
        ov.setAttribute('aria-label', 'Zoomed screenshot');
        var big = document.createElement('img');
        big.src = img.src;
        big.alt = img.alt || '';
        ov.appendChild(big);
        function closeZoom() {{
          if (ov.parentNode) ov.parentNode.removeChild(ov);
          document.removeEventListener('keydown', onKey);
        }}
        function onKey(ev) {{ if (ev.key === 'Escape') closeZoom(); }}
        ov.addEventListener('click', closeZoom);
        document.addEventListener('keydown', onKey);
        document.body.appendChild(ov);
        return;
      }}
    }}
    var btn = e.target.closest('button.copy-btn');
    if (btn) {{
      var code = btn.parentNode.querySelector('code');
      if (!code) return;
      var text = code.innerText || code.textContent || '';
      if (navigator.clipboard) {{
        if (navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(text).then(function () {{
            btn.textContent = 'Copied!';
            setTimeout(function () {{ btn.textContent = 'Copy'; }}, 1500);
          }});
        }}
      }}
    }}
  }});

  var menuBtn = document.getElementById('menuBtn');
  if (menuBtn) {{
    menuBtn.addEventListener('click', function () {{
      document.body.classList.toggle('navopen');
    }});
  }}

  var navLinks = [].slice.call(document.querySelectorAll('.guide-nav-item'));
  var sections = navLinks.map(function (a) {{
    return document.querySelector(a.getAttribute('href'));
  }}).filter(Boolean);

  function spy() {{
    var y = window.scrollY + 120;
    var activeId = sections[0] ? sections[0].id : 'overview';
    sections.forEach(function (sec) {{
      if (y >= sec.offsetTop) activeId = sec.id;
    }});
    navLinks.forEach(function (a) {{
      a.classList.toggle('active', a.getAttribute('href') === '#' + activeId);
    }});
  }}
  window.addEventListener('scroll', spy, {{ passive: true }});
  navLinks.forEach(function (a) {{
    a.addEventListener('click', function () {{ document.body.classList.remove('navopen'); }});
  }});
}})();
</script>
</body>
</html>
</j:jelly>
"""

    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({len(html) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
