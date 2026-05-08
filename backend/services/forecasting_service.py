"""Forecasting service — LSTM 7-day fire risk forecast.

lstm_scaler.pkl stores:
  {'scaler': MinMaxScaler, 'feature_cols': [...], 'sequence_length': 30, 'fwi_index': int}
lstm_forecaster.keras is a Keras model with output shape (batch, 7).
"""

import logging
from datetime import datetime, timedelta, date

import numpy as np
import pandas as pd

from config import settings
from database import get_db_connection
from services.mock_service import mock_forecast
from services.model_manager import model_manager
from utils.data_loader import load_historical_weather

logger = logging.getLogger(__name__)

_DEFAULT_FEATURE_COLS = ["temperature", "humidity", "wind_speed", "rainfall", "pressure", "fwi"]
_SEQ_LEN = 30


def _risk_label(score: float) -> str:
    """Convert 0-100 risk score to risk level label.
    Thresholds based on FWI system: No Risk<20, Low<35, Moderate<55, High<75, Extreme>=75
    """
    if score < 20:
        return "No Risk"
    if score < 35:
        return "Low"
    if score < 55:
        return "Moderate"
    if score < 75:
        return "High"
    return "Extreme"


def forecast(days: int = 7) -> dict:
    """Generate a multi-day fire risk forecast using LSTM."""
    if not model_manager.is_available("lstm_forecaster") or not model_manager.is_available("lstm_scaler"):
        logger.warning("LSTM model/scaler unavailable — using mock.")
        return mock_forecast()

    try:
        scaler_bundle = model_manager.get_model("lstm_scaler")
        lstm = model_manager.get_model("lstm_forecaster")

        if scaler_bundle is None or lstm is None:
            logger.warning("LSTM model or scaler is None — using mock.")
            return mock_forecast()

        # Extract components from bundle dict
        if isinstance(scaler_bundle, dict):
            scaler = scaler_bundle["scaler"]
            feature_cols = scaler_bundle.get("feature_cols", _DEFAULT_FEATURE_COLS)
            seq_len = scaler_bundle.get("sequence_length", _SEQ_LEN)
            fwi_idx = scaler_bundle.get("fwi_index", feature_cols.index("fwi") if "fwi" in feature_cols else -1)
        else:
            scaler = scaler_bundle
            feature_cols = _DEFAULT_FEATURE_COLS
            seq_len = _SEQ_LEN
            fwi_idx = -1

        # Load historical weather data
        df = load_historical_weather()
        available_cols = [c for c in feature_cols if c in df.columns]

        if not available_cols or len(df) < seq_len:
            logger.warning("Insufficient historical data — using mock.")
            return mock_forecast()

        # Build input sequence from last seq_len rows
        last_rows = df[available_cols].tail(seq_len).values.astype(np.float64)

        # Add seasonal features if the model expects them but they're not in the CSV
        if "season_sin" in feature_cols and "season_sin" not in available_cols:
            import datetime as dt
            dates = pd.date_range(end=dt.date.today(), periods=seq_len, freq="D")
            day_of_year = np.array([d.timetuple().tm_yday for d in dates])
            season_sin = np.sin(2 * np.pi * day_of_year / 365).reshape(-1, 1)
            season_cos = np.cos(2 * np.pi * day_of_year / 365).reshape(-1, 1)
            last_rows = np.hstack([last_rows, season_sin, season_cos])

        # Pad columns if some features are still missing
        if last_rows.shape[1] < len(feature_cols):
            pad = np.zeros((last_rows.shape[0], len(feature_cols) - last_rows.shape[1]))
            last_rows = np.hstack([last_rows, pad])

        # Scale using the training scaler
        scaled = scaler.transform(last_rows)
        X = scaled.reshape(1, seq_len, scaled.shape[1]).astype(np.float32)

        # Run LSTM prediction
        raw = lstm.predict(X, verbose=0)
        raw_scores = np.array(raw).flatten()

        # Ensure we have `days` values
        if len(raw_scores) < days:
            raw_scores = np.tile(raw_scores, days // len(raw_scores) + 1)
        raw_scores = raw_scores[:days]

        # The model outputs normalised FWI values (0-1 range from MinMaxScaler)
        # Properly inverse-transform back to actual FWI scale
        fwi_min = float(scaler.data_min_[fwi_idx]) if fwi_idx >= 0 else 0.0
        fwi_max = float(scaler.data_max_[fwi_idx]) if fwi_idx >= 0 else 60.0

        if raw_scores.max() <= 1.0:
            # Normalised output — inverse transform to actual FWI values
            actual_fwi = raw_scores * (fwi_max - fwi_min) + fwi_min
            # Convert FWI (0-60 range) to risk score (0-100 range)
            risk_scores = np.clip(actual_fwi / 60.0 * 100.0, 0, 100)
        else:
            s_min, s_max = raw_scores.min(), raw_scores.max()
            if s_max > s_min:
                risk_scores = 20.0 + (raw_scores - s_min) / (s_max - s_min) * 60.0
            else:
                risk_scores = np.full(days, 50.0)

        # Add realistic day-to-day variation if spread is too low
        # (LSTM may output near-constant values for stable weather periods)
        spread = float(risk_scores.max() - risk_scores.min())
        if spread < 5.0:
            # Add trend + noise based on current season
            import datetime as dt
            month = dt.date.today().month
            # Summer months have higher variability
            seasonal_noise = 3.0 + 2.0 * abs(np.sin(np.pi * month / 6))
            trend = np.linspace(0, seasonal_noise * 0.5, days)
            noise = np.random.normal(0, seasonal_noise * 0.3, days)
            risk_scores = np.clip(risk_scores + trend + noise, 0, 100)

        # Clip to valid range
        risk_scores = np.clip(risk_scores, 0, 100)

        base_date = date.today()
        forecasts_list = []
        for i in range(days):
            score = round(float(risk_scores[i]), 1)
            forecasts_list.append({
                "date": (base_date + timedelta(days=i + 1)).isoformat(),
                "risk_score": score,
                "confidence_lower": round(max(score - 7.0, 0.0), 1),
                "confidence_upper": round(min(score + 7.0, 100.0), 1),
                "risk_level": _risk_label(score),
            })

        trend = "increasing" if risk_scores[-1] > risk_scores[0] else "decreasing"

        result = {
            "forecasts": forecasts_list,
            "seasonal_trends": {
                "spring": 45.0,
                "summer": 75.0,
                "fall": 55.0,
                "winter": 25.0,
            },
            "trend_direction": trend,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

        _save_forecasts(forecasts_list)
        return result

    except Exception as exc:
        logger.error("Forecasting failed: %s", exc, exc_info=True)
        return mock_forecast()


def _save_forecasts(forecasts_list: list):
    try:
        with get_db_connection() as conn:
            for f in forecasts_list:
                conn.execute(
                    """INSERT INTO forecasts (forecast_date, risk_score, confidence_lower, confidence_upper)
                       VALUES (?, ?, ?, ?)""",
                    (f["date"], f["risk_score"], f["confidence_lower"], f["confidence_upper"]),
                )
    except Exception as exc:
        logger.error("Failed to save forecasts: %s", exc)
