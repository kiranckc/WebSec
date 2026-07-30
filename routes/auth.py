from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from models import db
from models.user import User
from models.profile import Profile
from models.audit_log import AuditLog

# Define the authentication blueprint
auth_bp = Blueprint('auth', __name__)

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role = request.form.get('role', 'User').strip()

        # Basic validations
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        # A07 Weak Password Policy
        if not is_vulnerable_mode():
            # Secure: Enforce password length requirements (min 8 chars)
            # Risk: Weak passwords are highly susceptible to credential stuffing and dictionary attacks.
            if len(password) < 8:
                flash('Password must be at least 8 characters long.', 'danger')
                return render_template('register.html')

        if role not in ['User', 'Admin']:
            flash('Invalid role selected.', 'danger')
            return render_template('register.html')

        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username is already taken.', 'danger')
            return render_template('register.html')

        try:
            # Create new user and hash password (will hash as MD5 or PBKDF2 dynamically)
            new_user = User(username=username, role=role)
            new_user.set_password(password)

            # Create associated profile
            new_profile = Profile(
                full_name=None,
                bio=None,
                last_login=datetime.utcnow()
            )
            new_user.profile = new_profile

            # Save to database
            db.session.add(new_user)
            db.session.add(new_profile)
            
            # Log registration in secure mode
            if not is_vulnerable_mode():
                log_entry = AuditLog(
                    username=username,
                    action=f"Registered account with role '{role}' (Secure Mode).",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)

            db.session.commit()

            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')
            return render_template('register.html')

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please enter both username and password.', 'danger')
            return render_template('login.html')

        if is_vulnerable_mode():
            # A07 Username Enumeration: distinct message responses disclose user existence
            # Risk: Attackers script username verification checks before conducting targeted brute force.
            user = User.query.filter_by(username=username).first()
            if not user:
                flash('Username not found.', 'danger')
                return render_template('login.html')
                
            if not user.check_password(password):
                flash('Incorrect password.', 'danger')
                return render_template('login.html')
                
            # Log in (session fixation vulnerability can be simulated here)
            login_user(user)
            if user.profile:
                user.profile.last_login = datetime.utcnow()
                db.session.commit()
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            # Secure Login: generic error message prevent user existence disclosures
            user = User.query.filter_by(username=username).first()
            
            if user and user.check_password(password):
                # Flask-Login login_user regenerates session cookies to prevent Session Fixation
                login_user(user)
                
                # Update last active timestamp
                if user.profile:
                    user.profile.last_login = datetime.utcnow()
                
                # Add Secure Audit Log
                log_entry = AuditLog(
                    user_id=user.id,
                    username=user.username,
                    action="Logged in successfully (Secure).",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)
                
                db.session.commit()
                flash(f'Welcome back, {user.username}!', 'success')
                return redirect(url_for('main.dashboard'))
            else:
                flash('Invalid username or password.', 'danger')
                return render_template('login.html')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    username = current_user.username
    uid = current_user.id
    
    # Log action if secure
    if not is_vulnerable_mode():
        try:
            log_entry = AuditLog(
                user_id=uid,
                username=username,
                action="Logged out securely.",
                ip_address=request.remote_addr
            )
            db.session.add(log_entry)
            db.session.commit()
        except Exception:
            db.session.rollback()

    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))
