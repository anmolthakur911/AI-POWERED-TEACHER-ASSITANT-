"""
Lesson Planning Routes for AI Teacher Assistant
API endpoints for lesson plan generation and management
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
lesson_bp = Blueprint('lesson', __name__, url_prefix='/api/lesson')

# Initialize components
db = DatabaseManager()
llm_client = LLMClient()
cache = CacheManager()
logger = setup_logger('lesson_routes')


@lesson_bp.route('/generate', methods=['POST'])
def generate_lesson_plan():
    """Generate a new lesson plan"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)  # Default to admin user
        
        # Validate input
        valid, message, validated_data = Validators.validate_lesson_plan_request(data)
        if not valid:
            return jsonify({'success': False, 'error': message}), 400
        
        # Check cache first
        cache_params = {
            'subject': validated_data['subject'],
            'topic': validated_data['topic'],
            'grade_level': validated_data['grade_level'],
            'duration': validated_data['duration']
        }
        
        cached_response = cache.get('lesson_plan', cache_params)
        if cached_response:
            logger.info(f"Returning cached lesson plan for {validated_data['topic']}")
            return jsonify({
                'success': True,
                'data': cached_response,
                'cached': True
            })
        
        # Generate prompt
        prompt = PromptTemplates.lesson_plan_prompt(
            subject=validated_data['subject'],
            topic=validated_data['topic'],
            grade_level=validated_data['grade_level'],
            duration=validated_data['duration'],
            additional_requirements=validated_data.get('additional_requirements', '')
        )
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=prompt,
            system_message="You are an expert educational content creator specializing in lesson planning."
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        # Format response
        formatted_lesson = ResponseFormatter.format_lesson_plan(response['content'])
        
        # Prepare lesson data for database (convert all fields to strings)
        objectives = formatted_lesson.get('objectives', [])
        materials = formatted_lesson.get('materials', [])
        
        lesson_data = {
            'title': formatted_lesson.get('title', f"{validated_data['subject']} - {validated_data['topic']}"),
            'subject': validated_data['subject'],
            'grade_level': validated_data['grade_level'],
            'duration': validated_data['duration'],
            'topic': validated_data['topic'],
            'objectives': '\n'.join(objectives) if isinstance(objectives, list) else str(objectives),
            'content': str(formatted_lesson.get('content', '')),
            'activities': str(formatted_lesson.get('activities', '')),
            'assessment': str(formatted_lesson.get('assessment', '')),
            'resources': '\n'.join(materials) if isinstance(materials, list) else str(materials)
        }
        
        # Save to database
        lesson_id = db.save_lesson_plan(user_id, lesson_data)
        
        # Log AI request
        db.log_ai_request(
            user_id=user_id,
            request_type='lesson_plan',
            input_data=validated_data,
            output_data=formatted_lesson,
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        # Cache the response
        cache.set('lesson_plan', cache_params, formatted_lesson)
        
        logger.info(f"Generated lesson plan ID {lesson_id} for {validated_data['topic']}")
        
        return jsonify({
            'success': True,
            'data': formatted_lesson,
            'lesson_id': lesson_id,
            'tokens_used': response['tokens_used'],
            'cached': False
        })
    
    except Exception as e:
        logger.error(f"Error generating lesson plan: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@lesson_bp.route('/list', methods=['GET'])
def list_lesson_plans():
    """Get list of lesson plans for a user"""
    try:
        user_id = request.args.get('user_id', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        lessons = db.get_lesson_plans(user_id, limit)
        
        return jsonify({
            'success': True,
            'data': lessons,
            'count': len(lessons)
        })
    
    except Exception as e:
        logger.error(f"Error listing lesson plans: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@lesson_bp.route('/<int:lesson_id>', methods=['GET'])
def get_lesson_plan(lesson_id):
    """Get a specific lesson plan"""
    try:
        lesson = db.get_lesson_plan(lesson_id)
        
        if not lesson:
            return jsonify({'success': False, 'error': 'Lesson plan not found'}), 404
        
        return jsonify({
            'success': True,
            'data': lesson
        })
    
    except Exception as e:
        logger.error(f"Error getting lesson plan: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@lesson_bp.route('/export/<int:lesson_id>', methods=['GET'])
def export_lesson_plan(lesson_id):
    """Export lesson plan to PDF"""
    try:
        lesson = db.get_lesson_plan(lesson_id)
        
        if not lesson:
            return jsonify({'success': False, 'error': 'Lesson plan not found'}), 404
        
        # Create exports directory
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate PDF
        filename = f"lesson_plan_{lesson_id}_{int(time.time())}.pdf"
        output_path = os.path.join(export_dir, filename)
        
        success = ExportUtils.export_lesson_plan_pdf(lesson, output_path)
        
        if not success:
            return jsonify({'success': False, 'error': 'Failed to generate PDF'}), 500
        
        return send_file(output_path, as_attachment=True, download_name=filename)
    
    except Exception as e:
        logger.error(f"Error exporting lesson plan: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
