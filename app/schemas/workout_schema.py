from marshmallow import Schema, fields, validate, pre_load

from app.schemas.workout_exercise_schema import WorkoutExerciseSchema


class WorkoutSchema(Schema):
    """Schema for serializing/deserializing Workout objects."""

    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=[
            validate.Length(min=1, max=100, error="Workout name must be between 1 and 100 characters."),
        ],
    )
    description = fields.String(allow_none=True, load_default=None)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_whitespace(self, data, **kwargs):
        """Strip whitespace from string fields before validation."""
        for field_name in ["name"]:
            if field_name in data and isinstance(data[field_name], str):
                data[field_name] = data[field_name].strip()
        return data


class WorkoutDetailSchema(WorkoutSchema):
    """Schema for workout detail responses including associated exercises."""

    workout_exercises = fields.List(
        fields.Nested(WorkoutExerciseSchema, dump_only=True),
        dump_only=True,
    )

