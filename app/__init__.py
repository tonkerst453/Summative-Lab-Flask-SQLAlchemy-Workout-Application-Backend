from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from marshmallow import Schema

from app.config import config_by_name

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name="default"):
    """Application factory function."""
    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models for Alembic to detect
    from app.models.workout import Workout
    from app.models.exercise import Exercise
    from app.models.workout_exercise import WorkoutExercise

    # Register blueprints
    from app.routes.workout_routes import workout_bp
    from app.routes.exercise_routes import exercise_bp

    app.register_blueprint(workout_bp, url_prefix="/api")
    app.register_blueprint(exercise_bp, url_prefix="/api")

    # Register error handlers
    from app.utils.errors import register_error_handlers

    register_error_handlers(app)

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()

    return app

