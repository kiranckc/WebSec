import pickle
import base64
import json
from flask import Blueprint, jsonify, request, session, current_app
from flask_login import login_required, current_user
from models import db
from models.user import User
from models.transaction import Transaction
from models.audit_log import AuditLog

# Define the API blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

@api_bp.route('/users', methods=['GET'])
@login_required
def get_users():
    """REST API: Get all registered usernames and roles."""
    users = User.query.order_by(User.id).all()
    user_list = [
        {
            'id': u.id,
            'username': u.username,
            'role': u.role
        }
        for u in users
    ]
    return jsonify({'success': True, 'users': user_list})

@api_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def user_profile():
    """REST API: Retrieve or update user profile details (IDOR and Privilege Escalation Target)."""
    # Determine target user
    target_user = current_user
    
    # A01 IDOR: fetch profile using query param ?id=X in vulnerable mode
    requested_id = request.args.get('id')
    if requested_id:
        try:
            uid = int(requested_id)
            if is_vulnerable_mode():
                # Vulnerable: Load target user without validation
                user_obj = User.query.get(uid)
                if user_obj:
                    target_user = user_obj
            else:
                # Secure: Restrict to logged-in user or admin
                if current_user.id != uid and not current_user.is_admin():
                    return jsonify({'success': False, 'message': 'Access Denied (Unauthorized IDOR query).'}), 403
                user_obj = User.query.get(uid)
                if user_obj:
                    target_user = user_obj
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid ID parameter.'}), 400

    # GET: return profile json
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'profile': {
                'id': target_user.id,
                'username': target_user.username,
                'role': target_user.role,
                'balance': target_user.balance,
                'full_name': target_user.profile.full_name,
                'bio': target_user.profile.bio,
                'last_login': target_user.profile.last_login.strftime('%Y-%m-%d %H:%M:%S') if target_user.profile.last_login else None
            }
        })

    # POST: handle JSON updates
    data = request.get_json() or {}
    full_name = data.get('full_name', '').strip()
    bio = data.get('bio', '').strip()
    submitted_role = data.get('role', '').strip()

    try:
        target_user.profile.full_name = full_name if full_name else None
        target_user.profile.bio = bio if bio else None
        
        # A01 Admin bypass: Allow role edits in vulnerable mode
        if is_vulnerable_mode():
            if submitted_role in ['User', 'Admin']:
                target_user.role = submitted_role
        else:
            if submitted_role and current_user.is_admin():
                target_user.role = submitted_role

        # Log changes in secure mode
        if not is_vulnerable_mode():
            log_entry = AuditLog(
                user_id=current_user.id,
                username=current_user.username,
                action=f"Updated profile values for User ID: {target_user.id}",
                ip_address=request.remote_addr
            )
            db.session.add(log_entry)

        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully!',
            'profile': {
                'username': target_user.username,
                'full_name': target_user.profile.full_name,
                'bio': target_user.profile.bio,
                'role': target_user.role
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Failed to update profile: {str(e)}'}), 500

@api_bp.route('/transfer', methods=['POST'])
@login_required
def perform_transfer():
    """REST API: Perform a money transfer (Business Logic Flaw Target)."""
    if request.is_json:
        data = request.get_json() or {}
    else:
        data = request.form

    recipient_username = data.get('recipient', '').strip()
    amount_val = data.get('amount')

    # Validations
    if not recipient_username or amount_val is None:
        return jsonify({'success': False, 'message': 'Missing recipient or amount.'}), 400

    try:
        amount = float(amount_val)
    except ValueError:
        return jsonify({'success': False, 'message': 'Amount must be numeric.'}), 400

    # A06 Business logic validation
    if not is_vulnerable_mode():
        if amount <= 0:
            return jsonify({'success': False, 'message': 'Amount must be greater than zero.'}), 400

    if recipient_username == current_user.username:
        return jsonify({'success': False, 'message': 'Cannot transfer money to yourself.'}), 400

    recipient = User.query.filter_by(username=recipient_username).first()
    if not recipient:
        return jsonify({'success': False, 'message': 'Recipient user not found.'}), 400

    # A06 Overdraft validation
    if not is_vulnerable_mode():
        if current_user.balance < amount:
            return jsonify({'success': False, 'message': 'Insufficient funds.'}), 400

    try:
        # Perform transactions
        current_user.balance -= amount
        recipient.balance += amount

        # Record transaction
        new_transaction = Transaction(
            sender_id=current_user.id,
            receiver_id=recipient.id,
            amount=amount
        )
        db.session.add(new_transaction)

        # A09 Logging Failures: skip logs in vulnerable mode
        if not is_vulnerable_mode():
            log_entry = AuditLog(
                user_id=current_user.id,
                username=current_user.username,
                action=f"API: Transferred ${amount:.2f} to {recipient.username}",
                ip_address=request.remote_addr
            )
            db.session.add(log_entry)

        db.session.commit()
        return jsonify({
            'success': True,
            'message': f'Successfully transferred ${amount:.2f} to {recipient.username}!',
            'new_balance': current_user.balance
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Transfer failed: {str(e)}'}), 500

@api_bp.route('/import-settings', methods=['POST'])
@login_required
def import_settings_api():
    """REST API: Preference Import settings endpoint (A08 Unsafe Deserialization Target)."""
    if request.is_json:
        payload = (request.get_json() or {}).get('payload', '').strip()
    else:
        payload = request.form.get('payload', '').strip()

    if not payload:
        return jsonify({'success': False, 'message': 'Missing payload.'}), 400

    if is_vulnerable_mode():
        # A08 Unsafe Deserialization
        try:
            decoded = base64.b64decode(payload)
            data = pickle.loads(decoded)
            return jsonify({'success': True, 'message': f'Pickle loaded: {str(data)}'})
        except Exception as e:
            return jsonify({'success': False, 'message': f'Deserialization error: {str(e)}'}), 500
    else:
        # Secure JSON
        try:
            decoded = base64.b64decode(payload).decode('utf-8')
            data = json.loads(decoded)
            return jsonify({'success': True, 'message': f'JSON loaded: {str(data)}'})
        except Exception as e:
            return jsonify({'success': False, 'message': 'Invalid settings payload (Only JSON permitted).'}), 400
