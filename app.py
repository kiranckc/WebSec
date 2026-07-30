import secrets
import traceback
from flask import Flask, session, request, abort, render_template
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User

# Import blueprints
from routes.auth import auth_bp
from routes.main import main_bp
from routes.transfer import transfer_bp
from routes.upload import upload_bp
from routes.admin import admin_bp
from routes.api import api_bp
from routes.lab import lab_bp

def seed_database():
    """Seeds the SQLite database with initial dummy data if empty."""
    from models.user import User
    from models.profile import Profile
    from models.comment import Comment
    from models.transaction import Transaction
    from models.audit_log import AuditLog
    
    # If users exist, do not seed
    if User.query.first() is not None:
        return
        
    print("Database empty. Seeding initial dummy records...")
    
    try:
        # 1. Create Users (with hashed passwords)
        admin = User(username='admin', role='Admin', balance=5000.0)
        admin.set_password('admin123')
        
        alice = User(username='alice', role='User', balance=1200.0)
        alice.set_password('alice123')
        
        bob = User(username='bob', role='User', balance=950.0)
        bob.set_password('bob123')
        
        charlie = User(username='charlie', role='User', balance=1000.0)
        charlie.set_password('charlie123')
        
        db.session.add_all([admin, alice, bob, charlie])
        db.session.flush() # Flush to allocate user IDs
        
        # 2. Create User Profiles
        p_admin = Profile(user_id=admin.id, full_name='Lab Administrator', bio='Primary security auditor and lab controller.')
        p_alice = Profile(user_id=alice.id, full_name='Alice Smith', bio='Cybersecurity student exploring defensive architectures.')
        p_bob = Profile(user_id=bob.id, full_name='Bob Johnson', bio='Software engineer curious about application vulnerabilities.')
        p_charlie = Profile(user_id=charlie.id, full_name='Charlie Brown', bio='Junior pentester validating baseline secure configurations.')
        
        db.session.add_all([p_admin, p_alice, p_bob, p_charlie])
        
        # 3. Create Dummy Comments
        c1 = Comment(user_id=alice.id, content='Hello world! Welcome to the cysecvulTN secure foundation playground.')
        c2 = Comment(user_id=bob.id, content='This is really impressive. The interface looks incredibly sleek and modern!')
        c3 = Comment(user_id=admin.id, content='Administrative announcement: All modules are currently running under Secure Mode. No vulnerabilities are exposed.')
        
        db.session.add_all([c1, c2, c3])
        
        # 4. Create Dummy Transactions
        t1 = Transaction(sender_id=admin.id, receiver_id=alice.id, amount=200.0)
        t2 = Transaction(sender_id=bob.id, receiver_id=admin.id, amount=50.0)
        
        db.session.add_all([t1, t2])
        
        # 5. Create Dummy Audit Logs
        log1 = AuditLog(action='System database initialized and seeded with dummy data.', ip_address='127.0.0.1')
        log2 = AuditLog(user_id=admin.id, username='admin', action='Admin account registered and profile created.', ip_address='127.0.0.1')
        log3 = AuditLog(user_id=alice.id, username='alice', action='User registration completed.', ip_address='127.0.0.1')
        
        db.session.add_all([log1, log2, log3])
        
        db.session.commit()
        print("Database seeding completed successfully.")
    except Exception as e:
        db.session.rollback()
        print(f"Error seeding database: {str(e)}")

def create_app(config_class=Config):
    """Application factory for cysecvulTN Flask Web Application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize SQLAlchemy with the Flask application
    db.init_app(app)

    # Initialize Flask-Login login manager
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'danger'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        """User loader callback required by Flask-Login."""
        return db.session.get(User, int(user_id))

    # Register blueprints for modular routing
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(transfer_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(lab_bp)

    # 1. Custom session CSRF token creation hook
    @app.before_request
    def ensure_csrf_token():
        """Ensure a CSRF token exists for the session."""
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(32)

    # Helper function to check lab vulnerability state
    def is_vulnerable_mode():
        try:
            if not app.config.get('DEBUG_LAB', False):
                return False
            return session.get('lab_vulnerable', True)
        except Exception:
            return False

    # 2. Custom CSRF check for state-changing endpoints (bypassed in vulnerable mode)
    @app.before_request
    def validate_csrf():
        """Validate CSRF token for all state-changing requests, unless vulnerable mode is active."""
        # A06 Insecure Design / A02 Misconfiguration: csrf bypass in vulnerable mode
        if is_vulnerable_mode():
            return # Skip validation entirely

        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            # Extract token from the request
            token = None
            
            # Check JSON body
            if request.is_json:
                try:
                    token = request.json.get('csrf_token')
                except Exception:
                    pass
            
            # Check Form parameters
            if not token:
                token = request.form.get('csrf_token')
                
            # Check custom headers (useful for frontend AJAX calls)
            if not token:
                token = request.headers.get('X-CSRF-Token')
                
            session_token = session.get('csrf_token')
            if not session_token or not token or session_token != token:
                abort(400, description="CSRF token validation failed. State-changing request rejected.")

    # 3. A02: Security Headers Appender
    @app.after_request
    def add_security_headers(response):
        """Append secure HTTP headers in secure mode."""
        if not is_vulnerable_mode():
            # A02 Security Misconfiguration headers
            response.headers['Content-Security-Policy'] = (
                "default-src 'self' https://code.jquery.com https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
                "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; "
                "img-src 'self' data:;"
            )
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        return response

    # 4. A10: Exception Handling & Stack Trace Disclosures
    @app.errorhandler(500)
    @app.errorhandler(Exception)
    def handle_exception(e):
        """Handle 500 exceptions dynamically (Traceback vs Generic error screens)."""
        from werkzeug.exceptions import HTTPException
        # Pass standard HTTP exceptions (like 404, 403) to default handlers
        if isinstance(e, HTTPException):
            return e

        if is_vulnerable_mode():
            # Vulnerable: Disclose traceback error metadata
            tb_text = traceback.format_exc()
            error_type = type(e).__name__
            error_msg = str(e)
            return render_template(
                'error_traceback.html',
                error_type=error_type,
                error_msg=error_msg,
                traceback_text=tb_text
            ), 500
        else:
            # Secure: Render generic friendly screen
            return render_template('error_generic.html'), 500

    # Context processor to make token value available to all HTML templates
    @app.context_processor
    def inject_csrf_token():
        return dict(csrf_token_value=lambda: session.get('csrf_token', ''))

    # Create tables and seed dummy data on boot
    with app.app_context():
        db.create_all()
        seed_database()

    return app

if __name__ == '__main__':
    app = create_app()
    # Secure server binding: Bind only to local loopback (127.0.0.1)
    app.run(host='127.0.0.1', port=5000, debug=True)
