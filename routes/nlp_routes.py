"""
Natural Language Processing Routes for AI Teacher Assistant
API endpoints for conversational queries
"""

from flask import Blueprint, request, jsonify
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ai.llm_client import LLMClient
from ai.prompt_templates import PromptTemplates
from database.db_manager import DatabaseManager
from utils.logger import setup_logger

# Create blueprint
nlp_bp = Blueprint('nlp', __name__, url_prefix='/api/nlp')

# Initialize components
llm_client = LLMClient()
db = DatabaseManager()
logger = setup_logger('nlp_routes')


@nlp_bp.route('/query', methods=['POST'])
def process_natural_language_query():
    """Process natural language query from teacher"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 1)
        
        query = data.get('query', '').strip()
        if not query:
            return jsonify({'success': False, 'error': 'Query is required'}), 400
        
        if len(query) > 1000:
            return jsonify({'success': False, 'error': 'Query too long (max 1000 characters)'}), 400
        
        # Get optional context
        context = data.get('context', '')
        
        # Generate prompt
        prompt = PromptTemplates.natural_language_query_prompt(query, context)
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=prompt,
            max_tokens=1000,
            system_message="You are a helpful AI assistant for teachers. Provide clear, actionable responses."
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        # Log AI request
        db.log_ai_request(
            user_id=user_id,
            request_type='nlp_query',
            input_data={'query': query, 'context': context},
            output_data={'response': response['content']},
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        logger.info(f"Processed NLP query: {query[:50]}...")
        
        return jsonify({
            'success': True,
            'response': response['content'],
            'tokens_used': response['tokens_used']
        })
    
    except Exception as e:
        logger.error(f"Error processing NLP query: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@nlp_bp.route('/suggestions', methods=['GET'])
def get_query_suggestions():
    """Get example queries teachers can ask"""
    suggestions = [
        "Create a 45-minute lesson plan for teaching photosynthesis to Grade 8 students",
        "Generate 10 MCQ questions on Newton's Laws of Motion for Grade 11",
        "Summarize this chapter on World War II",
        "Analyze the performance of a student who scored 65/100 in Mathematics",
        "Create a quiz on Python programming basics with 15 questions",
        "Generate a lesson plan for teaching quadratic equations",
        "What are some effective teaching strategies for visual learners?",
        "How can I improve student engagement in online classes?"
    ]
    
    return jsonify({
        'success': True,
        'suggestions': suggestions
    })
