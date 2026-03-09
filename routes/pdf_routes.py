"""
PDF Routes for AI Teacher Assistant
Handles uploading and retrieving student PDFs
"""

from flask import Blueprint, request, jsonify
import os
import sys
from werkzeug.utils import secure_filename

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_manager import DatabaseManager
from config import Config
from utils.logger import setup_logger

pdf_bp = Blueprint('pdf', __name__, url_prefix='/api/pdfs')
db = DatabaseManager()
logger = setup_logger('pdf_routes')

# Create uploads directory if not exists
UPLOAD_FOLDER = os.path.join(Config.BASE_DIR, 'uploads', 'pdfs')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@pdf_bp.route('/upload', methods=['POST'])
def upload_pdf():
    """Handle PDF upload"""
    try:
        # Get data
        student_id = request.form.get('student_id', 1)
        subject = request.form.get('subject', 'General')
        
        # Check if the post request has the file part
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file part'}), 400
            
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No selected file'}), 400
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            
            # Create subject folder
            subject_folder = os.path.join(UPLOAD_FOLDER, subject.lower())
            os.makedirs(subject_folder, exist_ok=True)
            
            filepath = os.path.join(subject_folder, filename)
            file.save(filepath)
            
            # Save to db
            pdf_id = db.save_student_pdf(
                user_id=student_id,
                subject=subject,
                filename=filename,
                filepath=filepath
            )
            
            logger.info(f"PDF uploaded: {filename} for {subject}")
            
            return jsonify({
                'success': True,
                'data': {
                    'id': pdf_id,
                    'filename': filename,
                    'subject': subject
                }
            })
            
        return jsonify({'success': False, 'error': 'Invalid file type'}), 400
        
    except Exception as e:
        logger.error(f"Error uploading PDF: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@pdf_bp.route('/list', methods=['GET'])
def list_pdfs():
    """List uploaded PDFs for a student"""
    try:
        student_id = request.args.get('student_id', 1)
        subject = request.args.get('subject')
        
        pdfs = db.get_student_pdfs(user_id=student_id, subject=subject)
        
        return jsonify({
            'success': True,
            'data': pdfs
        })
    except Exception as e:
        logger.error(f"Error listing PDFs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
