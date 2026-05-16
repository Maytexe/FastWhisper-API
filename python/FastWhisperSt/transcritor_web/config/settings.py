"""Application settings and configuration."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "Audio Transcription API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # API
    api_prefix: str = "/api/v1"
    max_upload_size: int = 50 * 1024 * 1024  # 50MB
    
    # Whisper Model
    whisper_model_size: str = "base"  # tiny, base, small, medium, large
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    
    # File Upload
    upload_dir: Path = Path(__file__).resolve().parent.parent / "uploads"
    allowed_extensions: set = {".wav", ".mp3", ".mp4", ".m4a", ".flac", ".ogg"}
    
    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 10
    rate_limit_period: int = 60  # seconds
    
    # CORS
    cors_origins: list = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list = ["*"]
    cors_allow_headers: list = ["*"]
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
