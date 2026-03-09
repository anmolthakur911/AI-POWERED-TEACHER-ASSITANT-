"""
Gamification System for Student AI Teacher
Tracks XP, levels, badges, and achievements
"""

import json
import time
from typing import Dict, List, Any


class GamificationSystem:
    """Manages student progress, XP, levels, and achievements"""
    
    # XP required for each level (exponential growth)
    LEVEL_XP = {
        1: 0, 2: 100, 3: 250, 4: 500, 5: 850,
        6: 1300, 7: 1900, 8: 2600, 9: 3500, 10: 5000,
        11: 7000, 12: 9500, 13: 12500, 14: 16000, 15: 20000
    }
    
    # XP rewards for different actions
    XP_REWARDS = {
        'ask_question': 10,
        'correct_answer': 25,
        'complete_quiz': 100,
        'study_streak_day': 50,
        'help_request': 5,
        'practice_problem': 15,
        'perfect_quiz': 200
    }
    
    # Achievement definitions
    ACHIEVEMENTS = {
        'first_question': {
            'name': '🌟 Curious Mind',
            'description': 'Asked your first question',
            'xp_bonus': 50
        },
        'quiz_master': {
            'name': '🎯 Quiz Master',
            'description': 'Completed 10 quizzes',
            'xp_bonus': 200
        },
        'week_streak': {
            'name': '🔥 Week Warrior',
            'description': '7-day learning streak',
            'xp_bonus': 300
        },
        'perfect_score': {
            'name': '💯 Perfectionist',
            'description': 'Got 100% on a quiz',
            'xp_bonus': 150
        },
        'early_bird': {
            'name': '🌅 Early Bird',
            'description': 'Studied before 8 AM',
            'xp_bonus': 100
        },
        'night_owl': {
            'name': '🦉 Night Owl',
            'description': 'Studied after 10 PM',
            'xp_bonus': 100
        },
        'math_whiz': {
            'name': '🧮 Math Whiz',
            'description': 'Solved 50 math problems',
            'xp_bonus': 250
        },
        'science_star': {
            'name': '🔬 Science Star',
            'description': 'Mastered 10 science topics',
            'xp_bonus': 250
        },
        'helpful_friend': {
            'name': '🤝 Helpful Friend',
            'description': 'Helped 5 study buddies',
            'xp_bonus': 200
        },
        'level_10': {
            'name': '👑 Champion',
            'description': 'Reached level 10',
            'xp_bonus': 500
        }
    }
    
    @staticmethod
    def calculate_level(total_xp: int) -> int:
        """Calculate level based on total XP"""
        level = 1
        for lvl, required_xp in sorted(GamificationSystem.LEVEL_XP.items()):
            if total_xp >= required_xp:
                level = lvl
            else:
                break
        return level
    
    @staticmethod
    def xp_for_next_level(current_xp: int) -> Dict[str, int]:
        """Calculate XP needed for next level"""
        current_level = GamificationSystem.calculate_level(current_xp)
        next_level = min(current_level + 1, 15)
        
        current_level_xp = GamificationSystem.LEVEL_XP[current_level]
        next_level_xp = GamificationSystem.LEVEL_XP[next_level]
        
        xp_in_current_level = current_xp - current_level_xp
        xp_needed = next_level_xp - current_level_xp
        
        return {
            'current_level': current_level,
            'next_level': next_level,
            'current_xp': current_xp,
            'xp_in_level': xp_in_current_level,
            'xp_needed': xp_needed,
            'progress_percent': int((xp_in_current_level / xp_needed) * 100) if xp_needed > 0 else 100
        }
    
    @staticmethod
    def award_xp(action: str, multiplier: float = 1.0) -> int:
        """Award XP for an action"""
        base_xp = GamificationSystem.XP_REWARDS.get(action, 0)
        return int(base_xp * multiplier)
    
    @staticmethod
    def check_achievements(student_data: Dict) -> List[str]:
        """Check if student has unlocked any new achievements"""
        unlocked = []
        earned_achievements = student_data.get('achievements', [])
        
        # Check first question
        if 'first_question' not in earned_achievements and student_data.get('questions_asked', 0) >= 1:
            unlocked.append('first_question')
        
        # Check quiz master
        if 'quiz_master' not in earned_achievements and student_data.get('quizzes_completed', 0) >= 10:
            unlocked.append('quiz_master')
        
        # Check week streak
        if 'week_streak' not in earned_achievements and student_data.get('study_streak', 0) >= 7:
            unlocked.append('week_streak')
        
        # Check perfect score
        if 'perfect_score' not in earned_achievements and student_data.get('perfect_quizzes', 0) >= 1:
            unlocked.append('perfect_score')
        
        # Check level 10
        level = GamificationSystem.calculate_level(student_data.get('total_xp', 0))
        if 'level_10' not in earned_achievements and level >= 10:
            unlocked.append('level_10')
        
        return unlocked
    
    @staticmethod
    def get_level_title(level: int) -> str:
        """Get title based on level"""
        titles = {
            1: "Beginner",
            3: "Learner",
            5: "Student",
            7: "Scholar",
            10: "Expert",
            12: "Master",
            15: "Genius"
        }
        
        title = "Beginner"
        for lvl, t in sorted(titles.items()):
            if level >= lvl:
                title = t
        
        return title
    
    @staticmethod
    def format_achievement_notification(achievement_id: str) -> Dict:
        """Format achievement unlock notification"""
        achievement = GamificationSystem.ACHIEVEMENTS.get(achievement_id, {})
        return {
            'id': achievement_id,
            'name': achievement.get('name', 'Achievement'),
            'description': achievement.get('description', ''),
            'xp_bonus': achievement.get('xp_bonus', 0),
            'message': f"🎉 Achievement Unlocked! {achievement.get('name', '')} - {achievement.get('description', '')}"
        }
