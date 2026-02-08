# Distant Expanse Audio Processor

Fully offline AI-powered audio processing system. Transcribe, analyze, and enhance audio without sending data to the cloud.

## Features

### Core Audio Processing

Local file transcription for MP3, WAV, M4A, FLAC formats.
YouTube audio extraction and transcription.
Real-time microphone recording with live transcription.
Speaker diarization to identify different speakers.
Batch processing for multiple files.

### Content Enhancement

Automatic summarization of transcripts.
Multi-language translation support.
AI chat to ask questions about content.
Full-text search across all transcripts.

### Privacy First

All processing happens locally on your machine.
No internet required after setup.
No telemetry or tracking.
Your data never leaves your computer.

## Quick Start

### Using Docker (Recommended)

```bash
docker-compose up
```

Access the app at http://localhost:5000

### Manual Installation

1. Install system dependencies:

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg portaudio19-dev

# macOS
brew install ffmpeg portaudio

# Windows
# Download FFmpeg from ffmpeg.org and add to PATH
```

2. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:

```bash
pip install -r requirements.txt
```

4. Download AI models:

```bash
python scripts/download_models.py
```

5. Configure environment:

```bash
cp .env.example .env
# Edit .env with your settings
```

6. Run the application:

```bash
python app.py
```

## Project Structure

```
distant-expanse/
├── app/                    # Application code
│   ├── api/               # REST API endpoints
│   ├── core/              # AI processing modules
│   ├── models/            # Database models
│   ├── services/          # Business logic
│   ├── static/            # CSS, JS, assets
│   └── templates/         # HTML templates
├── data/                  # Data storage
│   ├── audio/            # Uploaded audio files
│   ├── transcripts/      # Processed transcripts
│   ├── temp/             # Temporary files
│   └── models/           # AI model cache
├── tests/                 # Test suite
├── scripts/               # Utility scripts
└── docker/               # Docker configuration
```

## Configuration

Edit `.env` file to customize:

```
MODEL_SIZE=medium          # Whisper model: tiny, base, small, medium, large
MAX_CONCURRENT_JOBS=3      # Parallel processing limit
ENABLE_YOUTUBE=true        # Enable YouTube support
ENABLE_DIARIZATION=true    # Enable speaker detection
```

## API Documentation

### Upload File

```
POST /api/upload
Content-Type: multipart/form-data
Body: file=<audio-file>
```

### Start Transcription

```
POST /api/transcribe
Content-Type: application/json
Body: {"file_id": "123", "language": "en"}
```

### Get Job Status

```
GET /api/jobs/{job_id}
Response: {"status": "processing", "progress": 45.2}
```

### Search Transcripts

```
GET /api/search?q=keyword
Response: [{"id": 1, "content": "...", "matches": [...]}]
```

## Development

Run tests:

```bash
pytest tests/
```

Format code:

```bash
black app/ tests/
```

Lint code:

```bash
flake8 app/ tests/
```

## Performance

Typical processing times on modern CPU:
1 hour audio in 8-10 minutes with medium model.
5-6 minutes with small model.
2-3 minutes with GPU acceleration.

Memory usage:
Medium model requires 4GB RAM.
Small model requires 2GB RAM.
Base model requires 1GB RAM.

## Troubleshooting

### FFmpeg not found

Install FFmpeg and ensure it's in your system PATH.

### Out of memory errors

Switch to smaller Whisper model in `.env`:

```
MODEL_SIZE=small
```

### Slow transcription

Enable GPU acceleration if available.
Install CUDA for NVIDIA GPUs or use MPS on Apple Silicon.

### Docker build fails

Increase Docker memory limit to at least 8GB.

## License

MIT License

## Support

Open an issue for bugs or feature requests.
