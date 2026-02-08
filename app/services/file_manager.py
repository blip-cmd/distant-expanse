"""
File management service
"""

import os
import shutil
from pathlib import Path
from werkzeug.utils import secure_filename
from datetime import datetime
import uuid

class FileManager:
    """Handles file operations and storage"""
    
    def __init__(self):
        self.upload_folder = os.getenv('UPLOAD_FOLDER', 'data/audio')
        self.transcript_folder = os.getenv('TRANSCRIPT_FOLDER', 'data/transcripts')
        self.temp_folder = os.getenv('TEMP_FOLDER', 'data/temp')
        
        # Create directories
        for folder in [self.upload_folder, self.transcript_folder, self.temp_folder]:
            os.makedirs(folder, exist_ok=True)
    
    def save_upload(self, file) -> str:
        """
        Save uploaded file
        
        Args:
            file: Werkzeug FileStorage object
            
        Returns:
            Saved filename
        """
        # Generate unique filename
        original_name = secure_filename(file.filename)
        name, ext = os.path.splitext(original_name)
        unique_name = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
        
        # Save file
        file_path = os.path.join(self.upload_folder, unique_name)
        file.save(file_path)
        
        return unique_name
    
    def get_file_path(self, filename: str) -> str:
        """Get full path to uploaded file"""
        return os.path.join(self.upload_folder, filename)
    
    def delete_file(self, filename: str) -> bool:
        """Delete uploaded file"""
        try:
            file_path = self.get_file_path(filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    def export_transcript(self, transcript, format_type: str = 'txt') -> str:
        """
        Export transcript to file
        
        Args:
            transcript: Transcript model instance
            format_type: Export format (txt, srt, vtt, json)
            
        Returns:
            Path to exported file
        """
        # Generate filename
        base_name = Path(transcript.original_filename).stem
        export_filename = f"{base_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_type}"
        export_path = os.path.join(self.transcript_folder, export_filename)
        
        if format_type == 'txt':
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write(transcript.content)
        
        elif format_type == 'srt':
            # SRT format with timestamps
            content = self._generate_srt(transcript)
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        elif format_type == 'vtt':
            # WebVTT format
            content = self._generate_vtt(transcript)
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        elif format_type == 'json':
            import json
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(transcript.to_dict(), f, indent=2)
        
        return export_path
    
    def _generate_srt(self, transcript) -> str:
        """Generate SRT subtitle format"""
        segments = transcript.metadata.get('transcription', {}).get('segments', [])
        
        if not segments:
            return transcript.content
        
        srt_content = []
        for i, segment in enumerate(segments, 1):
            start = self._format_timestamp_srt(segment.get('start', 0))
            end = self._format_timestamp_srt(segment.get('end', 0))
            text = segment.get('text', '').strip()
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start} --> {end}")
            srt_content.append(text)
            srt_content.append("")
        
        return "\n".join(srt_content)
    
    def _generate_vtt(self, transcript) -> str:
        """Generate WebVTT format"""
        srt_content = self._generate_srt(transcript)
        # Convert SRT to VTT (simple conversion)
        vtt_content = "WEBVTT\n\n" + srt_content.replace(',', '.')
        return vtt_content
    
    def _format_timestamp_srt(self, seconds: float) -> str:
        """Format timestamp for SRT format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """Clean up temporary files older than max_age_hours"""
        try:
            now = datetime.now()
            for filename in os.listdir(self.temp_folder):
                file_path = os.path.join(self.temp_folder, filename)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                age_hours = (now - file_time).total_seconds() / 3600
                
                if age_hours > max_age_hours:
                    os.remove(file_path)
                    print(f"Cleaned up old temp file: {filename}")
        except Exception as e:
            print(f"Error cleaning temp files: {e}")
