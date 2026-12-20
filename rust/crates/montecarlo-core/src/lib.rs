use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChangeItem {
    pub number: String,
    pub short_description: String,
    pub risk: String,
    pub change_type: String,
    /// Probability (0.0..=1.0) that this change causes an incident/regression during the window
    pub fail_prob: f64,
    /// Expected P1 incidents spawned if the change fails
    pub extra_p1: f64,
    /// Expected P2 incidents spawned if the change fails
    pub extra_p2: f64,
    /// Engineering hours consumed by implementing / rolling back this change
    pub effort_hours: f64,
    pub approved: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SimulationInput {
    pub window_hours: f64,
    pub engineers: u32,
    pub open_p1: u32,
    pub open_p2: u32,
    pub open_p3: u32,
    pub p1_sla_hours: f64,
    pub p2_sla_hours: f64,
    pub p3_sla_hours: f64,
    pub changes: Vec<ChangeItem>,
    pub trials: u32,
    pub seed: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HistogramBucket {
    pub breaches: u32,
    pub count: u32,
    pub pct: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SimulationReport {
    pub trials: u32,
    pub approved_changes: usize,
    pub total_changes: usize,
    pub p_zero_p1_breach: f64,
    pub p_any_breach: f64,
    pub mean_breaches: f64,
    pub mean_p1_breaches: f64,
    pub p50_breaches: u32,
    pub p90_breaches: u32,
    pub p95_breaches: u32,
    pub p99_breaches: u32,
    pub max_breaches: u32,
    pub mean_overload_hours: f64,
    pub histogram: Vec<HistogramBucket>,
    pub checksum: f64,
}

/// Deterministic Mulberry32 PRNG using 32-bit unsigned arithmetic so Rust/WASM
/// and JavaScript (Math.imul) produce identical random streams and checksums.
pub struct Mulberry32 {
    state: u32,
}

impl Mulberry32 {
    pub fn new(seed: u32) -> Self {
        Self {
            state: if seed == 0 { 0x9E3779B9 } else { seed },
        }
    }

    #[inline]
    pub fn next_f64(&mut self) -> f64 {
        self.state = self.state.wrapping_add(0x6D2B79F5);
        let mut t = self.state;
        t = (t ^ (t >> 15)).wrapping_mul(t | 1);
        t ^= t.wrapping_add((t ^ (t >> 7)).wrapping_mul(t | 61));
        let out = t ^ (t >> 14);
        (out as f64) / 4294967296.0
    }

    /// Fast standard normal sample via Irwin-Hall (sum of 12 uniforms - 6.0):
    /// pure integer/add arithmetic with zero software libm ln/cos/sqrt calls.
    #[inline]
    pub fn next_normal(&mut self) -> f64 {
        let mut s = -6.0_f64;
        for _ in 0..12 {
            s += self.next_f64();
        }
        s
    }

    /// Log-normal sample with underlying mean `mu` and std-dev `sigma`.
    #[inline]
    pub fn next_lognormal(&mut self, mu: f64, sigma: f64) -> f64 {
        (mu + sigma * self.next_normal()).exp()
    }

    /// Poisson arrival count using Knuth's algorithm (fast for small/medium lambda).
    #[inline]
    pub fn next_poisson(&mut self, lambda: f64) -> u32 {
        if lambda <= 0.0 {
            return 0;
        }
        if lambda > 25.0 {
            let approx = (lambda + lambda.sqrt() * self.next_normal()).round();
            return approx.max(0.0) as u32;
        }
        let l = (-lambda).exp();
        let mut k = 0u32;
        let mut p = 1.0_f64;
        loop {
            k += 1;
            p *= self.next_f64();
            if p <= l {
                return k - 1;
            }
        }
    }
}

/// Default realistic change-window input used for SSR probe and fallback.
pub fn default_simulation_input(trials: u32) -> SimulationInput {
    SimulationInput {
        window_hours: 48.0,
        engineers: 6,
        open_p1: 2,
        open_p2: 9,
        open_p3: 18,
        p1_sla_hours: 4.0,
        p2_sla_hours: 8.0,
        p3_sla_hours: 24.0,
        changes: vec![
            ChangeItem {
                number: "CHG0030030".to_string(),
                short_description: "Revoke & rotate production TLS certificates".to_string(),
                risk: "High".to_string(),
                change_type: "Emergency".to_string(),
                fail_prob: 0.28,
                extra_p1: 1.8,
                extra_p2: 3.0,
                effort_hours: 6.0,
                approved: true,
            },
            ChangeItem {
                number: "CHG0030018".to_string(),
                short_description: "Upgrade OS kernel across payment nodes".to_string(),
                risk: "Moderate".to_string(),
                change_type: "Normal".to_string(),
                fail_prob: 0.16,
                extra_p1: 1.0,
                extra_p2: 2.2,
                effort_hours: 5.0,
                approved: true,
            },
            ChangeItem {
                number: "CHG0030086".to_string(),
                short_description: "Core database index rebuild and vacuum".to_string(),
                risk: "Moderate".to_string(),
                change_type: "Normal".to_string(),
                fail_prob: 0.14,
                extra_p1: 0.8,
                extra_p2: 1.8,
                effort_hours: 4.5,
                approved: true,
            },
        ],
        trials,
        seed: 20261220,
    }
}

/// Run `input.trials` stochastic Monte Carlo trials simulating incident arrivals,
/// change-induced regressions, log-normal resolution times, and engineer queueing pressure.
pub fn run_monte_carlo(input: &SimulationInput) -> SimulationReport {
    let trials = input.trials.max(1);
    let mut rng = Mulberry32::new(input.seed);

    let approved: Vec<&ChangeItem> = input.changes.iter().filter(|c| c.approved).collect();
    let base_change_effort: f64 = approved.iter().map(|c| c.effort_hours).sum();
    let capacity_hours = (input.window_hours * (input.engineers.max(1) as f64) * 0.85).max(1.0);

    // Expected new random arrivals over the window scaled by window length
    let win_scale = (input.window_hours / 48.0).max(0.25);
    let base_p1_lambda = 1.2 * win_scale;
    let base_p2_lambda = 5.5 * win_scale;
    let base_p3_lambda = 11.0 * win_scale;

    let mut breach_counts: Vec<u32> = Vec::with_capacity(trials as usize);
    let mut total_breaches_sum: u64 = 0;
    let mut total_p1_breaches_sum: u64 = 0;
    let mut zero_p1_trials: u32 = 0;
    let mut any_breach_trials: u32 = 0;
    let mut overload_sum: f64 = 0.0;
    let mut max_breaches: u32 = 0;

    // Reusable frequency buckets up to 64+ breaches
    let mut freq = [0u32; 65];

    for _ in 0..trials {
        let mut p1_count = input.open_p1 + rng.next_poisson(base_p1_lambda);
        let mut p2_count = input.open_p2 + rng.next_poisson(base_p2_lambda);
        let p3_count = input.open_p3 + rng.next_poisson(base_p3_lambda);

        let mut extra_effort = base_change_effort;
        for chg in &approved {
            if rng.next_f64() < chg.fail_prob {
                p1_count += rng.next_poisson(chg.extra_p1);
                p2_count += rng.next_poisson(chg.extra_p2);
                extra_effort += chg.effort_hours * 1.6;
            }
        }

        // First pass: estimate total engineering demand to compute queueing pressure
        let est_demand = extra_effort
            + (p1_count as f64) * 3.1
            + (p2_count as f64) * 2.2
            + (p3_count as f64) * 1.1;

        let overload = (est_demand - capacity_hours).max(0.0);
        overload_sum += overload;
        let pressure = 1.0 + (overload / capacity_hours) * 1.35;

        let ln_pressure = pressure.ln();
        // Hoist ln(sla / pressure) out of the inner incident loops:
        // exp(mu + sigma * Z) * pressure > sla  <=>  Z > (ln(sla) - ln(pressure) - mu) / sigma
        let z_thresh_p1 = (input.p1_sla_hours.ln() - ln_pressure - 0.75) / 0.58;
        let z_thresh_p2 = (input.p2_sla_hours.ln() - ln_pressure - 1.48) / 0.52;
        let z_thresh_p3 = (input.p3_sla_hours.ln() - ln_pressure - 2.58) / 0.48;

        let mut p1_breaches = 0u32;
        let mut p2_breaches = 0u32;
        let mut p3_breaches = 0u32;

        for _ in 0..p1_count {
            if rng.next_normal() > z_thresh_p1 {
                p1_breaches += 1;
            }
        }
        for _ in 0..p2_count {
            if rng.next_normal() > z_thresh_p2 {
                p2_breaches += 1;
            }
        }
        for _ in 0..p3_count {
            if rng.next_normal() > z_thresh_p3 {
                p3_breaches += 1;
            }
        }

        let total_b = p1_breaches + p2_breaches + p3_breaches;
        breach_counts.push(total_b);
        total_breaches_sum += total_b as u64;
        total_p1_breaches_sum += p1_breaches as u64;
        if p1_breaches == 0 {
            zero_p1_trials += 1;
        }
        if total_b > 0 {
            any_breach_trials += 1;
        }
        if total_b > max_breaches {
            max_breaches = total_b;
        }
        let bucket = (total_b as usize).min(64);
        freq[bucket] += 1;
    }

    breach_counts.sort_unstable();
    let pct_val = |p: f64| -> u32 {
        let idx = (((trials as f64) * p).floor() as usize).min((trials - 1) as usize);
        breach_counts[idx]
    };

    let p50 = pct_val(0.50);
    let p90 = pct_val(0.90);
    let p95 = pct_val(0.95);
    let p99 = pct_val(0.99);

    let tf = trials as f64;
    let mean_breaches = (total_breaches_sum as f64) / tf;
    let mean_p1_breaches = (total_p1_breaches_sum as f64) / tf;
    let p_zero_p1 = ((zero_p1_trials as f64) / tf) * 100.0;
    let p_any = ((any_breach_trials as f64) / tf) * 100.0;
    let mean_overload = overload_sum / tf;

    let max_bucket = (max_breaches as usize).min(64);
    let mut histogram = Vec::with_capacity(max_bucket + 1);
    for b in 0..=max_bucket {
        let cnt = freq[b];
        if cnt > 0 || b <= (p99 as usize) {
            histogram.push(HistogramBucket {
                breaches: b as u32,
                count: cnt,
                pct: (((cnt as f64) / tf) * 1000.0).round() / 10.0,
            });
        }
    }

    let checksum = ((mean_breaches * 100.0)
        + (mean_p1_breaches * 100.0)
        + (p95 as f64)
        + (p99 as f64))
        .round()
        / 100.0;

    SimulationReport {
        trials,
        approved_changes: approved.len(),
        total_changes: input.changes.len(),
        p_zero_p1_breach: (p_zero_p1 * 10.0).round() / 10.0,
        p_any_breach: (p_any * 10.0).round() / 10.0,
        mean_breaches: (mean_breaches * 100.0).round() / 100.0,
        mean_p1_breaches: (mean_p1_breaches * 100.0).round() / 100.0,
        p50_breaches: p50,
        p90_breaches: p90,
        p95_breaches: p95,
        p99_breaches: p99,
        max_breaches,
        mean_overload_hours: (mean_overload * 10.0).round() / 10.0,
        histogram,
        checksum,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_monte_carlo_deterministic() {
        let input = default_simulation_input(5_000);
        let r1 = run_monte_carlo(&input);
        let r2 = run_monte_carlo(&input);
        assert_eq!(r1.checksum, r2.checksum);
        assert_eq!(r1.p95_breaches, r2.p95_breaches);
        assert!(r1.p99_breaches >= r1.p50_breaches);
    }

    #[test]
    fn test_more_engineers_reduces_breaches() {
        let mut low = default_simulation_input(5_000);
        low.engineers = 2;
        let mut high = default_simulation_input(5_000);
        high.engineers = 16;
        let r_low = run_monte_carlo(&low);
        let r_high = run_monte_carlo(&high);
        assert!(r_low.mean_breaches > r_high.mean_breaches);
    }
}
