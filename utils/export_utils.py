"""
Export Utilities for AI Teacher Assistant
Handles PDF and CSV export functionality
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import csv
from datetime import datetime
from typing import Dict, List, Any
import os


class ExportUtils:
    """Utilities for exporting data to PDF and CSV"""
    
    @staticmethod
    def export_lesson_plan_pdf(lesson_data: Dict, output_path: str) -> bool:
        """Export lesson plan to PDF"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#34495e'),
                spaceAfter=12,
                spaceBefore=12
            )
            
            # Title
            title = lesson_data.get('title', 'Lesson Plan')
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Metadata table
            metadata = [
                ['Subject:', lesson_data.get('subject', 'N/A')],
                ['Grade Level:', lesson_data.get('grade_level', 'N/A')],
                ['Duration:', f"{lesson_data.get('duration', 'N/A')} minutes"],
                ['Topic:', lesson_data.get('topic', 'N/A')],
                ['Date Created:', lesson_data.get('created_at', datetime.now().strftime('%Y-%m-%d'))]
            ]
            
            t = Table(metadata, colWidths=[2*inch, 4*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            story.append(t)
            story.append(Spacer(1, 0.3*inch))
            
            # Sections
            sections = [
                ('Learning Objectives', lesson_data.get('objectives', '')),
                ('Materials Needed', lesson_data.get('resources', '')),
                ('Lesson Content', lesson_data.get('content', '')),
                ('Teaching Activities', lesson_data.get('activities', '')),
                ('Assessment Methods', lesson_data.get('assessment', '')),
            ]
            
            for section_title, section_content in sections:
                if section_content:
                    story.append(Paragraph(section_title, heading_style))
                    story.append(Paragraph(str(section_content), styles['BodyText']))
                    story.append(Spacer(1, 0.2*inch))
            
            # Build PDF
            doc.build(story)
            return True
        
        except Exception as e:
            print(f"Error exporting lesson plan to PDF: {e}")
            return False
    
    @staticmethod
    def export_quiz_pdf(quiz_data: Dict, output_path: str, include_answers: bool = False) -> bool:
        """Export quiz to PDF"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'QuizTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=20,
                alignment=TA_CENTER
            )
            
            title = quiz_data.get('title', 'Quiz')
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Metadata
            metadata = [
                ['Subject:', quiz_data.get('subject', 'N/A')],
                ['Grade Level:', quiz_data.get('grade_level', 'N/A')],
                ['Difficulty:', quiz_data.get('difficulty', 'N/A')],
                ['Total Questions:', str(quiz_data.get('total_questions', 0))],
                ['Total Marks:', str(quiz_data.get('total_marks', 0))]
            ]
            
            t = Table(metadata, colWidths=[2*inch, 4*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8)
            ]))
            story.append(t)
            story.append(Spacer(1, 0.3*inch))
            
            # Instructions
            if quiz_data.get('instructions'):
                story.append(Paragraph('<b>Instructions:</b>', styles['Heading3']))
                story.append(Paragraph(quiz_data['instructions'], styles['BodyText']))
                story.append(Spacer(1, 0.2*inch))
            
            # Questions
            story.append(Paragraph('<b>Questions:</b>', styles['Heading3']))
            story.append(Spacer(1, 0.1*inch))
            
            questions = quiz_data.get('questions', [])
            for i, q in enumerate(questions, 1):
                q_text = f"<b>Q{i}.</b> {q.get('text', '')} <i>[{q.get('marks', 1)} marks]</i>"
                story.append(Paragraph(q_text, styles['BodyText']))
                
                # Add options for MCQs
                if q.get('type') == 'MCQ' and q.get('options'):
                    for opt_key, opt_value in q['options'].items():
                        story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{opt_key}. {opt_value}", styles['BodyText']))
                
                story.append(Spacer(1, 0.15*inch))
            
            # Answer key (if requested)
            if include_answers and quiz_data.get('answer_key'):
                story.append(PageBreak())
                story.append(Paragraph('<b>Answer Key:</b>', styles['Heading2']))
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(quiz_data['answer_key'], styles['BodyText']))
            
            doc.build(story)
            return True
        
        except Exception as e:
            print(f"Error exporting quiz to PDF: {e}")
            return False
    
    @staticmethod
    def export_student_performance_csv(performance_data: List[Dict], output_path: str) -> bool:
        """Export student performance data to CSV"""
        try:
            if not performance_data:
                return False
            
            # Define CSV headers
            headers = [
                'Student Name', 'Subject', 'Grade Level', 'Test Name',
                'Marks Obtained', 'Total Marks', 'Percentage',
                'Attendance %', 'Test Date', 'Created At'
            ]
            
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                
                for record in performance_data:
                    writer.writerow({
                        'Student Name': record.get('student_name', ''),
                        'Subject': record.get('subject', ''),
                        'Grade Level': record.get('grade_level', ''),
                        'Test Name': record.get('test_name', ''),
                        'Marks Obtained': record.get('marks_obtained', ''),
                        'Total Marks': record.get('total_marks', ''),
                        'Percentage': record.get('percentage', ''),
                        'Attendance %': record.get('attendance_percentage', ''),
                        'Test Date': record.get('test_date', ''),
                        'Created At': record.get('created_at', '')
                    })
            
            return True
        
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    @staticmethod
    def export_summary_pdf(summary_data: Dict, output_path: str) -> bool:
        """Export content summary to PDF"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'SummaryTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=20,
                alignment=TA_CENTER
            )
            
            title = summary_data.get('title', 'Content Summary')
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Metadata
            if summary_data.get('subject'):
                story.append(Paragraph(f"<b>Subject:</b> {summary_data['subject']}", styles['BodyText']))
            story.append(Paragraph(f"<b>Date:</b> {summary_data.get('created_at', datetime.now().strftime('%Y-%m-%d'))}", styles['BodyText']))
            story.append(Spacer(1, 0.2*inch))
            
            # Summary
            story.append(Paragraph('<b>Summary:</b>', styles['Heading3']))
            summary_text = summary_data.get('summary', '')
            for paragraph in summary_text.split('\n\n'):
                if paragraph.strip():
                    story.append(Paragraph(paragraph, styles['BodyText']))
                    story.append(Spacer(1, 0.1*inch))
            
            doc.build(story)
            return True
        
        except Exception as e:
            print(f"Error exporting summary to PDF: {e}")
            return False


# Test function
if __name__ == "__main__":
    print("Testing Export Utilities...")
    
    # Test lesson plan export
    test_lesson = {
        'title': 'Introduction to Algebra',
        'subject': 'Mathematics',
        'grade_level': 'Grade 8',
        'duration': 45,
        'topic': 'Basic Algebraic Expressions',
        'objectives': 'Students will understand variables and expressions',
        'content': 'Introduction to variables, constants, and basic operations',
        'created_at': '2024-01-20'
    }
    
    output_file = 'test_lesson_plan.pdf'
    if ExportUtils.export_lesson_plan_pdf(test_lesson, output_file):
        print(f"✓ Lesson plan exported to {output_file}")
    else:
        print("✗ Export failed")
