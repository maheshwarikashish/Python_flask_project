from flask import Blueprint, render_template, request, redirect, flash, current_app
from werkzeug.utils import secure_filename
from app.services.ai_engine import ResumeParser
from app.models.resume import Resume
from app.extensions import db
import os

main_bp = Blueprint('main', __name__)
parser = ResumeParser()

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/upload', methods=['POST'])
def upload():
    # 1. Capture inputs from the Advanced UI
    file = request.files.get('resume')
    job_desc = request.form.get('job_description')

    if not file or file.filename == '':
        flash("Please upload a resume file.")
        return redirect('/')
    
    if not job_desc or len(job_desc.strip()) < 20:
        flash("Please provide a detailed Job Description for accurate matching.")
        return redirect('/')

    # 2. Securely handle the file upload
    filename = secure_filename(file.filename)
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        # 3. Extract text from the resume
        resume_text = parser.extract_text(filepath)
        
        # 4. Validate if it's a real resume
        is_valid, error_msg = parser.validate_is_resume(resume_text)
        if not is_valid:
            if os.path.exists(filepath):
                os.remove(filepath) 
            flash(error_msg)
            return redirect('/')

        # 5. Execute Analysis & Sub-Scoring
        # Get base skills and match data
        _, found_skills, missing_skills = parser.analyze_resume_comprehensive(resume_text, job_desc)
        
        # Calculate individual sub-scores specifically for report.html
        # Note: We pass resume_text to check for metrics and missing_skills for keywords
        total_score, keyword_s, impact_s = parser.calculate_detailed_scores(
            resume_text, missing_skills
        )

        # 6. Save to Database
        new_entry = Resume(
            filename=filename,
            score=total_score,
            skills_found=", ".join(found_skills),
            missing_skills=", ".join(missing_skills)
        )
        db.session.add(new_entry)
        db.session.commit()

        # 7. Render report with dynamic variables
        return render_template(
            'report.html', 
            score=total_score, 
            keyword_score=keyword_s,
            impact_score=impact_s,
            skills=found_skills, 
            missing=missing_skills
        )

    except Exception as e:
        # Error logging and automatic cleanup of failed uploads
        print(f"Server Error during AI processing: {e}")
        if os.path.exists(filepath):
            os.remove(filepath)
        flash("An error occurred during AI processing. Please check file format.")
        return redirect('/')