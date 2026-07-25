from flask import jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError, DataError
from werkzeug.exceptions import HTTPException, NotFound, BadRequest


def register_error_handlers(app):
    """Register error handlers for the Flask application."""

    @app.errorhandler(ValidationError)
    def handle_marshmallow_validation_error(error):
        """Handle Marshmallow validation errors."""
        return jsonify({"error": "Validation error", "messages": error.messages}), 400

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        """Handle database integrity errors (e.g., unique constraint violations)."""
        error_msg = str(error.orig)
        if "UNIQUE constraint failed" in error_msg:
            # Extract the field name from the error message
            field = error_msg.split("UNIQUE constraint failed: ")[-1] if "UNIQUE constraint failed: " in error_msg else ""
            field_name = field.split(".")[-1] if field else "field"
            return jsonify({"error": f"A record with this {field_name} already exists."}), 409
        return jsonify({"error": "Database integrity error."}), 409

    @app.errorhandler(DataError)
    def handle_data_error(error):
        """Handle database data errors (e.g., invalid data types)."""
        return jsonify({"error": "Invalid data format."}), 400

    @app.errorhandler(NotFound)
    def handle_not_found(error):
        """Handle 404 Not Found errors."""
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(BadRequest)
    def handle_bad_request(error):
        """Handle 400 Bad Request errors."""
        return jsonify({"error": str(error.description) if error.description else "Bad request."}), 400

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle other HTTP exceptions."""
        return jsonify({"error": error.name, "message": error.description}), error.code

    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500 Internal Server Error."""
        return jsonify({"error": "Internal server error. Please try again later."}), 500

    @app.errorhandler(404)
    def handle_404(error):
        """Handle 404 not found (non-HTTPException)."""
        return jsonify({"error": "The requested URL was not found on the server."}), 404

