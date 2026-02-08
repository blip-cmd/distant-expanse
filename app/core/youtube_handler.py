"""
YouTube audio extraction and downloading
"""

import yt_dlp
import os
from pathlib import Path
from typing import Dict, Optional, Callable

class YouTubeHandler:
    """Handles YouTube video/audio downloading"""
    
    def __init__(self, output_dir: str = 'data/audio'):
        """
        Initialize YouTube handler
        
        Args:
            output_dir: Directory to save downloaded audio
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def get_video_info(self, url: str) -> Dict:
        """
        Get video information without downloading
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary with video metadata
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    'title': info.get('title'),
                    'duration': info.get('duration'),
                    'uploader': info.get('uploader'),
                    'description': info.get('description'),
                    'thumbnail': info.get('thumbnail'),
                    'view_count': info.get('view_count'),
                    'upload_date': info.get('upload_date')
                }
        except Exception as e:
            raise Exception(f"Error fetching video info: {str(e)}")
    
    def download_audio(
        self,
        url: str,
        output_filename: Optional[str] = None,
        progress_callback: Optional[Callable] = None
    ) -> str:
        """
        Download audio from YouTube video
        
        Args:
            url: YouTube video URL
            output_filename: Custom output filename
            progress_callback: Function to call with download progress
            
        Returns:
            Path to downloaded audio file
        """
        # Generate output template
        if output_filename:
            output_template = str(Path(self.output_dir) / output_filename)
        else:
            output_template = str(Path(self.output_dir) / '%(title)s.%(ext)s')
        
        # Progress hook
        def progress_hook(d):
            if progress_callback and d['status'] == 'downloading':
                try:
                    percent = d.get('_percent_str', '0%').strip('%')
                    progress_callback(float(percent), d.get('status'))
                except:
                    pass
            elif progress_callback and d['status'] == 'finished':
                progress_callback(100, 'finished')
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': output_template,
            'progress_hooks': [progress_hook],
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                # Get the final filename
                filename = ydl.prepare_filename(info)
                filename = Path(filename).with_suffix('.mp3')
                
                print(f"Downloaded: {filename}")
                return str(filename)
                
        except Exception as e:
            raise Exception(f"Error downloading audio: {str(e)}")
    
    def validate_url(self, url: str) -> bool:
        """
        Validate if URL is a valid YouTube URL
        
        Args:
            url: URL to validate
            
        Returns:
            True if valid YouTube URL
        """
        youtube_domains = [
            'youtube.com',
            'youtu.be',
            'www.youtube.com',
            'm.youtube.com'
        ]
        
        return any(domain in url.lower() for domain in youtube_domains)
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """
        Extract video ID from YouTube URL
        
        Args:
            url: YouTube URL
            
        Returns:
            Video ID or None
        """
        import re
        
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
            r'youtube\.com\/embed\/([^&\n?#]+)',
            r'youtube\.com\/v\/([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
