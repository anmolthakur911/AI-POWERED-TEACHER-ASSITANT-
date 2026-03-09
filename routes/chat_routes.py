"""
Chat Routes for Student AI Teacher
Handles student questions and AI responses with gamification
"""

from flask import Blueprint, request, jsonify
import time
import os
import sys
import json
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from ai.llm_client import LLMClient
from utils.logger import setup_logger
from utils.gamification import GamificationSystem
from utils.visual_learning import VisualLearning

# Create blueprint
chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')

# Initialize components
db = DatabaseManager()
llm_client = LLMClient()
logger = setup_logger('chat_routes')


@chat_bp.route('/message', methods=['POST'])
def send_message():
    """Handle student message and return AI response with gamification"""
    try:
        data = request.get_json()
        
        # Extract data
        message = data.get('message', '').strip()
        subject = data.get('subject', 'General')
        grade_level = data.get('grade_level', 'Middle School')
        mode = data.get('mode', 'learn')
        chat_history = data.get('chat_history', [])
        student_id = data.get('student_id', 1)
        
        if not message:
            return jsonify({'success': False, 'error': 'Message is required'}), 400
        
        # Get student data for gamification
        student_data = get_student_data(student_id)
        
        # Award XP for asking a question
        xp_earned = GamificationSystem.award_xp('ask_question')
        student_data['total_xp'] = student_data.get('total_xp', 0) + xp_earned
        student_data['questions_asked'] = student_data.get('questions_asked', 0) + 1
        
        # Check for achievements
        new_achievements = GamificationSystem.check_achievements(student_data)
        achievement_notifications = []
        for achievement_id in new_achievements:
            achievement = GamificationSystem.format_achievement_notification(achievement_id)
            achievement_notifications.append(achievement)
            student_data['total_xp'] += achievement['xp_bonus']
            student_data.setdefault('achievements', []).append(achievement_id)
        
        # Calculate level progress
        level_info = GamificationSystem.xp_for_next_level(student_data['total_xp'])
        level_title = GamificationSystem.get_level_title(level_info['current_level'])
        
        # Build context-aware prompt
        system_message = build_system_prompt(subject, grade_level, mode)
        
        # Add study buddy mode enhancement
        if mode == 'practice':
            system_message += "\n\nOccasionally ask the student questions to test their understanding. Guide them to discover answers rather than just telling them."
        
        # Build conversation context
        conversation = build_conversation_context(chat_history, message)
        
        # Call LLM
        start_time = time.time()
        response = llm_client.generate_completion(
            prompt=conversation,
            system_message=system_message,
            max_tokens=1000,
            temperature=0.7
        )
        response_time = time.time() - start_time
        
        if not response['success']:
            logger.error(f"LLM error: {response['error']}")
            return jsonify({'success': False, 'error': response['error']}), 500
        
        ai_response = response['content']
        
        # Parse for JSON score block
        score_data = None
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', ai_response, re.DOTALL)
        if json_match:
            try:
                score_data = json.loads(json_match.group(1))
                # Remove the JSON block from the final response
                ai_response = ai_response[:json_match.start()].strip() + ai_response[json_match.end():].strip()
                
                # Save the score
                db.save_subject_score(
                    user_id=student_id,
                    subject=subject,
                    score=score_data.get('score', 0),
                    feedback=score_data.get('feedback', ''),
                    strength=score_data.get('strength', False),
                    weakness=score_data.get('weakness', False)
                )
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON score block")
        
        # Check if visual diagram would be helpful
        diagram = None
        if VisualLearning.should_generate_diagram(message, subject):
            diagram = VisualLearning.generate_concept_diagram(message, subject)
        
        # Save to database
        session_id = save_chat_session(student_id, subject, message, ai_response)
        save_student_data(student_id, student_data)
        
        # Log AI request
        db.log_ai_request(
            user_id=student_id,
            request_type='chat',
            input_data={'message': message, 'subject': subject, 'mode': mode},
            output_data={'response': ai_response, 'xp_earned': xp_earned},
            tokens_used=response['tokens_used'],
            response_time=response_time,
            success=True
        )
        
        logger.info(f"Chat response generated | XP: +{xp_earned} | Level: {level_info['current_level']}")
        
        return jsonify({
            'success': True,
            'data': {
                'response': ai_response,
                'session_id': session_id,
                'tokens_used': response['tokens_used'],
                'diagram': diagram,
                'gamification': {
                    'xp_earned': xp_earned,
                    'total_xp': student_data['total_xp'],
                    'level': level_info['current_level'],
                    'level_title': level_title,
                    'xp_progress': level_info['progress_percent'],
                    'xp_in_level': level_info['xp_in_level'],
                    'xp_needed': level_info['xp_needed'],
                    'achievements': achievement_notifications
                }
            }
        })
    
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


def build_system_prompt(subject, grade_level, mode):
    """Build system prompt based on context"""
    from ai.prompt_templates import PromptTemplates

    if mode == 'quiz' or mode == 'practice':
        return PromptTemplates.interactive_quiz_prompt(subject, grade_level)
    
    base_prompt = f"""You are a friendly, patient AI teacher helping a {grade_level} student learn {subject}.

Guidelines:
- Use simple, age-appropriate language for {grade_level} students
- Break down complex concepts into easy-to-understand steps
- Use relatable examples and analogies
- Be encouraging and supportive
- Never just give answers - guide students to understand
- Use emojis occasionally to keep it friendly and engaging
- Keep responses concise but thorough"""

    mode_prompts = {
        'learn': "\n- Focus on explaining concepts clearly\n- Ask if the student understands\n- Offer examples",
        'homework': "\n- Guide the student to the solution\n- Don't give direct answers\n- Teach problem-solving approach"
    }
    
    return base_prompt + mode_prompts.get(mode, '')


def build_conversation_context(chat_history, current_message):
    """Build conversation context from history"""
    context = ""
    
    # Include last few messages for context
    for msg in chat_history[-6:]:  # Last 3 exchanges
        role = "Student" if msg['role'] == 'student' else "AI Teacher"
        context += f"{role}: {msg['content']}\n\n"
    
    context += f"Student: {current_message}\n\nAI Teacher:"
    
    return context


def save_chat_session(student_id, subject, message, response):
    """Save chat session to database"""
    try:
        session_id = int(time.time())
        
        db.execute_query(
            """INSERT INTO messages (session_id, role, content, timestamp) 
               VALUES (?, ?, ?, ?)""",
            (session_id, 'student', message, time.time())
        )
        
        db.execute_query(
            """INSERT INTO messages (session_id, role, content, timestamp) 
               VALUES (?, ?, ?, ?)""",
            (session_id, 'ai', response, time.time())
        )
        
        return session_id
    except Exception as e:
        logger.error(f"Error saving chat session: {e}")
        return None


def get_student_data(student_id):
    """Get student gamification data"""
    try:
        result = db.execute_query(
            "SELECT data FROM student_progress WHERE student_id = ?",
            (student_id,),
            fetch_one=True
        )
        if result and result.get('data'):
            return json.loads(result['data'])
    except:
        pass
    
    return {
        'total_xp': 0,
        'questions_asked': 0,
        'quizzes_completed': 0,
        'study_streak': 0,
        'perfect_quizzes': 0,
        'achievements': []
    }


def save_student_data(student_id, data):
    """Save student gamification data"""
    try:
        db.execute_query(
            """INSERT OR REPLACE INTO student_progress (student_id, data, updated_at) 
               VALUES (?, ?, ?)""",
            (student_id, json.dumps(data), time.time())
        )
    except Exception as e:
        logger.error(f"Error saving student data: {e}")
