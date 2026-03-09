"""
Database Manager for AI Teacher Assistant
Handles all database operations with SQLite
"""

import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self, db_path: str = None):
        """Initialize database manager"""
        self.db_path = db_path or Config.DATABASE_PATH
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Create database and tables if they don't exist"""
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Read schema file
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        # Execute schema
        conn = self.get_connection()
        try:
            conn.executescript(schema_sql)
            conn.commit()
            print(f"✓ Database initialized at {self.db_path}")
        except Exception as e:
            print(f"✗ Error initializing database: {e}")
        finally:
            conn.close()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    # ==================== USER OPERATIONS ====================
    
    def create_user(self, username: str, email: str, full_name: str, role: str = 'teacher') -> int:
        """Create a new user"""
        conn = self.get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO users (username, email, full_name, role) VALUES (?, ?, ?, ?)",
                (username, email, full_name, role)
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    # ==================== LESSON PLAN OPERATIONS ====================
    
    def save_lesson_plan(self, user_id: int, lesson_data: Dict) -> int:
        """Save a lesson plan"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO lesson_plans 
                (user_id, title, subject, grade_level, duration, topic, objectives, 
                 content, activities, assessment, resources)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                lesson_data.get('title'),
                lesson_data.get('subject'),
                lesson_data.get('grade_level'),
                lesson_data.get('duration'),
                lesson_data.get('topic'),
                lesson_data.get('objectives'),
                lesson_data.get('content'),
                lesson_data.get('activities'),
                lesson_data.get('assessment'),
                lesson_data.get('resources')
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_lesson_plans(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get lesson plans for a user"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT * FROM lesson_plans 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_lesson_plan(self, lesson_id: int) -> Optional[Dict]:
        """Get a specific lesson plan"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("SELECT * FROM lesson_plans WHERE id = ?", (lesson_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    # ==================== QUIZ OPERATIONS ====================
    
    def save_quiz(self, user_id: int, quiz_data: Dict) -> int:
        """Save a quiz"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO quizzes 
                (user_id, title, subject, grade_level, difficulty, total_questions, total_marks, questions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                quiz_data.get('title'),
                quiz_data.get('subject'),
                quiz_data.get('grade_level'),
                quiz_data.get('difficulty'),
                quiz_data.get('total_questions'),
                quiz_data.get('total_marks'),
                json.dumps(quiz_data.get('questions', []))
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_quizzes(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get quizzes for a user"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT * FROM quizzes 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            quizzes = []
            for row in cursor.fetchall():
                quiz = dict(row)
                quiz['questions'] = json.loads(quiz['questions'])
                quizzes.append(quiz)
            return quizzes
        finally:
            conn.close()
    
    def get_quiz(self, quiz_id: int) -> Optional[Dict]:
        """Get a specific quiz"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,))
            row = cursor.fetchone()
            if row:
                quiz = dict(row)
                quiz['questions'] = json.loads(quiz['questions'])
                return quiz
            return None
        finally:
            conn.close()
    
    # ==================== STUDENT PERFORMANCE OPERATIONS ====================
    
    def save_student_performance(self, user_id: int, performance_data: Dict) -> int:
        """Save student performance data"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO student_performance 
                (user_id, student_name, subject, grade_level, test_name, marks_obtained, 
                 total_marks, percentage, attendance_percentage, weak_areas, recommendations, test_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                performance_data.get('student_name'),
                performance_data.get('subject'),
                performance_data.get('grade_level'),
                performance_data.get('test_name'),
                performance_data.get('marks_obtained'),
                performance_data.get('total_marks'),
                performance_data.get('percentage'),
                performance_data.get('attendance_percentage'),
                json.dumps(performance_data.get('weak_areas', [])),
                performance_data.get('recommendations'),
                performance_data.get('test_date')
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_student_performance(self, user_id: int, student_name: str = None, limit: int = 50) -> List[Dict]:
        """Get student performance records"""
        conn = self.get_connection()
        try:
            if student_name:
                cursor = conn.execute("""
                    SELECT * FROM student_performance 
                    WHERE user_id = ? AND student_name = ?
                    ORDER BY created_at DESC 
                    LIMIT ?
                """, (user_id, student_name, limit))
            else:
                cursor = conn.execute("""
                    SELECT * FROM student_performance 
                    WHERE user_id = ? 
                    ORDER BY created_at DESC 
                    LIMIT ?
                """, (user_id, limit))
            
            records = []
            for row in cursor.fetchall():
                record = dict(row)
                record['weak_areas'] = json.loads(record['weak_areas'])
                records.append(record)
            return records
        finally:
            conn.close()
    
    # ==================== SUMMARY OPERATIONS ====================
    
    def save_summary(self, user_id: int, summary_data: Dict) -> int:
        """Save a content summary"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO content_summaries 
                (user_id, title, subject, original_content, summary, summary_length)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                summary_data.get('title'),
                summary_data.get('subject'),
                summary_data.get('original_content'),
                summary_data.get('summary'),
                summary_data.get('summary_length', 'medium')
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    def get_summaries(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get summaries for a user"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT * FROM content_summaries 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    # ==================== AI LOG OPERATIONS ====================
    
    def log_ai_request(self, user_id: int, request_type: str, input_data: Dict, 
                       output_data: Dict = None, tokens_used: int = 0, 
                       response_time: float = 0, success: bool = True, 
                       error_message: str = None) -> int:
        """Log an AI request/response"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO ai_logs 
                (user_id, request_type, input_data, output_data, tokens_used, 
                 response_time, success, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                request_type,
                json.dumps(input_data),
                json.dumps(output_data) if output_data else None,
                tokens_used,
                response_time,
                success,
                error_message
            ))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
    
    # ==================== SUBJECT SCORES OPERATIONS ====================
    
    def save_subject_score(self, user_id: int, subject: str, score: int, feedback: str, strength: bool = False, weakness: bool = False) -> int:
        """Save a graded subject score"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO subject_scores 
                (user_id, subject, score, feedback, strength, weakness)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, subject, score, feedback, strength, weakness))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()
            
    def get_subject_scores(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get scores for a user"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT * FROM subject_scores 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_scoreboard_stats(self, user_id: int) -> Dict:
        """Get aggregated scoreboard stats for a user"""
        # Calculate averages, strongest, weakest
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT subject, AVG(score) as avg_score, COUNT(*) as attempts
                FROM subject_scores
                WHERE user_id = ?
                GROUP BY subject
            """, (user_id,))
            
            stats = {}
            strongest = None
            weakest = None
            max_avg = -1
            min_avg = 101
            
            for row in cursor.fetchall():
                subject = row['subject']
                avg = round(row['avg_score'], 1)
                attempts = row['attempts']
                stats[subject] = {'average': avg, 'attempts': attempts}
                
                if avg > max_avg:
                    max_avg = avg
                    strongest = subject
                if avg < min_avg:
                    min_avg = avg
                    weakest = subject
                    
            return {
                'subject_stats': stats,
                'strongest_subject': strongest,
                'weakest_subject': weakest
            }
        finally:
            conn.close()

    # ==================== STUDENT PDFS OPERATIONS ====================

    def save_student_pdf(self, user_id: int, subject: str, filename: str, filepath: str) -> int:
        """Save student uploaded pdf"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO student_pdfs 
                (user_id, subject, filename, filepath)
                VALUES (?, ?, ?, ?)
            """, (user_id, subject, filename, filepath))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_student_pdfs(self, user_id: int, subject: str = None) -> List[Dict]:
        """Get student uploaded pdfs"""
        conn = self.get_connection()
        try:
            if subject:
                cursor = conn.execute("""
                    SELECT * FROM student_pdfs 
                    WHERE user_id = ? AND subject = ?
                    ORDER BY uploaded_at DESC
                """, (user_id, subject))
            else:
                cursor = conn.execute("""
                    SELECT * FROM student_pdfs 
                    WHERE user_id = ?
                    ORDER BY uploaded_at DESC
                """, (user_id,))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
            
    # ==================== CACHE OPERATIONS ====================
    
    def set_cache(self, key: str, value: Any, ttl: int = None):
        """Set a cache value"""
        ttl = ttl or Config.CACHE_TTL
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        conn = self.get_connection()
        try:
            conn.execute("""
                INSERT OR REPLACE INTO cache (cache_key, cache_value, expires_at)
                VALUES (?, ?, ?)
            """, (key, json.dumps(value), expires_at))
            conn.commit()
        finally:
            conn.close()
    
    def get_cache(self, key: str) -> Optional[Any]:
        """Get a cache value"""
        conn = self.get_connection()
        try:
            cursor = conn.execute("""
                SELECT cache_value FROM cache 
                WHERE cache_key = ? AND expires_at > ?
            """, (key, datetime.now()))
            row = cursor.fetchone()
            return json.loads(row['cache_value']) if row else None
        finally:
            conn.close()
    
    def clear_expired_cache(self):
        """Clear expired cache entries"""
        conn = self.get_connection()
        try:
            conn.execute("DELETE FROM cache WHERE expires_at <= ?", (datetime.now(),))
            conn.commit()
        finally:
            conn.close()


# Test function
if __name__ == "__main__":
    print("Testing Database Manager...")
    db = DatabaseManager()
    print("✓ Database manager initialized successfully")
    
    # Test user creation
    try:
        user = db.get_user_by_username('admin')
        if user:
            print(f"✓ Found admin user: {user['full_name']}")
    except Exception as e:
        print(f"✗ Error: {e}")
