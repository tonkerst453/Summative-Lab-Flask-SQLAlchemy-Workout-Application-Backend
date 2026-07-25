from marshmallow import Schema, fields, validate, pre_load

from app.models.exercise import VALID_MUSCLE_GROUPS


class ExerciseSchema(Schema):
    """Schema for serializing/deserializing Exercise objects."""

    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=[
            validate.Length(min=1, max=100, error="Exercise name must be between 1 and 100 characters."),
        ],
    )
    description = fields.String(allow_none=True, load_default=None)
    muscle_group = fields.String(
        required=True,
        validate=validate.OneOf(
            VALID_MUSCLE_GROUPS,
            error=f"Invalid muscle group. Must be one of: {', '.join(VALID_MUSCLE_GROUPS)}",
        ),
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_whitespace(self, data, **kwargs):
        """Strip whitespace from string fields before validation."""
        for field_name in ["name", "muscle_group"]:
            if field_name in data and isinstance(data[field_name], str):
                data[field_name] = data[field_name].strip()
        return data


class ExerciseDetailSchema(ExerciseSchema):
    """Schema for exercise detail responses including associated workout exercises."""

    workout_exercises = fields.List(
        fields.Nested(lambda: _get_workout_exercise_schema(exclude=["exercise"]), dump_only=True),
        dump_only=True,
    )


def _get_workout_exercise_schema(exclude=None):
    """Lazy import to avoid circular dependency."""
    from app.schemas.workout_exercise_schema import WorkoutExerciseSchema
    return WorkoutExerciseSchema(exclude=exclude) if exclude else WorkoutExerciseSchema

