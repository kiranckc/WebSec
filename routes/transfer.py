from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from flask_login import login_required, current_user
from models import db
from models.user import User
from models.transaction import Transaction
from models.audit_log import AuditLog

# Define the transfer blueprint
transfer_bp = Blueprint('transfer', __name__)

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

@transfer_bp.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    """Handle money transfer page and form submission."""
    if request.method == 'POST':
        recipient_username = request.form.get('recipient', '').strip()
        amount_str = request.form.get('amount', '').strip()

        # Input validations
        if not recipient_username or not amount_str:
            flash('All fields are required.', 'danger')
            return redirect(url_for('transfer.transfer'))

        try:
            amount = float(amount_str)
        except ValueError:
            flash('Amount must be a numeric value.', 'danger')
            return redirect(url_for('transfer.transfer'))

        # A06 Business Logic check
        if not is_vulnerable_mode():
            # Secure: reject negative or zero transfer amounts
            if amount <= 0:
                flash('Amount must be greater than zero.', 'danger')
                return redirect(url_for('transfer.transfer'))

        # Check if sending to self
        if recipient_username == current_user.username:
            flash('You cannot transfer money to yourself.', 'danger')
            return redirect(url_for('transfer.transfer'))

        # Find recipient user
        recipient = User.query.filter_by(username=recipient_username).first()
        if not recipient:
            flash('Recipient user not found.', 'danger')
            return redirect(url_for('transfer.transfer'))

        # A06 Overdraft check
        if not is_vulnerable_mode():
            # Secure: Enforce balance overdraft check
            if current_user.balance < amount:
                flash('Insufficient funds in your account.', 'danger')
                return redirect(url_for('transfer.transfer'))

        try:
            # Perform transfer
            current_user.balance -= amount
            recipient.balance += amount

            # Record transaction
            new_transaction = Transaction(
                sender_id=current_user.id,
                receiver_id=recipient.id,
                amount=amount
            )
            db.session.add(new_transaction)

            # A09 Logging Failures: Skip audit trail logger writes in vulnerable mode
            if not is_vulnerable_mode():
                log_entry = AuditLog(
                    user_id=current_user.id,
                    username=current_user.username,
                    action=f"Transferred ${amount:.2f} to {recipient.username} (Secure)",
                    ip_address=request.remote_addr
                )
                db.session.add(log_entry)
            
            db.session.commit()
            flash(f'Successfully transferred ${amount:.2f} to {recipient.username}!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')

        return redirect(url_for('transfer.transfer'))

    # GET request: load page and tables
    # Fetch other users to populate recipient list
    recipients = User.query.filter(User.id != current_user.id).order_by(User.username).all()
    
    # Fetch transaction history
    history = Transaction.query.filter(
        (Transaction.sender_id == current_user.id) | 
        (Transaction.receiver_id == current_user.id)
    ).order_by(Transaction.timestamp.desc()).all()

    return render_template('transfer.html', recipients=recipients, history=history)
