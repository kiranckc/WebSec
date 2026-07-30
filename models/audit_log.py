from datetime import datetime
from models import db

class AuditLog(db.Model):
    """AuditLog model representing logs of administrative and user actions."""
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True) # Can be null for anonymous actions (failed login attempts)
    username = db.Column(db.String(64), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    ip_address = db.Column(db.String(45), nullable=True) # Holds both IPv4 and IPv6
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f'<AuditLog ID {self.id}: {self.username or "Anonymous"} - {self.action}>'
