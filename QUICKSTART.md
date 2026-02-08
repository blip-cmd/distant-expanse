# Quick Start Guide

## Installation

### Option 1: Windows

```cmd
setup.bat
```

### Option 2: Linux/Mac

```bash
chmod +x setup.sh
./setup.sh
```

### Option 3: Manual

```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Edit `.env` to customize settings if needed.

## Running the Application

```bash
python app.py
```

Open your browser to: http://localhost:5000

## First Time Setup

The first time you run the app, it will:

1. Create data directories
2. Initialize the database
3. Download the Whisper model (this may take a few minutes)

You can pre-download models by running:

```bash
python scripts/download_models.py
```

## Usage

1. **Local Files**: Drag and drop an audio file or click to select
2. **YouTube**: Paste a YouTube URL to download and transcribe
3. **View Transcripts**: Click "Recent Transcripts" to see all processed files
4. **Export**: Choose format (TXT, SRT, VTT, JSON) and click Export

## System Requirements

Minimum:

- Python 3.9+
- 4GB RAM
- 2GB free disk space

Recommended:

- Python 3.11+
- 8GB RAM
- NVIDIA GPU with CUDA support for faster processing
- 10GB free disk space

## Troubleshooting

**Error: FFmpeg not found**

- Windows: Download from ffmpeg.org and add to PATH
- Linux: `sudo apt install ffmpeg`
- Mac: `brew install ffmpeg`

**Out of memory**

- Reduce model size in `.env`: `MODEL_SIZE=small`

**Slow processing**

- Check if GPU is available
- Use smaller model for faster processing
- Close other applications

## Quick Commands

```bash
# Activate environment
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# Run application
python app.py

# Run with custom port
PORT=8000 python app.py

# Download models
python scripts/download_models.py
```
