from datetime import datetime
from models import db

class Transaction(db.Model):
    """Transaction model representing money transfers between users."""
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relationships (must specify primaryjoin because of double foreign key relationship)
    sender = db.relationship('User', foreign_keys=[sender_id], back_populates='transactions_sent')
    receiver = db.relationship('User', foreign_keys=[receiver_id], back_populates='transactions_received')

    def __repr__(self):
        return f'<Transaction ID {self.id}: User {self.sender_id} -> User {self.receiver_id} (${self.amount})>'
