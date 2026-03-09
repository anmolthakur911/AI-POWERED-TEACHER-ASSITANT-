"""
Main Flask Application for AI Teacher Assistant
Central application with all routes and configurations
"""

from flask import Flask, jsonify, render_template
from flask_cors import CORS
import os
import sys

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from database.db_manager import DatabaseManager
from utils.logger import setup_logger
from utils.cache_manager import CacheManager

# Import route blueprints
from routes.lesson_routes import lesson_bp
from routes.quiz_routes import quiz_bp
from routes.summary_routes import summary_bp
from routes.analytics_routes import analytics_bp
from routes.nlp_routes import nlp_bp
from routes.chat_routes import chat_bp  # NEW: Student chat interface
from routes.progress_routes import progress_bp  # NEW: Progress page
from routes.pdf_routes import pdf_bp
from routes.score_routes import score_bp


def create_app():
    """Create and configure Flask application"""
    
    app = Flask(__name__,
                template_folder='web/templates',
                static_folder='web/static')
    
    # Load configuration
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app)
    
    # Setup logger
    logger = setup_logger('app')
    
    # Initialize database
    try:
        db = DatabaseManager()
        logger.info("✓ Database initialized successfully")
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
    
    # Initialize cache
    try:
        cache = CacheManager()
        logger.info("✓ Cache manager initialized")
    except Exception as e:
        logger.error(f"✗ Cache initialization failed: {e}")
    
    # Register blueprints
    app.register_blueprint(lesson_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(summary_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(nlp_bp)
    app.register_blueprint(chat_bp)  # NEW: Student chat
    app.register_blueprint(progress_bp)  # NEW: Progress page
    app.register_blueprint(pdf_bp)
    app.register_blueprint(score_bp)
    
    logger.info("✓ All route blueprints registered")
    
    # ==================== WEB ROUTES ====================
    
    @app.route('/')
    def index():
        """Home page - Student Chat Interface"""
        return render_template('index.html')
    
    @app.route('/lesson-planner')
    def lesson_planner():
        """Lesson planner page"""
        return render_template('lesson_planner.html')
    
    @app.route('/quiz-generator')
    def quiz_generator():
        """Quiz generator page"""
        return render_template('quiz_generator.html')
    
    @app.route('/summarizer')
    def summarizer():
        """Content summarizer page"""
        return render_template('summarizer.html')
    
    @app.route('/analytics')
    def analytics():
        """Student analytics page"""
        return render_template('analytics.html')
    
    # ==================== API ROUTES ====================
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'version': '1.0.0',
            'config': Config.get_config_summary()
        })
    
    @app.route('/api/stats', methods=['GET'])
    def get_stats():
        """Get application statistics"""
        try:
            cache_stats = cache.get_cache_stats()
            
            return jsonify({
                'success': True,
                'stats': {
                    'cache': cache_stats,
                    'database': 'connected',
                    'llm': 'configured'
                }
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/config', methods=['GET'])
    def get_config():
        """Get public configuration"""
        return jsonify({
            'success': True,
            'config': {
                'subjects': Config.SUBJECTS,
                'grade_levels': Config.GRADE_LEVELS,
                'difficulty_levels': Config.DIFFICULTY_LEVELS,
                'question_types': Config.QUESTION_TYPES,
                'cache_enabled': Config.CACHE_ENABLED,
                'offline_mode': Config.OFFLINE_MODE
            }
        })
    
    # ==================== ERROR HANDLERS ====================
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({'success': False, 'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        logger.error(f"Internal server error: {error}")
        return jsonify({'success': False, 'error': 'Internal server error'}), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 errors"""
        return jsonify({'success': False, 'error': 'Bad request'}), 400
    
    # ==================== STARTUP MESSAGE ====================
    
    # Print startup message (moved from before_first_request for Flask 3.0 compatibility)
    logger.info("="*60)
    logger.info("🎓 AI-Powered Teacher Assistant")
    logger.info("="*60)
    logger.info(f"Server: http://{Config.HOST}:{Config.PORT}")
    logger.info(f"Environment: {Config.FLASK_ENV}")
    logger.info(f"Debug Mode: {Config.DEBUG}")
    logger.info(f"LLM Model: {Config.GEMINI_MODEL}")
    logger.info(f"Cache Enabled: {Config.CACHE_ENABLED}")
    logger.info(f"Offline Mode: {Config.OFFLINE_MODE}")
    logger.info("="*60)
    
    # Validate configuration
    config_errors = Config.validate_config()
    if config_errors:
        logger.warning("⚠️  Configuration Issues:")
        for error in config_errors:
            logger.warning(f"  - {error}")
    
    return app


# Create app instance
app = create_app()


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎓 AI-Powered Teacher Assistant")
    print("="*60)
    print(f"Starting server at http://{Config.HOST}:{Config.PORT}")
    print(f"Environment: {Config.FLASK_ENV}")
    print(f"Debug Mode: {Config.DEBUG}")
    print("="*60 + "\n")
    
    # Validate configuration before starting
    config_errors = Config.validate_config()
    if config_errors:
        print("⚠️  Configuration Warnings:")
        for error in config_errors:
            print(f"  - {error}")
        print()
    
    # Run the application
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
