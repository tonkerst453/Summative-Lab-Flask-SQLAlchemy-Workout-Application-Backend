from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from app import db
from app.models.workout import Workout
from app.models.workout_exercise import WorkoutExercise
from app.models.exercise import Exercise
from app.schemas.workout_schema import WorkoutSchema, WorkoutDetailSchema
from app.schemas.workout_exercise_schema import (
    WorkoutExerciseSchema,
    WorkoutExerciseCreateSchema,
    WorkoutExerciseUpdateSchema,
)

workout_bp = Blueprint("workouts", __name__)
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_detail_schema = WorkoutDetailSchema()


# ===== Workout Endpoints =====


@workout_bp.route("/workouts", methods=["GET"])
def get_workouts():
    """List all workouts."""
    workouts = Workout.query.order_by(Workout.created_at.desc()).all()
    return jsonify(workouts_schema.dump(workouts)), 200


@workout_bp.route("/workouts", methods=["POST"])
def create_workout():
    """Create a new workout."""
    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = workout_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    workout = Workout(name=data["name"], description=data.get("description"))

    try:
        db.session.add(workout)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"A workout with the name '{data['name']}' already exists."}), 409

    return jsonify(workout_schema.dump(workout)), 201


@workout_bp.route("/workouts/<int:workout_id>", methods=["GET"])
def get_workout(workout_id):
    """Get a single workout with its exercises."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": f"Workout with id {workout_id} not found."}), 404

    return jsonify(workout_detail_schema.dump(workout)), 200


@workout_bp.route("/workouts/<int:workout_id>", methods=["PATCH"])
def update_workout(workout_id):
    """Update a workout."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": f"Workout with id {workout_id} not found."}), 404

    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = workout_schema.load(json_data, partial=True)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    if "name" in data:
        workout.name = data["name"]
    if "description" in data:
        workout.description = data["description"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": f"A workout with the name '{data.get('name')}' already exists."}), 409

    return jsonify(workout_schema.dump(workout)), 200


@workout_bp.route("/workouts/<int:workout_id>", methods=["DELETE"])
def delete_workout(workout_id):
    """Delete a workout."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": f"Workout with id {workout_id} not found."}), 404

    db.session.delete(workout)
    db.session.commit()

    return jsonify({"message": f"Workout '{workout.name}' deleted successfully."}), 200


# ===== Workout-Exercise Association Endpoints =====


@workout_bp.route("/workouts/<int:workout_id>/exercises", methods=["POST"])
def add_exercise_to_workout(workout_id):
    """Add an existing exercise to a workout."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": f"Workout with id {workout_id} not found."}), 404

    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = WorkoutExerciseCreateSchema().load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    # Check if exercise exists
    exercise = db.session.get(Exercise, data["exercise_id"])
    if not exercise:
        return jsonify({"error": f"Exercise with id {data['exercise_id']} not found."}), 404

    # Check for duplicate exercise in workout
    existing = WorkoutExercise.query.filter_by(
        workout_id=workout_id, exercise_id=data["exercise_id"]
    ).first()
    if existing:
        return jsonify({"error": "This exercise is already added to the workout."}), 409

    workout_exercise = WorkoutExercise(
        workout_id=workout_id,
        exercise_id=data["exercise_id"],
        sets=data.get("sets"),
        reps=data.get("reps"),
        duration=data.get("duration"),
        exercise_order=data.get("exercise_order", 0),
    )

    try:
        db.session.add(workout_exercise)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to add exercise to workout. Check constraints."}), 409

    result = WorkoutExerciseSchema().dump(workout_exercise)
    return jsonify(result), 201


@workout_bp.route("/workout-exercises/<int:we_id>", methods=["PATCH"])
def update_workout_exercise(we_id):
    """Update a workout-exercise association (sets, reps, duration, order)."""
    workout_exercise = db.session.get(WorkoutExercise, we_id)
    if not workout_exercise:
        return jsonify({"error": f"Workout-Exercise with id {we_id} not found."}), 404

    json_data = request.get_json()
    if not json_data:
        return jsonify({"error": "No input data provided."}), 400

    try:
        data = WorkoutExerciseUpdateSchema().load(json_data)
    except ValidationError as err:
        return jsonify({"error": "Validation error", "messages": err.messages}), 400

    if "sets" in data:
        workout_exercise.sets = data["sets"]
    if "reps" in data:
        workout_exercise.reps = data["reps"]
    if "duration" in data:
        workout_exercise.duration = data["duration"]
    if "exercise_order" in data:
        workout_exercise.exercise_order = data["exercise_order"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to update workout-exercise. Check constraints."}), 409

    result = WorkoutExerciseSchema().dump(workout_exercise)
    return jsonify(result), 200


@workout_bp.route("/workout-exercises/<int:we_id>", methods=["DELETE"])
def delete_workout_exercise(we_id):
    """Remove an exercise from a workout."""
    workout_exercise = db.session.get(WorkoutExercise, we_id)
    if not workout_exercise:
        return jsonify({"error": f"Workout-Exercise with id {we_id} not found."}), 404

    db.session.delete(workout_exercise)
    db.session.commit()

    return jsonify({"message": "Exercise removed from workout successfully."}), 200

