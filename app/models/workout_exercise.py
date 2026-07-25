from datetime import datetime, timezone

from app import db


class WorkoutExercise(db.Model):
    """
    Join table linking workouts to exercises.
    Stores exercise-specific data like sets, reps, and duration within a workout.
    """

    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id", ondelete="CASCADE"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id", ondelete="CASCADE"), nullable=False)
    sets = db.Column(db.Integer, nullable=True)
    reps = db.Column(db.Integer, nullable=True)
    duration = db.Column(db.Integer, nullable=True)  # Duration in seconds
    exercise_order = db.Column("order", db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # Table constraints
    __table_args__ = (
        # Ensure at least one of sets, reps, or duration is provided
        db.CheckConstraint(
            "sets IS NOT NULL OR reps IS NOT NULL OR duration IS NOT NULL",
            name="ck_workout_exercise_at_least_one_metric",
        ),
        # Ensure positive values when provided
        db.CheckConstraint("sets IS NULL OR sets > 0", name="ck_workout_exercise_sets_positive"),
        db.CheckConstraint("reps IS NULL OR reps > 0", name="ck_workout_exercise_reps_positive"),
        db.CheckConstraint(
            "duration IS NULL OR duration > 0",
            name="ck_workout_exercise_duration_positive",
        ),
        # Ensure order is non-negative
        db.CheckConstraint('"order" >= 0', name="ck_workout_exercise_order_non_negative"),
        # Prevent duplicate exercise within the same workout
        db.UniqueConstraint(
            "workout_id", "exercise_id", name="uq_workout_exercise_unique_pair"
        ),
    )

    def __repr__(self):
        return f"<WorkoutExercise {self.id}: Workout {self.workout_id} - Exercise {self.exercise_id}>"

    def to_dict(self):
        """Serialize workout_exercise to dictionary."""
        return {
            "id": self.id,
            "workout_id": self.workout_id,
            "exercise_id": self.exercise_id,
            "sets": self.sets,
            "reps": self.reps,
            "duration": self.duration,
            "order": self.exercise_order,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

