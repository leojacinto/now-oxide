import {aiuxFetch} from '@servicenow/aiux/aiux-components-core';

const BENCH_TABLE = 'x_snc_lf_nowoxide_benchmark_run';

function val(cell) {
  if (cell == null) return '';
  return typeof cell === 'object' ? (cell.value ?? '') : cell;
}

function disp(cell) {
  if (cell == null) return '';
  if (typeof cell === 'object') return cell.display_value || cell.value || '';
  return cell;
}

function riskProfile(riskLabel, typeLabel) {
  const r = String(riskLabel || '').toLowerCase();
  const t = String(typeLabel || '').toLowerCase();
  if (t.includes('emergency') || r.includes('very high') || r.includes('high')) {
    return {fail_prob: 0.28, extra_p1: 1.8, extra_p2: 3.0, effort_hours: 6.0};
  }
  if (r.includes('moderate') || r.includes('medium')) {
    return {fail_prob: 0.16, extra_p1: 0.9, extra_p2: 2.0, effort_hours: 4.5};
  }
  return {fail_prob: 0.08, extra_p1: 0.3, extra_p2: 1.0, effort_hours: 2.5};
}

/**
 * Loads live OOTB Perelandra `incident`, `change_request`, and `task_sla` records
 * to calibrate the Monte Carlo Change & SLA Impact Analysis inputs.
 */
export async function fetchPerelandraItsmSnapshot() {
  const incQs = new URLSearchParams({
    sysparm_query: 'active=true^stateNOT IN6,7',
    sysparm_fields: 'sys_id,number,priority,state',
    sysparm_display_value: 'all',
    sysparm_exclude_reference_link: 'true',
    sysparm_limit: '250'
  }).toString();

  const chgQs = new URLSearchParams({
    sysparm_query: 'active=true^short_descriptionISNOTEMPTY^ORDERBYDESCsys_updated_on',
    sysparm_fields: 'sys_id,number,short_description,risk,type,impact,state',
    sysparm_display_value: 'all',
    sysparm_exclude_reference_link: 'true',
    sysparm_limit: '16'
  }).toString();

  const slaQs = new URLSearchParams({
    sysparm_query: 'active=true',
    sysparm_fields: 'sys_id,has_breached,stage',
    sysparm_display_value: 'all',
    sysparm_exclude_reference_link: 'true',
    sysparm_limit: '200'
  }).toString();

  const [incRes, chgRes, slaRes] = await Promise.allSettled([
    aiuxFetch(`/api/now/table/incident?${incQs}`, {headers: {Accept: 'application/json'}}),
    aiuxFetch(`/api/now/table/change_request?${chgQs}`, {headers: {Accept: 'application/json'}}),
    aiuxFetch(`/api/now/table/task_sla?${slaQs}`, {headers: {Accept: 'application/json'}})
  ]);

  const parse = async res => {
    if (res.status !== 'fulfilled' || !res.value.ok) return [];
    const j = await res.value.json();
    return Array.isArray(j?.result) ? j.result : [];
  };

  const [incRows, chgRows, slaRows] = await Promise.all([
    parse(incRes),
    parse(chgRes),
    parse(slaRes)
  ]);

  let p1 = 0;
  let p2 = 0;
  let p3 = 0;
  for (const r of incRows) {
    const pr = String(val(r.priority));
    if (pr === '1') p1 += 1;
    else if (pr === '2') p2 += 1;
    else p3 += 1;
  }

  let breachedSla = 0;
  for (const r of slaRows) {
    if (String(val(r.has_breached)) === 'true') breachedSla += 1;
  }

  const changes = chgRows.slice(0, 10).map((r, idx) => {
    const risk = disp(r.risk) || 'Moderate';
    const changeType = disp(r.type) || 'Normal';
    const profile = riskProfile(risk, changeType);
    return {
      sys_id: val(r.sys_id),
      number: disp(r.number) || `CHG-${idx + 1}`,
      short_description: disp(r.short_description) || 'Planned infrastructure change',
      risk,
      change_type: changeType,
      fail_prob: profile.fail_prob,
      extra_p1: profile.extra_p1,
      extra_p2: profile.extra_p2,
      effort_hours: profile.effort_hours,
      approved: idx < 5
    };
  });

  // Cap active incident backlog fed into a single 48h window so probabilities stay realistic
  return {
    totalOpenIncidents: incRows.length,
    totalActiveChanges: chgRows.length,
    totalActiveSlas: slaRows.length,
    breachedSlaPct:
      slaRows.length > 0 ? Math.round((breachedSla / slaRows.length) * 1000) / 10 : 0,
    open_p1: Math.max(1, Math.min(p1, 6)),
    open_p2: Math.max(3, Math.min(p2, 14)),
    open_p3: Math.max(6, Math.min(p3, 24)),
    changes
  };
}

export async function fetchBenchmarkRuns(limit = 20) {
  const qs = new URLSearchParams({
    sysparm_query: 'ORDERBYDESCsys_created_on',
    sysparm_fields:
      'sys_id,run_label,node_count,edge_count,iterations,wasm_ms,wasm_native_ms,js_ms,speedup_x,checksum_match,sys_created_on',
    sysparm_limit: String(limit)
  }).toString();

  const resp = await aiuxFetch(`/api/now/table/${BENCH_TABLE}?${qs}`, {
    headers: {Accept: 'application/json'}
  });
  if (!resp.ok) throw new Error(`${resp.status} ${resp.statusText}`);
  const json = await resp.json();
  const rows = Array.isArray(json?.result) ? json.result : [];
  return rows.map(r => ({
    sys_id: val(r.sys_id),
    run_label: val(r.run_label),
    node_count: Number(val(r.node_count)) || 0,
    edge_count: Number(val(r.edge_count)) || 0,
    iterations: Number(val(r.iterations)) || 0,
    wasm_ms: Number(val(r.wasm_ms)) || 0,
    wasm_native_ms: Number(val(r.wasm_native_ms)) || 0,
    js_ms: Number(val(r.js_ms)) || 0,
    speedup_x: Number(val(r.speedup_x)) || 0,
    checksum_match: val(r.checksum_match) === 'true' || val(r.checksum_match) === true,
    created_on: val(r.sys_created_on)
  }));
}

export async function saveMcBenchmarkRun(result) {
  const body = {
    run_label: `Monte Carlo ${result.trials.toLocaleString()} trials (${result.approvedChanges} CHGs)`,
    node_count: result.approvedChanges,
    edge_count: result.engineers,
    iterations: result.trials,
    wasm_ms: result.wasmMs,
    wasm_native_ms: result.wasmNativeMs,
    js_ms: result.jsMs,
    speedup_x: result.speedupVsBoundary,
    checksum_match: result.checksumMatch
  };
  const resp = await aiuxFetch(`/api/now/table/${BENCH_TABLE}`, {
    method: 'POST',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body)
  });
  if (!resp.ok) throw new Error(`${resp.status} ${resp.statusText}`);
  return resp.json();
}
