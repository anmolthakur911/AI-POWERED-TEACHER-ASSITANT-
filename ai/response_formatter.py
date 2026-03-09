"""
Response Formatter for AI Teacher Assistant
Formats LLM responses into structured, usable formats
"""

import json
import re
from typing import Dict, List, Any


class ResponseFormatter:
    """Formats AI responses into structured data"""
    
    @staticmethod
    def format_lesson_plan(raw_response: str) -> Dict[str, Any]:
        """
        Parse and format lesson plan response
        
        Returns structured lesson plan data
        """
        # Extract sections using regex patterns
        sections = {
            'title': ResponseFormatter._extract_section(raw_response, r'(?:LESSON TITLE|TITLE):\s*(.+?)(?:\n|$)', ''),
            'objectives': ResponseFormatter._extract_list_section(raw_response, r'LEARNING OBJECTIVES?:', r'MATERIALS NEEDED'),
            'materials': ResponseFormatter._extract_list_section(raw_response, r'MATERIALS NEEDED:', r'LESSON CONTENT'),
            'content': ResponseFormatter._extract_section(raw_response, r'LESSON CONTENT:(.*?)(?=TEACHING ACTIVITIES|ASSESSMENT|$)', ''),
            'activities': ResponseFormatter._extract_section(raw_response, r'TEACHING ACTIVITIES:(.*?)(?=ASSESSMENT|DIFFERENTIATION|$)', ''),
            'assessment': ResponseFormatter._extract_section(raw_response, r'ASSESSMENT METHODS?:(.*?)(?=DIFFERENTIATION|HOMEWORK|$)', ''),
            'differentiation': ResponseFormatter._extract_section(raw_response, r'DIFFERENTIATION:(.*?)(?=HOMEWORK|$)', ''),
            'homework': ResponseFormatter._extract_section(raw_response, r'HOMEWORK[/\s]*FOLLOW-UP:(.*?)$', ''),
            'full_content': raw_response
        }
        
        return sections
    
    @staticmethod
    def format_quiz(raw_response: str) -> Dict[str, Any]:
        """
        Parse and format quiz response
        
        Returns structured quiz data with questions and answers
        """
        quiz_data = {
            'title': ResponseFormatter._extract_section(raw_response, r'(?:QUIZ TITLE|TITLE):\s*(.+?)(?:\n|$)', 'Quiz'),
            'instructions': ResponseFormatter._extract_section(raw_response, r'INSTRUCTIONS?:(.*?)(?=QUESTIONS?:|$)', ''),
            'questions': [],
            'answer_key': ResponseFormatter._extract_section(raw_response, r'ANSWER KEY:(.*?)(?=TOTAL MARKS|$)', ''),
            'total_marks': ResponseFormatter._extract_total_marks(raw_response),
            'full_content': raw_response
        }
        
        # Extract questions (this is a simplified parser)
        # In production, you might want more sophisticated parsing
        questions = ResponseFormatter._extract_questions(raw_response)
        quiz_data['questions'] = questions
        
        return quiz_data
    
    @staticmethod
    def format_summary(raw_response: str, original_content: str) -> Dict[str, Any]:
        """Format content summary response"""
        return {
            'summary': raw_response.strip(),
            'word_count': len(raw_response.split()),
            'original_length': len(original_content.split()),
            'compression_ratio': round(len(raw_response.split()) / max(len(original_content.split()), 1), 2)
        }
    
    @staticmethod
    def format_student_analysis(raw_response: str) -> Dict[str, Any]:
        """Parse and format student performance analysis"""
        return {
            'overview': ResponseFormatter._extract_section(raw_response, r'PERFORMANCE OVERVIEW:(.*?)(?=STRENGTHS|$)', ''),
            'strengths': ResponseFormatter._extract_list_section(raw_response, r'STRENGTHS?:', r'AREAS FOR IMPROVEMENT'),
            'weak_areas': ResponseFormatter._extract_list_section(raw_response, r'AREAS FOR IMPROVEMENT:', r'POSSIBLE REASONS'),
            'reasons': ResponseFormatter._extract_section(raw_response, r'POSSIBLE REASONS:(.*?)(?=ACTIONABLE RECOMMENDATIONS|$)', ''),
            'recommendations': ResponseFormatter._extract_list_section(raw_response, r'ACTIONABLE RECOMMENDATIONS?:', r'NEXT STEPS'),
            'next_steps': ResponseFormatter._extract_list_section(raw_response, r'NEXT STEPS?:', r'$'),
            'full_analysis': raw_response
        }
    
    # ==================== HELPER METHODS ====================
    
    @staticmethod
    def _extract_section(text: str, pattern: str, default: str = '') -> str:
        """Extract a section using regex pattern"""
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
        return default
    
    @staticmethod
    def _extract_list_section(text: str, start_pattern: str, end_pattern: str) -> List[str]:
        """Extract a list section between two patterns"""
        pattern = f'{start_pattern}(.*?)(?={end_pattern}|$)'
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        
        if match:
            section_text = match.group(1).strip()
            # Extract bullet points or numbered items
            items = re.findall(r'[-•*]\s*(.+?)(?=\n[-•*]|\n\n|$)', section_text, re.DOTALL)
            if not items:
                items = re.findall(r'\d+\.\s*(.+?)(?=\n\d+\.|\n\n|$)', section_text, re.DOTALL)
            return [item.strip() for item in items if item.strip()]
        
        return []
    
    @staticmethod
    def _extract_total_marks(text: str) -> int:
        """Extract total marks from quiz"""
        match = re.search(r'TOTAL MARKS?:\s*(\d+)', text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Try to calculate from individual questions
        marks = re.findall(r'\[(\d+)\s*marks?\]', text, re.IGNORECASE)
        if marks:
            return sum(int(m) for m in marks)
        
        return 0
    
    @staticmethod
    def _extract_questions(text: str) -> List[Dict[str, Any]]:
        """
        Extract questions from quiz text
        This is a simplified parser - you may want to enhance this
        """
        questions = []
        
        # Look for numbered questions
        question_pattern = r'(?:Question\s+)?(\d+)[.:\)]\s*(.+?)(?=(?:Question\s+)?\d+[.:\)]|ANSWER KEY|$)'
        matches = re.findall(question_pattern, text, re.IGNORECASE | re.DOTALL)
        
        for num, question_text in matches:
            question_data = {
                'number': int(num),
                'text': question_text.strip(),
                'type': ResponseFormatter._detect_question_type(question_text),
                'marks': ResponseFormatter._extract_question_marks(question_text)
            }
            
            # Extract options for MCQs
            if question_data['type'] == 'MCQ':
                options = re.findall(r'([A-D])[.:\)]\s*(.+?)(?=[A-D][.:\)]|$)', question_text)
                question_data['options'] = {opt[0]: opt[1].strip() for opt in options}
            
            questions.append(question_data)
        
        return questions
    
    @staticmethod
    def _detect_question_type(question_text: str) -> str:
        """Detect question type from text"""
        if re.search(r'[A-D][.:\)]\s*', question_text):
            return 'MCQ'
        elif re.search(r'True\s+or\s+False', question_text, re.IGNORECASE):
            return 'True/False'
        elif re.search(r'Fill\s+in\s+the\s+blank|_____', question_text, re.IGNORECASE):
            return 'Fill in the Blanks'
        elif len(question_text.split()) > 50:
            return 'Long Answer'
        else:
            return 'Short Answer'
    
    @staticmethod
    def _extract_question_marks(question_text: str) -> int:
        """Extract marks for a question"""
        match = re.search(r'\[(\d+)\s*marks?\]', question_text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return 1  # Default to 1 mark
    
    @staticmethod
    def to_json(data: Dict) -> str:
        """Convert data to JSON string"""
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        return text.strip()


# Test function
if __name__ == "__main__":
    print("Testing Response Formatter...")
    
    # Test lesson plan formatting
    sample_lesson = """
    LESSON TITLE: Introduction to Quadratic Equations
    
    LEARNING OBJECTIVES:
    - Understand what quadratic equations are
    - Learn to identify quadratic equations
    - Solve simple quadratic equations
    
    MATERIALS NEEDED:
    - Whiteboard and markers
    - Calculator
    - Worksheet
    
    LESSON CONTENT:
    Introduction: Review linear equations...
    Main Content: Explain quadratic form ax² + bx + c = 0...
    """
    
    formatted = ResponseFormatter.format_lesson_plan(sample_lesson)
    print("✓ Lesson plan formatted:")
    print(f"  Title: {formatted['title']}")
    print(f"  Objectives: {len(formatted['objectives'])} items")
    print(f"  Materials: {len(formatted['materials'])} items")
