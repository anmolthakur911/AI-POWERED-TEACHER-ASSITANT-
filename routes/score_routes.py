"""
Score Routes for AI Teacher Assistant
Handles retrieving scoreboard statistics
"""

from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from utils.logger import setup_logger

score_bp = Blueprint('score', __name__, url_prefix='/api/scores')
db = DatabaseManager()
logger = setup_logger('score_routes')

@score_bp.route('/scoreboard', methods=['GET'])
def get_scoreboard():
    """Get scoreboard statistics for a student"""
    try:
        student_id = request.args.get('student_id', 1)
        stats = db.get_scoreboard_stats(user_id=student_id)
        
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error fetching scoreboard: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
