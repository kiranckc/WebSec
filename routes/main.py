import subprocess
import re
import pickle
import base64
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_required, current_user
from sqlalchemy import text
from models import db
from models.user import User
from models.comment import Comment
from models.audit_log import AuditLog

# Define the main blueprint
main_bp = Blueprint('main', __name__)

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

@main_bp.route('/')
def home():
    """Render the homepage."""
    return render_template('home.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Render the user dashboard displaying account info."""
    return render_template('dashboard.html', user=current_user)

@main_bp.route('/profile')
@login_required
def profile():
    """Render read-only user profile details for current user."""
    # A01 IDOR Secure: Enforce redirection/loading of own profile details
    return render_template('profile.html', profile=current_user.profile)

@main_bp.route('/profile/<int:user_id>')
@login_required
def profile_by_id(user_id):
    """Render read-only profile details for specific user ID (IDOR Lab Target)."""
    # Find user profile
    target_user = User.query.get(user_id)
    if not target_user:
        flash('User profile not found.', 'danger')
        return redirect(url_for('main.dashboard'))

    # A01 IDOR Check
    if is_vulnerable_mode():
        # Vulnerable: Allow viewing any profile without authorization checks
        # Risk: IDOR discloses private data to unauthorized standard users
        return render_template('profile.html', profile=target_user.profile)
    else:
        # Secure: Ensure requested profile belongs to logged user or requester is Admin
        if current_user.id != user_id and not current_user.is_admin():
            flash('Access Denied. You do not have permission to view this profile.', 'danger')
            return redirect(url_for('main.dashboard'))
        return render_template('profile.html', profile=target_user.profile)

@main_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def profile_edit():
    """Render and handle user profile updates (Admin Bypass Simulation)."""
    user_profile = current_user.profile
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        bio = request.form.get('bio', '').strip()
        submitted_role = request.form.get('role', '').strip()
        
        try:
            user_profile.full_name = full_name if full_name else None
            user_profile.bio = bio if bio else None
            
            # A01 Admin Bypass: Check if standard user attempts role modifications
            if is_vulnerable_mode():
                # Vulnerable: Accept role updates from user form fields directly (Over-posting)
                if submitted_role in ['User', 'Admin']:
                    current_user.role = submitted_role
            else:
                # Secure: Standard users cannot elevate privilege roles
                if submitted_role and current_user.is_admin():
                    current_user.role = submitted_role
            
            # Log action if not vulnerable
            if not is_vulnerable_mode():
                log_entry = AuditLog(
                    user_id=current_user.id,
                    username=current_user.username,
                    action="Updated profile data settings.",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)

            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
            
    return render_template('profile_edit.html', profile=user_profile)

@main_bp.route('/search')
@login_required
def search():
    """Search users (SQLi & XSS Lab Target)."""
    query = request.args.get('q', '').strip()
    results = []
    
    if query:
        if is_vulnerable_mode():
            # A05 SQL Injection: concatenate string inputs in raw SQL query executes
            # Risk: Raw SQL string merges command syntax with untrusted input data, enabling full DB dump.
            query_str = f"SELECT id, username, role FROM users WHERE username LIKE '%{query}%'"
            try:
                raw_result = db.session.execute(text(query_str))
                rows = raw_result.all()
                results = []
                for row in rows:
                    results.append({
                        'id': row[0],
                        'username': row[1],
                        'role': row[2]
                    })
            except Exception as e:
                results = []
                flash(f"SQL Database Query Error: {str(e)}", "danger")
        else:
            # Secure: SQLAlchemy parameterizes the LIKE argument automatically
            users_list = User.query.filter(User.username.like(f"%{query}%")).order_by(User.username).all()
            results = [
                {
                    'id': u.id,
                    'username': u.username,
                    'role': u.role
                }
                for u in users_list
            ]
        
    return render_template('search.html', query=query, results=results)

@main_bp.route('/comments', methods=['GET', 'POST'])
@login_required
def comments():
    """Render comments list and handle new posts (Stored XSS target)."""
    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        
        if not content:
            flash('Comment content cannot be empty.', 'danger')
        else:
            try:
                # Stored XSS vulnerable mode accepts everything. 
                # Secure mode stores the data similarly but Jinja safe-guards render loops.
                new_comment = Comment(user_id=current_user.id, content=content)
                db.session.add(new_comment)
                
                # A09 Logging Failures: skip logger write inside vulnerable mode
                if not is_vulnerable_mode():
                    log_entry = AuditLog(
                        user_id=current_user.id,
                        username=current_user.username,
                        action=f"Posted a public comment: {content[:30]}...",
                        ip_address=request.remote_addr
                    )
                    db.session.add(log_entry)

                db.session.commit()
                flash('Comment added successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Failed to add comment: {str(e)}', 'danger')
                
        return redirect(url_for('main.comments'))
        
    # GET request: list all comments
    all_comments = Comment.query.order_by(Comment.timestamp.desc()).all()
    return render_template('comments.html', comments=all_comments)

@main_bp.route('/diagnostic', methods=['GET', 'POST'])
@login_required
def diagnostic():
    """Command Injection Utility diagnostic tool."""
    output = None
    ip_address = None

    if request.method == 'POST':
        ip_address = request.form.get('ip_address', '').strip()
        
        if is_vulnerable_mode():
            # A05 Command Injection: Direct string concatenation into shell executor
            # Risk: Allows attacker to run arbitrary server commands (e.g. && whoami, ; dir)
            cmd = f"ping -n 1 {ip_address}"
            try:
                # shell=True evaluates shell metacharacters
                output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode('utf-8', errors='ignore')
            except Exception as e:
                output = getattr(e, 'output', b'').decode('utf-8', errors='ignore') or str(e)
        else:
            # Secure execution: Input validation & shell=False
            # 1. Regex validate strict IP address structure or localhost
            if not re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", ip_address) and ip_address != "localhost":
                output = "Rejected: Invalid IP parameter format. Only numeric IPv4 or 'localhost' are allowed."
            else:
                # 2. Run binary directly as list without system shell interpreter (shell=False)
                try:
                    output = subprocess.check_output(["ping", "-n", "1", ip_address], shell=False, stderr=subprocess.STDOUT).decode('utf-8', errors='ignore')
                except Exception as e:
                    output = getattr(e, 'output', b'').decode('utf-8', errors='ignore') or str(e)

            # Record audit log
            try:
                log_entry = AuditLog(
                    user_id=current_user.id,
                    username=current_user.username,
                    action=f"Ran connections diagnostics on target: {ip_address}",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)
                db.session.commit()
            except Exception:
                db.session.rollback()

    return render_template('diagnostic.html', output=output, ip_address=ip_address)

@main_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Insecure Design Password Recovery (A06)."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        security_answer = request.form.get('security_answer', '').strip()
        new_password = request.form.get('new_password', '')

        user = User.query.filter_by(username=username).first()
        if not user:
            flash('Username not registered.', 'danger')
            return redirect(url_for('main.reset_password'))

        if is_vulnerable_mode():
            # A06 Insecure Design - Guessable challenge reset bypass
            # Risk: Attackers bypass authorization by submitting blank inputs or guessable colors
            user.set_password(new_password)
            db.session.commit()
            flash(f"Password reset successfully updated for '{user.username}' (Vulnerable bypass).", 'success')
            return redirect(url_for('auth.login'))
        else:
            # Secure: validate challenge response strictly
            if security_answer.lower() == 'blue':
                user.set_password(new_password)
                
                # Log reset
                log_entry = AuditLog(
                    user_id=user.id,
                    username=user.username,
                    action="Recovered account password using security question.",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)
                
                db.session.commit()
                flash('Password updated successfully!', 'success')
                return redirect(url_for('auth.login'))
            else:
                flash('Incorrect security answer recovery challenge rejected.', 'danger')

    return render_template('reset_password.html')

@main_bp.route('/import-settings', methods=['GET', 'POST'])
@login_required
def import_settings():
    """Unsafe Deserialization import preference utility (A08)."""
    if request.method == 'POST':
        payload = request.form.get('payload', '').strip()
        
        if not payload:
            flash('No payload provided.', 'danger')
            return redirect(url_for('main.import_settings'))

        if is_vulnerable_mode():
            # A08 Unsafe Deserialization: Pickle loads base64 data
            # Risk: Arbitrary python class reducing executes host command commands on server
            try:
                decoded = base64.b64decode(payload)
                data = pickle.loads(decoded)
                flash(f"Import preferences success: {str(data)}", 'success')
            except Exception as e:
                flash(f"Settings deserialization crash: {str(e)}", 'danger')
        else:
            # Secure deserialization: Use JSON standard decodes
            try:
                decoded = base64.b64decode(payload).decode('utf-8')
                data = json.loads(decoded)
                
                # Log action
                log_entry = AuditLog(
                    user_id=current_user.id,
                    username=current_user.username,
                    action="Imported configuration preference JSON.",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)
                db.session.commit()
                
                flash(f"Import preferences success: {str(data)}", 'success')
            except Exception as e:
                flash(f"Settings parsing failed: Only JSON objects are permitted.", 'danger')

        return redirect(url_for('main.import_settings'))

    return render_template('import_settings.html')

@main_bp.route('/update-check', methods=['GET', 'POST'])
@login_required
def update_check():
    """Insecure Software Update Sim (A08)."""
    update_result = None
    if request.method == 'POST':
        if is_vulnerable_mode():
            update_result = (
                "CONNECTING: updates.cysecvultn.local via HTTP...\n"
                "WARNING: Connection is unencrypted (HTTP). MitM attacks are possible.\n"
                "DOWNLOADING: v2.5.0.tar.gz from repository...\n"
                "COMPLETED: Received 12.4 MB build package.\n"
                "INTEGRITY: Skipping SHA256 checksum checks and metadata digital signatures...\n"
                "DEPLOYING: Simulated build files updated successfully."
            )
        else:
            update_result = (
                "CONNECTING: Establishing SSL/TLS tunnel to https://updates.cysecvultn.local...\n"
                "DOWNLOADING: Fetching public key signature verification files...\n"
                "DOWNLOADING: Received v2.5.0.tar.gz build package.\n"
                "INTEGRITY: Generating SHA256 file checksum matches master manifest: OK\n"
                "AUTHENTICATION: Validating developer cryptographic signature matches public key: OK\n"
                "DEPLOYING: Secure update deployed successfully."
            )
    return render_template('update_check.html', update_result=update_result)

@main_bp.route('/test-error')
def test_error():
    """Trigger system crash simulation (A10)."""
    # Deliberately raise zero division exception to demonstrate trace handling
    return 1 / 0
