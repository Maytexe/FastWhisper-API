"""Tests for validation utilities."""
import pytest
from io import BytesIO
from fastapi import UploadFile
from ..utils.validators import sanitize_filename, validate_audio_file
from ..exceptions import InvalidFileFormatException, FileTooLargeException


class TestSanitizeFilename:
    """Tests for sanitize_filename function."""

    def test_sanitize_basic_filename(self):
        """Test sanitizing a basic filename."""
        result = sanitize_filename("test.wav")
        assert result == "test.wav"

    def test_sanitize_path_traversal(self):
        """Test sanitizing filename with path traversal."""
        result = sanitize_filename("../../../etc/passwd")
        assert ".." not in result
        assert "/" not in result

    def test_sanitize_backslash(self):
        """Test sanitizing filename with backslash."""
        result = sanitize_filename("path\\to\\file.wav")
        assert "\\" not in result

    def test_sanitize_null_byte(self):
        """Test sanitizing filename with null byte."""
        result = sanitize_filename("file\0.wav")
        assert "\0" not in result


@pytest.mark.asyncio
class TestValidateAudioFile:
    """Tests for validate_audio_file function."""

    async def test_valid_wav_file(self):
        """Test validating a valid WAV file."""
        content = b"dummy audio content"
        file = UploadFile(
            filename="test.wav",
            file=BytesIO(content),
            content_type="audio/wav"
        )

        # Should not raise exception
        await validate_audio_file(file)

    async def test_invalid_extension(self):
        """Test validating file with invalid extension."""
        content = b"dummy content"
        file = UploadFile(
            filename="test.txt",
            file=BytesIO(content),
            content_type="text/plain"
        )

        with pytest.raises(InvalidFileFormatException):
            await validate_audio_file(file)

    async def test_file_too_large(self, monkeypatch):
        """Test validating file that exceeds size limit."""
        # Create large content
        large_content = b"x" * (60 * 1024 * 1024)  # 60MB

        file = UploadFile(
            filename="large.wav",
            file=BytesIO(large_content),
            content_type="audio/wav"
        )

        with pytest.raises(FileTooLargeException):
            await validate_audio_file(file)

    async def test_valid_mp3_file(self):
        """Test validating a valid MP3 file."""
        content = b"dummy audio content"
        file = UploadFile(
            filename="test.mp3",
            file=BytesIO(content),
            content_type="audio/mpeg"
        )

        # Should not raise exception
        await validate_audio_file(file)
