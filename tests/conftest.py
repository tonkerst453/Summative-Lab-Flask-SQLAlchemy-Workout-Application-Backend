"""Pytest configuration and fixtures for the Workout Application Backend."""

import pytest
from app import create_app, db


@pytest.fixture(scope="function")
def app():
    """Create a fresh Flask application for each test with an in-memory SQLite database."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Create a test client for the application."""
    return app.test_client()


@pytest.fixture(scope="function")
def runner(app):
    """Create a test CLI runner for the application."""
    return app.test_cli_runner()


@pytest.fixture(scope="function")
def _db(app):
    """Provide the database instance for tests."""
    return db


# ---- Seed Data Fixtures ----

@pytest.fixture(scope="function")
def sample_workout_data():
    """Return sample workout creation data."""
    return {
        "name": "Morning Routine",
        "description": "A quick morning workout to start the day.",
    }


@pytest.fixture(scope="function")
def sample_exercise_data():
    """Return sample exercise creation data."""
    return {
        "name": "Push-ups",
        "description": "Bodyweight exercise targeting the chest, shoulders, and triceps.",
        "muscle_group": "Chest",
    }


@pytest.fixture(scope="function")
def sample_workout_exercise_data():
    """Return sample workout-exercise association data."""
    return {
        "exercise_id": 1,
        "sets": 3,
        "reps": 12,
        "order": 1,
    }


@pytest.fixture(scope="function")
def seeded_app(app):
    """Create an app with seeded data for testing."""
    with app.app_context():
        from app.models.workout import Workout
        from app.models.exercise import Exercise
        from app.models.workout_exercise import WorkoutExercise

        # Create exercises
        exercises_data = [
            {"name": "Bench Press", "description": "Barbell bench press.", "muscle_group": "Chest"},
            {"name": "Squats", "description": "Barbell squats.", "muscle_group": "Legs"},
            {"name": "Pull-ups", "description": "Bodyweight pull-ups.", "muscle_group": "Back"},
        ]
        exercises = []
        for ex_data in exercises_data:
            exercise = Exercise(**ex_data)
            db.session.add(exercise)
            exercises.append(exercise)

        # Create workouts
        workouts_data = [
            {"name": "Full Body Blast", "description": "A comprehensive full-body workout."},
            {"name": "Upper Body Power", "description": "Upper body strength workout."},
        ]
        workouts = []
        for w_data in workouts_data:
            workout = Workout(**w_data)
            db.session.add(workout)
            workouts.append(workout)

        db.session.flush()

        # Create associations
        associations = [
            WorkoutExercise(workout_id=workouts[0].id, exercise_id=exercises[0].id, sets=4, reps=10, exercise_order=1),
            WorkoutExercise(workout_id=workouts[0].id, exercise_id=exercises[1].id, sets=4, reps=8, exercise_order=2),
            WorkoutExercise(workout_id=workouts[1].id, exercise_id=exercises[2].id, sets=3, reps=12, exercise_order=1),
        ]
        for assoc in associations:
            db.session.add(assoc)

        db.session.commit()

    return app

