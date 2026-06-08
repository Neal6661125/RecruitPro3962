from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import User, Job, Application, Interview

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    total_users = User.query.count()
    total_jobs = Job.query.count()
    total_apps = Application.query.count()
    total_interviews = Interview.query.count()
    candidates = User.query.filter_by(role='candidate').count()
    recruiters = User.query.filter_by(role='recruiter').count()
    recent_apps = Application.query.order_by(Application.applied_date.desc()).limit(10).all()
    return render_template('admin/dashboard.html',
        total_users=total_users, total_jobs=total_jobs,
        total_apps=total_apps, total_interviews=total_interviews,
        candidates=candidates, recruiters=recruiters, recent_apps=recent_apps)

@admin_bp.route('/users')
@login_required
def users():
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)

@admin_bp.route('/users/<int:user_id>/toggle')
@login_required
def toggle_user(user_id):
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    if user.id != current_user.id:
        user.is_active_account = not user.is_active_account
        db.session.commit()
        status = 'enabled' if user.is_active_account else 'disabled'
        flash(f'User {user.name} has been {status}.', 'info')
    return redirect(url_for('admin.users'))

@admin_bp.route('/jobs')
@login_required
def jobs():
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    all_jobs = Job.query.order_by(Job.created_at.desc()).all()
    return render_template('admin/jobs.html', jobs=all_jobs)

@admin_bp.route('/report')
@login_required
def report():
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    status_counts = db.session.query(Application.status, db.func.count(Application.id))\
        .group_by(Application.status).all()
    top_jobs = db.session.query(Job.title, db.func.count(Application.id).label('count'))\
        .join(Application).group_by(Job.id).order_by(db.text('count DESC')).limit(5).all()
    return render_template('admin/report.html', status_counts=status_counts, top_jobs=top_jobs)
