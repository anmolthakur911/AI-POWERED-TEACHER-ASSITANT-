"""
Quiz Generation Routes for AI Teacher Assistant
API endpoints for quiz and question paper generation
"""

from flask import Blueprint, request, jsonify, send_file
import time
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from ai.llm_client import LLMClient
from ai.prompt_templates import PromptTemplates
from ai.response_formatter import ResponseFormatter
from utils.validators import Validators
from utils.cache_manager import CacheManager
from utils.export_utils import ExportUtils
from utils.logger import setup_logger

# Create blueprint
quiz_bp = Blueprint('quiz', __name__, url_prefix='/api/quiz')

# Initialize components
db = DatabaseManager()
llm_client = LLMClient()
cache = CacheManager()
logger = setup_logger('quiz_routes')


@quiz_bp.route('/generate', methods=['POST'])
def generate_quiz():
    """Generate a new quiz/question paper"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        # Validate input
        valid, message, validated_data = Validators.validate_quiz_request(data)
        if not valid:
            return jsonify({'success': False, 'error': message}), 400
        
        # Check cache
        cache_params = {
            'subject': validated_data['subject'],
            'topic': validated_data['topic'],
            'grade_level': validated_data['grade_level'],
            'difficulty': validated_data['difficulty'],
            'num_questions': validated_data['num_questions'],
            'question_types': validated_data['question_types']
        }
        
        cached_response = cache.get('quiz', cache_params)
        if cached_response:
            logger.info(f"Returning cached quiz for {validated_data['topic']}")
            return jsonify({
                'success': True,
                'data': cached_response,
                'cached': True
            })
        
        # Generate prompt
        prompt = PromptTemplates.quiz_generation_prompt(
            subject=validated_data['subject'],
            topic=validated_data['topic'],
            grade_level=validated_data['grade_level'],
            difficulty=validated_data['difficulty'],
            num_questions=validated_data['num_questions'],
            question_types=validated_data['question_types']
        )
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=prompt,
            max_tokens=3000,  # Quizzes need more tokens
            system_message="You are an expert educator creating assessment materials."
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        # Format response
        formatted_quiz = ResponseFormatter.format_quiz(response['content'])
        
        # Prepare quiz data for database (convert lists to strings)
        import json
        questions = formatted_quiz.get('questions', [])
        
        quiz_data = {
            'title': formatted_quiz.get('title', f"{validated_data['subject']} Quiz - {validated_data['topic']}"),
            'subject': validated_data['subject'],
            'grade_level': validated_data['grade_level'],
            'difficulty': validated_data['difficulty'],
            'total_questions': validated_data['num_questions'],
            'total_marks': formatted_quiz.get('total_marks', validated_data['num_questions']),
            'questions': json.dumps(questions) if isinstance(questions, list) else str(questions)
        }
        
        # Save to database
        quiz_id = db.save_quiz(user_id, quiz_data)
        
        # Log AI request
        db.log_ai_request(
            user_id=user_id,
            request_type='quiz',
            input_data=validated_data,
            output_data=formatted_quiz,
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        # Cache the response
        cache.set('quiz', cache_params, formatted_quiz)
        
        logger.info(f"Generated quiz ID {quiz_id} for {validated_data['topic']}")
        
        return jsonify({
            'success': True,
            'data': formatted_quiz,
            'quiz_id': quiz_id,
            'tokens_used': response['tokens_used'],
            'cached': False
        })
    
    except Exception as e:
        logger.error(f"Error generating quiz: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@quiz_bp.route('/list', methods=['GET'])
def list_quizzes():
    """Get list of quizzes for a user"""
    try:
        user_id = request.args.get('user_id', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        quizzes = db.get_quizzes(user_id, limit)
        
        return jsonify({
            'success': True,
            'data': quizzes,
            'count': len(quizzes)
        })
    
    except Exception as e:
        logger.error(f"Error listing quizzes: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@quiz_bp.route('/<int:quiz_id>', methods=['GET'])
def get_quiz(quiz_id):
    """Get a specific quiz"""
    try:
        quiz = db.get_quiz(quiz_id)
        
        if not quiz:
            return jsonify({'success': False, 'error': 'Quiz not found'}), 404
        
        return jsonify({
            'success': True,
            'data': quiz
        })
    
    except Exception as e:
        logger.error(f"Error getting quiz: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@quiz_bp.route('/export/<int:quiz_id>', methods=['GET'])
def export_quiz(quiz_id):
    """Export quiz to PDF"""
    try:
        quiz = db.get_quiz(quiz_id)
        
        if not quiz:
            return jsonify({'success': False, 'error': 'Quiz not found'}), 404
        
        # Check if answers should be included
        include_answers = request.args.get('include_answers', 'false').lower() == 'true'
        
        # Create exports directory
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate PDF
        filename = f"quiz_{quiz_id}_{int(time.time())}.pdf"
        output_path = os.path.join(export_dir, filename)
        
        success = ExportUtils.export_quiz_pdf(quiz, output_path, include_answers)
        
        if not success:
            return jsonify({'success': False, 'error': 'Failed to generate PDF'}), 500
        
        return send_file(output_path, as_attachment=True, download_name=filename)
    
    except Exception as e:
        logger.error(f"Error exporting quiz: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
