"""Whisper transcription service using faster-whisper."""
import time
from pathlib import Path
from typing import Union
from faster_whisper import WhisperModel
from ..config import get_settings
from ..schemas import TranscriptionResponse, TranscriptionSegment
from ..exceptions import ModelLoadException, TranscriptionProcessException
from ..utils import get_logger


logger = get_logger(__name__)


class WhisperTranscriptor:
    """
    Audio transcription service using Faster Whisper.

    This class provides methods to transcribe audio files using the
    faster-whisper library with optimized performance.
    """

    def __init__(self):
        """Initialize the Whisper model with configured settings."""
        try:
            settings = get_settings()
            logger.info(
                f"Loading Whisper model: {settings.whisper_model_size} "
                f"on {settings.whisper_device} with {settings.whisper_compute_type}"
            )

            self.model = WhisperModel(
                settings.whisper_model_size,
                device=settings.whisper_device,
                compute_type=settings.whisper_compute_type
            )

            logger.info("Whisper model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            raise ModelLoadException(
                message="Failed to initialize Whisper model",
                detail=str(e)
            )

    def transcribe_audio(self, audio_path: Union[str, Path]) -> TranscriptionResponse:
        """
        Transcribe an audio file.

        Args:
            audio_path: Path to the audio file

        Returns:
            TranscriptionResponse object with transcription results

        Raises:
            TranscriptionProcessException: If transcription fails
        """
        try:
            audio_path = str(audio_path)
            logger.info(f"Starting transcription for: {audio_path}")

            start_time = time.time()

            # Transcribe audio
            segments, info = self.model.transcribe(
                audio_path,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )

            # Process segments
            transcription_segments = []
            full_text_parts = []

            for segment in segments:
                transcription_segments.append(
                    TranscriptionSegment(
                        start=segment.start,
                        end=segment.end,
                        text=segment.text.strip()
                    )
                )
                full_text_parts.append(segment.text.strip())

            processing_time = time.time() - start_time

            # Build response
            response = TranscriptionResponse(
                language=info.language,
                language_probability=info.language_probability,
                duration=info.duration,
                processing_time=round(processing_time, 2),
                segments=transcription_segments,
                full_text=" ".join(full_text_parts)
            )

            logger.info(
                f"Transcription completed in {processing_time:.2f}s. "
                f"Language: {info.language} ({info.language_probability:.2%})"
            )

            return response

        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            raise TranscriptionProcessException(
                message="Failed to transcribe audio",
                detail=str(e)
            )
