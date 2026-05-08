from pydantic import field_validator
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Server
    host: str = "127.0.0.1"
    port: int = 8000

    # CORS
    cors_origins: List[str] = ["http://localhost:5173"]

    # Database
    database_path: str = "../database/forest_fire.db"

    # File upload limits (bytes)
    max_image_size: int = 10 * 1024 * 1024   # 10 MB
    max_document_size: int = 10 * 1024 * 1024  # 10 MB
    allowed_image_types: List[str] = ["image/jpeg", "image/png"]
    allowed_document_types: List[str] = ["application/pdf", "text/plain"]

    # Fire risk thresholds
    threshold_temperature: float = 30.0    # °C
    threshold_humidity: float = 30.0       # %
    threshold_wind_speed: float = 15.0     # m/s
    threshold_fwi: float = 25.0            # Fire Weather Index

    # Risk level FWI boundaries
    fwi_low: float = 5.0
    fwi_moderate: float = 15.0
    fwi_high: float = 25.0
    fwi_extreme: float = 40.0

    # Model paths
    models_dir: str = "models"
    data_dir: str = "data"
    logs_dir: str = "logs"

    # Agent polling intervals (seconds)
    alert_agent_interval: int = 60
    drone_agent_interval: int = 5
    strategy_agent_interval: int = 300

    # HuggingFace model names
    summarization_model: str = "facebook/bart-large-cnn"
    ner_model: str = "dslim/bert-base-NER"
    ner_confidence_threshold: float = 0.8

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/error.log"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
