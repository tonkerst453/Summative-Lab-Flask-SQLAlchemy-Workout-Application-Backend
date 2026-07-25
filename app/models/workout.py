from datetime import datetime, timezone

from app import db


class Workout(db.Model):
    """Workout model representing a workout session."""

    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    # Table constraints
    __table_args__ = (
        db.CheckConstraint("LENGTH(TRIM(name)) > 0", name="ck_workout_name_not_empty"),
        db.CheckConstraint(
            "description IS NULL OR LENGTH(TRIM(description)) > 0",
            name="ck_workout_description_valid",
        ),
    )

    def __repr__(self):
        return f"<Workout {self.id}: {self.name}>"

    def to_dict(self):
        """Serialize workout to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

