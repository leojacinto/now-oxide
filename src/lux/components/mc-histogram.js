import {html, css, isServer} from 'lit';
import {customElement} from 'lit/decorators.js';
import * as d3 from 'd3';
import {AIUXElement} from '@servicenow/aiux/aiux-components-core';
import {i18n} from '@servicenow/aiux/aiux-services/src/i18n.js';

@customElement('x-snc-lf-nowoxide-mc-histogram')
export class McHistogram extends AIUXElement {
  static properties = {
    report: {type: Object}
  };

  static styles = css`
    :host {
      display: block;
      width: 100%;
    }
    .chart-shell {
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 6px;
      overflow: hidden;
    }
    svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 1.15rem;
      align-items: center;
      padding: 0.6rem 0.9rem;
      font-size: 0.76rem;
      color: #cbd5e1;
      border-top: 1px solid #1e293b;
      background: #0b1220;
    }
    .item {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
    }
    .swatch {
      width: 10px;
      height: 10px;
      border-radius: 2px;
      display: inline-block;
    }
    .meta {
      margin-left: auto;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      color: #94a3b8;
      font-size: 0.74rem;
    }
  `;

  constructor() {
    super();
    this.report = null;
  }

  firstUpdated() {
    if (isServer) return;
    this._draw();
  }

  updated() {
    if (isServer) return;
    this._draw();
  }

  _draw() {
    const svgEl = this.renderRoot?.querySelector('svg');
    if (!svgEl || !this.report?.histogram?.length) return;

    const r = this.report;
    const data = r.histogram;

    const width = 760;
    const height = 340;
    const margin = {top: 32, right: 24, bottom: 44, left: 52};
    const innerW = width - margin.left - margin.right;
    const innerH = height - margin.top - margin.bottom;

    const svg = d3.select(svgEl);
    svg.selectAll('*').remove();

    const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`);

    const x = d3
      .scaleBand()
      .domain(data.map(d => d.breaches))
      .range([0, innerW])
      .padding(0.16);

    const maxPct = Math.max(...data.map(d => d.pct), 1);
    const y = d3.scaleLinear().domain([0, maxPct * 1.15]).range([innerH, 0]);

    // Horizontal grid lines
    g.append('g')
      .selectAll('line')
      .data(y.ticks(5))
      .join('line')
      .attr('x1', 0)
      .attr('x2', innerW)
      .attr('y1', d => y(d))
      .attr('y2', d => y(d))
      .attr('stroke', 'rgba(148, 163, 184, 0.14)')
      .attr('stroke-dasharray', '3 3');

    // Bars colored by risk percentile zone
    g.selectAll('rect.bar')
      .data(data)
      .join('rect')
      .attr('class', 'bar')
      .attr('x', d => x(d.breaches))
      .attr('y', d => y(d.pct))
      .attr('width', x.bandwidth())
      .attr('height', d => Math.max(0, innerH - y(d.pct)))
      .attr('rx', 2)
      .attr('fill', d => {
        if (d.breaches >= r.p95_breaches) return '#DC2626';
        if (d.breaches >= r.p90_breaches) return '#EA580C';
        if (d.breaches >= r.p50_breaches) return '#38BDF8';
        return '#22C55E';
      })
      .append('title')
      .text(
        d =>
          `${d.breaches} SLA breaches: ${d.count.toLocaleString()} of ${r.trials.toLocaleString()} trials (${d.pct}%)`
      );

    // X axis (skip dense ticks if many buckets)
    const tickStep = data.length > 24 ? 3 : data.length > 14 ? 2 : 1;
    const xAxis = d3
      .axisBottom(x)
      .tickValues(data.filter((_, i) => i % tickStep === 0).map(d => d.breaches));
    g.append('g')
      .attr('transform', `translate(0,${innerH})`)
      .call(xAxis)
      .call(sel => sel.selectAll('path,line').attr('stroke', '#475569'))
      .call(sel => sel.selectAll('text').attr('fill', '#94A3B8').attr('font-size', '10.5px'));

    // Y axis
    g.append('g')
      .call(d3.axisLeft(y).ticks(5).tickFormat(d => `${d}%`))
      .call(sel => sel.selectAll('path,line').attr('stroke', '#475569'))
      .call(sel => sel.selectAll('text').attr('fill', '#94A3B8').attr('font-size', '10.5px'));

    // Axis labels
    g.append('text')
      .attr('x', innerW / 2)
      .attr('y', innerH + 36)
      .attr('text-anchor', 'middle')
      .attr('fill', '#94A3B8')
      .attr('font-size', '11px')
      .text('Total SLA Breaches per Simulated Window');

    // Percentile marker lines (P50, P95, P99)
    const markers = [
      {label: `P50: ${r.p50_breaches}`, val: r.p50_breaches, color: '#38BDF8', dy: -10},
      {label: `P95: ${r.p95_breaches}`, val: r.p95_breaches, color: '#F97316', dy: -10},
      {label: `P99: ${r.p99_breaches}`, val: r.p99_breaches, color: '#EF4444', dy: -22}
    ];

    markers.forEach(m => {
      const bx = x(Math.min(m.val, 64));
      if (bx === undefined) return;
      const cx = bx + x.bandwidth() / 2;
      g.append('line')
        .attr('x1', cx)
        .attr('x2', cx)
        .attr('y1', 0)
        .attr('y2', innerH)
        .attr('stroke', m.color)
        .attr('stroke-width', 1.8)
        .attr('stroke-dasharray', '4 3');

      g.append('text')
        .attr('x', cx)
        .attr('y', m.dy)
        .attr('text-anchor', 'middle')
        .attr('fill', m.color)
        .attr('font-size', '10.5px')
        .attr('font-weight', '700')
        .text(m.label);
    });
  }

  render() {
    const r = this.report;
    return html`
      <div class="chart-shell">
        <svg
          viewBox="0 0 760 340"
          role="img"
          aria-label=${i18n.getMessage('Monte Carlo SLA breach probability distribution')}
        ></svg>
        <div class="legend">
          <span class="item">
            <span class="swatch" style="background:#22C55E"></span>
            ${i18n.getMessage('Below P50')}
          </span>
          <span class="item">
            <span class="swatch" style="background:#38BDF8"></span>
            ${i18n.getMessage('P50 to P89')}
          </span>
          <span class="item">
            <span class="swatch" style="background:#EA580C"></span>
            ${i18n.getMessage('P90 to P94')}
          </span>
          <span class="item">
            <span class="swatch" style="background:#DC2626"></span>
            ${i18n.getMessage('P95+ Tail Risk')}
          </span>
          <span class="meta">
            ${r ? `${r.trials.toLocaleString()} trials | Checksum ${r.checksum}` : ''}
          </span>
        </div>
      </div>
    `;
  }
}
