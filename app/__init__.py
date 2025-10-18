from flask import Flask
from config import Config
from .extensions import db, migrate, login_manager, bcrypt

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_class)

    # init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # register blueprints
    from .auth.routes import auth_bp
    from .patients.routes import patient_bp
    from .doctors.routes import doctors_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp, url_prefix="/patient")
    app.register_blueprint(doctors_bp, url_prefix="/doctors")

    return app
    