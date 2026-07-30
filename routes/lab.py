from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_required, current_user
from models import db
from models.audit_log import AuditLog

# Define the lab blueprint
lab_bp = Blueprint('lab', __name__)

@lab_bp.route('/lab')
@login_required
def index():
    """Render the OWASP Top 10 Lab Guide page."""
    # Ensure current lab toggle state is tracked in the session
    if 'lab_vulnerable' not in session:
        session['lab_vulnerable'] = True
        
    return render_template('lab.html')

@lab_bp.route('/lab/toggle', methods=['POST'])
@login_required
def toggle():
    """Toggle between Vulnerable and Secure modes in the lab environment."""
    if not current_app.config.get('DEBUG_LAB', False):
        flash('Lab debugging controls are disabled in config.py.', 'danger')
        return redirect(request.referrer or url_for('main.dashboard'))

    # Toggle lab vulnerability state
    current_state = session.get('lab_vulnerable', True)
    new_state = not current_state
    session['lab_vulnerable'] = new_state

    # Log toggle action
    try:
        log_entry = AuditLog(
            user_id=current_user.id,
            username=current_user.username,
            action=f"Toggled Lab Mode: Changed from {'VULNERABLE' if current_state else 'SECURE'} to {'VULNERABLE' if new_state else 'SECURE'}",
            ip_address=request.remote_addr
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception:
        db.session.rollback()

    status_str = "VULNERABLE (Vulnerabilities active)" if new_state else "SECURE (Remediations active)"
    flash(f"Lab environment mode switched to: {status_str}", 'info')
    return redirect(request.referrer or url_for('main.dashboard'))
