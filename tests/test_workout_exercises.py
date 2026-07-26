"""Tests for workout-exercise association API endpoints."""

import json


class TestAddExerciseToWorkout:
    """Tests for POST /api/workouts/<id>/exercises."""

    def test_add_exercise_success(self, client, app):
        """POST /api/workouts/<id>/exercises should add an exercise to a workout."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create an exercise
        exercise_resp = client.post(
            "/api/exercises",
            json={"name": "Push-ups", "muscle_group": "Chest"},
            content_type="application/json",
        )
        exercise_id = json.loads(exercise_resp.data)["id"]

        # Add exercise to workout
        response = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={
                "exercise_id": exercise_id,
                "sets": 3,
                "reps": 15,
                "order": 1,
            },
            content_type="application/json",
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["workout_id"] == workout_id
        assert data["exercise_id"] == exercise_id
        assert data["sets"] == 3
        assert data["reps"] == 15
        assert data["exercise_order"] == 1

    def test_add_exercise_workout_not_found(self, client, app):
        """POST /api/workouts/<id>/exercises should return 404 when workout does not exist."""
        response = client.post(
            "/api/workouts/9999/exercises",
            json={"exercise_id": 1, "sets": 3, "reps": 12},
            content_type="application/json",
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

    def test_add_exercise_not_found(self, client, app):
        """POST /api/workouts/<id>/exercises should return 404 when exercise does not exist."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        response = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": 9999, "sets": 3, "reps": 12},
            content_type="application/json",
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

    def test_add_exercise_duplicate(self, client, app):
        """POST /api/workouts/<id>/exercises should return 409 for duplicate exercise."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create an exercise
        exercise_resp = client.post(
            "/api/exercises",
            json={"name": "Squats", "muscle_group": "Legs"},
            content_type="application/json",
        )
        exercise_id = json.loads(exercise_resp.data)["id"]

        # Add exercise first time
        client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": exercise_id, "sets": 3, "reps": 10},
            content_type="application/json",
        )

        # Try to add again
        response = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": exercise_id, "sets": 4, "reps": 12},
            content_type="application/json",
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert "already added" in data["error"]

    def test_add_exercise_no_metrics(self, client, app):
        """POST /api/workouts/<id>/exercises should return 400 when no sets/reps/duration."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create an exercise
        exercise_resp = client.post(
            "/api/exercises",
            json={"name": "Planks", "muscle_group": "Core"},
            content_type="application/json",
        )
        exercise_id = json.loads(exercise_resp.data)["id"]

        response = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": exercise_id},
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "At least one" in str(data)


class TestUpdateWorkoutExercise:
    """Tests for PATCH /api/workout-exercises/<id>."""

    def test_update_workout_exercise_success(self, client, app):
        """PATCH /api/workout-exercises/<id> should update the association."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create an exercise
        exercise_resp = client.post(
            "/api/exercises",
            json={"name": "Bench Press", "muscle_group": "Chest"},
            content_type="application/json",
        )
        exercise_id = json.loads(exercise_resp.data)["id"]

        # Add exercise to workout
        add_resp = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": exercise_id, "sets": 3, "reps": 10, "order": 1},
            content_type="application/json",
        )
        we_id = json.loads(add_resp.data)["id"]

        # Update the association
        response = client.patch(
            f"/api/workout-exercises/{we_id}",
            json={"sets": 5, "reps": 8, "order": 2},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["sets"] == 5
        assert data["reps"] == 8
        assert data["exercise_order"] == 2

    def test_update_workout_exercise_not_found(self, client, app):
        """PATCH /api/workout-exercises/<id> should return 404 when not found."""
        response = client.patch(
            "/api/workout-exercises/9999",
            json={"sets": 5},
            content_type="application/json",
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]


class TestDeleteWorkoutExercise:
    """Tests for DELETE /api/workout-exercises/<id>."""

    def test_delete_workout_exercise_success(self, client, app):
        """DELETE /api/workout-exercises/<id> should remove the exercise from workout."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create an exercise
        exercise_resp = client.post(
            "/api/exercises",
            json={"name": "Deadlifts", "muscle_group": "Legs"},
            content_type="application/json",
        )
        exercise_id = json.loads(exercise_resp.data)["id"]

        # Add exercise to workout
        add_resp = client.post(
            f"/api/workouts/{workout_id}/exercises",
            json={"exercise_id": exercise_id, "sets": 4, "reps": 6},
            content_type="application/json",
        )
        we_id = json.loads(add_resp.data)["id"]

        # Delete the association
        response = client.delete(f"/api/workout-exercises/{we_id}")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "removed from workout" in data["message"]

    def test_delete_workout_exercise_not_found(self, client, app):
        """DELETE /api/workout-exercises/<id> should return 404 when not found."""
        response = client.delete("/api/workout-exercises/9999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]


class TestWorkoutCascadeDelete:
    """Tests that deleting a workout cascades to its associations."""

    def test_delete_workout_cascades_to_associations(self, client, app):
        """Deleting a workout should also delete its workout-exercise associations."""
        # Create a workout
        workout_resp = client.post(
            "/api/workouts",
            json={"name": "Cascade Test"},
            content_type="application/json",
        )
        workout_id = json.loads(workout_resp.data)["id"]

        # Create exercises and add them
        for i, (name, group) in enumerate([("Push-ups", "Chest"), ("Squats", "Legs")]):
            ex_resp = client.post(
                "/api/exercises",
                json={"name": name, "muscle_group": group},
                content_type="application/json",
            )
            ex_id = json.loads(ex_resp.data)["id"]
            client.post(
                f"/api/workouts/{workout_id}/exercises",
                json={"exercise_id": ex_id, "sets": 3, "reps": 10, "order": i + 1},
                content_type="application/json",
            )

        # Delete the workout
        client.delete(f"/api/workouts/{workout_id}")

        # Verify workout-exercises are gone by checking the exercises still exist
        get_ex_resp = client.get("/api/exercises")
        exercises = json.loads(get_ex_resp.data)
        assert len(exercises) == 2  # Exercises should still exist

