from flask import Flask, redirect, url_for
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from config import Config
from models import db, User

# Initialize extensions
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app(config_class=Config):
    """Application factory for creating the Flask app instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize SQLAlchemy database with app context
    db.init_app(app)
    
    # Initialize session login manager
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    # Enable CSRF Protection
    csrf.init_app(app)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.expense import expense_bp
    from routes.income import income_bp
    from routes.reports import reports_bp
    from routes.budget import budget_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(expense_bp, url_prefix='/expenses')
    app.register_blueprint(income_bp, url_prefix='/income')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(budget_bp, url_prefix='/budget')

    # Root route handler: Redirect to dashboard if logged in, otherwise show landing page
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        # Using index blueprint or render landing page directly
        # We will render index.html in the auth/index routing. Let's redirect to auth.index
        return redirect(url_for('auth.index'))

    # Context processor to make helpers available in templates
    @app.context_processor
    def utility_processor():
        def is_active(route_name):
            from flask import request
            if request.endpoint and request.endpoint.startswith(route_name):
                return 'active'
            return ''

        return dict(
            is_active=is_active,
            currency_symbol=app.config["CURRENCY_SYMBOL"],
            currency_code=app.config["CURRENCY_CODE"]
        )

    # Create tables automatically inside application context
    with app.app_context():
        db.create_all()

    return app

@login_manager.user_loader
def load_user(user_id):
    """User loader callback for Flask-Login."""
    return User.query.get(int(user_id))

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
