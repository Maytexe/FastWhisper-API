"""Tests for API endpoints."""
import pytest
from io import BytesIO
from fastapi import status


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "service" in data


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_redirects_to_docs(self, client):
        """Test that root redirects to documentation."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == status.HTTP_307_TEMPORARY_REDIRECT
        assert response.headers["location"] == "/docs"


class TestUploadEndpoint:
    """Tests for file upload endpoint."""

    def test_upload_valid_audio_file(self, client, cleanup_uploads):
        """Test uploading a valid audio file."""
        # Create dummy WAV file
        audio_content = b"RIFF" + b"\x00" * 100  # Minimal WAV header
        files = {
            "file": ("test.wav", BytesIO(audio_content), "audio/wav")
        }

        response = client.post("/api/v1/transcription/upload", files=files)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["filename"] == "test.wav"
        assert data["size"] > 0
        assert data["message"] == "File uploaded successfully"

    def test_upload_invalid_file_format(self, client):
        """Test uploading file with invalid format."""
        text_content = b"This is not an audio file"
        files = {
            "file": ("test.txt", BytesIO(text_content), "text/plain")
        }

        response = client.post("/api/v1/transcription/upload", files=files)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "error" in data["detail"]
        assert data["detail"]["error"] == "InvalidFileFormat"

    def test_upload_without_file(self, client):
        """Test upload endpoint without file."""
        response = client.post("/api/v1/transcription/upload")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestTranscribeEndpoint:
    """Tests for transcription endpoint."""

    def test_transcribe_nonexistent_file(self, client):
        """Test transcribing a file that doesn't exist."""
        response = client.post("/api/v1/transcription/transcribe/nonexistent.wav")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "error" in data["detail"]
        assert data["detail"]["error"] == "FileNotFound"
