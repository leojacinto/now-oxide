/**
 * Pure JavaScript mirror of `rust/crates/montecarlo-core/src/lib.rs`
 * using identical Mulberry32 PRNG, Box-Muller log-normal, and Poisson math
 * for apples-to-apples Rust/WASM vs. JS benchmarking and deterministic parity.
 */

class Mulberry32 {
  constructor(seed) {
    this.state = (seed === 0 ? 0x9e3779b9 : seed) >>> 0;
  }

  nextF64() {
    this.state = (this.state + 0x6d2b79f5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ ((t + Math.imul(t ^ (t >>> 7), t | 61)) >>> 0)) >>> 0;
    const out = (t ^ (t >>> 14)) >>> 0;
    return out / 4294967296.0;
  }

  nextNormal() {
    let s = -6.0;
    for (let i = 0; i < 12; i += 1) {
      s += this.nextF64();
    }
    return s;
  }

  nextLognormal(mu, sigma) {
    return Math.exp(mu + sigma * this.nextNormal());
  }

  nextPoisson(lambda) {
    if (lambda <= 0) return 0;
    if (lambda > 25) {
      return Math.max(0, Math.round(lambda + Math.sqrt(lambda) * this.nextNormal()));
    }
    const l = Math.exp(-lambda);
    let k = 0;
    let p = 1.0;
    while (true) {
      k += 1;
      p *= this.nextF64();
      if (p <= l) return k - 1;
    }
  }
}

export function runMonteCarloJs(input) {
  const trials = Math.max(1, input.trials | 0);
  const rng = new Mulberry32(input.seed >>> 0);

  const approved = (input.changes || []).filter(c => c.approved);
  let baseChangeEffort = 0;
  for (let i = 0; i < approved.length; i += 1) {
    baseChangeEffort += approved[i].effort_hours;
  }
  const capacityHours = Math.max(1.0, input.window_hours * Math.max(1, input.engineers) * 0.85);

  const winScale = Math.max(0.25, input.window_hours / 48.0);
  const baseP1Lambda = 1.2 * winScale;
  const baseP2Lambda = 5.5 * winScale;
  const baseP3Lambda = 11.0 * winScale;

  const breachCounts = new Uint32Array(trials);
  let totalBreachesSum = 0;
  let totalP1BreachesSum = 0;
  let zeroP1Trials = 0;
  let anyBreachTrials = 0;
  let overloadSum = 0;
  let maxBreaches = 0;
  const freq = new Uint32Array(65);

  for (let t = 0; t < trials; t += 1) {
    let p1Count = input.open_p1 + rng.nextPoisson(baseP1Lambda);
    let p2Count = input.open_p2 + rng.nextPoisson(baseP2Lambda);
    const p3Count = input.open_p3 + rng.nextPoisson(baseP3Lambda);

    let extraEffort = baseChangeEffort;
    for (let i = 0; i < approved.length; i += 1) {
      const chg = approved[i];
      if (rng.nextF64() < chg.fail_prob) {
        p1Count += rng.nextPoisson(chg.extra_p1);
        p2Count += rng.nextPoisson(chg.extra_p2);
        extraEffort += chg.effort_hours * 1.6;
      }
    }

    const estDemand = extraEffort + p1Count * 3.1 + p2Count * 2.2 + p3Count * 1.1;
    const overload = Math.max(0.0, estDemand - capacityHours);
    overloadSum += overload;
    const pressure = 1.0 + (overload / capacityHours) * 1.35;

    const lnPressure = Math.log(pressure);
    const zThreshP1 = (Math.log(input.p1_sla_hours) - lnPressure - 0.75) / 0.58;
    const zThreshP2 = (Math.log(input.p2_sla_hours) - lnPressure - 1.48) / 0.52;
    const zThreshP3 = (Math.log(input.p3_sla_hours) - lnPressure - 2.58) / 0.48;

    let p1Breaches = 0;
    let p2Breaches = 0;
    let p3Breaches = 0;

    for (let i = 0; i < p1Count; i += 1) {
      if (rng.nextNormal() > zThreshP1) p1Breaches += 1;
    }
    for (let i = 0; i < p2Count; i += 1) {
      if (rng.nextNormal() > zThreshP2) p2Breaches += 1;
    }
    for (let i = 0; i < p3Count; i += 1) {
      if (rng.nextNormal() > zThreshP3) p3Breaches += 1;
    }

    const totalB = p1Breaches + p2Breaches + p3Breaches;
    breachCounts[t] = totalB;
    totalBreachesSum += totalB;
    totalP1BreachesSum += p1Breaches;
    if (p1Breaches === 0) zeroP1Trials += 1;
    if (totalB > 0) anyBreachTrials += 1;
    if (totalB > maxBreaches) maxBreaches = totalB;
    freq[Math.min(totalB, 64)] += 1;
  }

  breachCounts.sort();
  const pctVal = p => breachCounts[Math.min(trials - 1, Math.floor(trials * p))];

  const p50 = pctVal(0.5);
  const p90 = pctVal(0.9);
  const p95 = pctVal(0.95);
  const p99 = pctVal(0.99);

  const meanBreaches = totalBreachesSum / trials;
  const meanP1Breaches = totalP1BreachesSum / trials;
  const pZeroP1 = (zeroP1Trials / trials) * 100.0;
  const pAny = (anyBreachTrials / trials) * 100.0;
  const meanOverload = overloadSum / trials;

  const maxBucket = Math.min(maxBreaches, 64);
  const histogram = [];
  for (let b = 0; b <= maxBucket; b += 1) {
    const cnt = freq[b];
    if (cnt > 0 || b <= p99) {
      histogram.push({
        breaches: b,
        count: cnt,
        pct: Math.round((cnt / trials) * 1000.0) / 10.0
      });
    }
  }

  const checksum =
    Math.round(meanBreaches * 100.0 + meanP1Breaches * 100.0 + p95 + p99) / 100.0;

  return {
    trials,
    approved_changes: approved.length,
    total_changes: (input.changes || []).length,
    p_zero_p1_breach: Math.round(pZeroP1 * 10.0) / 10.0,
    p_any_breach: Math.round(pAny * 10.0) / 10.0,
    mean_breaches: Math.round(meanBreaches * 100.0) / 100.0,
    mean_p1_breaches: Math.round(meanP1Breaches * 100.0) / 100.0,
    p50_breaches: p50,
    p90_breaches: p90,
    p95_breaches: p95,
    p99_breaches: p99,
    max_breaches: maxBreaches,
    mean_overload_hours: Math.round(meanOverload * 10.0) / 10.0,
    histogram,
    checksum
  };
}
