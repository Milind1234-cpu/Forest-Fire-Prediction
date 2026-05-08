"""Mock responses for all 8 ML modules.

Each function returns a structurally valid dict that matches the API schema
defined in the design document.  The ``_mock=True`` flag lets callers detect
that the response is synthetic.
"""

from datetime import datetime, timedelta, date


def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"


# ---------------------------------------------------------------------------
# 1. Classification
# ---------------------------------------------------------------------------

def mock_classification() -> dict:
    return {
        "risk_level": "High",
        "confidence": 0.87,
        "model_predictions": {
            "random_forest": "High",
            "xgboost": "High",
            "svm": "Moderate",
            "logistic_regression": "High",
        },
        "model_accuracies": {
            "random_forest": 0.92,
            "xgboost": 0.94,
            "svm": 0.88,
            "logistic_regression": 0.85,
        },
        "confusion_matrix": [
            [45, 3, 1, 0, 0],
            [2, 40, 4, 1, 0],
            [1, 3, 38, 2, 1],
            [0, 1, 2, 35, 3],
            [0, 0, 1, 2, 30],
        ],
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 2. Clustering
# ---------------------------------------------------------------------------

def mock_clustering() -> dict:
    clusters = [
        {
            "cluster_id": i,
            "center": {
                "lat": round(36.5 + (i - 2) * 0.15, 4),
                "lon": round(-119.5 + (i - 2) * 0.12, 4),
            },
            "points": 20 + i * 5,
            "avg_brightness": 340 + i * 12,
            "risk_level": ["Low", "Moderate", "High", "High", "Extreme"][i],
        }
        for i in range(5)
    ]
    heatmap_data = [
        [round(0.1 * ((r + c) % 10), 2) for c in range(10)]
        for r in range(10)
    ]
    return {
        "clusters": clusters,
        "statistics": {
            "total_hotspots": 150,
            "high_risk_zones": 3,
            "moderate_risk_zones": 2,
        },
        "heatmap_data": heatmap_data,
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 3. Burn-area prediction
# ---------------------------------------------------------------------------

def mock_prediction() -> dict:
    return {
        "predicted_area": 45.3,
        "confidence_interval": [38.2, 52.4],
        "feature_importance": {
            "temperature": 0.25,
            "dmc": 0.22,
            "dc": 0.18,
            "wind_speed": 0.15,
            "ffmc": 0.12,
            "isi": 0.08,
            "humidity": 0.06,
            "rainfall": 0.04,
        },
        "mae": 12.5,
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 4. 7-day forecasting
# ---------------------------------------------------------------------------

def mock_forecast() -> dict:
    base_date = date.today()
    risk_scores = [65.0, 70.0, 68.0, 72.0, 75.0, 71.0, 69.0]
    forecasts = [
        {
            "date": (base_date + timedelta(days=i + 1)).isoformat(),
            "risk_score": risk_scores[i],
            "confidence_lower": round(risk_scores[i] - 7.0, 1),
            "confidence_upper": round(risk_scores[i] + 7.0, 1),
            "risk_level": "Moderate" if risk_scores[i] < 70 else "High",
        }
        for i in range(7)
    ]
    return {
        "forecasts": forecasts,
        "seasonal_trends": {
            "spring": 45.0,
            "summer": 75.0,
            "fall": 55.0,
            "winter": 25.0,
        },
        "trend_direction": "increasing",
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 5. Fire/smoke detection
# ---------------------------------------------------------------------------

def mock_detection() -> dict:
    return {
        "fire_detected": True,
        "smoke_detected": True,
        "confidence": 0.92,
        "detections": [
            {
                "type": "fire",
                "bbox": [120, 80, 250, 200],
                "confidence": 0.94,
            },
            {
                "type": "smoke",
                "bbox": [100, 50, 300, 180],
                "confidence": 0.89,
            },
        ],
        "processed_image_url": "/api/images/processed_mock.jpg",
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 6. GAN scenario generation
# ---------------------------------------------------------------------------

def mock_scenario() -> dict:
    return {
        "scenario": {
            "temperature": 42.5,
            "humidity": 12.0,
            "wind_speed": 35.0,
            "rainfall": 0.0,
            "fwi": 45.0,
        },
        "extreme_type": "high_temperature_low_humidity",
        "comparison": {
            "real_mean": {"temperature": 28.5, "humidity": 45.0},
            "generated_mean": {"temperature": 41.2, "humidity": 15.3},
        },
        "distribution_similarity": 0.88,
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 7. Policy document analysis
# ---------------------------------------------------------------------------

def mock_analysis() -> dict:
    return {
        "summary": (
            "This policy document outlines wildfire prevention strategies "
            "including fuel reduction zones, evacuation planning, and "
            "inter-agency resource coordination for the upcoming fire season."
        ),
        "entities": {
            "organizations": ["CAL FIRE", "USDA Forest Service"],
            "locations": ["California", "Sierra Nevada"],
            "dates": ["2024-01-01", "2024-12-31"],
            "regulations": ["AB 38", "SB 901"],
        },
        "compliance_checklist": [
            {"item": "Fuel reduction zones", "status": "mentioned"},
            {"item": "Evacuation plans", "status": "detailed"},
            {"item": "Resource allocation", "status": "not_mentioned"},
            {"item": "Inter-agency coordination", "status": "mentioned"},
            {"item": "Public notification procedures", "status": "detailed"},
        ],
        "document_length": 5420,
        "processing_time": 8.5,
        "timestamp": _now(),
        "_mock": True,
    }


# ---------------------------------------------------------------------------
# 8. Agent endpoints
# ---------------------------------------------------------------------------

def mock_alert_status() -> dict:
    return {
        "status": "active",
        "current_conditions": {
            "temperature": 35.0,
            "humidity": 25.0,
            "wind_speed": 20.0,
            "fwi": 32.0,
        },
        "thresholds": {
            "temperature": 30.0,
            "humidity": 30.0,
            "wind_speed": 15.0,
            "fwi": 25.0,
        },
        "alerts": [
            {
                "type": "high_temperature",
                "severity": "warning",
                "message": "Temperature exceeds threshold (35.0 °C > 30.0 °C)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=5)).isoformat() + "Z",
            },
            {
                "type": "low_humidity",
                "severity": "warning",
                "message": "Humidity below threshold (25.0 % < 30.0 %)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=4)).isoformat() + "Z",
            },
            {
                "type": "high_fwi",
                "severity": "critical",
                "message": "Fire Weather Index critical (32.0 > 25.0)",
                "timestamp": (datetime.utcnow() - timedelta(minutes=2)).isoformat() + "Z",
            },
        ],
        "timestamp": _now(),
        "_mock": True,
    }


def mock_drone_detections() -> dict:
    return {
        "detections": [
            {
                "frame_id": 1521,
                "timestamp": (datetime.utcnow() - timedelta(seconds=30)).isoformat() + "Z",
                "smoke_detected": True,
                "confidence": 0.91,
                "coordinates": {"lat": 36.502, "lon": -119.487},
            },
            {
                "frame_id": 1522,
                "timestamp": (datetime.utcnow() - timedelta(seconds=20)).isoformat() + "Z",
                "smoke_detected": True,
                "confidence": 0.88,
                "coordinates": {"lat": 36.505, "lon": -119.490},
            },
            {
                "frame_id": 1523,
                "timestamp": (datetime.utcnow() - timedelta(seconds=10)).isoformat() + "Z",
                "smoke_detected": True,
                "confidence": 0.93,
                "coordinates": {"lat": 36.508, "lon": -119.493},
            },
        ],
        "current_frame": "/api/images/sample_frame.jpg",
        "total_detections": 15,
        "timestamp": _now(),
        "_mock": True,
    }


def mock_strategy() -> dict:
    return {
        "recommendations": [
            {
                "priority": 1,
                "action": "Deploy fire crews to Zone A",
                "reason": "High-risk cluster detected with FWI > 30",
                "resources": ["3 fire crews", "2 helicopters"],
            },
            {
                "priority": 2,
                "action": "Establish containment line at northern perimeter",
                "reason": "Predicted fire spread direction based on wind data",
                "resources": ["Bulldozers", "Hand crews"],
            },
        ],
        "containment_zones": [
            {
                "zone_id": "A",
                "coordinates": [
                    [36.50, -119.50],
                    [36.52, -119.50],
                    [36.52, -119.48],
                    [36.50, -119.48],
                ],
            }
        ],
        "resource_allocation": {
            "fire_crews": 8,
            "helicopters": 3,
            "bulldozers": 2,
        },
        "simulated_spread": {
            "current_area": 100,
            "predicted_24h": 250,
            "predicted_48h": 450,
        },
        "timestamp": _now(),
        "_mock": True,
    }
