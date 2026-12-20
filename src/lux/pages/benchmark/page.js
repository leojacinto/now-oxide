import {html, css, isServer} from 'lit';
import {customElement} from 'lit/decorators.js';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';
import {setDocumentTitle} from '../../utils/document-title.js';
import {initMcEngine} from '../../engine/mc-engine.js';
import {fetchBenchmarkRuns} from '../../loaders/mc-loader.js';
import '../../components/mc-benchmark-panel.js';

@customElement('x-snc-lf-nowoxide-benchmark-page')
export default class BenchmarkPage extends AIUXElement {
  static properties = {
    _ready: {type: Boolean, state: true},
    _runs: {type: Array, state: true}
  };

  static styles = css`
    :host {
      display: block;
      padding: 0.75rem 1.5rem 2.5rem;
      color: #0f172a;
    }
    .history {
      margin-top: 1rem;
      background: #ffffff;
      border: 1px solid #d7dee7;
      border-radius: 6px;
      padding: 1rem 1.25rem;
    }
    h2 {
      font-size: 0.94rem;
      font-weight: 700;
      margin: 0 0 0.75rem;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.82rem;
    }
    th {
      text-align: left;
      font-size: 0.72rem;
      text-transform: uppercase;
      color: #64748b;
      padding: 0.5rem;
      border-bottom: 1px solid #e2e8f0;
    }
    td {
      padding: 0.55rem 0.5rem;
      border-bottom: 1px solid #f1f5f9;
    }
  `;

  constructor() {
    super();
    this._ready = false;
    this._runs = [];
  }

  static async loader(ctx) {
    return {basePath: ctx?.basePath || ''};
  }

  async firstUpdated() {
    if (isServer) return;
    setDocumentTitle(i18n.getMessage('NowOxide: JS vs WASM Benchmark'));
    await initMcEngine();
    this._ready = true;
    await this._loadRuns();
  }

  async _loadRuns() {
    try {
      this._runs = await fetchBenchmarkRuns(20);
    } catch (_err) {
      this._runs = [];
    }
  }

  render() {
    return html`
      ${this._ready
        ? html`<x-snc-lf-nowoxide-mc-benchmark-panel
            @benchmark-saved=${() => this._loadRuns()}
          ></x-snc-lf-nowoxide-mc-benchmark-panel>`
        : html`<p>${i18n.getMessage('Initializing Rust/WASM module...')}</p>`}

      <div class="history">
        <h2>${i18n.getMessage('Recorded Benchmark Runs on Perelandra')}</h2>
        <table>
          <thead>
            <tr>
              <th>${i18n.getMessage('Run')}</th>
              <th>${i18n.getMessage('Trials / Scope')}</th>
              <th>${i18n.getMessage('JavaScript')}</th>
              <th>${i18n.getMessage('Rust / WASM')}</th>
              <th>${i18n.getMessage('Rust / WASM (Native)')}</th>
              <th>${i18n.getMessage('Speedup')}</th>
              <th>${i18n.getMessage('Checksum')}</th>
            </tr>
          </thead>
          <tbody>
            ${this._runs.map(
              r => html`
                <tr>
                  <td>${r.run_label}</td>
                  <td>${r.iterations.toLocaleString()}</td>
                  <td>${r.js_ms.toFixed(2)} ms</td>
                  <td>${r.wasm_ms.toFixed(2)} ms</td>
                  <td><strong>${r.wasm_native_ms.toFixed(2)} ms</strong></td>
                  <td><strong>${r.speedup_x.toFixed(2)}x</strong></td>
                  <td>${r.checksum_match ? 'MATCH' : 'DRIFT'}</td>
                </tr>
              `
            )}
          </tbody>
        </table>
      </div>
    `;
  }
}
