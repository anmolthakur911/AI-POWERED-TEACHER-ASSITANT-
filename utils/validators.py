"""
Input Validators for AI Teacher Assistant
Validates and sanitizes user inputs
"""

import re
from typing import Dict, List, Any, Tuple
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class ValidationError(Exception):
    """Custom validation error"""
    pass


class Validators:
    """Input validation functions"""
    
    @staticmethod
    def validate_subject(subject: str) -> Tuple[bool, str]:
        """Validate subject input"""
        if not subject or not subject.strip():
            return False, "Subject is required"
        
        subject = subject.strip()
        
        if len(subject) > 100:
            return False, "Subject name too long (max 100 characters)"
        
        # Check if it's a known subject (optional warning)
        if subject not in Config.SUBJECTS:
            # Still valid, just not in predefined list
            pass
        
        return True, subject
    
    @staticmethod
    def validate_grade_level(grade_level: str) -> Tuple[bool, str]:
        """Validate grade level input"""
        if not grade_level or not grade_level.strip():
            return False, "Grade level is required"
        
        grade_level = grade_level.strip()
        
        if len(grade_level) > 50:
            return False, "Grade level too long (max 50 characters)"
        
        return True, grade_level
    
    @staticmethod
    def validate_duration(duration: Any) -> Tuple[bool, int]:
        """Validate lesson duration"""
        try:
            duration = int(duration)
        except (ValueError, TypeError):
            return False, "Duration must be a number"
        
        if duration < 5:
            return False, "Duration must be at least 5 minutes"
        
        if duration > 300:
            return False, "Duration cannot exceed 300 minutes (5 hours)"
        
        return True, duration
    
    @staticmethod
    def validate_difficulty(difficulty: str) -> Tuple[bool, str]:
        """Validate difficulty level"""
        if not difficulty or not difficulty.strip():
            return False, "Difficulty level is required"
        
        difficulty = difficulty.strip().capitalize()
        
        if difficulty not in Config.DIFFICULTY_LEVELS:
            return False, f"Difficulty must be one of: {', '.join(Config.DIFFICULTY_LEVELS)}"
        
        return True, difficulty
    
    @staticmethod
    def validate_question_count(count: Any) -> Tuple[bool, int]:
        """Validate number of questions"""
        try:
            count = int(count)
        except (ValueError, TypeError):
            return False, "Question count must be a number"
        
        if count < 1:
            return False, "Must have at least 1 question"
        
        if count > 100:
            return False, "Cannot generate more than 100 questions at once"
        
        return True, count
    
    @staticmethod
    def validate_question_types(types: List[str]) -> Tuple[bool, List[str]]:
        """Validate question types"""
        if not types or len(types) == 0:
            return False, "At least one question type is required"
        
        validated_types = []
        for qtype in types:
            qtype = qtype.strip()
            if qtype not in Config.QUESTION_TYPES:
                return False, f"Invalid question type: {qtype}. Must be one of: {', '.join(Config.QUESTION_TYPES)}"
            validated_types.append(qtype)
        
        return True, validated_types
    
    @staticmethod
    def validate_text_content(content: str, min_length: int = 10, max_length: int = 50000) -> Tuple[bool, str]:
        """Validate text content"""
        if not content or not content.strip():
            return False, "Content is required"
        
        content = content.strip()
        
        if len(content) < min_length:
            return False, f"Content too short (minimum {min_length} characters)"
        
        if len(content) > max_length:
            return False, f"Content too long (maximum {max_length} characters)"
        
        return True, content
    
    @staticmethod
    def validate_marks(marks: Any) -> Tuple[bool, float]:
        """Validate marks/score"""
        try:
            marks = float(marks)
        except (ValueError, TypeError):
            return False, "Marks must be a number"
        
        if marks < 0:
            return False, "Marks cannot be negative"
        
        if marks > 1000:
            return False, "Marks value too high (max 1000)"
        
        return True, marks
    
    @staticmethod
    def validate_percentage(percentage: Any) -> Tuple[bool, float]:
        """Validate percentage"""
        try:
            percentage = float(percentage)
        except (ValueError, TypeError):
            return False, "Percentage must be a number"
        
        if percentage < 0 or percentage > 100:
            return False, "Percentage must be between 0 and 100"
        
        return True, percentage
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """Validate email address"""
        if not email or not email.strip():
            return False, "Email is required"
        
        email = email.strip().lower()
        
        # Simple email regex
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        return True, email
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, str]:
        """Validate username"""
        if not username or not username.strip():
            return False, "Username is required"
        
        username = username.strip()
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(username) > 50:
            return False, "Username too long (max 50 characters)"
        
        # Only alphanumeric and underscore
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        return True, username
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """Sanitize text input (remove potentially harmful content)"""
        if not text:
            return ""
        
        # Remove any HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def validate_lesson_plan_request(data: Dict) -> Tuple[bool, str, Dict]:
        """Validate complete lesson plan request"""
        errors = []
        validated = {}
        
        # Validate subject
        valid, result = Validators.validate_subject(data.get('subject', ''))
        if not valid:
            errors.append(result)
        else:
            validated['subject'] = result
        
        # Validate topic
        valid, result = Validators.validate_text_content(data.get('topic', ''), min_length=3, max_length=200)
        if not valid:
            errors.append(f"Topic: {result}")
        else:
            validated['topic'] = result
        
        # Validate grade level
        valid, result = Validators.validate_grade_level(data.get('grade_level', ''))
        if not valid:
            errors.append(result)
        else:
            validated['grade_level'] = result
        
        # Validate duration
        valid, result = Validators.validate_duration(data.get('duration', 0))
        if not valid:
            errors.append(result)
        else:
            validated['duration'] = result
        
        # Optional: additional requirements
        if data.get('additional_requirements'):
            validated['additional_requirements'] = Validators.sanitize_text(data['additional_requirements'])
        
        if errors:
            return False, "; ".join(errors), {}
        
        return True, "Valid", validated
    
    @staticmethod
    def validate_quiz_request(data: Dict) -> Tuple[bool, str, Dict]:
        """Validate complete quiz generation request"""
        errors = []
        validated = {}
        
        # Validate subject
        valid, result = Validators.validate_subject(data.get('subject', ''))
        if not valid:
            errors.append(result)
        else:
            validated['subject'] = result
        
        # Validate topic
        valid, result = Validators.validate_text_content(data.get('topic', ''), min_length=3, max_length=200)
        if not valid:
            errors.append(f"Topic: {result}")
        else:
            validated['topic'] = result
        
        # Validate grade level
        valid, result = Validators.validate_grade_level(data.get('grade_level', ''))
        if not valid:
            errors.append(result)
        else:
            validated['grade_level'] = result
        
        # Validate difficulty
        valid, result = Validators.validate_difficulty(data.get('difficulty', ''))
        if not valid:
            errors.append(result)
        else:
            validated['difficulty'] = result
        
        # Validate question count
        valid, result = Validators.validate_question_count(data.get('num_questions', 0))
        if not valid:
            errors.append(result)
        else:
            validated['num_questions'] = result
        
        # Validate question types
        valid, result = Validators.validate_question_types(data.get('question_types', []))
        if not valid:
            errors.append(result)
        else:
            validated['question_types'] = result
        
        if errors:
            return False, "; ".join(errors), {}
        
        return True, "Valid", validated


# Test function
if __name__ == "__main__":
    print("Testing Validators...")
    
    # Test lesson plan validation
    test_data = {
        'subject': 'Mathematics',
        'topic': 'Quadratic Equations',
        'grade_level': 'Grade 10',
        'duration': 45
    }
    
    valid, message, validated = Validators.validate_lesson_plan_request(test_data)
    if valid:
        print("✓ Lesson plan validation passed")
        print(f"  Validated data: {validated}")
    else:
        print(f"✗ Validation failed: {message}")
