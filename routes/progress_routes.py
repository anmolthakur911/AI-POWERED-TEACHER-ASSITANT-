"""
Progress Routes
Handles student progress tracking, stats, and gamification display
"""

from flask import Blueprint, render_template, jsonify, request
import json
import os
import sys

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from utils.gamification import GamificationSystem

progress_bp = Blueprint('progress', __name__)
db = DatabaseManager()

@progress_bp.route('/progress')
def progress_page():
    """Render the student progress page"""
    # In a real app, successful login would provide the student_id
    # Here we default to student_id=1 for demo purposes
    student_id = 1 
    
    # Get gamification data
    student_data = get_student_data(student_id)
    
    # Calculate level info
    level_info = GamificationSystem.xp_for_next_level(student_data.get('total_xp', 0))
    current_level = level_info['current_level']
    level_title = GamificationSystem.get_level_title(current_level)
    
    # Get achievements
    achievements_unlocked = student_data.get('achievements', [])
    all_achievements = []
    
    for aid, ach_data in GamificationSystem.ACHIEVEMENTS.items():
        is_unlocked = aid in achievements_unlocked
        all_achievements.append({
            'id': aid,
            'name': ach_data['name'],
            'description': ach_data['description'],
            'xp_bonus': ach_data['xp_bonus'],
            'unlocked': is_unlocked,
            'icon': get_achievement_icon(aid)
        })
    
    return render_template('progress.html', 
                          student_data=student_data,
                          level_info=level_info,
                          level_title=level_title,
                          achievements=all_achievements)

def get_student_data(student_id):
    """Helper to get student data from DB"""
    try:
        result = db.execute_query(
            "SELECT data FROM student_progress WHERE student_id = ?",
            (student_id,),
            fetch_one=True
        )
        if result and result.get('data'):
            return json.loads(result['data'])
    except Exception as e:
        print(f"Error fetching student data: {e}")
    
    # Return default if not found
    return {
        'total_xp': 0,
        'questions_asked': 0,
        'quizzes_completed': 0,
        'study_streak': 0,
        'achievements': []
    }

def get_achievement_icon(achievement_id):
    """Map achievement IDs to emojis/icons"""
    icons = {
        'first_question': '🌟',
        'quiz_master': '🎯',
        'week_streak': '🔥',
        'perfect_score': '💯',
        'early_bird': '🌅',
        'night_owl': '🦉',
        'math_whiz': '🧮',
        'science_star': '🔬',
        'helpful_friend': '🤝',
        'level_10': '👑'
    }
    return icons.get(achievement_id, '🏆')
