"""Custom exceptions for the application."""


class TranscriptionException(Exception):
    """Base exception for transcription errors."""
    
    def __init__(self, message: str, detail: str = None):
        self.message = message
        self.detail = detail
        super().__init__(self.message)


class InvalidFileFormatException(TranscriptionException):
    """Exception raised when file format is not supported."""
    pass


class FileTooLargeException(TranscriptionException):
    """Exception raised when file size exceeds limit."""
    pass


class FileProcessingException(TranscriptionException):
    """Exception raised when file processing fails."""
    pass


class ModelLoadException(TranscriptionException):
    """Exception raised when model loading fails."""
    pass


class TranscriptionProcessException(TranscriptionException):
    """Exception raised when transcription process fails."""
    pass
