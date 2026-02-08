"""
REST API routes and endpoints
"""

from flask import Blueprint, request, jsonify, render_template, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from pathlib import Path
import traceback

from app.models import get_session, Transcript, Job, Project
from app.core import AudioProcessor, Transcriber, YouTubeHandler
from app.services.file_manager import FileManager

# Create blueprint
api_bp = Blueprint('api', __name__)

# Initialize services
transcriber = None
file_manager = FileManager()
youtube_handler = YouTubeHandler()

def get_transcriber():
    """Lazy load transcriber"""
    global transcriber
    if transcriber is None:
        model_size = os.getenv('MODEL_SIZE', 'medium')
        transcriber = Transcriber(model_size=model_size)
        transcriber.load_model()
    return transcriber


@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload audio file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file
        if not AudioProcessor.is_supported_format(file.filename):
            return jsonify({'error': 'Unsupported file format'}), 400
        
        # Save file
        filename = file_manager.save_upload(file)
        file_path = file_manager.get_file_path(filename)
        
        # Validate audio
        is_valid, error = AudioProcessor.validate_audio_file(file_path)
        if not is_valid:
            file_manager.delete_file(filename)
            return jsonify({'error': error}), 400
        
        # Get audio info
        info = AudioProcessor.get_audio_info(file_path)
        
        # Create transcript record
        session = get_session()
        transcript = Transcript(
            filename=filename,
            original_filename=file.filename,
            duration=info.get('duration'),
            status='uploaded',
            metadata=info
        )
        session.add(transcript)
        session.commit()
        
        return jsonify({
            'success': True,
            'transcript_id': transcript.id,
            'filename': filename,
            'duration': info.get('duration'),
            'size': info.get('size')
        })
        
    except Exception as e:
        print(f"Upload error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """Start transcription job"""
    try:
        data = request.get_json()
        transcript_id = data.get('transcript_id')
        language = data.get('language')
        
        if not transcript_id:
            return jsonify({'error': 'transcript_id required'}), 400
        
        # Get transcript record
        session = get_session()
        transcript = session.query(Transcript).get(transcript_id)
        
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        # Create job
        job = Job(
            job_type='transcription',
            status='pending'
        )
        session.add(job)
        session.commit()
        
        # Start transcription in background
        # For MVP, we'll do it synchronously
        try:
            job.status = 'processing'
            job.started_at = datetime.utcnow()
            session.commit()
            
            # Get file path
            file_path = file_manager.get_file_path(transcript.filename)
            
            # Transcribe
            transcriber_instance = get_transcriber()
            result = transcriber_instance.transcribe(
                file_path,
                language=language
            )
            
            # Update transcript
            transcript.content = result['text']
            transcript.language = result['language']
            transcript.status = 'completed'
            transcript.metadata = {
                **transcript.metadata,
                'transcription': {
                    'segments': result['segments'],
                    'duration': result['duration']
                }
            }
            
            # Update job
            job.status = 'completed'
            job.progress = 100
            job.completed_at = datetime.utcnow()
            job.result = {'transcript_id': transcript.id}
            
            session.commit()
            
            return jsonify({
                'success': True,
                'job_id': job.id,
                'transcript': transcript.to_dict()
            })
            
        except Exception as e:
            job.status = 'failed'
            job.error = str(e)
            job.completed_at = datetime.utcnow()
            transcript.status = 'failed'
            session.commit()
            raise e
        
    except Exception as e:
        print(f"Transcription error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcripts', methods=['GET'])
def get_transcripts():
    """Get all transcripts"""
    try:
        session = get_session()
        transcripts = session.query(Transcript).order_by(Transcript.created_at.desc()).all()
        
        return jsonify({
            'transcripts': [t.to_dict() for t in transcripts]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcripts/<int:transcript_id>', methods=['GET'])
def get_transcript(transcript_id):
    """Get specific transcript"""
    try:
        session = get_session()
        transcript = session.query(Transcript).get(transcript_id)
        
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        return jsonify(transcript.to_dict())
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcripts/<int:transcript_id>', methods=['PUT'])
def update_transcript(transcript_id):
    """Update transcript"""
    try:
        data = request.get_json()
        
        session = get_session()
        transcript = session.query(Transcript).get(transcript_id)
        
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        # Update fields
        if 'content' in data:
            transcript.content = data['content']
        
        session.commit()
        
        return jsonify({
            'success': True,
            'transcript': transcript.to_dict()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcripts/<int:transcript_id>', methods=['DELETE'])
def delete_transcript(transcript_id):
    """Delete transcript"""
    try:
        session = get_session()
        transcript = session.query(Transcript).get(transcript_id)
        
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        # Delete file
        file_manager.delete_file(transcript.filename)
        
        # Delete record
        session.delete(transcript)
        session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/transcripts/<int:transcript_id>/export', methods=['POST'])
def export_transcript(transcript_id):
    """Export transcript to file"""
    try:
        data = request.get_json()
        format_type = data.get('format', 'txt')
        
        session = get_session()
        transcript = session.query(Transcript).get(transcript_id)
        
        if not transcript:
            return jsonify({'error': 'Transcript not found'}), 404
        
        # Export
        export_path = file_manager.export_transcript(transcript, format_type)
        
        return send_file(
            export_path,
            as_attachment=True,
            download_name=f"{Path(transcript.original_filename).stem}.{format_type}"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/youtube', methods=['POST'])
def process_youtube():
    """Process YouTube URL"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL required'}), 400
        
        if not youtube_handler.validate_url(url):
            return jsonify({'error': 'Invalid YouTube URL'}), 400
        
        # Get video info
        info = youtube_handler.get_video_info(url)
        
        # Download audio
        audio_path = youtube_handler.download_audio(url)
        filename = Path(audio_path).name
        
        # Create transcript record
        session = get_session()
        transcript = Transcript(
            filename=filename,
            original_filename=info['title'] + '.mp3',
            duration=info['duration'],
            status='uploaded',
            metadata={
                'youtube': info,
                'source': 'youtube',
                'url': url
            }
        )
        session.add(transcript)
        session.commit()
        
        return jsonify({
            'success': True,
            'transcript_id': transcript.id,
            'info': info
        })
        
    except Exception as e:
        print(f"YouTube error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/search', methods=['GET'])
def search_transcripts():
    """Search transcripts"""
    try:
        query = request.args.get('q', '')
        
        if not query:
            return jsonify({'results': []})
        
        session = get_session()
        transcripts = session.query(Transcript).filter(
            Transcript.content.like(f'%{query}%')
        ).all()
        
        return jsonify({
            'results': [t.to_dict() for t in transcripts]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/jobs/<int:job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get job status"""
    try:
        session = get_session()
        job = session.query(Job).get(job_id)
        
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        return jsonify(job.to_dict())
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Main route
def index():
    """Serve main page"""
    return render_template('index.html')
