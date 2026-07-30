import os

class Config:
    """Base configuration class for cysecvulTN Flask Application."""
    
    # Secret key for signing sessions and CSRF tokens.
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secure-key-12345-change-in-production')
    
    # Base directory of the application
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # SQLite Database URI configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 
        f"sqlite:///{os.path.join(BASE_DIR, 'database.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File upload configurations
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit

    # ==========================================
    # SECURITY TRAINING LAB CONFIGURATIONS
    # ==========================================
    # Enables the lab controls and vulnerability toggling mechanisms.
    DEBUG_LAB = True

    # A04: Plaintext secrets example
    # In a production environment, secrets must NEVER be hardcoded in configurations or code.
    # Instead, they should be loaded via system environment variables.
    LAB_PLAINTEXT_API_KEY = "cysecvulTN_secret_api_token_abc123xyz_unsecure"
