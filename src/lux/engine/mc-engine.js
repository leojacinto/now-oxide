import {
  ensureWasmReady,
  ensureWasmReadySync,
  WASM_BYTE_SIZE
} from '../wasm/montecarlo-wasm-inline.js';
import {runMonteCarloJs} from './js-montecarlo.js';

export {WASM_BYTE_SIZE};

let wasmApi = null;

function nowMs() {
  if (typeof performance !== 'undefined' && typeof performance.now === 'function') {
    return performance.now();
  }
  return Date.now();
}

export async function initMcEngine() {
  if (!wasmApi) {
    wasmApi = await ensureWasmReady();
  }
  return wasmApi;
}

export function getDefaultMcInput(trials = 10000) {
  if (!wasmApi) throw new Error('Monte Carlo WASM engine not initialized');
  return wasmApi.defaultInput(trials);
}

/**
 * Runs synchronously inside ServiceNow Lux (Karuna) SSR V8 isolate `loader(ctx)`
 * to execute a live 2,000-trial Rust/WASM Monte Carlo forecast on the ServiceNow server.
 */
export function runSsrMonteCarloProbe(trials = 2000, isServerEnv = true) {
  const hasWebAssembly = typeof WebAssembly !== 'undefined';
  const base = {
    executedOnServer: Boolean(isServerEnv),
    wasmAvailable: hasWebAssembly,
    wasmExecuted: false,
    runtime: isServerEnv ? 'ServiceNow Karuna V8 Isolate (SSR)' : 'Browser V8 (Client)',
    wasmBytes: WASM_BYTE_SIZE,
    trials,
    initMs: 0,
    computeMs: 0,
    meanBreaches: 0,
    p95Breaches: 0,
    pZeroP1: 0,
    checksum: 0,
    error: ''
  };

  if (!hasWebAssembly) {
    base.error = 'WebAssembly global is disabled in this isolate';
    return base;
  }

  try {
    const tInit0 = nowMs();
    const api = ensureWasmReadySync();
    wasmApi = api;
    const initMs = nowMs() - tInit0;

    const tRun0 = nowMs();
    const report = api.runBenchmarkNative(trials, 6);
    const computeMs = nowMs() - tRun0;

    return {
      ...base,
      wasmExecuted: true,
      initMs: Number(initMs.toFixed(2)),
      computeMs: Number(computeMs.toFixed(2)),
      meanBreaches: report.mean_breaches,
      p95Breaches: report.p95_breaches,
      pZeroP1: report.p_zero_p1_breach,
      checksum: report.checksum
    };
  } catch (err) {
    return {
      ...base,
      error: err?.message || String(err)
    };
  }
}

export function runMonteCarlo(input, mode = 'wasm') {
  const t0 = nowMs();
  let report;
  if (mode === 'wasm' && wasmApi) {
    report = wasmApi.runMonteCarlo(JSON.stringify(input));
  } else {
    report = runMonteCarloJs(input);
  }
  const elapsedMs = nowMs() - t0;
  return {report, elapsedMs, engine: mode === 'wasm' && wasmApi ? 'wasm' : 'js'};
}

/**
 * Head-to-head benchmark comparing Pure JavaScript vs Rust/WASM on the
 * exact same SimulationInput and trial count (e.g. 25,000 or 50,000 trials).
 */
export function runHeadToHeadMcBenchmark(baseInput, trials = 50000) {
  if (!wasmApi) throw new Error('Monte Carlo WASM engine not initialized');

  const input = {...baseInput, trials};
  const inputJson = JSON.stringify(input);

  // Short warmup
  runMonteCarloJs({...input, trials: 500});
  wasmApi.runMonteCarlo(JSON.stringify({...input, trials: 500}));

  const tJs0 = nowMs();
  const jsRes = runMonteCarloJs(input);
  const jsMs = nowMs() - tJs0;

  const tWasm0 = nowMs();
  const wasmRes = wasmApi.runMonteCarlo(inputJson);
  const wasmMs = nowMs() - tWasm0;

  const tNative0 = nowMs();
  const wasmNativeRes = wasmApi.runBenchmarkNative(trials, input.engineers);
  const wasmNativeMs = nowMs() - tNative0;

  const checksumMatch =
    Math.abs(jsRes.checksum - wasmRes.checksum) < 0.05 &&
    jsRes.p95_breaches === wasmRes.p95_breaches;

  return {
    trials,
    approvedChanges: input.changes.filter(c => c.approved).length,
    engineers: input.engineers,
    jsMs: Number(jsMs.toFixed(2)),
    wasmMs: Number(wasmMs.toFixed(2)),
    wasmNativeMs: Number(wasmNativeMs.toFixed(2)),
    speedupVsBoundary: Number((jsMs / Math.max(wasmMs, 0.01)).toFixed(2)),
    speedupVsNative: Number((jsMs / Math.max(wasmNativeMs, 0.01)).toFixed(2)),
    checksumMatch,
    jsChecksum: jsRes.checksum,
    wasmChecksum: wasmRes.checksum,
    p95Breaches: wasmRes.p95_breaches,
    meanBreaches: wasmRes.mean_breaches,
    nativeP95: wasmNativeRes.p95_breaches
  };
}
