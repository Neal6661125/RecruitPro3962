from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Job, Application, Interview, Notification, User
from app.utils import get_matched_keywords
from datetime import datetime

recruiter_bp = Blueprint('recruiter', __name__, url_prefix='/recruiter')

@recruiter_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    jobs = Job.query.filter_by(recruiter_id=current_user.id).all()
    total_apps = sum(len(j.applications) for j in jobs)
    shortlisted = Application.query.join(Job).filter(
        Job.recruiter_id==current_user.id, Application.status=='Shortlisted').count()
    return render_template('recruiter/dashboard.html', jobs=jobs,
                           total_apps=total_apps, shortlisted=shortlisted)

@recruiter_bp.route('/jobs/new', methods=['GET', 'POST'])
@login_required
def new_job():
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        job = Job(
            recruiter_id=current_user.id,
            title=request.form.get('title'),
            description=request.form.get('description'),
            skills=request.form.get('skills'),
            location=request.form.get('location')
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('recruiter.dashboard'))
    return render_template('recruiter/job_form.html', job=None)

@recruiter_bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_job(job_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    job = Job.query.get_or_404(job_id)
    if request.method == 'POST':
        job.title = request.form.get('title')
        job.description = request.form.get('description')
        job.skills = request.form.get('skills')
        job.location = request.form.get('location')
        db.session.commit()
        flash('Job updated!', 'success')
        return redirect(url_for('recruiter.dashboard'))
    return render_template('recruiter/job_form.html', job=job)

@recruiter_bp.route('/jobs/<int:job_id>/delete')
@login_required
def delete_job(job_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    job = Job.query.get_or_404(job_id)
    job.is_active = False
    db.session.commit()
    flash('Job removed.', 'info')
    return redirect(url_for('recruiter.dashboard'))

@recruiter_bp.route('/jobs/<int:job_id>/candidates')
@login_required
def candidates(job_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    job = Job.query.get_or_404(job_id)
    apps = Application.query.filter_by(job_id=job_id).order_by(Application.match_score.desc()).all()
    return render_template('recruiter/candidates.html', job=job, applications=apps)

@recruiter_bp.route('/application/<int:app_id>/update', methods=['POST'])
@login_required
def update_application(app_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    app_obj = Application.query.get_or_404(app_id)
    new_status = request.form.get('status')
    feedback = request.form.get('feedback', '')
    app_obj.status = new_status
    app_obj.recruiter_feedback = feedback

    msg = f'Your application for "{app_obj.job.title}" has been updated to: {new_status}.'
    notif = Notification(user_id=app_obj.user_id, message=msg)
    db.session.add(notif)
    db.session.commit()
    flash('Application status updated.', 'success')
    return redirect(url_for('recruiter.candidates', job_id=app_obj.job_id))

@recruiter_bp.route('/application/<int:app_id>/interview', methods=['GET', 'POST'])
@login_required
def schedule_interview(app_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('auth.login'))
    app_obj = Application.query.get_or_404(app_id)
    if request.method == 'POST':
        date_str = request.form.get('interview_date')
        interview_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        interview = Interview(
            application_id=app_id,
            interview_date=interview_date,
            location=request.form.get('location'),
            notes=request.form.get('notes')
        )
        db.session.add(interview)
        msg = f'You have been invited for an interview for "{app_obj.job.title}" on {interview_date.strftime("%b %d, %Y at %H:%M")}.'
        notif = Notification(user_id=app_obj.user_id, message=msg)
        db.session.add(notif)
        app_obj.status = 'Interview Scheduled'
        db.session.commit()
        flash('Interview scheduled and candidate notified!', 'success')
        return redirect(url_for('recruiter.candidates', job_id=app_obj.job_id))
    return render_template('recruiter/schedule_interview.html', application=app_obj)
