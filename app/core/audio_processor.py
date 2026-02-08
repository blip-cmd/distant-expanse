"""
Audio file processing and format conversion
"""

import os
import ffmpeg
from pathlib import Path
from typing import Optional, Tuple
import soundfile as sf

class AudioProcessor:
    """Handles audio file processing and conversion"""
    
    SUPPORTED_FORMATS = {
        'mp3', 'wav', 'm4a', 'flac', 'ogg', 'webm', 'mp4', 'avi', 'mkv'
    }
    
    @staticmethod
    def is_supported_format(filename: str) -> bool:
        """Check if file format is supported"""
        ext = Path(filename).suffix.lower().lstrip('.')
        return ext in AudioProcessor.SUPPORTED_FORMATS
    
    @staticmethod
    def get_audio_info(audio_path: str) -> dict:
        """
        Get audio file information
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with audio metadata
        """
        try:
            probe = ffmpeg.probe(audio_path)
            audio_stream = next(
                (stream for stream in probe['streams'] if stream['codec_type'] == 'audio'),
                None
            )
            
            if audio_stream:
                duration = float(probe['format']['duration'])
                sample_rate = int(audio_stream['sample_rate'])
                channels = int(audio_stream['channels'])
                
                return {
                    'duration': duration,
                    'sample_rate': sample_rate,
                    'channels': channels,
                    'format': probe['format']['format_name'],
                    'size': int(probe['format']['size'])
                }
        except Exception as e:
            print(f"Error getting audio info: {e}")
        
        return {}
    
    @staticmethod
    def convert_to_wav(
        input_path: str,
        output_path: Optional[str] = None,
        sample_rate: int = 16000,
        mono: bool = True
    ) -> str:
        """
        Convert audio file to WAV format
        
        Args:
            input_path: Path to input audio file
            output_path: Path for output WAV file
            sample_rate: Target sample rate
            mono: Convert to mono if True
            
        Returns:
            Path to converted WAV file
        """
        if output_path is None:
            output_path = str(Path(input_path).with_suffix('.wav'))
        
        try:
            # Build ffmpeg command
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                acodec='pcm_s16le',
                ar=sample_rate,
                ac=1 if mono else 2
            )
            
            # Run conversion
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            print(f"Converted {input_path} to {output_path}")
            return output_path
            
        except ffmpeg.Error as e:
            raise Exception(f"Error converting audio: {e.stderr.decode()}")
    
    @staticmethod
    def extract_audio_segment(
        input_path: str,
        output_path: str,
        start_time: float,
        duration: Optional[float] = None
    ) -> str:
        """
        Extract a segment from audio file
        
        Args:
            input_path: Path to input audio file
            output_path: Path for output file
            start_time: Start time in seconds
            duration: Duration in seconds (None for end of file)
            
        Returns:
            Path to extracted segment
        """
        try:
            stream = ffmpeg.input(input_path, ss=start_time)
            
            if duration:
                stream = ffmpeg.output(stream, output_path, t=duration)
            else:
                stream = ffmpeg.output(stream, output_path)
            
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            return output_path
            
        except ffmpeg.Error as e:
            raise Exception(f"Error extracting audio segment: {e.stderr.decode()}")
    
    @staticmethod
    def normalize_audio(input_path: str, output_path: str, target_level: float = -20.0) -> str:
        """
        Normalize audio volume
        
        Args:
            input_path: Path to input audio
            output_path: Path for output file
            target_level: Target level in dB
            
        Returns:
            Path to normalized file
        """
        try:
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.filter(stream, 'loudnorm', I=target_level)
            stream = ffmpeg.output(stream, output_path)
            
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            return output_path
            
        except ffmpeg.Error as e:
            raise Exception(f"Error normalizing audio: {e.stderr.decode()}")
    
    @staticmethod
    def reduce_noise(input_path: str, output_path: str) -> str:
        """
        Apply basic noise reduction
        
        Args:
            input_path: Path to input audio
            output_path: Path for output file
            
        Returns:
            Path to processed file
        """
        try:
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.filter(stream, 'highpass', f=200)
            stream = ffmpeg.filter(stream, 'lowpass', f=3000)
            stream = ffmpeg.output(stream, output_path)
            
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            return output_path
            
        except ffmpeg.Error as e:
            raise Exception(f"Error reducing noise: {e.stderr.decode()}")
    
    @staticmethod
    def get_duration(audio_path: str) -> float:
        """
        Get audio duration in seconds
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Duration in seconds
        """
        info = AudioProcessor.get_audio_info(audio_path)
        return info.get('duration', 0.0)
    
    @staticmethod
    def validate_audio_file(file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file
        
        Args:
            file_path: Path to file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file exists
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return False, "File is empty"
        
        if file_size > 2 * 1024 * 1024 * 1024:  # 2GB limit
            return False, "File too large (max 2GB)"
        
        # Check format
        if not AudioProcessor.is_supported_format(file_path):
            return False, f"Unsupported format. Supported: {', '.join(AudioProcessor.SUPPORTED_FORMATS)}"
        
        # Try to get audio info
        try:
            info = AudioProcessor.get_audio_info(file_path)
            if not info:
                return False, "Unable to read audio file"
        except Exception as e:
            return False, f"Invalid audio file: {str(e)}"
        
        return True, None
