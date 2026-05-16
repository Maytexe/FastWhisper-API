# FastWhisper API

Production-ready Speech-to-Text API — upload audio files and get high-quality transcriptions via Faster Whisper with multi-format support and real-time processing.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start (Docker)](#quick-start-docker)
- [API Reference](#api-reference)
- [Environment Variables](#environment-variables)
- [Running Tests](#running-tests)
- [Architectural Decisions](#architectural-decisions)

---

## Overview

FastWhisper API is a production-grade backend that enables:

- **Audio transcription** — WAV, MP3, MP4, M4A, FLAC, OGG support with async processing
- **Faster Whisper engine** — OpenAI's Whisper optimized with CTranslate2 for 4x faster inference
- **Detailed output** — Full text + segmented timestamps + language detection + confidence scores
- **RESTful design** — Upload-then-transcribe or one-shot endpoints
- **Docker ready** — Single-command deployment with docker-compose
- **Observability** — Structured JSON logging, health checks, auto-generated OpenAPI docs

---

## Architecture

```
HTTP Client
    │
    ▼
FastAPI (Interface Layer)
  ├── Middleware: CORS
  ├── Routers: /api/v1/transcription
  └── Health: /health
    │
    ▼
Service Layer
  ├── TranscriptionService  (Faster Whisper wrapper)
  │     ├── load model (lazy init)
  │     ├── transcribe audio (detect language + segment)
  │     └── return structured response
  └── FileRepository  (upload management)
        ├── save file to uploads/
        ├── validate format/size
        └── retrieve file by name
    │
    ▼
Infrastructure
  ├── File System  (transcritor_web/uploads/)
  └── Faster Whisper  (CTranslate2 + OpenAI Whisper models)
```

### Transcription Flow

```
POST /api/v1/transcription/upload-and-transcribe
  →  validate file (type, size)
  →  save to uploads/
  →  load Whisper model (cached)
  →  transcribe audio
       ├── detect language
       ├── segment text with timestamps
       └── compute confidence
  →  optionally delete temp file
  →  return JSON response (200 OK)
```

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Web framework | FastAPI 0.136+ |
| ASGI server | uvicorn with standard extras |
| ML engine | faster-whisper 1.2+ (CTranslate2) |
| Audio processing | ffmpeg (Docker) |
| Configuration | pydantic-settings + python-dotenv |
| Logging | Python logging (JSON-structured) |
| Validation | Pydantic v2 |
| Testing | pytest + httpx |
| Containers | Docker + Docker Compose |
| Documentation | OpenAPI (Swagger + ReDoc) |

---

## Project Structure

```
FastWhisperSt/
├── main.py                          # FastAPI app factory + lifespan events
├── transcritor_web/
│   ├── config/                      # Settings (pydantic-settings)
│   │   └── settings.py              # Environment-based config
│   │
│   ├── schemas/                     # Pydantic v2 request/response models
│   │   └── transcription.py         # TranscriptionResponse, UploadResponse
│   │
│   ├── service/                     # Business logic
│   │   └── transcriptor_whisper.py  # Faster Whisper integration
│   │
│   ├── repository/                  # File I/O layer
│   │   └── recuperar_arquivo.py     # Upload/retrieve files
│   │
│   ├── routes/                      # API endpoints
│   │   └── transcritor_web.py       # /upload, /transcribe, /upload-and-transcribe
│   │
│   ├── utils/                       # Cross-cutting concerns
│   │   ├── logger.py                # Structured logging
│   │   └── validators.py            # File format/size validation
│   │
│   ├── exceptions/                  # Domain exception hierarchy
│   │   └── custom_exceptions.py     # ValidationError, TranscriptionError
│   │
│   ├── tests/                       # Pytest test suite
│   │   ├── conftest.py              # Shared fixtures
│   │   ├── test_api.py              # Endpoint tests
│   │   └── test_validators.py       # Validation logic tests
│   │
│   └── uploads/                     # Temporary file storage
│       └── .gitkeep
│
├── .env.example                     # All configuration variables documented
├── .gitignore                       # Python + IDE + Docker ignores
├── requirements.txt                 # Production dependencies
├── requirements-dev.txt             # Dev dependencies (pytest, black, etc.)
├── pytest.ini                       # Pytest configuration
├── Dockerfile                       # Multi-stage production image
├── docker-compose.yml               # App + dependencies orchestration
├── CONTRIBUTING.md                  # Contribution guidelines
├── EXAMPLES.md                      # Usage examples (cURL, Python, JS)
└── LICENSE                          # MIT License
```

---

## Quick Start (Docker)

### Prerequisites

- Docker Desktop
- 2GB RAM minimum (4GB recommended for larger models)

### Steps

```bash
# 1. Clone and configure
git clone <your-repo>
cd FastWhisperSt
cp .env.example .env

# 2. (Optional) Edit .env to change model size or limits
nano .env

# 3. Start services
docker-compose up --build

# 4. API is available at:
#    http://localhost:8000/docs  (Swagger UI)
#    http://localhost:8000/redoc (ReDoc)
```

### Quick Test

```bash
# Health check
curl http://localhost:8000/health

# Transcribe audio (requires audio file)
curl -X POST "http://localhost:8000/api/v1/transcription/upload-and-transcribe" \
  -F "file=@sample.wav"
```

---

## API Reference

All endpoints are prefixed with `/api/v1`.

### Health Check

```bash
GET /health

# Response
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "Audio Transcription API"
}
```

### Upload Audio File

```bash
POST /api/v1/transcription/upload

# Request (multipart/form-data)
file: <audio_file>

# Response
{
  "filename": "audio.wav",
  "size": 524288,
  "content_type": "audio/wav",
  "message": "File uploaded successfully"
}
```

### Transcribe Uploaded File

```bash
POST /api/v1/transcription/transcribe/{filename}

# Response
{
  "language": "en",
  "language_probability": 0.9876,
  "duration": 12.5,
  "processing_time": 3.2,
  "segments": [
    {
      "start": 0.0,
      "end": 4.2,
      "text": "Hello, this is a test recording."
    },
    {
      "start": 4.2,
      "end": 8.5,
      "text": "Faster Whisper provides excellent accuracy."
    }
  ],
  "full_text": "Hello, this is a test recording. Faster Whisper provides excellent accuracy."
}
```

### Upload and Transcribe (One-Shot)

```bash
POST /api/v1/transcription/upload-and-transcribe?keep_file=false

# Request (multipart/form-data)
file: <audio_file>

# Query Parameters
keep_file (optional, default=false): Keep uploaded file after transcription

# Response: Same as /transcribe endpoint
```

---

## Environment Variables

See `.env.example` for the complete list. Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application display name | `Audio Transcription API` |
| `APP_VERSION` | API version | `1.0.0` |
| `DEBUG` | Enable debug mode | `False` |
| `API_PREFIX` | API route prefix | `/api/v1` |
| `MAX_UPLOAD_SIZE` | Max file size in bytes | `52428800` (50MB) |
| `WHISPER_MODEL_SIZE` | Model: tiny, base, small, medium, large | `base` |
| `WHISPER_DEVICE` | Device: cpu or cuda | `cpu` |
| `WHISPER_COMPUTE_TYPE` | int8, int8_float16, float16, float32 | `int8` |
| `ALLOWED_EXTENSIONS` | Comma-separated file extensions | `.wav,.mp3,.mp4,.m4a,.flac,.ogg` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `RATE_LIMIT_ENABLED` | Enable rate limiting | `True` |
| `RATE_LIMIT_REQUESTS` | Requests per period | `10` |
| `RATE_LIMIT_PERIOD` | Period in seconds | `60` |

### Whisper Model Sizes

| Model | Parameters | VRAM | Speed | Accuracy |
|-------|-----------|------|-------|----------|
| tiny | 39M | ~1GB | ~32x | Good |
| base | 74M | ~1GB | ~16x | Better |
| small | 244M | ~2GB | ~6x | Great |
| medium | 769M | ~5GB | ~2x | Excellent |
| large | 1550M | ~10GB | 1x | Best |

*Speeds are relative to real-time audio duration on CPU*

---

## Running Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=transcritor_web --cov-report=html

# Run specific test file
pytest transcritor_web/tests/test_api.py -v

# Run with verbose output
pytest -vv
```

---

## Architectural Decisions

### Faster Whisper over OpenAI Whisper

The official OpenAI Whisper model runs on PyTorch and is slow on CPU. **faster-whisper** uses CTranslate2 (a C++ inference engine) and achieves:
- 4x faster inference on CPU
- 2x faster on GPU
- Lower memory footprint
- Identical accuracy to the original model

### Layered Architecture

The codebase follows clean architecture principles:

- **routes/** (Interface) — HTTP endpoints, request/response serialization
- **service/** (Application) — Business logic, Whisper integration
- **repository/** (Infrastructure) — File I/O, storage abstraction
- **schemas/** (Domain) — Data transfer objects (Pydantic)
- **exceptions/** (Domain) — Custom error hierarchy

This separation makes the code:
- **Testable** — Each layer can be tested in isolation
- **Maintainable** — Clear separation of concerns
- **Extensible** — Easy to swap implementations (e.g., S3 storage instead of local files)

### File-based Storage

For simplicity, uploaded files are stored in `transcritor_web/uploads/`. For production at scale, consider:
- Object storage (S3, Azure Blob, GCS)
- Automatic cleanup of old files
- Database tracking of transcriptions

### Lazy Model Loading

The Whisper model is loaded on first transcription request (not at startup). This:
- Reduces container startup time
- Allows health checks to pass before model download
- Saves memory if the API is idle

The model is cached in memory for subsequent requests.

### Error Handling

Custom exceptions (`ValidationException`, `TranscriptionProcessException`) are caught by FastAPI's exception handlers and mapped to HTTP status codes:
- `400 Bad Request` — Invalid file format/size
- `404 Not Found` — File doesn't exist
- `500 Internal Server Error` — Transcription failure

---

## Usage Examples

See [EXAMPLES.md](EXAMPLES.md) for detailed usage examples:
- Python (requests, httpx, async)
- JavaScript (fetch, axios, React)
- cURL
- Batch processing
- Error handling

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code style guidelines (PEP 8, Black, isort)
- Testing requirements
- Pull request process
- Commit message conventions

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

## Acknowledgments

- [Faster Whisper](https://github.com/guillaumekln/faster-whisper) — High-performance Whisper inference
- [OpenAI Whisper](https://github.com/openai/whisper) — Original speech recognition model
- [FastAPI](https://fastapi.tiangolo.com/) — Modern, fast web framework
- [CTranslate2](https://github.com/OpenNMT/CTranslate2) — Fast inference engine

---

**Made with ❤️ for the developer community**
