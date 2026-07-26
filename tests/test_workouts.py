"""Tests for workout API endpoints."""

import json


class TestGetWorkouts:
    """Tests for GET /api/workouts."""

    def test_get_workouts_empty(self, client, app):
        """GET /api/workouts should return an empty list when no workouts exist."""
        response = client.get("/api/workouts")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data == []

    def test_get_workouts_with_data(self, client, seeded_app):
        """GET /api/workouts should return all workouts."""
        with seeded_app.app_context():
            client = seeded_app.test_client()
            response = client.get("/api/workouts")
            assert response.status_code == 200
            data = json.loads(response.data)
            assert len(data) == 2
            assert data[0]["name"] == "Upper Body Power"  # Ordered by created_at desc
            assert data[1]["name"] == "Full Body Blast"


class TestCreateWorkout:
    """Tests for POST /api/workouts."""

    def test_create_workout_success(self, client, app):
        """POST /api/workouts should create a new workout."""
        response = client.post(
            "/api/workouts",
            json={"name": "Morning Routine", "description": "A quick morning workout."},
            content_type="application/json",
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["name"] == "Morning Routine"
        assert data["description"] == "A quick morning workout."
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_workout_no_name(self, client, app):
        """POST /api/workouts should return 400 when name is missing."""
        response = client.post(
            "/api/workouts",
            json={"description": "No name provided."},
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "Validation error" in str(data)

    def test_create_workout_empty_name(self, client, app):
        """POST /api/workouts should return 400 when name is empty."""
        response = client.post(
            "/api/workouts",
            json={"name": "", "description": "Empty name."},
            content_type="application/json",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "Validation error" in str(data)

    def test_create_workout_duplicate_name(self, client, app):
        """POST /api/workouts should return 409 when name already exists."""
        # Create first workout
        client.post(
            "/api/workouts",
            json={"name": "Unique Workout", "description": "First workout."},
            content_type="application/json",
        )
        # Try to create duplicate
        response = client.post(
            "/api/workouts",
            json={"name": "Unique Workout", "description": "Duplicate workout."},
            content_type="application/json",
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert "already exists" in data["error"]

    def test_create_workout_no_json(self, client, app):
        """POST /api/workouts should return 400 when no JSON body is provided."""
        response = client.post(
            "/api/workouts",
            data="not json",
            content_type="text/plain",
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "No input data provided" in data["error"]


class TestGetWorkout:
    """Tests for GET /api/workouts/<id>."""

    def test_get_workout_success(self, client, app):
        """GET /api/workouts/<id> should return the workout with exercises."""
        # Create a workout first
        create_resp = client.post(
            "/api/workouts",
            json={"name": "Test Workout", "description": "A test workout."},
            content_type="application/json",
        )
        workout_id = json.loads(create_resp.data)["id"]

        # Get the workout
        response = client.get(f"/api/workouts/{workout_id}")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["name"] == "Test Workout"
        assert data["description"] == "A test workout."
        assert "workout_exercises" in data
        assert data["workout_exercises"] == []

    def test_get_workout_not_found(self, client, app):
        """GET /api/workouts/<id> should return 404 when workout does not exist."""
        response = client.get("/api/workouts/9999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

    def test_get_workout_with_exercises(self, client, seeded_app):
        """GET /api/workouts/<id> should include associated exercises."""
        with seeded_app.app_context():
            seeded_client = seeded_app.test_client()
            response = seeded_client.get("/api/workouts/1")
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data["name"] == "Full Body Blast"
            assert len(data["workout_exercises"]) == 2
            assert data["workout_exercises"][0]["exercise_order"] == 1
            assert data["workout_exercises"][1]["exercise_order"] == 2


class TestUpdateWorkout:
    """Tests for PATCH /api/workouts/<id>."""

    def test_update_workout_name(self, client, app):
        """PATCH /api/workouts/<id> should update the workout name."""
        create_resp = client.post(
            "/api/workouts",
            json={"name": "Old Name", "description": "Will be updated."},
            content_type="application/json",
        )
        workout_id = json.loads(create_resp.data)["id"]

        response = client.patch(
            f"/api/workouts/{workout_id}",
            json={"name": "New Name"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["name"] == "New Name"

    def test_update_workout_not_found(self, client, app):
        """PATCH /api/workouts/<id> should return 404 when workout does not exist."""
        response = client.patch(
            "/api/workouts/9999",
            json={"name": "Ghost"},
            content_type="application/json",
        )
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

    def test_update_workout_duplicate_name(self, client, app):
        """PATCH /api/workouts/<id> should return 409 when name already exists."""
        # Create two workouts
        client.post(
            "/api/workouts",
            json={"name": "Workout A"},
            content_type="application/json",
        )
        create_resp = client.post(
            "/api/workouts",
            json={"name": "Workout B"},
            content_type="application/json",
        )
        workout_b_id = json.loads(create_resp.data)["id"]

        # Try to rename Workout B to Workout A
        response = client.patch(
            f"/api/workouts/{workout_b_id}",
            json={"name": "Workout A"},
            content_type="application/json",
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert "already exists" in data["error"]


class TestDeleteWorkout:
    """Tests for DELETE /api/workouts/<id>."""

    def test_delete_workout_success(self, client, app):
        """DELETE /api/workouts/<id> should delete the workout."""
        create_resp = client.post(
            "/api/workouts",
            json={"name": "To Delete", "description": "Will be deleted."},
            content_type="application/json",
        )
        workout_id = json.loads(create_resp.data)["id"]

        response = client.delete(f"/api/workouts/{workout_id}")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "deleted successfully" in data["message"]

        # Verify it's gone
        get_resp = client.get(f"/api/workouts/{workout_id}")
        assert get_resp.status_code == 404

    def test_delete_workout_not_found(self, client, app):
        """DELETE /api/workouts/<id> should return 404 when workout does not exist."""
        response = client.delete("/api/workouts/9999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "not found" in data["error"]

