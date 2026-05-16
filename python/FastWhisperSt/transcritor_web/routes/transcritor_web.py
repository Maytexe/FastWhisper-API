"""API routes for audio transcription."""
import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse

from ..config import get_settings
from ..schemas import UploadResponse, TranscriptionResponse, ErrorResponse
from ..service import WhisperTranscriptor
from ..repository import get_uploaded_file, delete_file
from ..utils import validate_audio_file, sanitize_filename, get_logger
from ..exceptions import (
    TranscriptionException,
    InvalidFileFormatException,
    FileTooLargeException,
    FileProcessingException
)


router = APIRouter(prefix="/transcription", tags=["transcription"])
logger = get_logger(__name__)

# Initialize transcriptor as singleton
_transcriptor = None


def get_transcriptor() -> WhisperTranscriptor:
    """Get or create transcriptor instance."""
    global _transcriptor
    if _transcriptor is None:
        _transcriptor = WhisperTranscriptor()
    return _transcriptor


@router.post(
    "/upload",
    response_model=UploadResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Upload audio file",
    description="Upload an audio file for transcription. Supported formats: WAV, MP3, MP4, M4A, FLAC, OGG"
)
async def upload_audio(file: UploadFile = File(..., description="Audio file to upload")):
    """Upload an audio file to the server."""
    try:
        settings = get_settings()

        # Validate file
        await validate_audio_file(file)

        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        file_path = settings.upload_dir / safe_filename

        # Ensure upload directory exists
        settings.upload_dir.mkdir(exist_ok=True)

        # Save file
        try:
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            file_size = file_path.stat().st_size
            logger.info(f"File uploaded successfully: {safe_filename} ({file_size} bytes)")

            return UploadResponse(
                filename=safe_filename,
                size=file_size,
                content_type=file.content_type or "application/octet-stream",
                message="File uploaded successfully"
            )

        except Exception as e:
            logger.error(f"Failed to save file: {str(e)}")
            raise FileProcessingException(
                message="Failed to save uploaded file",
                detail=str(e)
            )

    except InvalidFileFormatException as e:
        logger.warning(f"Invalid file format: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "InvalidFileFormat", "message": e.message, "detail": e.detail}
        )

    except FileTooLargeException as e:
        logger.warning(f"File too large: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"error": "FileTooLarge", "message": e.message, "detail": e.detail}
        )

    except FileProcessingException as e:
        logger.error(f"File processing error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "FileProcessingError", "message": e.message, "detail": e.detail}
        )

    except Exception as e:
        logger.error(f"Unexpected error during upload: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalServerError", "message": "An unexpected error occurred"}
        )


@router.post(
    "/transcribe/{filename}",
    response_model=TranscriptionResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Transcribe audio file",
    description="Transcribe a previously uploaded audio file"
)
async def transcribe_audio(filename: str):
    """Transcribe an uploaded audio file."""
    try:
        # Sanitize filename
        safe_filename = sanitize_filename(filename)

        # Get file
        file_path = get_uploaded_file(safe_filename)
        if not file_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "FileNotFound",
                    "message": f"File '{safe_filename}' not found",
                    "detail": "Please upload the file first"
                }
            )

        # Transcribe
        transcriptor = get_transcriptor()
        result = transcriptor.transcribe_audio(file_path)

        return result

    except HTTPException:
        raise

    except TranscriptionException as e:
        logger.error(f"Transcription error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "TranscriptionError", "message": e.message, "detail": e.detail}
        )

    except Exception as e:
        logger.error(f"Unexpected error during transcription: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalServerError", "message": "An unexpected error occurred"}
        )


@router.post(
    "/upload-and-transcribe",
    response_model=TranscriptionResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Upload and transcribe audio file",
    description="Upload and immediately transcribe an audio file in a single request"
)
async def upload_and_transcribe(
    file: UploadFile = File(..., description="Audio file to upload and transcribe"),
    keep_file: bool = False
):
    """Upload and transcribe an audio file in one step."""
    file_path = None
    try:
        settings = get_settings()

        # Validate file
        await validate_audio_file(file)

        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        file_path = settings.upload_dir / safe_filename

        # Ensure upload directory exists
        settings.upload_dir.mkdir(exist_ok=True)

        # Save file
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File uploaded: {safe_filename}")

        # Transcribe
        transcriptor = get_transcriptor()
        result = transcriptor.transcribe_audio(file_path)

        # Clean up if requested
        if not keep_file:
            delete_file(file_path)

        return result

    except InvalidFileFormatException as e:
        if file_path:
            delete_file(file_path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "InvalidFileFormat", "message": e.message, "detail": e.detail}
        )

    except FileTooLargeException as e:
        if file_path:
            delete_file(file_path)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"error": "FileTooLarge", "message": e.message, "detail": e.detail}
        )

    except TranscriptionException as e:
        if file_path and not keep_file:
            delete_file(file_path)
        logger.error(f"Transcription error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "TranscriptionError", "message": e.message, "detail": e.detail}
        )

    except Exception as e:
        if file_path:
            delete_file(file_path)
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "InternalServerError", "message": "An unexpected error occurred"}
        )