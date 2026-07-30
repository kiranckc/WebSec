from datetime import datetime
from models import db

class Profile(db.Model):
    """Profile model representing additional user account details."""
    __tablename__ = 'profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Profile details
    full_name = db.Column(db.String(100), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    last_login = db.Column(db.DateTime, nullable=True, default=datetime.utcnow)

    # Reference back to the User model
    user = db.relationship('User', back_populates='profile')

    def __repr__(self):
        return f'<Profile for User ID {self.user_id} ({self.full_name or "No Name"})>'
