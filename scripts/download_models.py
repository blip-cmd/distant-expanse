"""
Model download helper script
"""

import whisper
import os

def download_models():
    """Download required AI models"""
    model_path = os.getenv('MODEL_PATH', 'data/models')
    os.makedirs(model_path, exist_ok=True)
    
    print("Downloading Whisper models...")
    
    # Download medium model by default
    model_size = os.getenv('MODEL_SIZE', 'medium')
    print(f"Downloading {model_size} model...")
    whisper.load_model(model_size, download_root=model_path)
    
    print("Model download complete!")

if __name__ == '__main__':
    download_models()
