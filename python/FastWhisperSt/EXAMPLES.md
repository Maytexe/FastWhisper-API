# Usage Examples

This document provides comprehensive examples of how to use the Audio Transcription API in various scenarios and programming languages.

## Table of Contents

- [Quick Start](#quick-start)
- [Python Examples](#python-examples)
- [JavaScript Examples](#javascript-examples)
- [cURL Examples](#curl-examples)
- [Advanced Usage](#advanced-usage)
- [Error Handling](#error-handling)

## Quick Start

### Start the Server

```bash
# Using Python directly
python main.py

# Using uvicorn
uvicorn main:app --reload

# Using Docker
docker-compose up
```

### Test Basic Functionality

```bash
# Health check
curl http://localhost:8000/health

# Access interactive docs
# Open http://localhost:8000/docs in your browser
```

## Python Examples

### Example 1: Simple Upload and Transcribe

```python
import requests

# Upload and transcribe in one request
url = "http://localhost:8000/api/v1/transcription/upload-and-transcribe"

with open("audio.wav", "rb") as audio_file:
    files = {"file": audio_file}
    response = requests.post(url, files=files)

if response.status_code == 200:
    result = response.json()
    print(f"Language: {result['language']}")
    print(f"Confidence: {result['language_probability']:.2%}")
    print(f"Duration: {result['duration']:.2f}s")
    print(f"Processing Time: {result['processing_time']:.2f}s")
    print(f"\nTranscription:\n{result['full_text']}")
    
    # Print segments with timestamps
    print("\nSegments:")
    for segment in result['segments']:
        print(f"[{segment['start']:.2f}s - {segment['end']:.2f}s] {segment['text']}")
else:
    print(f"Error: {response.status_code}")
    print(response.json())
```

### Example 2: Two-Step Process (Upload then Transcribe)

```python
import requests

base_url = "http://localhost:8000/api/v1/transcription"

# Step 1: Upload file
with open("audio.mp3", "rb") as f:
    files = {"file": f}
    upload_response = requests.post(f"{base_url}/upload", files=files)

if upload_response.status_code == 200:
    upload_data = upload_response.json()
    filename = upload_data['filename']
    print(f"Uploaded: {filename} ({upload_data['size']} bytes)")
    
    # Step 2: Transcribe
    transcribe_response = requests.post(f"{base_url}/transcribe/{filename}")
    
    if transcribe_response.status_code == 200:
        result = transcribe_response.json()
        print(f"Transcription: {result['full_text']}")
    else:
        print(f"Transcription failed: {transcribe_response.json()}")
else:
    print(f"Upload failed: {upload_response.json()}")
```

### Example 3: Async Python with httpx

```python
import asyncio
import httpx

async def transcribe_audio(file_path: str):
    """Async transcription using httpx."""
    url = "http://localhost:8000/api/v1/transcription/upload-and-transcribe"
    
    async with httpx.AsyncClient() as client:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = await client.post(url, files=files, timeout=300.0)
            
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error: {response.status_code} - {response.text}")

# Run async function
result = asyncio.run(transcribe_audio("audio.wav"))
print(result['full_text'])
```

### Example 4: Batch Processing Multiple Files

```python
import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def transcribe_file(file_path):
    """Transcribe a single file."""
    url = "http://localhost:8000/api/v1/transcription/upload-and-transcribe"
    
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(url, files=files)
    
    if response.status_code == 200:
        result = response.json()
        return {
            "file": file_path.name,
            "text": result['full_text'],
            "language": result['language']
        }
    else:
        return {
            "file": file_path.name,
            "error": response.json()
        }

# Process multiple files
audio_files = list(Path("audio_files").glob("*.wav"))

with ThreadPoolExecutor(max_workers=3) as executor:
    futures = {executor.submit(transcribe_file, f): f for f in audio_files}
    
    for future in as_completed(futures):
        result = future.result()
        if "error" not in result:
            print(f"{result['file']}: {result['text'][:100]}...")
        else:
            print(f"{result['file']}: Error - {result['error']}")
```

## JavaScript Examples

### Example 1: Using Fetch API

```javascript
// Upload and transcribe
async function transcribeAudio(audioFile) {
    const formData = new FormData();
    formData.append('file', audioFile);

    try {
        const response = await fetch('http://localhost:8000/api/v1/transcription/upload-and-transcribe', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        console.log('Language:', result.language);
        console.log('Text:', result.full_text);
        
        // Display segments
        result.segments.forEach(segment => {
            console.log(`[${segment.start}s - ${segment.end}s] ${segment.text}`);
        });

        return result;
    } catch (error) {
        console.error('Error:', error);
        throw error;
    }
}

// Usage with file input
document.getElementById('fileInput').addEventListener('change', async (event) => {
    const file = event.target.files[0];
    if (file) {
        const result = await transcribeAudio(file);
        document.getElementById('result').textContent = result.full_text;
    }
});
```

### Example 2: Using Axios

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

async function transcribeAudio(filePath) {
    const form = new FormData();
    form.append('file', fs.createReadStream(filePath));

    try {
        const response = await axios.post(
            'http://localhost:8000/api/v1/transcription/upload-and-transcribe',
            form,
            {
                headers: form.getHeaders(),
                maxContentLength: Infinity,
                maxBodyLength: Infinity
            }
        );

        console.log('Language:', response.data.language);
        console.log('Full text:', response.data.full_text);
        
        return response.data;
    } catch (error) {
        console.error('Error:', error.response?.data || error.message);
        throw error;
    }
}

// Usage
transcribeAudio('./audio.wav');
```

### Example 3: React Component

```jsx
import React, { useState } from 'react';

function AudioTranscriber() {
    const [file, setFile] = useState(null);
    const [transcription, setTranscription] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleFileChange = (event) => {
        setFile(event.target.files[0]);
        setError(null);
    };

    const handleTranscribe = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('http://localhost:8000/api/v1/transcription/upload-and-transcribe', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Transcription failed');
            }

            const result = await response.json();
            setTranscription(result);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <input type="file" accept="audio/*" onChange={handleFileChange} />
            <button onClick={handleTranscribe} disabled={!file || loading}>
                {loading ? 'Transcribing...' : 'Transcribe'}
            </button>

            {error && <div style={{color: 'red'}}>Error: {error}</div>}

            {transcription && (
                <div>
                    <h3>Results</h3>
                    <p><strong>Language:</strong> {transcription.language}</p>
                    <p><strong>Confidence:</strong> {(transcription.language_probability * 100).toFixed(2)}%</p>
                    <p><strong>Duration:</strong> {transcription.duration.toFixed(2)}s</p>
                    <p><strong>Processing Time:</strong> {transcription.processing_time.toFixed(2)}s</p>
                    <h4>Transcription:</h4>
                    <p>{transcription.full_text}</p>
                    <h4>Segments:</h4>
                    {transcription.segments.map((segment, index) => (
                        <div key={index}>
                            [{segment.start.toFixed(2)}s - {segment.end.toFixed(2)}s] {segment.text}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default AudioTranscriber;
```

## cURL Examples

### Example 1: Upload and Transcribe

```bash
curl -X POST \
  "http://localhost:8000/api/v1/transcription/upload-and-transcribe" \
  -F "file=@audio.wav" \
  | jq '.'
```

### Example 2: Two-Step Process

```bash
# Upload
curl -X POST \
  "http://localhost:8000/api/v1/transcription/upload" \
  -F "file=@audio.mp3" \
  | jq '.filename' -r

# Transcribe (using filename from above)
curl -X POST \
  "http://localhost:8000/api/v1/transcription/transcribe/audio.mp3" \
  | jq '.'
```

### Example 3: Keep File After Transcription

```bash
curl -X POST \
  "http://localhost:8000/api/v1/transcription/upload-and-transcribe?keep_file=true" \
  -F "file=@audio.wav" \
  | jq '.full_text'
```

### Example 4: Extract Only Full Text

```bash
curl -s -X POST \
  "http://localhost:8000/api/v1/transcription/upload-and-transcribe" \
  -F "file=@audio.wav" \
  | jq -r '.full_text'
```

## Advanced Usage

### Custom Configuration

```python
import os

# Set environment variables before importing
os.environ['WHISPER_MODEL_SIZE'] = 'medium'
os.environ['WHISPER_DEVICE'] = 'cuda'
os.environ['MAX_UPLOAD_SIZE'] = '104857600'  # 100MB

import requests

# Now use the API with custom settings
```

### Progress Tracking (Polling)

```python
import requests
import time

def transcribe_with_progress(file_path):
    """Simulate progress tracking."""
    base_url = "http://localhost:8000/api/v1/transcription"
    
    # Upload
    print("Uploading file...")
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{base_url}/upload", files=files)
    
    filename = response.json()['filename']
    print(f"Upload complete: {filename}")
    
    # Transcribe
    print("Transcribing...")
    start_time = time.time()
    response = requests.post(f"{base_url}/transcribe/{filename}")
    elapsed = time.time() - start_time
    
    result = response.json()
    print(f"Transcription complete in {elapsed:.2f}s")
    
    return result
```

## Error Handling

### Python Error Handling

```python
import requests

def safe_transcribe(file_path):
    """Transcribe with comprehensive error handling."""
    url = "http://localhost:8000/api/v1/transcription/upload-and-transcribe"
    
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(url, files=files, timeout=300)
        
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.Timeout:
        print("Request timed out. Try a smaller file or increase timeout.")
        
    except requests.exceptions.ConnectionError:
        print("Failed to connect to server. Is it running?")
        
    except requests.exceptions.HTTPError as e:
        error_data = e.response.json()
        error_detail = error_data.get('detail', {})
        
        if e.response.status_code == 400:
            print(f"Invalid file: {error_detail.get('message')}")
        elif e.response.status_code == 413:
            print(f"File too large: {error_detail.get('message')}")
        elif e.response.status_code == 404:
            print(f"File not found: {error_detail.get('message')}")
        else:
            print(f"Server error: {error_detail.get('message')}")
            
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
    
    return None

# Usage
result = safe_transcribe("audio.wav")
if result:
    print(result['full_text'])
```

### JavaScript Error Handling

```javascript
async function safeTranscribe(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(
            'http://localhost:8000/api/v1/transcription/upload-and-transcribe',
            {
                method: 'POST',
                body: formData
            }
        );

        if (!response.ok) {
            const error = await response.json();
            
            switch (response.status) {
                case 400:
                    throw new Error(`Invalid file: ${error.detail.message}`);
                case 413:
                    throw new Error(`File too large: ${error.detail.message}`);
                case 404:
                    throw new Error(`File not found: ${error.detail.message}`);
                case 500:
                    throw new Error(`Server error: ${error.detail.message}`);
                default:
                    throw new Error(`Error: ${response.status}`);
            }
        }

        return await response.json();

    } catch (error) {
        console.error('Transcription failed:', error.message);
        throw error;
    }
}
```

## Tips and Best Practices

1. **File Size**: Keep files under 50MB for best performance
2. **Audio Quality**: Higher quality audio = better transcription accuracy
3. **Model Selection**: Use `tiny` or `base` for speed, `medium` or `large` for accuracy
4. **Timeouts**: Set appropriate timeouts for large files (5-10 minutes)
5. **Error Handling**: Always implement proper error handling
6. **Keep Files**: Use `keep_file=true` if you need to transcribe the same file multiple times
7. **Language**: The model auto-detects language, but you can check the `language_probability` for confidence

## Need Help?

- Check the [README](README.md) for general information
- Visit the API docs at http://localhost:8000/docs
- Open an issue on GitHub for bugs or feature requests
