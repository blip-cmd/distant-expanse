"""
Application factory and configuration
"""

from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize extensions
socketio = SocketIO(cors_allowed_origins='*')

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-this')
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'data/audio')
    app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 2147483648))
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///data/transcripts.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    CORS(app)
    socketio.init_app(app)
    
    # Create data directories
    os.makedirs('data/audio', exist_ok=True)
    os.makedirs('data/transcripts', exist_ok=True)
    os.makedirs('data/temp', exist_ok=True)
    os.makedirs('data/models', exist_ok=True)
    
    # Initialize database
    from app.models.database import init_db
    init_db(app)
    
    # Register blueprints
    from app.api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Register main route
    from app.api.routes import index
    app.add_url_rule('/', 'index', index)
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    
    return app
