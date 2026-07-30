import hashlib
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

def is_vulnerable_mode():
    """Helper to check if vulnerable mode is active for the current request session."""
    try:
        from flask import current_app, session
        if not current_app or not current_app.config.get('DEBUG_LAB', False):
            return False
        # Default to True in debug lab context if not explicitly set
        return session.get('lab_vulnerable', True)
    except Exception:
        return False

class User(db.Model, UserMixin):
    """User model representing application accounts."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='User') # 'User' or 'Admin'
    balance = db.Column(db.Float, nullable=False, default=1000.0)

    # One-to-one relationship with Profile. 
    profile = db.relationship('Profile', back_populates='user', uselist=False, cascade="all, delete-orphan")

    # Relationships
    transactions_sent = db.relationship('Transaction', foreign_keys='Transaction.sender_id', back_populates='sender', cascade="all, delete-orphan")
    transactions_received = db.relationship('Transaction', foreign_keys='Transaction.receiver_id', back_populates='receiver', cascade="all, delete-orphan")
    comments = db.relationship('Comment', back_populates='user', cascade="all, delete-orphan")
    uploads = db.relationship('Upload', back_populates='user', cascade="all, delete-orphan")

    def set_password(self, password):
        """Hashes the password using MD5 (weak) if vulnerable mode is active, else PBKDF2 (secure)."""
        if is_vulnerable_mode():
            # A04: Weak Password Hashing - MD5
            # Risk: MD5 is computationally broken and vulnerable to collision/rainbow table attacks.
            self.password_hash = f"md5:{hashlib.md5(password.encode()).hexdigest()}"
        else:
            # Secure: PBKDF2 hashing
            self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifies the password against the stored hash format (supports MD5 and PBKDF2)."""
        if self.password_hash.startswith("md5:"):
            stored_md5 = self.password_hash.split("md5:")[1]
            return hashlib.md5(password.encode()).hexdigest() == stored_md5
        else:
            return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """Helper to check if user has admin privileges."""
        return self.role == 'Admin'

    def __repr__(self):
        return f'<User {self.username} (Role: {self.role})>'
