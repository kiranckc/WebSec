import os
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app, session
from flask_login import login_required, current_user
from models import db
from models.user import User
from models.upload import Upload
from models.audit_log import AuditLog

# Define the admin blueprint
admin_bp = Blueprint('admin', __name__)

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

def admin_required(f):
    """Decorator to enforce Admin-only route access, bypassed in vulnerable mode."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # A01 Missing Function Level Authorization
        # Risk: Allows horizontal/vertical privilege escalation for general users
        if not is_vulnerable_mode():
            if not current_user.is_authenticated or not current_user.is_admin():
                abort(403)
        else:
            # Bypassed in vulnerable mode (only checks standard auth)
            if not current_user.is_authenticated:
                abort(403)
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/admin')
@login_required
@admin_required
def index():
    """Render the Admin Control Panel."""
    # 1. Fetch all users
    users = User.query.order_by(User.id).all()
    
    # 2. Fetch all system audit logs (limited to last 100 for performance)
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    
    # 3. Fetch all uploaded files across the system
    uploads = Upload.query.order_by(Upload.timestamp.desc()).all()
    
    return render_template(
        'admin.html', 
        users=users, 
        logs=logs, 
        uploads=uploads
    )

@admin_bp.route('/admin/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user account and associated system resources."""
    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.index'))

    # Check if deleting self (even in vulnerable mode, we prevent this to avoid locks)
    if user.id == current_user.id:
        flash('You cannot delete your own admin account.', 'danger')
        return redirect(url_for('admin.index'))

    try:
        # Delete user files from local storage
        user_uploads = Upload.query.filter_by(user_id=user.id).all()
        for item in user_uploads:
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], item.filename)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    pass
        
        # Keep copy of username for logging
        deleted_username = user.username

        # Delete from DB
        db.session.delete(user)

        # Log administrative action in secure mode
        if not is_vulnerable_mode():
            log_entry = AuditLog(
                user_id=current_user.id,
                username=current_user.username,
                action=f"Deleted user account '{deleted_username}' (User ID: {user_id})",
                ip_address=request.remote_addr
            )
            db.session.add(log_entry)
        
        db.session.commit()
        flash(f"User '{deleted_username}' deleted successfully.", 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete user: {str(e)}", 'danger')

    return redirect(url_for('admin.index'))
