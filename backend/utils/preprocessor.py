import math
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from typing import Tuple, List, Dict, Any


def scale_features(
    df: pd.DataFrame, feature_cols: List[str]
) -> Tuple[np.ndarray, StandardScaler]:
    """Fit a StandardScaler on *feature_cols* and return (scaled_array, scaler)."""
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[feature_cols].values)
    return scaled, scaler


def encode_month_day(month: int, day: int) -> Dict[str, float]:
    """Return sin/cos cyclical encoding for month (1-12) and day (1-31)."""
    return {
        "month_sin": math.sin(2 * math.pi * month / 12),
        "month_cos": math.cos(2 * math.pi * month / 12),
        "day_sin": math.sin(2 * math.pi * day / 31),
        "day_cos": math.cos(2 * math.pi * day / 31),
    }


def build_lstm_sequences(
    df: pd.DataFrame,
    feature_cols: List[str],
    target_col: str,
    seq_len: int = 30,
) -> Tuple[np.ndarray, np.ndarray]:
    """Build sliding-window sequences for LSTM training.

    Returns:
        X: shape (n_samples, seq_len, n_features)
        y: shape (n_samples,)
    """
    data = df[feature_cols].values
    targets = df[target_col].values

    X, y = [], []
    for i in range(len(data) - seq_len):
        X.append(data[i : i + seq_len])
        y.append(targets[i + seq_len])

    return np.array(X), np.array(y)


def preprocess_classification_input(input_dict: Dict[str, Any]) -> np.ndarray:
    """Convert a classification request dict to a fixed-length numpy array.

    Feature order:
        temperature, humidity, wind_speed, rainfall, fwi,
        month, day, ffmc, dmc, dc, isi, bui
    Missing keys default to 0.0.
    """
    keys = [
        "temperature", "humidity", "wind_speed", "rainfall", "fwi",
        "month", "day", "ffmc", "dmc", "dc", "isi", "bui",
    ]
    values = [float(input_dict.get(k, 0.0)) for k in keys]
    return np.array(values, dtype=np.float64).reshape(1, -1)
