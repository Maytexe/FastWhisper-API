"""Pytest configuration and fixtures."""
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from ..config import Settings, get_settings


@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        debug=True,
        upload_dir=Path("test_uploads"),
        max_upload_size=10 * 1024 * 1024,  # 10MB for tests
        whisper_model_size="tiny",  # Use tiny model for faster tests
    )


@pytest.fixture
def client(test_settings, monkeypatch):
    """Create test client with test settings."""
    # Override settings
    monkeypatch.setattr("transcritor_web.config.get_settings", lambda: test_settings)

    from main import app
    return TestClient(app)


@pytest.fixture
def sample_audio_path():
    """Path to sample audio file for testing."""
    return Path(__file__).parent / "fixtures" / "sample_audio.wav"


@pytest.fixture
def cleanup_uploads():
    """Cleanup test uploads after tests."""
    yield
    test_upload_dir = Path("test_uploads")
    if test_upload_dir.exists():
        import shutil
        shutil.rmtree(test_upload_dir)
