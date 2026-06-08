from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import Job, Application, Resume, Notification
from app.utils import extract_text_from_file, calculate_match_score

candidate_bp = Blueprint('candidate', __name__, url_prefix='/candidate')

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@candidate_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'candidate':
        return redirect(url_for('auth.login'))
    applications = Application.query.filter_by(user_id=current_user.id).order_by(Application.applied_date.desc()).all()
    notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    return render_template('candidate/dashboard.html', applications=applications, notif_count=notifications)

@candidate_bp.route('/jobs')
@login_required
def jobs():
    if current_user.role != 'candidate':
        return redirect(url_for('auth.login'))
    search = request.args.get('search', '')
    if search:
        job_list = Job.query.filter(Job.is_active==True,
            (Job.title.ilike(f'%{search}%') | Job.skills.ilike(f'%{search}%'))).all()
    else:
        job_list = Job.query.filter_by(is_active=True).all()
    applied_ids = [a.job_id for a in Application.query.filter_by(user_id=current_user.id).all()]
    return render_template('candidate/jobs.html', jobs=job_list, applied_ids=applied_ids, search=search)

@candidate_bp.route('/apply/<int:job_id>', methods=['GET', 'POST'])
@login_required
def apply(job_id):
    if current_user.role != 'candidate':
        return redirect(url_for('auth.login'))
    job = Job.query.get_or_404(job_id)
    existing = Application.query.filter_by(user_id=current_user.id, job_id=job_id).first()
    if existing:
        flash('You have already applied for this job.', 'warning')
        return redirect(url_for('candidate.jobs'))

    if request.method == 'POST':
        file = request.files.get('resume')
        if not file or not allowed_file(file.filename):
            flash('Please upload a valid resume (PDF, DOCX, TXT).', 'danger')
            return redirect(request.url)

        filename = secure_filename(f"{current_user.id}_{file.filename}")
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        extracted = extract_text_from_file(filepath)
        resume = Resume(user_id=current_user.id, file_name=filename,
                       file_path=filepath, extracted_text=extracted)
        db.session.add(resume)
        db.session.flush()

        score = calculate_match_score(extracted, job.skills)
        application = Application(user_id=current_user.id, job_id=job_id,
                                  resume_id=resume.id, match_score=score)
        db.session.add(application)

        notif = Notification(user_id=current_user.id,
                             message=f'You successfully applied for "{job.title}".')
        db.session.add(notif)
        db.session.commit()
        flash(f'Application submitted! Your match score: {score}%', 'success')
        return redirect(url_for('candidate.dashboard'))

    resumes = Resume.query.filter_by(user_id=current_user.id).all()
    return render_template('candidate/apply.html', job=job, resumes=resumes)

@candidate_bp.route('/notifications')
@login_required
def notifications():
    if current_user.role != 'candidate':
        return redirect(url_for('auth.login'))
    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.date.desc()).all()
    for n in notifs:
        n.is_read = True
    db.session.commit()
    return render_template('candidate/notifications.html', notifications=notifs)
