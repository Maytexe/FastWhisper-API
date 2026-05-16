# Contributing to Audio Transcription API

First off, thank you for considering contributing to this project! 🎉

## Code of Conduct

This project and everyone participating in it is governed by a Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples**
- **Describe the behavior you observed and what you expected**
- **Include screenshots if relevant**
- **Include your environment details** (OS, Python version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Use a clear and descriptive title**
- **Provide a detailed description of the proposed feature**
- **Explain why this enhancement would be useful**
- **List any alternatives you've considered**

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following the code style guidelines
3. **Add tests** if you've added code that should be tested
4. **Ensure the test suite passes** (`pytest`)
5. **Update documentation** as needed
6. **Write a clear commit message**
7. **Submit your pull request**

## Development Setup

1. Clone your fork:
   ```bash
   git clone https://github.com/your-username/transcritor_web.git
   cd transcritor_web
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

4. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```

## Code Style Guidelines

This project follows:

- **PEP 8** for Python code style
- **Type hints** for function signatures
- **Docstrings** for all public functions and classes
- **Black** for code formatting
- **isort** for import sorting

### Running Code Formatters

```bash
# Format code with Black
black transcritor_web/

# Sort imports with isort
isort transcritor_web/

# Check with flake8
flake8 transcritor_web/
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=transcritor_web --cov-report=html

# Run specific test file
pytest transcritor_web/tests/test_api.py
```

### Writing Tests

- Write tests for all new features
- Follow the existing test structure
- Use descriptive test names
- Test both success and error cases
- Use fixtures when appropriate

Example:
```python
def test_upload_valid_audio_file(client):
    """Test uploading a valid audio file."""
    # Arrange
    files = {"file": ("test.wav", audio_content, "audio/wav")}
    
    # Act
    response = client.post("/api/v1/transcription/upload", files=files)
    
    # Assert
    assert response.status_code == 200
    assert response.json()["filename"] == "test.wav"
```

## Documentation

- Update the README.md for any user-facing changes
- Add docstrings to all functions and classes
- Update API documentation if adding/modifying endpoints
- Include examples for new features

### Docstring Format

Use Google-style docstrings:

```python
def transcribe_audio(audio_path: str) -> TranscriptionResponse:
    """
    Transcribe an audio file.

    Args:
        audio_path: Path to the audio file

    Returns:
        TranscriptionResponse object with transcription results

    Raises:
        TranscriptionProcessException: If transcription fails
    """
```

## Commit Messages

- Use the present tense ("Add feature" not "Added feature")
- Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 72 characters
- Reference issues and pull requests

Example:
```
Add support for MP4 video transcription

- Implement video file handling
- Add validation for video formats
- Update tests and documentation

Fixes #123
```

## Branch Naming

- `feature/` for new features (e.g., `feature/add-streaming`)
- `fix/` for bug fixes (e.g., `fix/upload-validation`)
- `docs/` for documentation (e.g., `docs/update-readme`)
- `refactor/` for refactoring (e.g., `refactor/service-layer`)
- `test/` for test improvements (e.g., `test/add-integration-tests`)

## Review Process

1. All submissions require review before merging
2. We may ask for changes via code review
3. Address all review comments
4. Keep the discussion focused and professional

## Questions?

Feel free to open an issue with the `question` label or reach out to the maintainers.

## Recognition

Contributors will be recognized in the project's README.md and release notes.

Thank you for contributing! 🚀
