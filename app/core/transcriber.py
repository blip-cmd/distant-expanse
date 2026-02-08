"""
Core audio transcription engine using OpenAI Whisper
"""

import whisper
import os
import torch
from pathlib import Path
from typing import Optional, Dict, Any

class Transcriber:
    """Handles audio transcription using Whisper"""
    
    def __init__(self, model_size: str = 'medium', model_path: str = 'data/models'):
        """
        Initialize transcriber with specified model size
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
            model_path: Path to store/load models
        """
        self.model_size = model_size
        self.model_path = model_path
        self.model = None
        self.device = self._get_device()
        
    def _get_device(self) -> str:
        """Determine best available device for processing"""
        if torch.cuda.is_available():
            return 'cuda'
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return 'mps'
        return 'cpu'
    
    def load_model(self):
        """Load Whisper model into memory"""
        if self.model is None:
            print(f"Loading Whisper {self.model_size} model on {self.device}...")
            self.model = whisper.load_model(
                self.model_size,
                device=self.device,
                download_root=self.model_path
            )
            print("Model loaded successfully")
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        task: str = 'transcribe',
        word_timestamps: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Transcribe audio file
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'es', 'fr')
            task: 'transcribe' or 'translate'
            word_timestamps: Include word-level timestamps
            **kwargs: Additional Whisper options
            
        Returns:
            Dictionary with transcription results
        """
        # Load model if not already loaded
        if self.model is None:
            self.load_model()
        
        # Verify file exists
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        print(f"Transcribing {audio_path}...")
        
        # Transcribe
        result = self.model.transcribe(
            audio_path,
            language=language,
            task=task,
            word_timestamps=word_timestamps,
            verbose=False,
            **kwargs
        )
        
        # Extract useful information
        output = {
            'text': result['text'],
            'language': result.get('language'),
            'segments': result.get('segments', []),
            'duration': result.get('segments', [{}])[-1].get('end', 0) if result.get('segments') else 0
        }
        
        print(f"Transcription complete. Duration: {output['duration']:.2f}s")
        
        return output
    
    def transcribe_with_progress(
        self,
        audio_path: str,
        progress_callback=None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Transcribe with progress updates
        
        Args:
            audio_path: Path to audio file
            progress_callback: Function to call with progress updates
            **kwargs: Additional transcription options
            
        Returns:
            Dictionary with transcription results
        """
        # Simple implementation - Whisper doesn't natively support progress
        # In production, you'd chunk the audio and report progress per chunk
        
        if progress_callback:
            progress_callback(0, 'Starting transcription...')
        
        result = self.transcribe(audio_path, **kwargs)
        
        if progress_callback:
            progress_callback(100, 'Transcription complete')
        
        return result
    
    def get_supported_languages(self) -> list:
        """Get list of supported language codes"""
        return list(whisper.tokenizer.LANGUAGES.keys())
    
    def detect_language(self, audio_path: str) -> str:
        """
        Detect the language of an audio file
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Detected language code
        """
        if self.model is None:
            self.load_model()
        
        # Load audio and detect language
        audio = whisper.load_audio(audio_path)
        audio = whisper.pad_or_trim(audio)
        
        mel = whisper.log_mel_spectrogram(audio).to(self.device)
        _, probs = self.model.detect_language(mel)
        
        detected_language = max(probs, key=probs.get)
        confidence = probs[detected_language]
        
        print(f"Detected language: {detected_language} (confidence: {confidence:.2%})")
        
        return detected_language
