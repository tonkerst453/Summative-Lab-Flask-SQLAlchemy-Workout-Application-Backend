"""
Seed script to populate the database with starter data.

Run with:
    python seed.py
"""

import sys
import os

# Ensure the parent directory is in the path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models.workout import Workout
from app.models.exercise import Exercise, VALID_MUSCLE_GROUPS
from app.models.workout_exercise import WorkoutExercise


def seed_database():
    """Populate the database with starter data."""
    app = create_app()

    with app.app_context():
        # Check if data already exists
        if Workout.query.first() or Exercise.query.first():
            print("Database already contains data. Skipping seed.")
            return

        print("Seeding exercises...")
        exercises_data = [
            # Chest exercises
            {"name": "Bench Press", "description": "Barbell bench press targeting the chest, shoulders, and triceps.", "muscle_group": "Chest"},
            {"name": "Push-ups", "description": "Bodyweight exercise targeting the chest, shoulders, and triceps.", "muscle_group": "Chest"},
            {"name": "Dumbbell Flyes", "description": "Isolation exercise for the chest muscles.", "muscle_group": "Chest"},
            # Back exercises
            {"name": "Pull-ups", "description": "Bodyweight exercise targeting the back and biceps.", "muscle_group": "Back"},
            {"name": "Bent Over Row", "description": "Barbell row targeting the back muscles.", "muscle_group": "Back"},
            {"name": "Lat Pulldown", "description": "Machine exercise targeting the latissimus dorsi.", "muscle_group": "Back"},
            # Leg exercises
            {"name": "Squats", "description": "Barbell squat targeting the quadriceps, hamstrings, and glutes.", "muscle_group": "Legs"},
            {"name": "Deadlifts", "description": "Barbell deadlift targeting the entire posterior chain.", "muscle_group": "Legs"},
            {"name": "Lunges", "description": "Dumbbell lunges targeting the legs and glutes.", "muscle_group": "Legs"},
            {"name": "Leg Press", "description": "Machine exercise targeting the quadriceps, hamstrings, and glutes.", "muscle_group": "Legs"},
            # Shoulder exercises
            {"name": "Overhead Press", "description": "Barbell overhead press targeting the shoulders.", "muscle_group": "Shoulders"},
            {"name": "Lateral Raises", "description": "Dumbbell lateral raises targeting the side delts.", "muscle_group": "Shoulders"},
            # Arm exercises
            {"name": "Bicep Curls", "description": "Dumbbell bicep curls targeting the biceps.", "muscle_group": "Arms"},
            {"name": "Tricep Pushdowns", "description": "Cable tricep pushdowns targeting the triceps.", "muscle_group": "Arms"},
            # Core exercises
            {"name": "Planks", "description": "Core stability exercise targeting the abs and lower back.", "muscle_group": "Core"},
            {"name": "Russian Twists", "description": "Rotation exercise targeting the obliques.", "muscle_group": "Core"},
            # Cardio exercises
            {"name": "Treadmill Running", "description": "Cardiovascular exercise on the treadmill.", "muscle_group": "Cardio"},
            {"name": "Jump Rope", "description": "High-intensity cardiovascular exercise.", "muscle_group": "Cardio"},
        ]

        exercises = []
        for ex_data in exercises_data:
            exercise = Exercise(**ex_data)
            db.session.add(exercise)
            exercises.append(exercise)

        db.session.flush()  # Flush to get IDs

        print("Seeding workouts...")
        workouts_data = [
            {
                "name": "Full Body Blast",
                "description": "A comprehensive full-body workout targeting all major muscle groups. Perfect for overall strength and conditioning.",
            },
            {
                "name": "Upper Body Power",
                "description": "Focus on building upper body strength with compound movements for chest, back, shoulders, and arms.",
            },
            {
                "name": "Leg Day",
                "description": "Intense lower body workout focusing on building leg strength and size.",
            },
            {
                "name": "Core Crusher",
                "description": "Targeted core workout to build abdominal strength and improve stability.",
            },
        ]

        workouts = []
        for w_data in workouts_data:
            workout = Workout(name=w_data["name"], description=w_data["description"])
            db.session.add(workout)
            workouts.append(workout)

        db.session.flush()  # Flush to get IDs

        print("Associating exercises with workouts...")
        # Full Body Blast exercises
        workout_exercises_data = [
            # Full Body Blast (workouts[0])
            {"workout_id": workouts[0].id, "exercise_id": exercises[0].id, "sets": 4, "reps": 10, "exercise_order": 1},     # Bench Press
            {"workout_id": workouts[0].id, "exercise_id": exercises[4].id, "sets": 4, "reps": 8, "exercise_order": 2},      # Bent Over Row
            {"workout_id": workouts[0].id, "exercise_id": exercises[6].id, "sets": 4, "reps": 10, "exercise_order": 3},     # Squats
            {"workout_id": workouts[0].id, "exercise_id": exercises[10].id, "sets": 3, "reps": 12, "exercise_order": 4},    # Overhead Press
            {"workout_id": workouts[0].id, "exercise_id": exercises[12].id, "sets": 3, "reps": 12, "exercise_order": 5},    # Bicep Curls
            {"workout_id": workouts[0].id, "exercise_id": exercises[13].id, "sets": 3, "reps": 12, "exercise_order": 6},    # Tricep Pushdowns
            # Upper Body Power (workouts[1])
            {"workout_id": workouts[1].id, "exercise_id": exercises[0].id, "sets": 5, "reps": 6, "exercise_order": 1},      # Bench Press
            {"workout_id": workouts[1].id, "exercise_id": exercises[3].id, "sets": 4, "reps": 8, "exercise_order": 2},      # Pull-ups
            {"workout_id": workouts[1].id, "exercise_id": exercises[10].id, "sets": 4, "reps": 8, "exercise_order": 3},     # Overhead Press
            {"workout_id": workouts[1].id, "exercise_id": exercises[4].id, "sets": 4, "reps": 10, "exercise_order": 4},     # Bent Over Row
            {"workout_id": workouts[1].id, "exercise_id": exercises[11].id, "sets": 3, "reps": 15, "exercise_order": 5},    # Lateral Raises
            # Leg Day (workouts[2])
            {"workout_id": workouts[2].id, "exercise_id": exercises[6].id, "sets": 5, "reps": 8, "exercise_order": 1},      # Squats
            {"workout_id": workouts[2].id, "exercise_id": exercises[7].id, "sets": 4, "reps": 6, "exercise_order": 2},      # Deadlifts
            {"workout_id": workouts[2].id, "exercise_id": exercises[9].id, "sets": 4, "reps": 12, "exercise_order": 3},     # Leg Press
            {"workout_id": workouts[2].id, "exercise_id": exercises[8].id, "sets": 3, "reps": 12, "exercise_order": 4},     # Lunges
            # Core Crusher (workouts[3])
            {"workout_id": workouts[3].id, "exercise_id": exercises[14].id, "duration": 60, "exercise_order": 1},           # Planks (60 seconds)
            {"workout_id": workouts[3].id, "exercise_id": exercises[15].id, "sets": 3, "reps": 15, "exercise_order": 2},    # Russian Twists
            {"workout_id": workouts[3].id, "exercise_id": exercises[1].id, "sets": 3, "reps": 20, "exercise_order": 3},     # Push-ups
        ]

        for we_data in workout_exercises_data:
            we = WorkoutExercise(**we_data)
            db.session.add(we)

        db.session.commit()
        print("Database seeded successfully!")
        print(f"  - {len(exercises)} exercises created")
        print(f"  - {len(workouts)} workouts created")
        print(f"  - {len(workout_exercises_data)} workout-exercise associations created")


if __name__ == "__main__":
    seed_database()

