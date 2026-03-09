"""
Configuration Management for AI Teacher Assistant
Handles environment variables and application settings
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Application configuration class"""
    
    # Base directory
    BASE_DIR = Path(__file__).parent.absolute()
    
    # Google Gemini Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    MAX_TOKENS = int(os.getenv('MAX_TOKENS', 2000))
    TEMPERATURE = float(os.getenv('TEMPERATURE', 0.7))
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database Configuration
    DATABASE_PATH = os.path.join(BASE_DIR, os.getenv('DATABASE_PATH', 'database/teacher_assistant.db'))
    
    # Cache Configuration
    CACHE_ENABLED = os.getenv('CACHE_ENABLED', 'True').lower() == 'true'
    CACHE_DIR = os.path.join(BASE_DIR, os.getenv('CACHE_DIR', 'cache'))
    CACHE_TTL = int(os.getenv('CACHE_TTL', 3600))  # 1 hour default
    
    # Server Configuration
    HOST = os.getenv('HOST', '127.0.0.1')
    PORT = int(os.getenv('PORT', 5000))
    
    # Application Settings
    OFFLINE_MODE = os.getenv('OFFLINE_MODE', 'False').lower() == 'true'
    
    # Supported subjects
    SUBJECTS = [
        'Maths', 'Physics', 'Chemistry', 'English'
    ]
    
    # Grade levels
    GRADE_LEVELS = [
        'Grade 6', 'Grade 7', 'Grade 8', 'Grade 9', 'Grade 10',
        'Grade 11', 'Grade 12', 'Undergraduate', 'Postgraduate'
    ]
    
    # Difficulty levels
    DIFFICULTY_LEVELS = ['Easy', 'Medium', 'Hard', 'Mixed']
    
    # Question types
    QUESTION_TYPES = ['MCQ', 'Short Answer', 'Long Answer', 'True/False', 'Fill in the Blanks']
    
    @classmethod
    def validate_config(cls):
        """Validate critical configuration settings"""
        errors = []
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is not set. Please add it to .env file")
        
        # Create necessary directories
        os.makedirs(os.path.dirname(cls.DATABASE_PATH), exist_ok=True)
        if cls.CACHE_ENABLED:
            os.makedirs(cls.CACHE_DIR, exist_ok=True)
        
        return errors
    
    @classmethod
    def get_config_summary(cls):
        """Get configuration summary for logging"""
        return {
            'model': cls.GEMINI_MODEL,
            'database': cls.DATABASE_PATH,
            'cache_enabled': cls.CACHE_ENABLED,
            'offline_mode': cls.OFFLINE_MODE,
            'debug': cls.DEBUG
        }


# Validate configuration on import
config_errors = Config.validate_config()
if config_errors:
    print("⚠️  Configuration Warnings:")
    for error in config_errors:
        print(f"  - {error}")
