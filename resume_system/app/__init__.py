from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    # For demo/testing, use SQLite. For MySQL, replace with:
    # app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://user:password@localhost/resume_db'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///resume_system.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'app/static/uploads'
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    from app.routes.auth import auth_bp
    from app.routes.candidate import candidate_bp
    from app.routes.recruiter import recruiter_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(candidate_bp)
    app.register_blueprint(recruiter_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        db.create_all()
        from app.models import User
        # Create default admin
        if not User.query.filter_by(email='admin@system.com').first():
            from werkzeug.security import generate_password_hash
            admin = User(name='Admin', email='admin@system.com',
                        password=generate_password_hash('admin123'), role='admin')
            db.session.add(admin)
            db.session.commit()

    return app
