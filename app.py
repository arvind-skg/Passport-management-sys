from flask import Flask, render_template
from flask_cors import CORS
from config import config
from models import db
from routes.applicant import applicant_bp
from routes.application import application_bp
from routes.verification import verification_bp
from routes.passport import passport_bp
from routes.officer import officer_bp
from routes.pso import pso_bp

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize database
    db.init_app(app)
    
    # Enable CORS
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(applicant_bp)
    app.register_blueprint(application_bp)
    app.register_blueprint(verification_bp)
    app.register_blueprint(passport_bp)
    app.register_blueprint(officer_bp)
    app.register_blueprint(pso_bp)
    
    # Web routes
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/applicant/register')
    def register():
        return render_template('register.html')
    
    @app.route('/application/submit')
    def submit_application():
        return render_template('application.html')
    
    @app.route('/search')
    def search():
        return render_template('search.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return {'error': 'Internal server error'}, 500
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
