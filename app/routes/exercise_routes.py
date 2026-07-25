from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from app import db
from app.models.exercise import Exercise
from app.schemas.exercise_schema import ExerciseSchema, ExerciseDetailSchema

exercise_bp = Blueprint("exercises", __name__)
exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseDetailSchema()


# ===== Exercise Endpoints =====


@exercise_bp.route("/exercises", methods=["GET"])
def get_exercises():
    """List all exercises."""
    exercises = Exercise.query.order_by(Exercise.name).all()
    return jsonify(exercises_schema.dump(exercises)), 200


@exercise_bp.route("/exercises", methods=["POST"])
def create_exercise():
    """Create a new exercise."""
    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = exercise_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    # Run model-level validation for muscle_group
    try:
        Exercise.validate_muscle_group(data["muscle_group"])
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    exercise = Exercise(
        name=data["name"],
        description=data.get("description"),
        muscle_group=data["muscle_group"],
    )

    try:
        db.session.add(exercise)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"An exercise with the name '{data['name']}' already exists."}), 409

    return jsonify(exercise_schema.dump(exercise)), 201


@exercise_bp.route("/exercises/<int:exercise_id>", methods=["GET"])
def get_exercise(exercise_id):
    """Get a single exercise with its workout associations."""
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": f"Exercise with id {exercise_id} not found."}), 404

    return jsonify(exercise_detail_schema.dump(exercise)), 200


@exercise_bp.route("/exercises/<int:exercise_id>", methods=["PATCH"])
def update_exercise(exercise_id):
    """Update an exercise."""
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": f"Exercise with id {exercise_id} not found."}), 404

    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = exercise_schema.load(json_data, partial=True)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    if "name" in data:
        exercise.name = data["name"]
    if "description" in data:
        exercise.description = data["description"]
    if "muscle_group" in data:
        # Run model-level validation
        try:
            Exercise.validate_muscle_group(data["muscle_group"])
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        exercise.muscle_group = data["muscle_group"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"An exercise with the name '{data.get('name')}' already exists."}), 409

    return jsonify(exercise_schema.dump(exercise)), 200


@exercise_bp.route("/exercises/<int:exercise_id>", methods=["DELETE"])
def delete_exercise(exercise_id):
    """Delete an exercise."""
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": f"Exercise with id {exercise_id} not found."}), 404

    db.session.delete(exercise)
    db.session.commit()

    return jsonify({"message": f"Exercise '{exercise.name}' deleted successfully."}), 200

