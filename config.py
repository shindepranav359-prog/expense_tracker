import os

class Config:
    """Base configuration settings for the Expense Tracker application."""
    
    # Security keys
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_key_must_be_changed_in_production_987654321')
    
    # Base folder configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database configuration
    # By default, SQLAlchemy will place the SQLite DB in the instance folder of the app
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'expense_tracker.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configurations
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    
    # Default pagination settings
    ITEMS_PER_PAGE = 10
    
    # Currency Settings
    CURRENCY_SYMBOL = "₹"
    CURRENCY_CODE = "INR"