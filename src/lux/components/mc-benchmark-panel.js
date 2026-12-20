import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import * as d3 from 'd3';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {
  getDefaultMcInput,
  runHeadToHeadMcBenchmark,
  WASM_BYTE_SIZE
} from '../engine/mc-engine.js';
import {saveMcBenchmarkRun} from '../loaders/mc-loader.js';

@customElement('x-snc-lf-nowoxide-mc-benchmark-panel')
export class McBenchmarkPanel extends AIUXElement {
  static properties = {
    baseInput: {type: Object},
    _trials: {type: Number, state: true},
    _running: {type: Boolean, state: true},
    _saving: {type: Boolean, state: true},
    _savedNotice: {type: String, state: true},
    _result: {type: Object, state: true},
    _error: {type: String, state: true}
  };

  static styles = css`
    :host {
      display: block;
    }
    .card {
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-radius: 6px;
      padding: 1rem 1.25rem;
    }
    .header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.85rem;
    }
    .title {
      font-size: 0.96rem;
      font-weight: 700;
      color: #0f172a;
      margin: 0;
    }
    .subtitle {
      font-size: 0.8rem;
      color: #475569;
      margin: 0.15rem 0 0;
    }
    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      align-items: center;
    }
    select,
    button {
      font-family: inherit;
      font-size: 0.82rem;
      border-radius: 4px;
      padding: 0.42rem 0.75rem;
      border: 1px solid #cbd5e1;
      background: #ffffff;
      color: #0f172a;
      cursor: pointer;
    }
    button.primary {
      background: #0b3c5d;
      color: #ffffff;
      border-color: #0b3c5d;
      font-weight: 600;
    }
    button.primary:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
    .metrics {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 0.75rem;
      margin: 0.9rem 0;
    }
    .metric {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 4px;
      padding: 0.65rem 0.75rem;
    }
    .metric-label {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #64748b;
    }
    .metric-val {
      font-size: 1.25rem;
      font-weight: 700;
      color: #0f172a;
      margin-top: 0.2rem;
    }
    .metric-val.oxide {
      color: #c2410c;
    }
    .metric-val.ok {
      color: #15803d;
    }
    svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .foot {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-top: 0.75rem;
      padding-top: 0.65rem;
      border-top: 1px solid #e2e8f0;
      font-size: 0.78rem;
      color: #475569;
    }
    .checksum-ok {
      font-weight: 600;
      color: #166534;
    }
    .err {
      color: #b91c1c;
      font-size: 0.82rem;
      margin-top: 0.5rem;
    }
  `;

  constructor() {
    super();
    this.baseInput = null;
    this._trials = 50000;
    this._running = false;
    this._saving = false;
    this._savedNotice = '';
    this._result = null;
    this._error = '';
  }

  updated() {
    if (isServer) return;
    if (this._result) {
      this._drawChart();
    }
  }

  async _runBenchmark() {
    if (isServer || this._running) return;
    this._running = true;
    this._error = '';
    this._savedNotice = '';
    await this.updateComplete;

    setTimeout(async () => {
      try {
        const input = this.baseInput || getDefaultMcInput(this._trials);
        const res = runHeadToHeadMcBenchmark(input, this._trials);
        this._result = res;
        this._running = false;
        this._saving = true;
        try {
          await saveMcBenchmarkRun(res);
          this._savedNotice = i18n.getMessage('Saved run to ServiceNow');
          this.dispatchEvent(
            new CustomEvent('benchmark-saved', {
              detail: res,
              bubbles: true,
              composed: true
            })
          );
        } catch (_saveErr) {
          this._savedNotice = i18n.getMessage('Completed locally');
        } finally {
          this._saving = false;
        }
      } catch (err) {
        this._error = err?.message || String(err);
        this._running = false;
      }
    }, 30);
  }

  _drawChart() {
    const svgEl = this.renderRoot?.querySelector('svg');
    if (!svgEl || !this._result) return;

    const r = this._result;
    const rows = [
      {label: 'Pure JavaScript (V8)', ms: r.jsMs, color: '#475569'},
      {label: 'Rust / WASM (Live Perelandra JSON)', ms: r.wasmMs, color: '#EA580C'},
      {label: 'Rust / WASM (Native linear mem)', ms: r.wasmNativeMs, color: '#16A34A'}
    ];

    const width = 680;
    const height = 148;
    const margin = {top: 10, right: 92, bottom: 14, left: 235};
    const innerW = width - margin.left - margin.right;
    const innerH = height - margin.top - margin.bottom;

    const svg = d3.select(svgEl);
    svg.selectAll('*').remove();

    const maxMs = Math.max(...rows.map(d => d.ms), 1);
    const x = d3.scaleLinear().domain([0, maxMs * 1.08]).range([0, innerW]);
    const y = d3
      .scaleBand()
      .domain(rows.map(d => d.label))
      .range([0, innerH])
      .padding(0.32);

    const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`);

    g.selectAll('rect')
      .data(rows)
      .join('rect')
      .attr('x', 0)
      .attr('y', d => y(d.label))
      .attr('height', y.bandwidth())
      .attr('width', d => Math.max(4, x(d.ms)))
      .attr('rx', 3)
      .attr('fill', d => d.color);

    g.selectAll('text.lbl')
      .data(rows)
      .join('text')
      .attr('class', 'lbl')
      .attr('x', -10)
      .attr('y', d => y(d.label) + y.bandwidth() / 2)
      .attr('dy', '0.35em')
      .attr('text-anchor', 'end')
      .attr('fill', '#1E293B')
      .attr('font-size', '11.5px')
      .attr('font-weight', '600')
      .text(d => d.label);

    g.selectAll('text.val')
      .data(rows)
      .join('text')
      .attr('class', 'val')
      .attr('x', d => Math.max(4, x(d.ms)) + 8)
      .attr('y', d => y(d.label) + y.bandwidth() / 2)
      .attr('dy', '0.35em')
      .attr('fill', '#0F172A')
      .attr('font-size', '12px')
      .attr('font-weight', '700')
      .text(d => `${d.ms.toFixed(2)} ms`);
  }

  render() {
    const r = this._result;
    return html`
      <div class="card">
        <div class="header">
          <div>
            <h2 class="title">${i18n.getMessage('Rust/WASM vs. JavaScript Monte Carlo Benchmark')}</h2>
            <p class="subtitle">
              ${i18n.getMessage('Identical Mulberry32 + Box-Muller + Poisson trials on the same change queue')}
              (${(WASM_BYTE_SIZE / 1024).toFixed(1)} KB .wasm)
            </p>
          </div>
          <div class="controls">
            <select
              aria-label=${i18n.getMessage('Trial count')}
              .value=${String(this._trials)}
              @change=${e => {
                this._trials = Number(e.target.value);
              }}
            >
              <option value="10000">10,000 trials</option>
              <option value="25000">25,000 trials</option>
              <option value="50000">50,000 trials</option>
              <option value="100000">100,000 trials</option>
            </select>
            <button
              class="primary"
              ?disabled=${this._running}
              @click=${this._runBenchmark}
            >
              ${this._running
                ? i18n.getMessage('Running trials...')
                : i18n.getMessage('Run Head-to-Head Benchmark')}
            </button>
          </div>
        </div>

        ${this._error ? html`<div class="err">${this._error}</div>` : nothing}

        ${r
          ? html`
              <div class="metrics">
                <div class="metric">
                  <div class="metric-label">${i18n.getMessage('JavaScript')}</div>
                  <div class="metric-val">${r.jsMs.toFixed(2)} ms</div>
                </div>
                <div class="metric">
                  <div class="metric-label">${i18n.getMessage('Rust / WASM')}</div>
                  <div class="metric-val oxide">${r.wasmMs.toFixed(2)} ms</div>
                </div>
                <div class="metric">
                  <div class="metric-label">${i18n.getMessage('WASM Speedup')}</div>
                  <div class="metric-val ok">${r.speedupVsBoundary}x</div>
                </div>
                <div class="metric">
                  <div class="metric-label">${i18n.getMessage('P95 SLA Breaches')}</div>
                  <div class="metric-val">${r.p95Breaches}</div>
                </div>
              </div>
              <svg
                viewBox="0 0 680 148"
                role="img"
                aria-label=${i18n.getMessage('Rust/WASM vs JavaScript Monte Carlo latency comparison')}
              ></svg>
              <div class="foot">
                <span class="checksum-ok">
                  ${r.checksumMatch
                    ? i18n.getMessage('Deterministic Checksum Match')
                    : i18n.getMessage('Checksum Drift')}
                  (${r.wasmChecksum})
                </span>
                <span>
                  ${this._saving ? i18n.getMessage('Saving to ServiceNow...') : this._savedNotice}
                </span>
              </div>
            `
          : nothing}
      </div>
    `;
  }
}
