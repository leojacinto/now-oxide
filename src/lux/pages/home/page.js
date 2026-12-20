import {html, css, isServer, nothing} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../utils/document-title.js';
import {
  initMcEngine,
  getDefaultMcInput,
  runSsrMonteCarloProbe,
  runMonteCarlo,
  WASM_BYTE_SIZE
} from '../../engine/mc-engine.js';
import {fetchPerelandraItsmSnapshot} from '../../loaders/mc-loader.js';
import '../../components/mc-histogram.js';
import '../../components/mc-benchmark-panel.js';

function riskTone(risk) {
  const r = String(risk || '').toLowerCase();
  if (r.includes('high')) return 'risk-high';
  if (r.includes('moderate') || r.includes('medium')) return 'risk-med';
  return 'risk-low';
}

@customElement('x-snc-lf-nowoxide-home-page')
export default class HomePage extends AIUXElement {
  static properties = {
    _engineMode: {type: String, state: true},
    _wasmReady: {type: Boolean, state: true},
    _input: {type: Object, state: true},
    _report: {type: Object, state: true},
    _lastComputeMs: {type: Number, state: true},
    _itsmMeta: {type: Object, state: true}
  };

  static styles = css`
    :host {
      display: block;
      min-height: 100%;
      padding: 0.75rem 1.5rem 2.5rem;
      box-sizing: border-box;
      color: #0f172a;
    }
    .toolbar-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding: 0.7rem 0.9rem;
      margin-bottom: 0.9rem;
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-radius: 6px;
    }
    .controls-group {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.8rem;
    }
    .field {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      font-size: 0.8rem;
      font-weight: 600;
      color: #334155;
    }
    select {
      font-family: inherit;
      font-size: 0.8rem;
      border: 1px solid #cbd5e1;
      border-radius: 4px;
      padding: 0.34rem 0.55rem;
      background: #ffffff;
      color: #0f172a;
    }
    input[type='range'] {
      width: 110px;
      accent-color: #0b3c5d;
    }
    .seg {
      display: inline-flex;
      border: 1px solid #cbd5e1;
      border-radius: 4px;
      overflow: hidden;
      background: #ffffff;
    }
    .seg button {
      border: none;
      background: transparent;
      padding: 0.36rem 0.75rem;
      font-size: 0.78rem;
      font-weight: 600;
      color: #334155;
      cursor: pointer;
    }
    .seg button.active-wasm {
      background: #c2410c;
      color: #ffffff;
    }
    .seg button.active-js {
      background: #0b3c5d;
      color: #ffffff;
    }
    .meta-readout {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.75rem;
      color: #334155;
      padding: 0.34rem 0.55rem;
      background: #f8fafc;
      border: 1px solid #d7dee7;
      border-radius: 4px;
    }
    .ssr-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      padding: 0.65rem 0.95rem;
      margin-bottom: 0.9rem;
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-left: 4px solid #15803d;
      border-radius: 4px;
      font-size: 0.79rem;
    }
    .ssr-strip.warn {
      border-left-color: #b45309;
    }
    .ssr-title {
      font-weight: 700;
      color: #0f172a;
    }
    .ssr-metrics {
      display: flex;
      flex-wrap: wrap;
      gap: 1.15rem;
      color: #334155;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.75rem;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
      gap: 0.85rem;
      margin-bottom: 0.95rem;
    }
    .kpi {
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-radius: 6px;
      padding: 0.85rem 1rem;
    }
    .kpi-label {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #64748b;
      font-weight: 600;
    }
    .kpi-val {
      font-size: 1.55rem;
      font-weight: 700;
      color: #0f172a;
      margin-top: 0.2rem;
    }
    .kpi-val.ok {
      color: #15803d;
    }
    .kpi-val.warn {
      color: #c2410c;
    }
    .kpi-val.danger {
      color: #dc2626;
    }
    .kpi-sub {
      font-size: 0.74rem;
      color: #64748b;
      margin-top: 0.2rem;
    }
    .main-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.55fr) minmax(320px, 1fr);
      gap: 1rem;
      margin-bottom: 1rem;
    }
    @media (max-width: 1120px) {
      .main-grid {
        grid-template-columns: 1fr;
      }
    }
    .panel {
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-radius: 6px;
      padding: 1rem;
      min-width: 0;
    }
    .panel-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.75rem;
      gap: 0.5rem;
    }
    .panel-title {
      font-size: 0.94rem;
      font-weight: 700;
      margin: 0;
      color: #0f172a;
    }
    .panel-meta {
      font-size: 0.75rem;
      font-weight: 600;
      color: #475569;
    }
    .chg-list {
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
      max-height: 390px;
      overflow-y: auto;
    }
    .chg-row {
      display: flex;
      align-items: flex-start;
      gap: 0.65rem;
      padding: 0.55rem 0.7rem;
      border: 1px solid #e2e8f0;
      border-left: 3px solid #94a3b8;
      border-radius: 4px;
      background: #f8fafc;
      cursor: pointer;
    }
    .chg-row.risk-high {
      border-left-color: #dc2626;
    }
    .chg-row.risk-med {
      border-left-color: #ea580c;
    }
    .chg-row.risk-low {
      border-left-color: #16a34a;
    }
    .chg-row.deferred {
      opacity: 0.55;
      background: #ffffff;
    }
    .chg-row input[type='checkbox'] {
      margin-top: 0.2rem;
      accent-color: #0b3c5d;
    }
    .chg-body {
      flex: 1;
      min-width: 0;
    }
    .chg-top {
      display: flex;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.8rem;
      font-weight: 700;
      color: #0f172a;
    }
    .chg-desc {
      font-size: 0.75rem;
      color: #334155;
      margin-top: 0.15rem;
      line-height: 1.3;
    }
    .chg-meta {
      font-size: 0.7rem;
      color: #64748b;
      margin-top: 0.2rem;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    .btn-sm {
      padding: 0.28rem 0.55rem;
      border-radius: 4px;
      border: 1px solid #cbd5e1;
      background: #ffffff;
      font-size: 0.74rem;
      font-weight: 600;
      color: #0f172a;
      cursor: pointer;
    }
  `;

  constructor() {
    super();
    this._engineMode = 'wasm';
    this._wasmReady = false;
    this._input = null;
    this._report = null;
    this._lastComputeMs = 0;
    this._itsmMeta = null;
  }

  static async loader(ctx) {
    const ssrTelemetry = runSsrMonteCarloProbe(2000, isServer);
    return {
      basePath: ctx?.basePath || '',
      ssrTelemetry
    };
  }

  async firstUpdated() {
    if (isServer) return;
    setDocumentTitle(i18n.getMessage('NowOxide: Monte Carlo Change & SLA Impact Analysis'));

    await initMcEngine();
    this._wasmReady = true;
    this._input = getDefaultMcInput(10000);
    this._recompute();

    try {
      const live = await fetchPerelandraItsmSnapshot();
      this._itsmMeta = live;
      if (live.changes.length > 0) {
        this._input = {
          ...this._input,
          open_p1: live.open_p1,
          open_p2: live.open_p2,
          open_p3: live.open_p3,
          changes: live.changes
        };
        this._recompute();
      }
    } catch (_err) {
      // Keep default calibration if REST call fails
    }
  }

  _recompute() {
    if (!this._input) return;
    const {report, elapsedMs} = runMonteCarlo(this._input, this._engineMode);
    this._report = report;
    this._lastComputeMs = elapsedMs;
  }

  _setEngine(mode) {
    this._engineMode = mode;
    this._recompute();
  }

  _updateInput(patch) {
    this._input = {...this._input, ...patch};
    this._recompute();
  }

  _toggleChange(number) {
    const nextChanges = this._input.changes.map(c =>
      c.number === number ? {...c, approved: !c.approved} : c
    );
    this._updateInput({changes: nextChanges});
  }

  _setAllChanges(approved) {
    const nextChanges = this._input.changes.map(c => ({...c, approved}));
    this._updateInput({changes: nextChanges});
  }

  render() {
    const r = this._report;
    const inp = this._input;
    const ssr = this.loaderData?.ssrTelemetry;

    return html`
      <section class="toolbar-bar" aria-label=${i18n.getMessage('Simulation controls')}>
        <div class="controls-group">
          <label class="field">
            ${i18n.getMessage('Window')}
            <select
              .value=${String(inp?.window_hours ?? 48)}
              @change=${e => this._updateInput({window_hours: Number(e.target.value)})}
            >
              <option value="24">24 hours</option>
              <option value="48">48 hours (Weekend)</option>
              <option value="72">72 hours (Long Weekend)</option>
            </select>
          </label>

          <label class="field">
            ${i18n.getMessage('On-Call Engineers')}: <strong>${inp?.engineers ?? 6}</strong>
            <input
              type="range"
              min="2"
              max="20"
              step="1"
              .value=${String(inp?.engineers ?? 6)}
              @input=${e => this._updateInput({engineers: Number(e.target.value)})}
            />
          </label>

          <label class="field">
            ${i18n.getMessage('Trials')}
            <select
              .value=${String(inp?.trials ?? 10000)}
              @change=${e => this._updateInput({trials: Number(e.target.value)})}
            >
              <option value="5000">5,000</option>
              <option value="10000">10,000</option>
              <option value="50000">50,000</option>
            </select>
          </label>
        </div>

        <div class="controls-group">
          <div class="seg" role="group" aria-label=${i18n.getMessage('Compute engine selector')}>
            <button
              class=${this._engineMode === 'wasm' ? 'active-wasm' : ''}
              @click=${() => this._setEngine('wasm')}
            >
              ${i18n.getMessage('Rust / WASM')}
            </button>
            <button
              class=${this._engineMode === 'js' ? 'active-js' : ''}
              @click=${() => this._setEngine('js')}
            >
              ${i18n.getMessage('JavaScript')}
            </button>
          </div>
          <span class="meta-readout">
            ${this._engineMode === 'wasm' ? 'WASM' : 'JS'} ${this._lastComputeMs.toFixed(2)} ms |
            ${(WASM_BYTE_SIZE / 1024).toFixed(0)} KB
          </span>
        </div>
      </section>

      ${ssr
        ? html`
            <section
              class="ssr-strip ${ssr.wasmExecuted ? '' : 'warn'}"
              aria-label=${i18n.getMessage('Server-side Rust/WASM status')}
            >
              <span class="ssr-title">
                ${ssr.wasmExecuted
                  ? `${i18n.getMessage('Server-Side Rust/WASM Active')}: ${ssr.runtime}`
                  : `${i18n.getMessage('Server-Side WASM Status')}: ${ssr.error || 'Unavailable'}`}
              </span>
              ${ssr.wasmExecuted
                ? html`
                    <div class="ssr-metrics">
                      <span>Init: ${ssr.initMs} ms</span>
                      <span>SSR Forecast (${ssr.trials.toLocaleString()} trials): ${ssr.computeMs} ms</span>
                      <span>P95 Breaches: ${ssr.p95Breaches}</span>
                      <span>Checksum: ${ssr.checksum}</span>
                    </div>
                  `
                : nothing}
            </section>
          `
        : nothing}

      <section class="kpi-grid" aria-label=${i18n.getMessage('Monte Carlo impact metrics')}>
        <div class="kpi">
          <div class="kpi-label">${i18n.getMessage('Zero P1 Breach Probability')}</div>
          <div class="kpi-val ${(r?.p_zero_p1_breach ?? 0) >= 60 ? 'ok' : 'danger'}">
            ${r ? `${r.p_zero_p1_breach.toFixed(1)}%` : '-'}
          </div>
          <div class="kpi-sub">
            ${r ? `${i18n.getMessage('Avg P1 breaches')}: ${r.mean_p1_breaches}` : ''}
          </div>
        </div>
        <div class="kpi">
          <div class="kpi-label">${i18n.getMessage('Expected SLA Breaches (Mean)')}</div>
          <div class="kpi-val">${r ? r.mean_breaches.toFixed(2) : '-'}</div>
          <div class="kpi-sub">
            ${r ? `Median (P50): ${r.p50_breaches} | P90: ${r.p90_breaches}` : ''}
          </div>
        </div>
        <div class="kpi">
          <div class="kpi-label">${i18n.getMessage('CAB Tail Risk (P95)')}</div>
          <div class="kpi-val ${(r?.p95_breaches ?? 0) >= 10 ? 'danger' : 'warn'}">
            ${r ? `${r.p95_breaches} breaches` : '-'}
          </div>
          <div class="kpi-sub">
            ${r ? `Worst-case P99: ${r.p99_breaches} (max ${r.max_breaches})` : ''}
          </div>
        </div>
        <div class="kpi">
          <div class="kpi-label">${i18n.getMessage('Avg Engineer Overload')}</div>
          <div class="kpi-val">${r ? `${r.mean_overload_hours.toFixed(1)} hrs` : '-'}</div>
          <div class="kpi-sub">
            ${this._itsmMeta
              ? `Live Perelandra: ${this._itsmMeta.totalOpenIncidents} open INCs, ${this._itsmMeta.totalActiveChanges} CHGs`
              : i18n.getMessage('Loading live Perelandra ITSM counts...')}
          </div>
        </div>
      </section>

      <section class="main-grid">
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">
              ${i18n.getMessage('SLA Breach Probability Distribution')}
            </h2>
            <span class="panel-meta">
              ${r
                ? `${r.approved_changes} of ${r.total_changes} changes approved`
                : ''}
            </span>
          </div>
          <x-snc-lf-nowoxide-mc-histogram .report=${this._report}></x-snc-lf-nowoxide-mc-histogram>
        </div>

        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">
              ${i18n.getMessage('Live Perelandra Change Queue (change_request)')}
            </h2>
            <div style="display:flex;gap:0.35rem;">
              <button class="btn-sm" @click=${() => this._setAllChanges(true)}>
                ${i18n.getMessage('Approve All')}
              </button>
              <button class="btn-sm" @click=${() => this._setAllChanges(false)}>
                ${i18n.getMessage('Defer All')}
              </button>
            </div>
          </div>

          <div class="chg-list">
            ${(inp?.changes || []).map(
              c => html`
                <label
                  class="chg-row ${riskTone(c.risk)} ${c.approved ? '' : 'deferred'}"
                >
                  <input
                    type="checkbox"
                    .checked=${c.approved}
                    @change=${() => this._toggleChange(c.number)}
                  />
                  <div class="chg-body">
                    <div class="chg-top">
                      <span>${c.number} (${c.change_type})</span>
                      <span>${c.risk}</span>
                    </div>
                    <div class="chg-desc">${c.short_description}</div>
                    <div class="chg-meta">
                      Fail prob: ${Math.round(c.fail_prob * 100)}% | Effort: ${c.effort_hours}h |
                      ${c.approved ? 'APPROVED' : 'DEFERRED'}
                    </div>
                  </div>
                </label>
              `
            )}
          </div>
        </div>
      </section>

      ${this._wasmReady
        ? html`<x-snc-lf-nowoxide-mc-benchmark-panel
            .baseInput=${this._input}
          ></x-snc-lf-nowoxide-mc-benchmark-panel>`
        : nothing}
    `;
  }
}
