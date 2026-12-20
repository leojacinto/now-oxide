use montecarlo_core::{default_simulation_input, run_monte_carlo, SimulationInput};
use wasm_bindgen::prelude::*;

/// Return the default change-window simulation input as JSON.
#[wasm_bindgen]
pub fn default_input_json(trials: u32) -> String {
    let input = default_simulation_input(trials);
    serde_json::to_string(&input).unwrap_or_else(|_| "{}".to_string())
}

/// Run Monte Carlo Change & SLA Impact Analysis on a JSON SimulationInput.
#[wasm_bindgen]
pub fn run_monte_carlo_json(input_json: &str) -> Result<String, JsValue> {
    let input: SimulationInput = serde_json::from_str(input_json)
        .map_err(|e| JsValue::from_str(&format!("Invalid SimulationInput JSON: {e}")))?;
    let report = run_monte_carlo(&input);
    serde_json::to_string(&report)
        .map_err(|e| JsValue::from_str(&format!("Serialization error: {e}")))
}

/// Run a self-contained Monte Carlo benchmark directly in WASM linear memory
/// (zero JSON input parsing overhead).
#[wasm_bindgen]
pub fn run_benchmark_native_json(trials: u32, engineers: u32) -> Result<String, JsValue> {
    let mut input = default_simulation_input(trials);
    input.engineers = engineers;
    let report = run_monte_carlo(&input);
    serde_json::to_string(&report)
        .map_err(|e| JsValue::from_str(&format!("Serialization error: {e}")))
}
