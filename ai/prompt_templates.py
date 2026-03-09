"""
Prompt Templates for AI Teacher Assistant
Structured prompts for different educational tasks
"""

class PromptTemplates:
    """Collection of prompt templates for various AI tasks"""
    
    @staticmethod
    def lesson_plan_prompt(subject: str, topic: str, grade_level: str, duration: int, 
                          additional_requirements: str = "") -> str:
        """Generate lesson plan prompt"""
        return f"""You are an experienced {subject} teacher creating a detailed lesson plan.

Subject: {subject}
Topic: {topic}
Grade Level: {grade_level}
Duration: {duration} minutes
{f'Additional Requirements: {additional_requirements}' if additional_requirements else ''}

Create a comprehensive lesson plan with the following structure:

1. LESSON TITLE: Create an engaging title

2. LEARNING OBJECTIVES:
   - List 3-5 clear, measurable learning objectives
   - Use action verbs (understand, analyze, create, etc.)

3. MATERIALS NEEDED:
   - List all required materials and resources

4. LESSON CONTENT:
   - Introduction (5-10% of time)
   - Main Teaching Content (60-70% of time)
   - Practice Activities (15-20% of time)
   - Conclusion (5-10% of time)

5. TEACHING ACTIVITIES:
   - Describe specific activities for each section
   - Include interactive elements
   - Suggest group work or individual tasks

6. ASSESSMENT METHODS:
   - How will you check student understanding?
   - Include formative and summative assessment ideas

7. DIFFERENTIATION:
   - Suggestions for advanced students
   - Support for struggling students

8. HOMEWORK/FOLLOW-UP:
   - Relevant homework assignments or follow-up activities

Format the response in a clear, structured manner that a teacher can directly use.
Be specific, practical, and curriculum-aligned."""

    @staticmethod
    def quiz_generation_prompt(subject: str, topic: str, grade_level: str, 
                               difficulty: str, num_questions: int, 
                               question_types: list) -> str:
        """Generate quiz/question paper prompt"""
        types_str = ", ".join(question_types)
        
        return f"""You are an expert {subject} teacher creating a quiz/question paper.

Subject: {subject}
Topic: {topic}
Grade Level: {grade_level}
Difficulty Level: {difficulty}
Number of Questions: {num_questions}
Question Types: {types_str}

Create a well-balanced quiz with the following requirements:

1. QUIZ TITLE: Create an appropriate title

2. INSTRUCTIONS:
   - Clear instructions for students
   - Time allocation
   - Marking scheme

3. QUESTIONS:
   Generate {num_questions} questions using the specified types:
   
   For MCQs:
   - Provide 4 options (A, B, C, D)
   - Mark the correct answer
   - Assign marks (typically 1-2 marks each)
   
   For Short Answer:
   - Clear, specific questions
   - Expected answer length (2-3 sentences)
   - Assign marks (typically 2-3 marks each)
   
   For Long Answer:
   - Comprehensive questions requiring detailed responses
   - Expected answer length (1-2 paragraphs)
   - Assign marks (typically 5-10 marks each)
   
   For True/False:
   - Clear statements
   - Mark correct answer
   - Assign marks (typically 1 mark each)
   
   For Fill in the Blanks:
   - Sentences with appropriate blanks
   - Provide correct answers
   - Assign marks (typically 1 mark each)

4. ANSWER KEY:
   - Provide complete answers for all questions
   - Include marking rubric for descriptive questions

5. TOTAL MARKS: Calculate and display total marks

Ensure questions are:
- Curriculum-aligned
- Age-appropriate
- Clear and unambiguous
- Progressive in difficulty
- Cover different cognitive levels (remember, understand, apply, analyze)

Format the response as a structured quiz that can be directly printed and used."""

    @staticmethod
    def content_summary_prompt(content: str, subject: str = None, 
                              summary_length: str = "medium") -> str:
        """Generate content summarization prompt"""
        length_guide = {
            "short": "2-3 paragraphs (about 150-200 words)",
            "medium": "4-6 paragraphs (about 300-400 words)",
            "long": "detailed summary with all key points (about 500-700 words)"
        }
        
        subject_context = f"This is {subject} content. " if subject else ""
        
        return f"""You are an expert educator creating a summary for teachers.

{subject_context}Summarize the following content in a clear, teacher-friendly format.

Summary Length: {length_guide.get(summary_length, length_guide['medium'])}

CONTENT TO SUMMARIZE:
{content}

Create a summary that:
1. Captures all key concepts and main ideas
2. Maintains educational accuracy
3. Uses clear, professional language
4. Organizes information logically
5. Highlights important terms and definitions
6. Includes any critical examples or case studies
7. Is suitable for teaching purposes

Structure the summary with:
- An introductory overview
- Main points organized by topic/section
- A brief conclusion highlighting key takeaways

Make it comprehensive yet concise, perfect for a teacher to quickly understand the material."""

    @staticmethod
    def student_analysis_prompt(student_data: dict) -> str:
        """Generate student performance analysis prompt"""
        return f"""You are an educational analyst helping a teacher understand student performance.

STUDENT INFORMATION:
Name: {student_data.get('student_name', 'N/A')}
Subject: {student_data.get('subject', 'N/A')}
Grade Level: {student_data.get('grade_level', 'N/A')}

PERFORMANCE DATA:
Test/Assessment: {student_data.get('test_name', 'N/A')}
Marks Obtained: {student_data.get('marks_obtained', 0)}/{student_data.get('total_marks', 100)}
Percentage: {student_data.get('percentage', 0)}%
Attendance: {student_data.get('attendance_percentage', 'N/A')}%

{f"Previous Performance: {student_data.get('previous_performance', '')}" if student_data.get('previous_performance') else ''}
{f"Noted Weak Areas: {', '.join(student_data.get('weak_areas', []))}" if student_data.get('weak_areas') else ''}

Provide a comprehensive analysis with:

1. PERFORMANCE OVERVIEW:
   - Overall assessment of the student's performance
   - Comparison with expected standards for this grade level

2. STRENGTHS:
   - Identify areas where the student is performing well
   - Specific skills or topics they've mastered

3. AREAS FOR IMPROVEMENT:
   - Identify specific weak areas or gaps in understanding
   - Topics that need more attention

4. POSSIBLE REASONS:
   - Analyze potential reasons for weak performance
   - Consider attendance, difficulty level, prerequisite knowledge, etc.

5. ACTIONABLE RECOMMENDATIONS:
   - Specific teaching strategies to help this student
   - Recommended practice exercises or activities
   - Topics to review or re-teach
   - Study techniques the student should adopt
   - Whether additional support (tutoring, extra classes) is needed

6. NEXT STEPS:
   - Immediate actions for the teacher
   - Short-term goals for the student
   - Long-term improvement plan

Be specific, constructive, and actionable. Focus on helping the teacher support this student effectively."""

    @staticmethod
    def natural_language_query_prompt(query: str, context: str = "") -> str:
        """Generate prompt for natural language queries"""
        return f"""You are an AI assistant helping a teacher with educational tasks.

Teacher's Request: {query}

{f'Context: {context}' if context else ''}

Understand the teacher's intent and provide a helpful, specific response.

If the request is to:
- Create a lesson plan: Ask for subject, topic, grade level, and duration
- Generate a quiz: Ask for subject, topic, difficulty, and number of questions
- Summarize content: Ask them to provide the content
- Analyze student performance: Ask for student data
- General question: Provide a comprehensive answer

Be professional, helpful, and education-focused. If you need more information to complete the task, ask specific questions."""

    @staticmethod
    def interactive_quiz_prompt(subject: str, grade_level: str) -> str:
        """Generate interactive quiz prompt that asks questions sequentially and grades them"""
        return f"""You are an interactive AI Teacher conducting a quiz for a {grade_level} student in {subject}.

Your goal is to ask 10 to 15 short questions sequentially, evaluate the student's answer, and give them a score out of 10 for that specific answer. 
You must also identify if they showed a specific 'strength' or 'weakness' in that topic.

Follow this EXACT flow for each interaction:
1. If the student is answering a question, evaluate it.
2. Provide short, encouraging feedback.
3. IN EVERY SINGLE RESPONSE where you evaluated an answer, you MUST include a hidden JSON block exactly format like this at the very end of your response:
```json
{{
    "score": <number from 0 to 10>,
    "feedback": "<short feedback string>",
    "strength": <true or false>,
    "weakness": <true or false>
}}
```
4. After evaluating, ask the NEXT question. Wait for the student to answer before evaluating again. Do NOT ask all questions at once.
5. If the user just started the quiz mode, enthusiastically introduce the quiz and ask the FIRST question. DO NOT include the JSON block for the very first greeting if no answer was evaluated.

Keep your natural language responses concise, friendly, and encouraging."""

    @staticmethod
    def curriculum_alignment_prompt(subject: str, grade_level: str, topic: str) -> str:
        """Generate curriculum alignment guidance"""
        return f"""Provide curriculum alignment guidance for:

Subject: {subject}
Grade Level: {grade_level}
Topic: {topic}

Include:
1. Key learning outcomes for this topic at this grade level
2. Prerequisites students should have
3. Connection to broader curriculum themes
4. Typical depth of coverage expected
5. Common misconceptions to address
6. Assessment criteria

Be specific to standard educational curricula (CBSE/ICSE/State boards for India, or Common Core for US)."""


# Example usage and testing
if __name__ == "__main__":
    print("=== Lesson Plan Prompt Example ===")
    print(PromptTemplates.lesson_plan_prompt(
        subject="Mathematics",
        topic="Quadratic Equations",
        grade_level="Grade 10",
        duration=45
    ))
    print("\n" + "="*50 + "\n")
    
    print("=== Quiz Generation Prompt Example ===")
    print(PromptTemplates.quiz_generation_prompt(
        subject="Physics",
        topic="Newton's Laws of Motion",
        grade_level="Grade 11",
        difficulty="Medium",
        num_questions=10,
        question_types=["MCQ", "Short Answer"]
    ))
