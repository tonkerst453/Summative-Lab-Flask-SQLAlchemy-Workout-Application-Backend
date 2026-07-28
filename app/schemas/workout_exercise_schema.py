from marshmallow import Schema, fields, validate, pre_load, validates_schema, ValidationError


class WorkoutExerciseSchema(Schema):
    """Schema for serializing/deserializing WorkoutExercise objects."""

    id = fields.Integer(dump_only=True)
    workout_id = fields.Integer(required=True, strict=True)
    exercise_id = fields.Integer(required=True, strict=True)
    sets = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Sets must be greater than 0.")],
    )
    reps = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Reps must be greater than 0.")],
    )
    duration = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Duration must be greater than 0.")],
    )
    exercise_order = fields.Integer(
        load_default=0,
        validate=[validate.Range(min=0, error="Order must be a non-negative integer.")],
    )
    created_at = fields.DateTime(dump_only=True)

    # Nested relationships (lazy-loaded to avoid circular import issues)
    workout = fields.Nested(
        lambda: _get_workout_nested_schema(),
        dump_only=True,
    )
    exercise = fields.Nested(
        lambda: _get_exercise_nested_schema(),
        dump_only=True,
    )

    @validates_schema
    def validate_at_least_one_metric(self, data, **kwargs):
        """Schema validation: ensure at least one of sets, reps, or duration is provided."""
        if not data.get("sets") and not data.get("reps") and not data.get("duration"):
            raise ValidationError(
                "At least one of 'sets', 'reps', or 'duration' must be provided.",
                field_name="_schema",
            )

    @pre_load
    def strip_whitespace_and_clean(self, data, **kwargs):
        """Clean data before validation."""
        # Handle 'order' key mapping to exercise_order
        if "order" in data and "exercise_order" not in data:
            data["exercise_order"] = data.pop("order")
        # Convert empty strings to None for nullable integer fields
        for field_name in ["sets", "reps", "duration"]:
            if field_name in data and data[field_name] == "":
                data[field_name] = None
        return data


class WorkoutExerciseCreateSchema(Schema):
    """Schema specifically for creating a workout-exercise association."""

    exercise_id = fields.Integer(
        required=True, strict=True, validate=[validate.Range(min=1)]
    )
    sets = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Sets must be greater than 0.")],
    )
    reps = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Reps must be greater than 0.")],
    )
    duration = fields.Integer(
        allow_none=True,
        load_default=None,
        validate=[validate.Range(min=1, error="Duration must be greater than 0.")],
    )
    exercise_order = fields.Integer(
        load_default=0,
        validate=[validate.Range(min=0, error="Order must be a non-negative integer.")],
    )

    @validates_schema
    def validate_at_least_one_metric(self, data, **kwargs):
        """Ensure at least one of sets, reps, or duration is provided."""
        if not data.get("sets") and not data.get("reps") and not data.get("duration"):
            raise ValidationError(
                "At least one of 'sets', 'reps', or 'duration' must be provided.",
                field_name="_schema",
            )

    @pre_load
    def clean_data(self, data, **kwargs):
        """Clean data before validation."""
        # Handle 'order' key mapping to exercise_order
        if "order" in data and "exercise_order" not in data:
            data["exercise_order"] = data.pop("order")
        for field_name in ["sets", "reps", "duration"]:
            if field_name in data and data[field_name] == "":
                data[field_name] = None
        return data


class WorkoutExerciseUpdateSchema(Schema):
    """Schema for updating a workout-exercise association (all fields optional)."""

    sets = fields.Integer(
        allow_none=True,
        validate=[validate.Range(min=1, error="Sets must be greater than 0.")],
    )
    reps = fields.Integer(
        allow_none=True,
        validate=[validate.Range(min=1, error="Reps must be greater than 0.")],
    )
    duration = fields.Integer(
        allow_none=True,
        validate=[validate.Range(min=1, error="Duration must be greater than 0.")],
    )
    exercise_order = fields.Integer(
        validate=[validate.Range(min=0, error="Order must be a non-negative integer.")],
    )

    @pre_load
    def clean_data(self, data, **kwargs):
        """Clean data before validation."""
        # Handle 'order' key mapping to exercise_order
        if "order" in data and "exercise_order" not in data:
            data["exercise_order"] = data.pop("order")
        for field_name in ["sets", "reps", "duration"]:
            if field_name in data and data[field_name] == "":
                data[field_name] = None
        return data


# Lazy imports
def _get_workout_nested_schema():
    from app.schemas.workout_schema import WorkoutSchema
    return WorkoutSchema


def _get_exercise_nested_schema():
    from app.schemas.exercise_schema import ExerciseSchema
    return ExerciseSchema

