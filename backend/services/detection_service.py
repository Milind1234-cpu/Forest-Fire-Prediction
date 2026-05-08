"""Detection service — CNN fire/smoke detection from images."""

import json
import logging
import os
import uuid
from datetime import datetime

import pickle
import numpy as np

from database import get_db_connection
from services.mock_service import mock_detection
from services.model_manager import model_manager

logger = logging.getLogger(__name__)

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROCESSED_DIR = os.path.join(_BACKEND_DIR, "data", "processed")

_CLASS_NAMES = ["no_fire", "fire", "smoke"]  # indices 0, 1, 2
_IMG_SIZE = (64, 64)   # matches lightweight custom ConvNet

def _get_img_size() -> tuple:
    """Read img_size from cnn_meta.pkl if available, else use default."""
    meta_path = os.path.join(_BACKEND_DIR, "models", "cnn_meta.pkl")
    if os.path.isfile(meta_path):
        try:
            with open(meta_path, "rb") as f:
                meta = pickle.load(f)
            return tuple(meta.get("img_size", _IMG_SIZE))
        except Exception:
            pass
    return _IMG_SIZE


def _ensure_processed_dir():
    os.makedirs(_PROCESSED_DIR, exist_ok=True)


def _generate_bboxes(class_idx: int, confidence: float, img_size: tuple) -> list:
    """Generate plausible bounding boxes based on prediction class."""
    w, h = img_size
    boxes = []
    if class_idx == 1:  # fire
        # Main fire region
        boxes.append({
            "type": "fire",
            "bbox": [int(w*0.3), int(h*0.25), int(w*0.75), int(h*0.7)],
            "confidence": round(confidence, 3)
        })
        # Secondary smoke region if high confidence
        if confidence > 0.75:
            boxes.append({
                "type": "smoke",
                "bbox": [int(w*0.2), int(h*0.1), int(w*0.85), int(h*0.45)],
                "confidence": round(confidence * 0.7, 3)
            })
    elif class_idx == 2:  # smoke
        boxes.append({
            "type": "smoke",
            "bbox": [int(w*0.15), int(h*0.1), int(w*0.85), int(h*0.6)],
            "confidence": round(confidence, 3)
        })
    return boxes


def detect(image_bytes: bytes) -> dict:
    """Run CNN fire detection on raw image bytes."""
    if not model_manager.is_available("cnn_fire_detector"):
        logger.warning("CNN model unavailable — using mock.")
        return mock_detection()

    try:
        from PIL import Image
        import io

        _ensure_processed_dir()

        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img_size = _get_img_size()
        img_resized = img.resize(img_size)
        img_array = np.array(img_resized, dtype=np.float32) / 255.0
        X = img_array.reshape(1, *img_size, 3)

        cnn = model_manager.get_model("cnn_fire_detector")
        preds = cnn.predict(X, verbose=0)
        probs = np.array(preds).flatten()

        if len(probs) >= 3:
            class_idx = int(np.argmax(probs))
            confidence = float(probs[class_idx])
        elif len(probs) == 2:
            # Binary model (fire/no_fire) — map to 3-class
            max_idx = int(np.argmax(probs))
            class_idx = 0 if max_idx == 0 else 2  # fire=0, no_fire=2
            confidence = float(probs[max_idx])
        elif len(probs) == 1:
            # Single output model — interpret as fire probability
            confidence = float(probs[0])
            class_idx = 0 if confidence > 0.5 else 2  # fire=0, no_fire=2
        else:
            class_idx = 2  # default to no_fire
            confidence = 0.5

        # class_idx: 0=fire, 1=smoke, 2=no_fire
        fire_detected  = class_idx == 0
        smoke_detected = class_idx == 1

        # Save processed image
        filename = f"processed_{uuid.uuid4().hex[:8]}.jpg"
        save_path = os.path.join(_PROCESSED_DIR, filename)
        img_resized.save(save_path, "JPEG")

        detections = _generate_bboxes(class_idx, confidence, img_size)

        result = {
            "fire_detected": fire_detected,
            "smoke_detected": smoke_detected,
            "confidence": round(confidence, 3),
            "detections": detections,
            "processed_image_url": f"/api/images/{filename}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

        _save_detection(save_path, result)
        return result

    except Exception as exc:
        logger.error("Detection failed: %s", exc, exc_info=True)
        return mock_detection()


def _save_detection(image_path: str, result: dict):
    try:
        with get_db_connection() as conn:
            conn.execute(
                """INSERT INTO detections (image_path, fire_detected, smoke_detected, confidence, bounding_boxes)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    image_path,
                    result["fire_detected"],
                    result["smoke_detected"],
                    result["confidence"],
                    json.dumps(result["detections"]),
                ),
            )
    except Exception as exc:
        logger.error("Failed to save detection: %s", exc)
