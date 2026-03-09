

def get_student_data(student_id):
    """Get student gamification data"""
    try:
        result = db.execute_query(
            "SELECT data FROM student_progress WHERE student_id = ?",
            (student_id,),
            fetch_one=True
        )
        if result and result.get('data'):
            import json
            return json.loads(result['data'])
    except:
        pass
    
    # Return default data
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
        import json
        db.execute_query(
            """INSERT OR REPLACE INTO student_progress (student_id, data, updated_at) 
               VALUES (?, ?, ?)""",
            (student_id, json.dumps(data), time.time())
        )
    except Exception as e:
        logger.error(f"Error saving student data: {e}")
