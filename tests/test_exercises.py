"""Tests for exercise API endpoints."""

import json


class TestGetExercises:
    """Tests for GET /api/exercises."""

    def test_get_exercises_empty(self, client, app):
        """GET /api/exercises should return an empty list when no exercises exist."""
        response = client.get("/api/exercises")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data == []

    def test_get_exercises_with_data(self, client, seeded_app):
        """GET /api/exercises should return all exercises."""
        with seeded_app.app_context():
            seeded_client = seeded_app.test_client()
            response = seeded_client.get("/api/exercises")
            assert response.status_code == 200
            data = json.loads(response.data)
            assert len(data) == 3
            # Exercises are ordered by name
            assert data[0]["name"] == "Bench Press"
            assert data[1]["name"] == "Pull-ups"
            assert data[2]["name"] == "Squats"


class TestCreateExercise:
    """Tests for POST /api/exercises."""

    def test_create_exercise_success(self, client, app):
        """POST /api/exercises should create a new exercise."""
        response = client.post(
            "/api/exercises",
            json={
                "name": "Deadlifts",
                "description": "Barbell deadlift targeting the posterior chain.",
                "muscle_group": "Legs",
            },
            content_type="application/json",
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["name"] == "Deadlifts"
        assert data["muscle_group"] == "Legs"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_exercise_no_name(self, client, app):
        """POST /api/exercises should return 400 when name is missing."""
        response = client.post(
            "/api/exercises",
            json={"muscle_group": "Chest"},
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "Validation error" in str(data)

    def test_create_exercise_invalid_muscle_group(self, client, app):
        """POST /api/exercises should return 400 for invalid muscle group."""
        response = client.post(
            "/api/exercises",
            json={
                "name": "Invalid Exercise",
                "muscle_group": "InvalidGroup",
            },
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "Validation error" in str(data)

    def test_create_exercise_duplicate_name(self, client, app):
        """POST /api/exercises should return 409 when name already exists."""
        client.post(
            "/api/exercises",
            json={"name": "Push-ups", "muscle_group": "Chest"},
            content_type="application/json",
        )
        response = client.post(
            "/api/exercises",
            json={"name": "Push-ups", "muscle_group": "Arms"},
            content_type="application/json",
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert "already exists" in data["error"]

    def test_create_exercise_no_json(self, client, app):
        """POST /api/exercises should return 400 when no JSON body is provided."""
        response = client.post(
            "/api/exercises",
            data="not json",
            content_type="text/plain",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "No input data provided" in data["error"]


class TestGetExercise:
    """Tests for GET /api/exercises/<id>."""

    def test_get_exercise_success(self, client, app):
        """GET /api/exercises/<id> should return the exercise."""
        create_resp = client.post(
            "/api/exercises",
            json={"name": "Planks", "muscle_group": "Core"},
            content_type="application/json",
        )
        exercise_id = json.loads(create_resp.data)["id"]

        response = client.get(f"/api/exercises/{exercise_id}")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["name"] == "Planks"
        assert data["muscle_group"] == "Core"
        assert "workout_exercises" in data

    def test_get_exercise_not_found(self, client, app):
        """GET /api/exercises/<id> should return 404 when exercise does not exist."""
        response = client.get("/api/exercises/9999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]


class TestUpdateExercise:
    """Tests for PATCH /api/exercises/<id>."""

    def test_update_exercise_name(self, client, app):
        """PATCH /api/exercises/<id> should update the exercise name."""
        create_resp = client.post(
            "/api/exercises",
            json={"name": "Old Name", "muscle_group": "Chest"},
            content_type="application/json",
        )
        exercise_id = json.loads(create_resp.data)["id"]

        response = client.patch(
            f"/api/exercises/{exercise_id}",
            json={"name": "New Name"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["name"] == "New Name"

    def test_update_exercise_muscle_group(self, client, app):
        """PATCH /api/exercises/<id> should update the muscle group."""
        create_resp = client.post(
            "/api/exercises",
            json={"name": "Squats", "muscle_group": "Legs"},
            content_type="application/json",
        )
        exercise_id = json.loads(create_resp.data)["id"]

        response = client.patch(
            f"/api/exercises/{exercise_id}",
            json={"muscle_group": "Quadriceps"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["muscle_group"] == "Quadriceps"

    def test_update_exercise_not_found(self, client, app):
        """PATCH /api/exercises/<id> should return 404 when exercise does not exist."""
        response = client.patch(
            "/api/exercises/9999",
            json={"name": "Ghost"},
            content_type="application/json",
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

    def test_update_exercise_invalid_muscle_group(self, client, app):
        """PATCH /api/exercises/<id> should return 400 for invalid muscle group."""
        create_resp = client.post(
            "/api/exercises",
            json={"name": "Test", "muscle_group": "Chest"},
            content_type="application/json",
        )
        exercise_id = json.loads(create_resp.data)["id"]

        response = client.patch(
            f"/api/exercises/{exercise_id}",
            json={"muscle_group": "InvalidGroup"},
            content_type="application/json",
        )
        assert response.status_code == 400


class TestDeleteExercise:
    """Tests for DELETE /api/exercises/<id>."""

    def test_delete_exercise_success(self, client, app):
        """DELETE /api/exercises/<id> should delete the exercise."""
        create_resp = client.post(
            "/api/exercises",
            json={"name": "To Delete", "muscle_group": "Core"},
            content_type="application/json",
        )
        exercise_id = json.loads(create_resp.data)["id"]

        response = client.delete(f"/api/exercises/{exercise_id}")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "deleted successfully" in data["message"]

        # Verify it's gone
        get_resp = client.get(f"/api/exercises/{exercise_id}")
        assert get_resp.status_code == 404

    def test_delete_exercise_not_found(self, client, app):
        """DELETE /api/exercises/<id> should return 404 when exercise does not exist."""
        response = client.delete("/api/exercises/9999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

