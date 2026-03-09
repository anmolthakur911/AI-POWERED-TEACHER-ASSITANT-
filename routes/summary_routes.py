"""
Content Summarization Routes for AI Teacher Assistant
API endpoints for summarizing educational content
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
summary_bp = Blueprint('summary', __name__, url_prefix='/api/summary')

# Initialize components
db = DatabaseManager()
llm_client = LLMClient()
cache = CacheManager()
logger = setup_logger('summary_routes')


@summary_bp.route('/generate', methods=['POST'])
def generate_summary():
    """Generate content summary"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        # Validate content
        valid, content = Validators.validate_text_content(
            data.get('content', ''),
            min_length=50,
            max_length=20000
        )
        if not valid:
            return jsonify({'success': False, 'error': content}), 400
        
        # Get optional parameters
        subject = data.get('subject', '')
        summary_length = data.get('summary_length', 'medium')
        title = data.get('title', 'Content Summary')
        
        # Validate summary length
        if summary_length not in ['short', 'medium', 'long']:
            summary_length = 'medium'
        
        # Check cache
        cache_params = {
            'content_hash': hash(content),
            'summary_length': summary_length
        }
        
        cached_response = cache.get('summary', cache_params)
        if cached_response:
            logger.info("Returning cached summary")
            return jsonify({
                'success': True,
                'data': cached_response,
                'cached': True
            })
        
        # Generate prompt
        prompt = PromptTemplates.content_summary_prompt(
            content=content,
            subject=subject,
            summary_length=summary_length
        )
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=prompt,
            max_tokens=1500,
            system_message="You are an expert educator creating concise, accurate summaries."
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        # Format response
        formatted_summary = ResponseFormatter.format_summary(response['content'], content)
        
        # Prepare summary data for database
        summary_data = {
            'title': title,
            'subject': subject,
            'original_content': content[:5000],  # Store first 5000 chars
            'summary': formatted_summary['summary'],
            'summary_length': summary_length
        }
        
        # Save to database
        summary_id = db.save_summary(user_id, summary_data)
        
        # Log AI request
        db.log_ai_request(
            user_id=user_id,
            request_type='summary',
            input_data={'content_length': len(content), 'summary_length': summary_length},
            output_data=formatted_summary,
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        # Cache the response
        cache.set('summary', cache_params, formatted_summary)
        
        logger.info(f"Generated summary ID {summary_id}")
        
        return jsonify({
            'success': True,
            'data': formatted_summary,
            'summary_id': summary_id,
            'tokens_used': response['tokens_used'],
            'cached': False
        })
    
    except Exception as e:
        logger.error(f"Error generating summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@summary_bp.route('/list', methods=['GET'])
def list_summaries():
    """Get list of summaries for a user"""
    try:
        user_id = request.args.get('user_id', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        summaries = db.get_summaries(user_id, limit)
        
        return jsonify({
            'success': True,
            'data': summaries,
            'count': len(summaries)
        })
    
    except Exception as e:
        logger.error(f"Error listing summaries: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@summary_bp.route('/export/<int:summary_id>', methods=['GET'])
def export_summary(summary_id):
    """Export summary to PDF"""
    try:
        # Get summary from database
        summaries = db.get_summaries(user_id=1, limit=1000)  # Get all and filter
        summary = next((s for s in summaries if s['id'] == summary_id), None)
        
        if not summary:
            return jsonify({'success': False, 'error': 'Summary not found'}), 404
        
        # Create exports directory
        export_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate PDF
        filename = f"summary_{summary_id}_{int(time.time())}.pdf"
        output_path = os.path.join(export_dir, filename)
        
        success = ExportUtils.export_summary_pdf(summary, output_path)
        
        if not success:
            return jsonify({'success': False, 'error': 'Failed to generate PDF'}), 500
        
        return send_file(output_path, as_attachment=True, download_name=filename)
    
    except Exception as e:
        logger.error(f"Error exporting summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
