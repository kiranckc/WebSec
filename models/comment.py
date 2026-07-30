from datetime import datetime
from models import db

class Comment(db.Model):
    """Comment model representing user feedback or posts."""
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Reference back to the User model
    user = db.relationship('User', back_populates='comments')

    def __repr__(self):
        return f'<Comment ID {self.id} by User ID {self.user_id}>'
