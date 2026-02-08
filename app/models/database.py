"""
Database models and initialization
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session, relationship
from datetime import datetime
import os

Base = declarative_base()

class Project(Base):
    """Project model for organizing transcripts"""
    __tablename__ = 'projects'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    transcripts = relationship('Transcript', back_populates='project', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'transcript_count': len(self.transcripts)
        }


class Transcript(Base):
    """Transcript model for storing processed audio"""
    __tablename__ = 'transcripts'
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255))
    duration = Column(Float)
    language = Column(String(10))
    content = Column(Text)
    metadata = Column(JSON)
    status = Column(String(50), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship('Project', back_populates='transcripts')
    speakers = relationship('Speaker', back_populates='transcript', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'duration': self.duration,
            'language': self.language,
            'content': self.content,
            'metadata': self.metadata,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'speakers': [s.to_dict() for s in self.speakers]
        }


class Speaker(Base):
    """Speaker model for diarization data"""
    __tablename__ = 'speakers'
    
    id = Column(Integer, primary_key=True)
    transcript_id = Column(Integer, ForeignKey('transcripts.id'), nullable=False)
    speaker_id = Column(String(50))
    speaker_name = Column(String(255))
    segments = Column(JSON)
    
    transcript = relationship('Transcript', back_populates='speakers')
    
    def to_dict(self):
        return {
            'id': self.id,
            'transcript_id': self.transcript_id,
            'speaker_id': self.speaker_id,
            'speaker_name': self.speaker_name,
            'segments': self.segments
        }


class Job(Base):
    """Job model for tracking processing tasks"""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    job_type = Column(String(50), nullable=False)
    status = Column(String(50), default='pending')
    progress = Column(Float, default=0.0)
    result = Column(JSON)
    error = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'job_type': self.job_type,
            'status': self.status,
            'progress': self.progress,
            'result': self.result,
            'error': self.error,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }


# Database session management
db_session = None
engine = None

def init_db(app):
    """Initialize database with Flask app"""
    global db_session, engine
    
    database_url = app.config['SQLALCHEMY_DATABASE_URI']
    engine = create_engine(database_url, echo=False)
    
    session_factory = sessionmaker(bind=engine)
    db_session = scoped_session(session_factory)
    
    Base.query = db_session.query_property()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Teardown
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db_session.remove()


def get_session():
    """Get database session"""
    return db_session
