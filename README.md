# NowOxide: Monte Carlo Change & SLA Impact Analysis

NowOxide (`x_snc_lf_nowoxide`) is a standalone ServiceNow Lux app that answers a question out-of-the-box ServiceNow reporting cannot:

> *"If these specific Change Requests are approved for this weekend's window with the current open incident backlog and on-call headcount, what is the probability of breaching P1/P2/P3 SLAs?"*

Instead of asking an LLM to guess a number, NowOxide runs **10,000 to 50,000 simulated weekend trials** using a **compiled Rust / WebAssembly (WASM)** engine packaged directly inside ServiceNow. It runs in **two places inside ServiceNow** with no external servers and no MID server:

1. **On the ServiceNow server itself** during page load (inside Lux/Karuna's V8 SSR isolate), running a 2,000-trial forecast before the HTML even leaves ServiceNow.
2. **In the user's browser** every time you toggle **Approve / Defer** on a live `change_request`, adjust the **On-Call Engineers** slider, or change the window length (`24h` / `48h` / `72h`).

---

## How It Works

```mermaid
flowchart LR
    subgraph SN["ServiceNow Perelandra (x_snc_lf_nowoxide)"]
        ITSM[("OOTB Tables\nincident, change_request, task_sla")]
        BENCH[("x_snc_lf_nowoxide_benchmark_run\nSaved benchmark history")]
        SSR["Lux Server (Karuna V8 SSR)\nRuns 2,000 Rust/WASM trials on load"]
        UI["Lux UI in Browser\nD3 Histogram + Change Queue + JS vs WASM"]
    end

    ITSM -->|"Loads live open INCs & CHGs"| UI
    SSR -->|"Sends server-side forecast"| UI
    UI <-->|"Saves benchmark runs"| BENCH
```

- **Real OOTB ServiceNow data:** Pulls live open `incident`, active `change_request`, and `task_sla` records from Perelandra.
- **Auditable math:** Uses a deterministic PRNG (`Mulberry32`), Poisson random incident arrivals, log-normal resolution times (Box-Muller), change failure cascades, and finite engineer capacity. Same inputs + same seed = exact same P50, P90, P95, and P99 numbers every time.
- **Rust/WASM vs. JavaScript toggle:** Switch engines live or run a 50,000-trial head-to-head benchmark with automatic checksum verification.

---

## Where the Rust Code Sits

- `rust/crates/montecarlo-core/src/lib.rs`: Pure-Rust Monte Carlo engine (`2/2` unit tests passing).
- `rust/crates/montecarlo-wasm/src/lib.rs`: `wasm-bindgen` wrapper compiled with `wasm-pack` (`opt-level = 3`, `132.1 KB` `.wasm`).
- `scripts/inline-wasm.mjs`: Base64-inlines `montecarlo_wasm_bg.wasm` into `src/lux/wasm/montecarlo-wasm-inline.js` with a pure-JS Base64 decoder so it runs cleanly in both ServiceNow's server-side Karuna V8 isolate and the browser.
- Previous CMDB Impact Analysis v1 (and all 13 of its screenshots) is safely shelved in `archive/cmdb-impact-v1/`.

---

## Measured Results on Perelandra

### 1. Server-Side Execution (inside ServiceNow Karuna V8 SSR)
Measured live on `https://perelandra.service-now.com/aiux/nowoxide/home`:
- **WASM init inside ServiceNow SSR:** `3 ms` (`125.2 KB` `.wasm`)
- **2,000 Monte Carlo trials on ServiceNow server:** `6 ms` (`P95 Breaches: 10`, `Checksum: 6.54`)

### 2. Live 50,000-Trial Browser Benchmark (Perelandra Change Queue)
Both engines ran 50,000 identical trials (`Checksum: 6.45`, `MATCH`, saved to `x_snc_lf_nowoxide_benchmark_run`):

| Engine | Time (50,000 trials) | Speedup vs. JS |
| --- | ---: | ---: |
| Pure JavaScript (V8) | `304.40 ms` | `1.00x` |
| Rust / WASM (Live Perelandra JSON) | `54.40 ms` | `5.60x` |
| Rust / WASM (Native linear memory) | `45.90 ms` | `6.63x` |

---

## Commands

```bash
# Run Rust unit tests
cargo test --manifest-path rust/Cargo.toml -p montecarlo-core

# Rebuild Rust/WASM and inline into src/lux/wasm/
npm run build:wasm

# Build and deploy to Perelandra
npm run build
npm run deploy
```

---

## Lab Screenshots (`screenshots/`)

1. `01_mc_home_live_perelandra.png` - Single-header Lux UI, Karuna V8 SSR telemetry strip (`Init: 5 ms`, `2,000 trials: 18 ms`), D3 probability histogram, and live Perelandra `change_request` queue
2. `02_mc_approve_all_whatif.png` - Live what-if update after clicking `Approve All` (`P95` shifts to `11`, `Zero P1 Breach` drops to `27.2%`)
3. `03_mc_50k_benchmark_5.6x.png` - 50,000-trial Rust/WASM vs. JavaScript benchmark (`5.60x` JSON / `6.63x` native speedup, `6.45` checksum match, clean history table)
