import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory, current_app, session, abort
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.upload import Upload
from models.audit_log import AuditLog

# Define the upload blueprint
upload_bp = Blueprint('upload', __name__)

# Extension whitelist for safe file uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt'}

def allowed_file(filename):
    """Check if file extension is whitelisted."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

@upload_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Handle file upload form and file processing."""
    if request.method == 'POST':
        # Check if file part is in request
        if 'file' not in request.files:
            flash('No file part in the request.', 'danger')
            return redirect(request.url)
            
        file = request.files['file']
        
        # If user does not select a file, browser submits an empty file part
        if file.filename == '':
            flash('No selected file.', 'danger')
            return redirect(request.url)
            
        if file:
            # A02 Security Misconfiguration upload extension bypass
            if not is_vulnerable_mode():
                # Secure: strictly validate against whitelist extensions
                if not allowed_file(file.filename):
                    flash('Unsupported file type. Only PNG, JPG, JPEG, GIF, PDF, and TXT are allowed.', 'danger')
                    
                    # Log unauthorized file attempt
                    log_entry = AuditLog(
                        user_id=current_user.id,
                        username=current_user.username,
                        action=f"Failed upload attempt: unsupported file '{file.filename}'",
                        ip_address=request.remote_addr
                    )
                    db.session.add(log_entry)
                    db.session.commit()
                    return redirect(request.url)

            # Sanitize filename and make it unique
            orig_name = file.filename
            secure_name = secure_filename(orig_name)
            
            # If vulnerable mode, let's keep original name if secure_filename is empty,
            # or default to secure_name
            if is_vulnerable_mode() and not secure_name:
                secure_name = "unsecure_name"
                
            unique_prefix = uuid.uuid4().hex
            final_filename = f"{unique_prefix}_{secure_name}"

            try:
                # Ensure the upload folder exists
                upload_folder = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)

                # Save file
                file_path = os.path.join(upload_folder, final_filename)
                file.save(file_path)

                # Determine file type group
                ext = secure_name.rsplit('.', 1)[1].lower() if '.' in secure_name else 'unknown'
                if ext in {'png', 'jpg', 'jpeg', 'gif'}:
                    file_type = 'image'
                elif ext == 'pdf':
                    file_type = 'pdf'
                elif ext == 'txt':
                    file_type = 'text'
                else:
                    file_type = 'binary'

                # Record upload database metadata
                new_upload = Upload(
                    user_id=current_user.id,
                    filename=final_filename,
                    original_name=orig_name,
                    file_type=file_type
                )
                db.session.add(new_upload)

                # Record audit log in secure mode
                if not is_vulnerable_mode():
                    log_entry = AuditLog(
                        user_id=current_user.id,
                        username=current_user.username,
                        action=f"Uploaded file '{orig_name}' (stored as '{final_filename}')",
                        ip_address=request.remote_addr
                    )
                    db.session.add(log_entry)

                db.session.commit()
                flash(f"File '{orig_name}' uploaded successfully!", 'success')
            except Exception as e:
                db.session.rollback()
                flash(f"Upload failed: {str(e)}", 'danger')

            return redirect(url_for('upload.upload'))

    # GET request: Show user's uploaded files
    user_uploads = Upload.query.filter_by(user_id=current_user.id).order_by(Upload.timestamp.desc()).all()
    return render_template('upload.html', uploads=user_uploads)

@upload_bp.route('/uploads')
@upload_bp.route('/uploads/')
@login_required
def directory_listing():
    """Directory listing simulation route (A02 Security Misconfiguration)."""
    if is_vulnerable_mode():
        # Vulnerable: List all files in the UPLOAD_FOLDER
        # Risk: Directory listing discloses files and internal filenames to attackers
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        
        files = os.listdir(upload_folder)
        # Format a basic HTML directory listing
        html = "<html><head><title>Index of /uploads</title></head><body style='background:#0a0e17;color:#f3f4f6;font-family:monospace;padding:2rem;'>"
        html += "<h1>Index of /uploads</h1><hr>"
        html += "<ul>"
        for f in files:
            html += f"<li><a href='/uploads/{f}' style='color:#00f2fe;'>{f}</a></li>"
        html += "</ul><hr></body></html>"
        return html
    else:
        # Secure: return 403 Forbidden
        abort(403, description="Directory listing is disabled.")

@upload_bp.route('/uploads/<filename>')
@login_required
def serve_file(filename):
    """Serve uploaded files securely from the upload folder."""
    upload_record = Upload.query.filter_by(filename=filename).first()
    if not upload_record:
        abort(404, description="File not found.")
        
    if not is_vulnerable_mode():
        # Secure: Ensure file belongs to the logged-in user or they are an Admin
        if upload_record.user_id != current_user.id and not current_user.is_admin():
            abort(403, description="Unauthorized file access.")

    # Serve the file securely using Flask send_from_directory
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'], 
        filename,
        as_attachment=(upload_record.file_type == 'pdf')
    )
