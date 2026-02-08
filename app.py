"""
Distant Expanse Audio Processor
Main application entry point
"""

from app import create_app
import os

if __name__ == '__main__':
    app = create_app()
    
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('FLASK_ENV') == 'development'
    
    print(f"Starting Distant Expanse on {host}:{port}")
    print(f"Open your browser to http://localhost:{port}")
    
    app.run(host=host, port=port, debug=debug)
