"""
Simple test script to verify installation
"""

import sys

def test_imports():
    """Test that all required packages are installed"""
    print("Testing imports...")
    
    try:
        import flask
        print("✓ Flask installed")
    except ImportError:
        print("✗ Flask not installed")
        return False
    
    try:
        import whisper
        print("✓ Whisper installed")
    except ImportError:
        print("✗ Whisper not installed")
        return False
    
    try:
        import torch
        print("✓ PyTorch installed")
        device = "cuda" if torch.cuda.is_available() else "mps" if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available() else "cpu"
        print(f"  Device available: {device}")
    except ImportError:
        print("✗ PyTorch not installed")
        return False
    
    try:
        import ffmpeg
        print("✓ FFmpeg Python installed")
    except ImportError:
        print("✗ FFmpeg Python not installed")
        return False
    
    try:
        import yt_dlp
        print("✓ yt-dlp installed")
    except ImportError:
        print("✗ yt-dlp not installed")
        return False
    
    try:
        import sqlalchemy
        print("✓ SQLAlchemy installed")
    except ImportError:
        print("✗ SQLAlchemy not installed")
        return False
    
    print("\n✓ All imports successful!")
    return True

def test_directories():
    """Test that required directories exist"""
    import os
    print("\nTesting directories...")
    
    dirs = ['data', 'data/audio', 'data/transcripts', 'data/temp', 'data/models']
    
    for dir_path in dirs:
        if os.path.exists(dir_path):
            print(f"✓ {dir_path} exists")
        else:
            print(f"  Creating {dir_path}...")
            os.makedirs(dir_path, exist_ok=True)
            print(f"✓ {dir_path} created")
    
    return True

def main():
    print("=" * 50)
    print("Distant Expanse - Installation Test")
    print("=" * 50)
    print()
    
    if not test_imports():
        print("\n⚠ Some packages are missing.")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)
    
    if not test_directories():
        print("\n⚠ Directory setup failed")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("✓ Installation verified successfully!")
    print("=" * 50)
    print("\nYou can now run the application:")
    print("  python app.py")
    print()

if __name__ == '__main__':
    main()
