"""Schemas for transcription requests and responses."""
from pydantic import BaseModel, Field
from typing import List, Optional


class TranscriptionSegment(BaseModel):
    """Individual transcription segment with timing."""
    
    start: float = Field(..., description="Start time in seconds", ge=0)
    end: float = Field(..., description="End time in seconds", ge=0)
    text: str = Field(..., description="Transcribed text")
    
    class Config:
        json_schema_extra = {
            "example": {
                "start": 0.0,
                "end": 2.5,
                "text": "Hello, this is a test."
            }
        }


class TranscriptionResponse(BaseModel):
    """Complete transcription response."""
    
    language: str = Field(..., description="Detected language code")
    language_probability: float = Field(..., description="Language detection confidence", ge=0, le=1)
    duration: float = Field(..., description="Total audio duration in seconds", ge=0)
    processing_time: float = Field(..., description="Processing time in seconds", ge=0)
    segments: List[TranscriptionSegment] = Field(..., description="List of transcription segments")
    full_text: str = Field(..., description="Complete transcription text")
    
    class Config:
        json_schema_extra = {
            "example": {
                "language": "en",
                "language_probability": 0.95,
                "duration": 10.5,
                "processing_time": 2.3,
                "segments": [
                    {"start": 0.0, "end": 2.5, "text": "Hello, this is a test."},
                    {"start": 2.5, "end": 5.0, "text": "This is another segment."}
                ],
                "full_text": "Hello, this is a test. This is another segment."
            }
        }


class UploadResponse(BaseModel):
    """File upload response."""
    
    filename: str = Field(..., description="Uploaded file name")
    size: int = Field(..., description="File size in bytes", ge=0)
    content_type: str = Field(..., description="MIME type of the file")
    message: str = Field(default="File uploaded successfully")
    
    class Config:
        json_schema_extra = {
            "example": {
                "filename": "audio.wav",
                "size": 1024000,
                "content_type": "audio/wav",
                "message": "File uploaded successfully"
            }
        }


class ErrorResponse(BaseModel):
    """Error response schema."""
    
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid file format",
                "detail": "Only audio files are allowed"
            }
        }
