# Workout Tracker API

A Flask-based RESTful API for tracking workouts and exercises. Built with **Flask**, **SQLAlchemy**, and **Marshmallow** — featuring CRUD operations, many-to-many relationships, and multi-layer validation (table constraints, model validations, schema validations).

---

## Features
- **Workouts CRUD** — Create, retrieve, delete workout sessions (date, duration, notes)
- **Exercises CRUD** — Create, retrieve, delete reusable exercises (name, category, equipment)
- **Workout-Exercise Associations** — Add exercises to workouts with sets, reps, or duration
- **Validation Layers**: 6 table constraints, 5 model validations, 7 schema validations
- **Serialization** — Marshmallow schemas for consistent JSON
- **Seed Data** — Pre-populated starter data for all models

## Technologies
| Technology | Version | Purpose |
|------------|---------|---------|
| Flask | 3.1.3 | Web framework |
| Flask-SQLAlchemy | 3.1.1 | ORM |
| Flask-Migrate | 4.1.0 | Migrations |
| Marshmallow | 4.3.0 | Serialization & validation |
| SQLite | — | Database |

## Installation

```bash
git clone <repository-url>
cd Summative_lab2
pipenv install
pipenv shell
export FLASK_APP=server.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
python seed.py        # Optional: seed example data
```

## Run

```bash
pipenv shell
flask run
# Or: python server.py (port 5555)
```

## API Endpoints

### Workouts
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/workouts` | Retrieve all workouts |
| `GET` | `/workouts/<id>` | Retrieve workout by ID (includes exercises) |
| `POST` | `/workouts` | Create workout |
| `DELETE` | `/workouts/<id>` | Delete workout |

**POST /workouts** body: `{"date": "2026-07-27", "duration_minutes": 60, "notes": "Full body workout"}`

### Exercises
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/exercises` | Retrieve all exercises |
| `GET` | `/exercises/<id>` | Retrieve exercise by ID |
| `POST` | `/exercises` | Create exercise |
| `DELETE` | `/exercises/<id>` | Delete exercise |

**POST /exercises** body: `{"name": "Push Up", "category": "Strength", "equipment_needed": false}`

### Workout-Exercises
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/workouts/<id>/exercises/<eid>/workout_exercises` | Add exercise to workout |
| `POST` | `/workouts/<id>/exercises` | Add exercise (alternative) |

Body: `{"sets": 3, "reps": 15, "duration_seconds": 120}` (at least one metric required)

## Data Models

**Workout**: `id` (PK), `date` (NOT NULL), `duration_minutes` (optional, > 0), `notes`, `created_at`, `updated_at`
- Relationship: one-to-many with WorkoutExercise (cascade delete)

**Exercise**: `id` (PK), `name` (UNIQUE, NOT NULL, 1-100 chars), `category`, `equipment_needed` (NOT NULL), `created_at`, `updated_at`
- Relationship: one-to-many with WorkoutExercise (cascade delete)

**WorkoutExercise**: `id` (PK), `workout_id` (FK), `exercise_id` (FK), `sets` (optional, > 0), `reps` (optional, > 0), `duration_seconds` (optional, > 0), `created_at`
- Relationships: many-to-one with Workout and Exercise

## Validations

### Table Constraints (6)
1. `UNIQUE(name)` on Exercise — prevents duplicate names
2. `CHECK(duration_minutes > 0)` on Workout
3. `CHECK(sets > 0)` on WorkoutExercise
4. `CHECK(reps > 0)` on WorkoutExercise
5. `CHECK(duration_seconds > 0)` on WorkoutExercise
6. `CHECK(LENGTH(name) > 0)` on Exercise

### Model Validations (5)
1. Workout `date` must be present
2. Workout `duration_minutes` must be positive if provided
3. Exercise `name` must not be empty
4. Exercise `name` must be ≤ 100 characters
5. WorkoutExercise needs at least one metric (sets/reps/duration_seconds)

### Schema Validations (7)
1. Exercise name: 1-100 chars, not blank
2. Exercise `equipment_needed`: required
3. Workout `duration_minutes`: positive if provided
4. WorkoutExercise `sets`: positive if provided
5. WorkoutExercise `reps`: positive if provided
6. WorkoutExercise `duration_seconds`: positive if provided
7. At least one metric required (custom `@pre_load` validator)

## Project Structure
```
Summative_lab2/
├── app/
│   ├── __init__.py      # Flask app init & config
│   ├── models.py         # SQLAlchemy models
│   └── scheema.py        # Marshmallow schemas
├── tests/
│   └── test_app.py       # Unit tests
├── server.py             # Routes & entry point
├── seed.py               # Seed script
├── Pipfile / Pipfile.lock / requirements.txt
└── README.md
```

## Error Handling
| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Validation error |
| 404 | Not found |
| 405 | Method not allowed |
| 409 | Conflict (duplicate) |

## Testing
```bash
pipenv shell
python -m unittest discover tests
```
Tests cover: CRUD operations, adding exercises to workouts, 404 handling, validation.
