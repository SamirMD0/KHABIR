import os
from flask import Flask, render_template
from flask_cors import CORS
from flask_migrate import Migrate
from backend.database.models import db
from .routes.generate_simulation_video import generate_bp
from .routes.dashboard import dashboard_bp
import requests
from .routes.auth import auth_bp
from livereload import Server
from .routes.poll import poll_bp
from dotenv import load_dotenv

load_dotenv()

migrate = Migrate()

def warmup_ollama():
    try:
        print("Warming up Ollama...")
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "llama3",
            "prompt": "Just reply: ready",
            "stream": False
        }, timeout=15)
        print("Ollama warmup complete:", r.json().get("response"))
    except Exception as e:
        print("⚠️ Ollama warmup failed:", e)

def create_app():
    app = Flask(__name__)
    
    # Enable CORS for all routes
    CORS(app)
    
    # Configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, '..', 'database', 'accident.db')
    
    # ⚠️ SECURITY: Session configuration
    app.config.update(
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{db_path}',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=os.path.join(basedir, 'static', 'videos'),
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16MB upload limit
        
        # ⚠️ CRITICAL: Session security settings
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-key-change-in-production'),  # Use env variable
        SESSION_COOKIE_SECURE=os.getenv('FLASK_ENV') == 'production',  # HTTPS only in production
        SESSION_COOKIE_HTTPONLY=True,  # Prevent JavaScript access to session cookie
        SESSION_COOKIE_SAMESITE='Lax',  # CSRF protection
        PERMANENT_SESSION_LIFETIME=86400  # 24 hours
    )
    
    # Initialize database
    db.init_app(app)
    migrate.init_app(app, db)
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register routes
    register_routes(app)
    
    return app

def register_blueprints(app):
    """Register all application blueprints"""
    from .routes.upload import upload_bp
    from .routes.analyze import analyze_bp
    from .routes.result import result_bp
    from .routes.chat import chat_bp
    
    app.register_blueprint(upload_bp, url_prefix='/api')
    app.register_blueprint(analyze_bp, url_prefix='/api')
    app.register_blueprint(result_bp, url_prefix='/api')
    app.register_blueprint(chat_bp, url_prefix='/api')
    app.register_blueprint(generate_bp, url_prefix='/api')
  
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(poll_bp)

def register_routes(app):
    """Register main application routes"""
    @app.route("/")
    def home():
        return render_template("index.html")
    
    @app.route('/static/<path:filename>')
    def serve_static(filename):
        return send_from_directory(os.path.join(app.root_path, 'static'), filename)

def initialize_database(app):
    """Initialize database tables"""
    with app.app_context():
        db_dir = os.path.dirname(app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', ''))
        os.makedirs(db_dir, exist_ok=True)
        db.create_all()
        print(f"Database initialized at {db_dir}")

if __name__ == "__main__":
    app = create_app()
    initialize_database(app)

    if os.environ.get("WARMUP_OLLAMA", "true") == "true":
        warmup_ollama()

    from pathlib import Path
    base_dir = Path(__file__).resolve().parent
    template_dir = base_dir / "templates"
    static_dir = base_dir / "static"

    server = Server(app.wsgi_app)
    server.watch(str(template_dir), delay=0.5)
    server.watch(str(static_dir), delay=0.5)
    server.serve(port=5000, host="0.0.0.0", debug=True)
   

