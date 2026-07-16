import os
from flask import Flask
from flask_login import LoginManager
from backend.models import db, User
from backend.config import Config

# Initialize extensions
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'templates'),
        static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'static')
    )
    app.config.from_object(config_class)

    # Initialize db and login manager with app
    db.init_init_db = db.init_app(app)
    login_manager.init_app(app)

    # Ensure uploads folders exist
    uploads_dirs = [
        os.path.join(app.config['UPLOAD_FOLDER'], 'covers'),
        os.path.join(app.config['UPLOAD_FOLDER'], 'barcodes'),
        os.path.join(app.config['UPLOAD_FOLDER'], 'qrcodes')
    ]
    for directory in uploads_dirs:
        if not os.path.exists(directory):
            os.makedirs(directory)

    # Register Blueprints
    from backend.auth import auth as auth_blueprint
    from backend.routes.admin import admin as admin_blueprint
    from backend.routes.librarian import librarian as librarian_blueprint
    from backend.routes.member import member as member_blueprint
    from backend.routes.catalog import catalog as catalog_blueprint
    from backend.routes.assistant import assistant as assistant_blueprint
    from backend.routes.reports import reports as reports_blueprint
    
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    app.register_blueprint(librarian_blueprint, url_prefix='/librarian')
    app.register_blueprint(member_blueprint, url_prefix='/member')
    app.register_blueprint(catalog_blueprint, url_prefix='/catalog')
    app.register_blueprint(assistant_blueprint, url_prefix='/assistant')
    app.register_blueprint(reports_blueprint, url_prefix='/reports')
    
    # Root route redirect
    from flask import redirect, url_for
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    # Serve uploads static directory
    from flask import send_from_directory
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    return app
