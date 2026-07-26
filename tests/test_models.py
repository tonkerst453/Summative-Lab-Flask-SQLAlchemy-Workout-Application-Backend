"""Tests for database models."""

import pytest
from app import db
from app.models.workout import Workout
from app.models.exercise import Exercise, VALID_MUSCLE_GROUPS
from app.models.workout_exercise import WorkoutExercise


class TestWorkoutModel:
    """Tests for the Workout model."""

    def test_create_workout(self, app):
        """Test creating a workout."""
        with app.app_context():
            workout = Workout(name="Test Workout", description="A test workout.")
            db.session.add(workout)
            db.session.commit()
            assert workout.id is not None
            assert workout.name == "Test Workout"
            assert workout.description == "A test workout."
            assert workout.created_at is not None
            assert workout.updated_at is not None

    def test_workout_unique_name(self, app):
        """Test that workout names must be unique."""
        with app.app_context():
            workout1 = Workout(name="Unique Workout")
            db.session.add(workout1)
            db.session.commit()

            workout2 = Workout(name="Unique Workout")
            db.session.add(workout2)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_workout_repr(self, app):
        """Test the string representation of Workout."""
        with app.app_context():
            workout = Workout(name="Repr Test")
            db.session.add(workout)
            db.session.commit()
            assert repr(workout) == f"<Workout {workout.id}: Repr Test>"

    def test_workout_to_dict(self, app):
        """Test the to_dict method."""
        with app.app_context():
            workout = Workout(name="Dict Test", description="Test description.")
            db.session.add(workout)
            db.session.commit()
            data = workout.to_dict()
            assert data["name"] == "Dict Test"
            assert data["description"] == "Test description."
            assert "id" in data
            assert "created_at" in data

    def test_workout_relationship_with_exercises(self, app):
        """Test workout-exercise relationship."""
        with app.app_context():
            workout = Workout(name="Relationship Test")
            exercise = Exercise(
                name="Test Exercise",
                muscle_group="Chest",
            )
            db.session.add_all([workout, exercise])
            db.session.flush()

            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                sets=3,
                reps=12,
                exercise_order=1,
            )
            db.session.add(we)
            db.session.commit()

            # Test relationship
            assert len(list(workout.workout_exercises)) == 1
            assert workout.workout_exercises[0].exercise.name == "Test Exercise"


class TestExerciseModel:
    """Tests for the Exercise model."""

    def test_create_exercise(self, app):
        """Test creating an exercise."""
        with app.app_context():
            exercise = Exercise(
                name="Bench Press",
                description="Barbell bench press.",
                muscle_group="Chest",
            )
            db.session.add(exercise)
            db.session.commit()
            assert exercise.id is not None
            assert exercise.name == "Bench Press"
            assert exercise.muscle_group == "Chest"

    def test_exercise_unique_name(self, app):
        """Test that exercise names must be unique."""
        with app.app_context():
            ex1 = Exercise(name="Push-ups", muscle_group="Chest")
            db.session.add(ex1)
            db.session.commit()

            ex2 = Exercise(name="Push-ups", muscle_group="Arms")
            db.session.add(ex2)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_valid_muscle_groups(self, app):
        """Test that muscle group must be from valid list."""
        with app.app_context():
            exercise = Exercise(
                name="Test Exercise",
                muscle_group=VALID_MUSCLE_GROUPS[0],
            )
            db.session.add(exercise)
            db.session.commit()

    def test_invalid_muscle_group(self, app):
        """Test that invalid muscle group raises ValueError."""
        with app.app_context():
            with pytest.raises(ValueError, match="Invalid muscle group"):
                Exercise(name="Bad Exercise", muscle_group="InvalidGroup")

    def test_exercise_repr(self, app):
        """Test the string representation of Exercise."""
        with app.app_context():
            exercise = Exercise(name="Squats", muscle_group="Legs")
            db.session.add(exercise)
            db.session.commit()
            assert repr(exercise) == f"<Exercise {exercise.id}: Squats (Legs)>"

    def test_exercise_to_dict(self, app):
        """Test the to_dict method."""
        with app.app_context():
            exercise = Exercise(
                name="Planks",
                description="Core exercise.",
                muscle_group="Core",
            )
            db.session.add(exercise)
            db.session.commit()
            data = exercise.to_dict()
            assert data["name"] == "Planks"
            assert data["muscle_group"] == "Core"
            assert "id" in data


class TestWorkoutExerciseModel:
    """Tests for the WorkoutExercise join model."""

    def test_create_workout_exercise(self, app):
        """Test creating a workout-exercise association."""
        with app.app_context():
            workout = Workout(name="Test Workout")
            exercise = Exercise(name="Test Exercise", muscle_group="Back")
            db.session.add_all([workout, exercise])
            db.session.flush()

            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                sets=4,
                reps=10,
                exercise_order=1,
            )
            db.session.add(we)
            db.session.commit()

            assert we.id is not None
            assert we.sets == 4
            assert we.reps == 10
            assert we.exercise_order == 1

    def test_workout_exercise_duration_only(self, app):
        """Test workout-exercise with duration instead of sets/reps."""
        with app.app_context():
            workout = Workout(name="Duration Test")
            exercise = Exercise(name="Planks", muscle_group="Core")
            db.session.add_all([workout, exercise])
            db.session.flush()

            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                duration=60,
                exercise_order=1,
            )
            db.session.add(we)
            db.session.commit()

            assert we.duration == 60
            assert we.sets is None
            assert we.reps is None

    def test_workout_exercise_no_metrics(self, app):
        """Test that workout-exercise requires at least one metric."""
        with app.app_context():
            workout = Workout(name="No Metrics Test")
            exercise = Exercise(name="Test", muscle_group="Chest")
            db.session.add_all([workout, exercise])
            db.session.flush()

            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                exercise_order=1,
            )
            db.session.add(we)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_workout_exercise_unique_pair(self, app):
        """Test that (workout_id, exercise_id) must be unique."""
        with app.app_context():
            workout = Workout(name="Unique Pair Test")
            exercise = Exercise(name="Test Exercise", muscle_group="Legs")
            db.session.add_all([workout, exercise])
            db.session.flush()

            we1 = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                sets=3,
                reps=10,
                exercise_order=1,
            )
            db.session.add(we1)
            db.session.commit()

            we2 = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                sets=4,
                reps=12,
                exercise_order=2,
            )
            db.session.add(we2)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_workout_exercise_repr(self, app):
        """Test the string representation of WorkoutExercise."""
        with app.app_context():
            workout = Workout(name="Repr Test")
            exercise = Exercise(name="Repr Exercise", muscle_group="Arms")
            db.session.add_all([workout, exercise])
            db.session.flush()

            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                sets=3,
                reps=12,
            )
            db.session.add(we)
            db.session.commit()
            assert repr(we) == f"<WorkoutExercise {we.id}: Workout {workout.id} - Exercise {exercise.id}>"

