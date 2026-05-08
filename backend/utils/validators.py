from typing import Any, Dict

# ---------------------------------------------------------------------------
# Allowed MIME types and size limits
# ---------------------------------------------------------------------------
_ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png"}
_ALLOWED_DOCUMENT_TYPES = {"application/pdf", "text/plain"}
_MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ---------------------------------------------------------------------------
# Classification input
# ---------------------------------------------------------------------------
_CLASSIFICATION_FIELDS = {
    "temperature": (-50.0, 60.0),
    "humidity": (0.0, 100.0),
    "wind_speed": (0.0, 200.0),
    "rainfall": (0.0, 500.0),
    "fwi": (0.0, 100.0),
}


def validate_classification_input(data: Dict[str, Any]) -> None:
    """Validate classification request fields.

    Raises:
        ValueError: with a descriptive message on the first failing check.
    """
    required = list(_CLASSIFICATION_FIELDS.keys())
    for field in required:
        if field not in data:
            raise ValueError(f"Missing required field: '{field}'")

    for field, (lo, hi) in _CLASSIFICATION_FIELDS.items():
        value = data[field]
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Field '{field}' must be a number, got {value!r}")
        if not (lo <= value <= hi):
            raise ValueError(
                f"Field '{field}' must be between {lo} and {hi}, got {value}"
            )


# ---------------------------------------------------------------------------
# Prediction input
# ---------------------------------------------------------------------------
_PREDICTION_FIELDS = [
    "temperature", "humidity", "wind_speed", "rainfall",
    "ffmc", "dmc", "dc", "isi",
]


def validate_prediction_input(data: Dict[str, Any]) -> None:
    """Validate burn-area prediction request fields.

    Raises:
        ValueError: with a descriptive message on the first failing check.
    """
    for field in _PREDICTION_FIELDS:
        if field not in data:
            raise ValueError(f"Missing required field: '{field}'")
        try:
            float(data[field])
        except (TypeError, ValueError):
            raise ValueError(f"Field '{field}' must be a number, got {data[field]!r}")


# ---------------------------------------------------------------------------
# File validators
# ---------------------------------------------------------------------------

def validate_image_file(content_type: str, size: int) -> None:
    """Validate an uploaded image file.

    Raises:
        ValueError: if the MIME type is not jpeg/png or the file exceeds 10 MB.
    """
    if content_type not in _ALLOWED_IMAGE_TYPES:
        raise ValueError(
            f"Invalid image type '{content_type}'. "
            f"Allowed types: {sorted(_ALLOWED_IMAGE_TYPES)}"
        )
    if size > _MAX_FILE_SIZE:
        raise ValueError(
            f"Image file size {size} bytes exceeds the 10 MB limit."
        )


def validate_document_file(content_type: str, size: int) -> None:
    """Validate an uploaded document file.

    Raises:
        ValueError: if the MIME type is not pdf/plain or the file exceeds 10 MB.
    """
    if content_type not in _ALLOWED_DOCUMENT_TYPES:
        raise ValueError(
            f"Invalid document type '{content_type}'. "
            f"Allowed types: {sorted(_ALLOWED_DOCUMENT_TYPES)}"
        )
    if size > _MAX_FILE_SIZE:
        raise ValueError(
            f"Document file size {size} bytes exceeds the 10 MB limit."
        )
