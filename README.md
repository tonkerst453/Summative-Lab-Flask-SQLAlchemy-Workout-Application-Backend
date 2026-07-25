# 🏋️ Workout Application Backend

A robust Flask-based REST API for a workout tracking application, built with SQLAlchemy and Marshmallow. This backend allows personal trainers and fitness enthusiasts to manage workouts, exercises, and their associations with full validation and serialization.

## Features

- **Workout Management**: Create, read, update, and delete workout sessions
- **Exercise Library**: Manage a reusable library of exercises with muscle group categorization
- **Workout-Exercise Associations**: Add exercises to workouts with sets, reps, duration, and ordering
- **Data Validation**: Multiple layers of validation (model-level, schema-level, and table constraints)
- **Relationship Serialization**: Nested Marshmallow schemas for rich API responses
- **Error Handling**: Comprehensive error handling with meaningful HTTP status codes

## Tech Stack

- **Framework**: Flask 2.2.2
- **ORM**: SQLAlchemy 3.0.3 with Flask-SQLAlchemy
- **Migrations**: Flask-Migrate 3.1.0
- **Serialization**: Marshmallow 3.20.1
- **Database**: SQLite (development) / PostgreSQL (production)

## Project Structure

```
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   ├── workout.py           # Workout model
│   │   ├── exercise.py          # Exercise model
│   │   └── workout_exercise.py  # Join table model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── workout_schema.py
│   │   ├── exercise_schema.py
│   │   └── workout_exercise_schema.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── workout_routes.py    # Workout API endpoints
│   │   └── exercise_routes.py   # Exercise API endpoints
│   └── utils/
│       ├── __init__.py
│       └── errors.py            # Error handlers
├── app.py                       # Entry point
├── seed.py                      # Database seeder
├── Pipfile                      # Dependencies
└── README.md
```

## Installation

### Prerequisites

- Python 3.8.13+
- Pipenv

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd workout-application-backend
   ```

2. **Install dependencies using Pipenv**
   ```bash
   pipenv install
   ```

3. **Activate the virtual environment**
   ```bash
   pipenv shell
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Seed the database with starter data** (optional)
   ```bash
   python seed.py
   ```

The server will start at `http://localhost:5555`.

## Database

By default, the application uses SQLite with a database file created in `app/instance/workout.db`. The tables are created automatically when the app starts. The database is seeded with:

- **18 exercises** across multiple muscle groups (Chest, Back, Legs, Shoulders, Arms, Core, Cardio)
- **4 sample workouts** (Full Body Blast, Upper Body Power, Leg Day, Core Crusher)
- **18 workout-exercise associations**

## API Endpoints

### Workouts

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/workouts` | List all workouts |
| `POST` | `/api/workouts` | Create a new workout |
| `GET` | `/api/workouts/<id>` | Get a workout with its exercises |
| `PATCH` | `/api/workouts/<id>` | Update a workout |
| `DELETE` | `/api/workouts/<id>` | Delete a workout |

### Exercises

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/exercises` | List all exercises |
| `POST` | `/api/exercises` | Create a new exercise |
| `GET` | `/api/exercises/<id>` | Get an exercise with its workout associations |
| `PATCH` | `/api/exercises/<id>` | Update an exercise |
| `DELETE` | `/api/exercises/<id>` | Delete an exercise |

### Workout-Exercise Associations

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/workouts/<id>/exercises` | Add an exercise to a workout |
| `PATCH` | `/api/workout-exercises/<id>` | Update a workout-exercise association |
| `DELETE` | `/api/workout-exercises/<id>` | Remove an exercise from a workout |

## Example API Usage

### Create a Workout
```bash
curl -X POST http://localhost:5555/api/workouts \
  -H "Content-Type: application/json" \
  -d '{"name": "Morning Routine", "description": "Quick morning workout"}'
```

### Add Exercise to Workout
```bash
curl -X POST http://localhost:5555/api/workouts/1/exercises \
  -H "Content-Type: application/json" \
  -d '{"exercise_id": 1, "sets": 3, "reps": 12, "order": 1}'
```

### Get Workout Details
```bash
curl http://localhost:5555/api/workouts/1
```

## Validations

### Model-Level Validations
- Exercise muscle group must be from a predefined list of valid groups
- Workout name presence validation (enforced at schema level)

### Schema Validations (Marshmallow)
- Workout/Exercise names: required, 1-100 characters
- Muscle group: must be one of predefined categories
- Sets, reps, duration: must be positive integers when provided
- At least one of sets, reps, or duration required for workout-exercise associations
- Whitespace trimming before validation

### Table Constraints (Database-level)
- `UNIQUE` constraint on `workouts.name`
- `UNIQUE` constraint on `exercises.name`
- `UNIQUE` constraint on `workout_exercises` (workout_id, exercise_id) pair
- `CHECK` constraints ensuring positive values for sets, reps, duration
- `CHECK` constraint ensuring at least one metric is provided for associations

## Running Tests

```bash
pipenv run pytest
```

## Git Workflow

1. Create feature branches for new functionality
2. Use meaningful commit messages
3. Merge branches via pull requests
4. Keep a clean, organized commit history

## License

This project is for educational purposes as part of a summative lab assessment.

