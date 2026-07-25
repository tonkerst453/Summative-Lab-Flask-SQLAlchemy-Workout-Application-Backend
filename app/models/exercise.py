from datetime import datetime, timezone

from app import db


# Predefined list of valid muscle groups for validation
VALID_MUSCLE_GROUPS = [
    "Chest",
    "Back",
    "Legs",
    "Shoulders",
    "Arms",
    "Core",
    "Cardio",
    "Full Body",
    "Glutes",
    "Hamstrings",
    "Quadriceps",
    "Triceps",
    "Biceps",
    "Abs",
    "Obliques",
    "Lower Back",
    "Traps",
    "Forearms",
    "Calves",
    "Hip Flexors",
]


class Exercise(db.Model):
    """Exercise model representing a reusable exercise."""

    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    muscle_group = db.Column(db.String(50), nullable=False)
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
        back_populates="exercise",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    # Table constraints
    __table_args__ = (
        db.CheckConstraint("LENGTH(TRIM(name)) > 0", name="ck_exercise_name_not_empty"),
        db.CheckConstraint(
            "LENGTH(TRIM(muscle_group)) > 0",
            name="ck_exercise_muscle_group_not_empty",
        ),
    )

    # --- Model Validations ---

    @staticmethod
    def validate_muscle_group(muscle_group):
        """Validate that muscle_group is from the predefined list."""
        if muscle_group not in VALID_MUSCLE_GROUPS:
            raise ValueError(
                f"Invalid muscle group '{muscle_group}'. Valid groups are: {', '.join(VALID_MUSCLE_GROUPS)}"
            )
        return muscle_group

    def __init__(self, *args, **kwargs):
        """Override __init__ to run model validations on creation."""
        if "muscle_group" in kwargs:
            self.validate_muscle_group(kwargs["muscle_group"])
        super().__init__(*args, **kwargs)

    def __repr__(self):
        return f"<Exercise {self.id}: {self.name} ({self.muscle_group})>"

    def to_dict(self):
        """Serialize exercise to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "muscle_group": self.muscle_group,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

