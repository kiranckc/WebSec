from datetime import datetime
from models import db

class Upload(db.Model):
    """Upload model representing metadata for files uploaded by users."""
    __tablename__ = 'uploads'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50), nullable=False) # 'image', 'pdf', 'text'
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Reference back to the User model
    user = db.relationship('User', back_populates='uploads')

    def __repr__(self):
        return f'<Upload ID {self.id} for User ID {self.user_id} ({self.original_name})>'
