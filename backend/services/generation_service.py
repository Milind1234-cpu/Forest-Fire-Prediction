"""Generation service — CTGAN synthetic extreme scenario generation."""

import json
import logging
from datetime import datetime

import numpy as np

from database import get_db_connection
from services.mock_service import mock_scenario
from services.model_manager import model_manager
from utils.data_loader import load_algerian_fires

logger = logging.getLogger(__name__)

_SCENARIO_COLS = ["temperature", "humidity", "wind_speed", "rainfall", "fwi"]

# Fallback distribution stats for extreme fire scenarios
_DIST_STATS = {
    "temperature": {"mean": 36.0, "std": 5.0, "min": 28.0, "max": 45.0},
    "humidity":    {"mean": 18.0, "std": 8.0, "min": 5.0,  "max": 35.0},
    "wind_speed":  {"mean": 22.0, "std": 8.0, "min": 10.0, "max": 40.0},
    "rainfall":    {"mean": 0.1,  "std": 0.3, "min": 0.0,  "max": 2.0},
    "fwi":         {"mean": 42.0, "std": 10.0,"min": 30.0, "max": 60.0},
}


def _classify_extreme(scenario: dict) -> str:
    temp = scenario.get("temperature", 0)
    hum  = scenario.get("humidity", 100)
    wind = scenario.get("wind_speed", 0)
    fwi  = scenario.get("fwi", 0)
    rain = scenario.get("rainfall", 0)

    # Score each extreme type
    scores = {
        "high_temperature_low_humidity": (temp - 35) / 10 + (20 - hum) / 10,
        "high_wind":                     (wind - 20) / 10,
        "extreme_fwi":                   (fwi - 35) / 10,
        "drought_conditions":            (rain < 0.5) * 2 + (hum < 25) * 1,
        "general_extreme":               0.1,
    }
    return max(scores, key=scores.get)


def _generate_extreme_from_distribution(bundle=None) -> dict:
    """Generate an extreme scenario from empirical or fallback distribution."""
    # Use time-based seed for variation between calls
    import time
    rng = np.random.default_rng(int(time.time() * 1000) % 2**32)
    scenario = {}

    if bundle and isinstance(bundle, dict) and bundle.get("type") in ("mock_ctgan", "empirical_ctgan"):
        means = bundle.get("means", {})
        stds  = bundle.get("stds", {})
        mins  = bundle.get("mins", {})
        maxs  = bundle.get("maxs", {})
        # Randomly choose which extreme dimension to emphasize
        extreme_dim = rng.choice(["temperature", "humidity", "wind_speed", "fwi"])
        for col in bundle.get("feature_names", _SCENARIO_COLS):
            mean = means.get(col, _DIST_STATS.get(col, {}).get("mean", 30.0))
            std  = max(stds.get(col, _DIST_STATS.get(col, {}).get("std", 5.0)), 1.0)
            lo   = mins.get(col, _DIST_STATS.get(col, {}).get("min", 0.0))
            hi   = maxs.get(col, _DIST_STATS.get(col, {}).get("max", 100.0))
            # Emphasize the chosen extreme dimension
            shift = 2.0 if col == extreme_dim else rng.uniform(0.5, 1.5)
            val = rng.normal(mean + shift * std, std)
            scenario[col] = round(float(np.clip(val, lo, hi)), 2)
    else:
        # Randomly choose an extreme scenario type
        extreme_type = rng.choice(["hot_dry", "high_wind", "drought", "combined"])
        for col, stats in _DIST_STATS.items():
            if extreme_type == "hot_dry":
                shift = 2.0 if col in ("temperature",) else (-1.5 if col == "humidity" else 0.5)
            elif extreme_type == "high_wind":
                shift = 2.5 if col == "wind_speed" else 0.5
            elif extreme_type == "drought":
                shift = 1.5 if col == "fwi" else (-2.0 if col in ("humidity", "rainfall") else 0.5)
            else:
                shift = rng.uniform(1.0, 2.0)
            val = rng.normal(stats["mean"] + shift * stats["std"], stats["std"])
            scenario[col] = round(float(np.clip(val, stats["min"], stats["max"])), 2)

    return scenario


def _compute_similarity(scenario: dict, real_mean: dict, real_std: dict, cols: list) -> float:
    """Compute distribution similarity (0-1) between generated and real data."""
    if not cols:
        return 0.75
    deviations = []
    for col in cols:
        r_std = real_std.get(col, 1.0) or 1.0
        r_mean = real_mean.get(col, 0.0)
        g_val = scenario.get(col, 0.0)
        deviations.append(abs(g_val - r_mean) / (r_std * 3.0))
    return round(float(np.clip(1.0 - np.mean(deviations), 0.0, 1.0)), 3)


def generate() -> dict:
    """Generate a synthetic extreme fire scenario."""
    try:
        # Get CTGAN bundle (may be real CTGAN or empirical dict)
        ctgan_bundle = None
        if model_manager.is_available("ctgan_model"):
            ctgan_bundle = model_manager.get_model("ctgan_model")

        # Try real CTGAN first
        scenario = None
        if ctgan_bundle is not None and not isinstance(ctgan_bundle, dict):
            try:
                sample_df = ctgan_bundle.sample(1)
                row = sample_df.iloc[0]
                scenario = {col: round(float(row[col]), 2)
                            for col in _SCENARIO_COLS if col in row}
            except Exception as exc:
                logger.warning("CTGAN sample failed: %s", exc)

        # Fall back to empirical/distribution generation
        if not scenario:
            scenario = _generate_extreme_from_distribution(ctgan_bundle)

        # Load real data for comparison
        df = load_algerian_fires()
        available_cols = [c for c in _SCENARIO_COLS if c in df.columns]

        if available_cols:
            real_mean = {col: round(float(df[col].mean()), 2) for col in available_cols}
            real_std  = {col: float(df[col].std()) for col in available_cols}
            gen_mean  = {col: scenario.get(col, 0.0) for col in available_cols}
        else:
            real_mean = {"temperature": 28.5, "humidity": 45.0, "fwi": 20.0}
            real_std  = {"temperature": 8.0,  "humidity": 20.0, "fwi": 12.0}
            gen_mean  = {k: scenario.get(k, 0.0) for k in real_mean}
            available_cols = list(real_mean.keys())

        extreme_type = _classify_extreme(scenario)
        distribution_similarity = _compute_similarity(scenario, real_mean, real_std, available_cols)

        result = {
            "scenario": scenario,
            "extreme_type": extreme_type,
            "comparison": {
                "real_mean": real_mean,
                "generated_mean": gen_mean,
            },
            "distribution_similarity": distribution_similarity,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

        _save_scenario(result)
        return result

    except Exception as exc:
        logger.error("Generation failed: %s", exc, exc_info=True)
        return mock_scenario()


def _save_scenario(result: dict):
    try:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO scenarios (scenario_data, extreme_type) VALUES (?, ?)",
                (json.dumps(result["scenario"]), result["extreme_type"]),
            )
    except Exception as exc:
        logger.error("Failed to save scenario: %s", exc)
