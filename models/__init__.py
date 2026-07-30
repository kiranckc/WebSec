from flask_sqlalchemy import SQLAlchemy

# Initialize the SQLAlchemy database object
db = SQLAlchemy()

# Import models here to ensure they are registered when models is imported
from models.user import User
from models.profile import Profile
from models.comment import Comment
from models.transaction import Transaction
from models.upload import Upload
from models.audit_log import AuditLog
