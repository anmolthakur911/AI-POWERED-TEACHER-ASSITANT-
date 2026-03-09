"""
Student Analytics Routes for AI Teacher Assistant
API endpoints for student performance analysis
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
from utils.export_utils import ExportUtils
from utils.logger import setup_logger

# Create blueprint
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

# Initialize components
db = DatabaseManager()
llm_client = LLMClient()
logger = setup_logger('analytics_routes')


@analytics_bp.route('/analyze', methods=['POST'])
def analyze_student_performance():
    """Analyze student performance and provide recommendations"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        # Validate required fields
        student_name = data.get('student_name', '').strip()
        if not student_name:
            return jsonify({'success': False, 'error': 'Student name is required'}), 400
        
        # Validate marks
        valid, marks_obtained = Validators.validate_marks(data.get('marks_obtained', 0))
        if not valid:
            return jsonify({'success': False, 'error': marks_obtained}), 400
        
        valid, total_marks = Validators.validate_marks(data.get('total_marks', 100))
        if not valid:
            return jsonify({'success': False, 'error': total_marks}), 400
        
        # Calculate percentage
        percentage = (marks_obtained / total_marks * 100) if total_marks > 0 else 0
        
        # Prepare student data
        student_data = {
            'student_name': student_name,
            'subject': data.get('subject', ''),
            'grade_level': data.get('grade_level', ''),
            'test_name': data.get('test_name', ''),
            'marks_obtained': marks_obtained,
            'total_marks': total_marks,
            'percentage': round(percentage, 2),
            'attendance_percentage': data.get('attendance_percentage'),
            'weak_areas': data.get('weak_areas', []),
            'previous_performance': data.get('previous_performance', '')
        }
        
        # Generate analysis prompt
        prompt = PromptTemplates.student_analysis_prompt(student_data)
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=prompt,
            max_tokens=1500,
            system_message="You are an educational analyst helping teachers understand and support student performance."
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        # Format response
        formatted_analysis = ResponseFormatter.format_student_analysis(response['content'])
        
        # Prepare performance data for database
        performance_data = {
            'student_name': student_name,
            'subject': student_data['subject'],
            'grade_level': student_data['grade_level'],
            'test_name': student_data['test_name'],
            'marks_obtained': marks_obtained,
            'total_marks': total_marks,
            'percentage': percentage,
            'attendance_percentage': student_data.get('attendance_percentage'),
            'weak_areas': student_data.get('weak_areas', []),
            'recommendations': formatted_analysis.get('full_analysis', ''),
            'test_date': data.get('test_date')
        }
        
        # Save to database
        performance_id = db.save_student_performance(user_id, performance_data)
        
        # Log AI request
        db.log_ai_request(
            user_id=user_id,
            request_type='analytics',
            input_data=student_data,
            output_data=formatted_analysis,
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        logger.info(f"Analyzed performance for {student_name}, ID {performance_id}")
        
        return jsonify({
            'success': True,
            'data': formatted_analysis,
            'performance_id': performance_id,
            'percentage': percentage,
            'tokens_used': response['tokens_used']
        })
    
    except Exception as e:
        logger.error(f"Error analyzing student performance: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@analytics_bp.route('/performance/list', methods=['GET'])
def list_student_performance():
    """Get student performance records"""
    try:
        user_id = request.args.get('user_id', 1, type=int)
        student_name = request.args.get('student_name')
        limit = request.args.get('limit', 50, type=int)
        
        records = db.get_student_performance(user_id, student_name, limit)
        
        return jsonify({
            'success': True,
            'data': records,
            'count': len(records)
        })
    
    except Exception as e:
        logger.error(f"Error listing performance records: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@analytics_bp.route('/performance/export', methods=['GET'])
def export_performance_data():
    """Export student performance data to CSV"""
    try:
        user_id = request.args.get('user_id', 1, type=int)
        student_name = request.args.get('student_name')
        
        records = db.get_student_performance(user_id, student_name, limit=1000)
        
        if not records:
            return jsonify({'success': False, 'error': 'No performance data found'}), 404
        
        # Create exports directory
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate CSV
        filename = f"student_performance_{int(time.time())}.csv"
        output_path = os.path.join(export_dir, filename)
        
        success = ExportUtils.export_student_performance_csv(records, output_path)
        
        if not success:
            return jsonify({'success': False, 'error': 'Failed to generate CSV'}), 500
        
        return send_file(output_path, as_attachment=True, download_name=filename)
    
    except Exception as e:
        logger.error(f"Error exporting performance data: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
