"""Validation utilities for file uploads and inputs."""
from pathlib import Path
from typing import Optional
from fastapi import UploadFile
from ..config import get_settings
from ..exceptions import InvalidFileFormatException, FileTooLargeException


async def validate_audio_file(file: UploadFile) -> None:
    """
    Validate uploaded audio file.
    
    Args:
        file: Uploaded file object
        
    Raises:
        InvalidFileFormatException: If file format is not supported
        FileTooLargeException: If file size exceeds limit
    """
    settings = get_settings()
    
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.allowed_extensions:
        raise InvalidFileFormatException(
            message=f"File format '{file_ext}' is not supported",
            detail=f"Allowed formats: {', '.join(settings.allowed_extensions)}"
        )
    
    # Validate file size
    file.file.seek(0, 2)  # Move to end of file
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.max_upload_size:
        max_size_mb = settings.max_upload_size / (1024 * 1024)
        file_size_mb = file_size / (1024 * 1024)
        raise FileTooLargeException(
            message=f"File size ({file_size_mb:.2f}MB) exceeds maximum allowed size",
            detail=f"Maximum file size: {max_size_mb:.2f}MB"
        )
    
    # Validate content type
    if file.content_type and not file.content_type.startswith('audio/'):
        if file.content_type not in ['video/mp4', 'application/octet-stream']:
            raise InvalidFileFormatException(
                message="Invalid content type",
                detail=f"Expected audio file, got: {file.content_type}"
            )


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = Path(filename).name
    
    # Remove or replace dangerous characters
    dangerous_chars = ['..', '/', '\\', '\0']
    for char in dangerous_chars:
        filename = filename.replace(char, '_')
    
    return filename
