"""Repository for file operations."""
from pathlib import Path
from typing import Optional
from ..config import get_settings
from ..utils import get_logger


logger = get_logger(__name__)


def get_uploaded_file(filename: str) -> Optional[Path]:
    """
    Retrieve an uploaded file from the uploads directory.

    Args:
        filename: Name of the file to retrieve

    Returns:
        Path object if file exists, None otherwise
    """
    settings = get_settings()
    file_path = settings.upload_dir / filename

    if file_path.exists() and file_path.is_file():
        logger.debug(f"File found: {file_path}")
        return file_path

    logger.warning(f"File not found: {file_path}")
    return None


def delete_file(file_path: Path) -> bool:
    """
    Delete a file from the filesystem.

    Args:
        file_path: Path to the file to delete

    Returns:
        True if file was deleted, False otherwise
    """
    try:
        if file_path.exists() and file_path.is_file():
            file_path.unlink()
            logger.info(f"File deleted: {file_path}")
            return True
        return False
    except Exception as e:
        logger.error(f"Failed to delete file {file_path}: {str(e)}")
        return False
