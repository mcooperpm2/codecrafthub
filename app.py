"""CodeCraftHub REST API.

A small, single-user course-tracking API backed by a JSON file.

Run locally with:

    python app.py
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException, BadRequest

app = Flask(__name__)

# Allow cross-origin requests from the local frontend
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://127.0.0.1:5500",
            "http://localhost:5500"
        ]
    }
})

STORAGE_FILE = Path(__file__).with_name("courses.json")

VALID_STATUSES = {
    "Not Started",
    "In Progress",
    "Completed",
}

REQUIRED_COURSE_FIELDS = {
    "name",
    "description",
    "target_date",
    "status",
}

EDITABLE_COURSE_FIELDS = REQUIRED_COURSE_FIELDS

PROTECTED_COURSE_FIELDS = {
    "id",
    "created_at",
}

MAX_NAME_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 5_000


class StorageError(Exception):
    """Represent an error while reading or writing course data."""


def error_response(
    code: str,
    message: str,
    status_code: int,
    details: list[dict[str, str]] | None = None,
):
    """Build a consistent JSON error response."""
    error: dict[str, Any] = {
        "code": code,
        "message": message,
    }

    if details:
        error["details"] = details

    return jsonify({"error": error}), status_code


def utc_timestamp() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00",
        "Z",
    )


def validate_date(value: Any, field_name: str = "target_date") -> str:
    """Validate and return a date in YYYY-MM-DD format."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string in YYYY-MM-DD format.")

    try:
        parsed_date = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"{field_name} must be a valid date in YYYY-MM-DD format."
        ) from exc

    # date.fromisoformat accepts the required representation for normal
    # YYYY-MM-DD input. Formatting again also rejects unusual equivalents.
    normalized_date = parsed_date.isoformat()
    if value != normalized_date:
        raise ValueError(f"{field_name} must use YYYY-MM-DD format.")

    return value


def validate_course_fields(
    data: Any,
    *,
    partial: bool,
) -> dict[str, Any]:
    """Validate client-provided course fields.

    Args:
        data: Parsed JSON request body.
        partial: Whether omitted fields are allowed.

    Returns:
        A validated copy of the request data.

    Raises:
        ValueError: If the request is invalid.
    """
    if not isinstance(data, dict):
        raise ValueError("The JSON request body must be an object.")

    if not data:
        raise ValueError("The request body must contain at least one field.")

    unknown_fields = set(data) - EDITABLE_COURSE_FIELDS - PROTECTED_COURSE_FIELDS
    if unknown_fields:
        names = ", ".join(sorted(unknown_fields))
        raise ValueError(f"Unknown field(s): {names}.")

    protected_fields = set(data) & PROTECTED_COURSE_FIELDS
    if protected_fields:
        names = ", ".join(sorted(protected_fields))
        raise ValueError(f"System-generated field(s) cannot be changed: {names}.")
    if not partial:
        missing_fields = REQUIRED_COURSE_FIELDS - set(data)
        if missing_fields:
            names = ", ".join(sorted(missing_fields))
            raise ValueError(f"Missing required field(s): {names}.")

    validated: dict[str, Any] = {}

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str):
            raise ValueError("name must be a string.")
        if not name.strip():
            raise ValueError("name must not be empty.")
        if len(name.strip()) > MAX_NAME_LENGTH:
            raise ValueError(
                f"name must not exceed {MAX_NAME_LENGTH} characters."
            )
        validated["name"] = name.strip()

    if "description" in data:
        description = data["description"]
        if not isinstance(description, str):
            raise ValueError("description must be a string.")
        if not description.strip():
            raise ValueError("description must not be empty.")
        if len(description.strip()) > MAX_DESCRIPTION_LENGTH:
            raise ValueError(
                "description must not exceed "
                f"{MAX_DESCRIPTION_LENGTH} characters."
            )
        validated["description"] = description.strip()

    if "target_date" in data:
        validated["target_date"] = validate_date(data["target_date"])

    if "status" in data:
        status = data["status"]
        if not isinstance(status, str):
            raise ValueError("status must be a string.")
        if status not in VALID_STATUSES:
            allowed = ", ".join(sorted(VALID_STATUSES))
            raise ValueError(f"status must be one of: {allowed}.")
        validated["status"] = status
    return validated


def ensure_storage_file() -> None:
    """Create an empty storage file if it does not already exist."""
    if STORAGE_FILE.exists():
        return

    save_courses([])


def load_courses() -> list[dict[str, Any]]:
    """Load courses from the JSON storage file.

    Returns:
        A list of course dictionaries.

    Raises:
        StorageError: If the file cannot be read, parsed, or validated.
    """
    try:
        ensure_storage_file()

        with STORAGE_FILE.open("r", encoding="utf-8") as file:
            courses = json.load(file)
    except FileNotFoundError:
        # This can occur if the file is removed between the existence check
        # and the open operation.
        raise StorageError("The course storage file does not exist.") from None
    except json.JSONDecodeError as exc:
        raise StorageError(
            "The course storage file contains invalid JSON."
        ) from exc
    except OSError as exc:
        raise StorageError("The course storage file could not be read.") from exc

    if not isinstance(courses, list):
        raise StorageError("The course storage must contain a JSON array.")

    for course in courses:
        if not isinstance(course, dict):
            raise StorageError("Each stored course must be a JSON object.")

    return courses


def save_courses(courses: list[dict[str, Any]]) -> None:
    """Atomically save courses to the JSON storage file.

    The original file is replaced only after the complete temporary file has
    been written successfully. If writing fails, the original file remains
    unchanged.
    """
    temporary_path: str | None = None

    try:
        STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=STORAGE_FILE.parent,
            prefix=f".{STORAGE_FILE.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = temporary_file.name
            json.dump(courses, temporary_file, indent=2, ensure_ascii=False)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, STORAGE_FILE)
        temporary_path = None
    except (OSError, TypeError, ValueError) as exc:
        raise StorageError("The course storage file could not be saved.") from exc
    finally:
        if temporary_path is not None:
            try:
                os.unlink(temporary_path)
            except OSError:
                # The original storage file is still preserved. There is no
                # useful recovery action for a failed temporary-file cleanup.
                pass


def get_next_course_id(courses: list[dict[str, Any]]) -> int:
    """Return the next available positive course ID."""
    ids = [
        course["id"]
        for course in courses
        if isinstance(course.get("id"), int)
        and not isinstance(course.get("id"), bool)
        and course["id"] > 0
    ]

    return max(ids, default=0) + 1


def find_course(
    courses: list[dict[str, Any]],
    course_id: int,
) -> dict[str, Any] | None:
    """Return a course by ID, or None if it does not exist."""
    return next(
        (course for course in courses if course.get("id") == course_id),
        None,
    )


def parse_json_body() -> Any:
    """Parse a JSON request body or raise a Flask BadRequest."""
    if not request.is_json:
        raise BadRequest("Content-Type must be application/json.")

    try:
        return request.get_json()
    except BadRequest:
        raise
    except (TypeError, ValueError) as exc:
        raise BadRequest("The request body contains invalid JSON.") from exc


def parse_validation_error(exc: ValueError):
    """Convert a validation exception into a JSON error response."""
    return error_response(
        code="validation_error",
        message=str(exc),
        status_code=400,
    )


@app.errorhandler(HTTPException)
def handle_http_exception(exc: HTTPException):
    """Return Flask HTTP errors as JSON responses."""
    code = "http_error"

    if exc.code == 400:
        code = "invalid_request"
    elif exc.code == 404:
        code = "not_found"
    elif exc.code == 405:
        code = "method_not_allowed"
    elif exc.code == 415:
        code = "unsupported_media_type"

    return error_response(
        code=code,
        message=exc.description,
        status_code=exc.code or 500,
    )


@app.errorhandler(StorageError)
def handle_storage_error(exc: StorageError):
    """Return storage failures without exposing internal details."""
    app.logger.exception("Course storage error: %s", exc)

    return error_response(
        code="storage_error",
        message="Course data could not be read or saved.",
        status_code=500,
    )


@app.errorhandler(Exception)
def handle_unexpected_exception(exc: Exception):
    """Return a safe response for unexpected application errors."""
    app.logger.exception("Unexpected application error: %s", exc)

    return error_response(
        code="internal_error",
        message="An unexpected server error occurred.",
        status_code=500,
    )


@app.post("/api/courses")
def create_course():
    """Create and persist a new course."""
    body = parse_json_body()

    try:
        validated = validate_course_fields(body, partial=False)
    except ValueError as exc:
        return parse_validation_error(exc)

    courses = load_courses()

    course = {
        "id": get_next_course_id(courses),
        "name": validated["name"],
        "description": validated["description"],
        "target_date": validated["target_date"],
        "status": validated["status"],
        "created_at": utc_timestamp(),
    }

    courses.append(course)
    save_courses(courses)

    return jsonify(course), 201


@app.get("/api/courses")
def list_courses():
    """Return all stored courses."""
    return jsonify(load_courses()), 200


@app.get("/api/courses/<int:course_id>")
def get_course(course_id: int):
    """Return one course by ID."""
    if course_id <= 0:
        return error_response(
            code="invalid_course_id",
            message="course_id must be a positive integer.",
            status_code=400,
        )

    course = find_course(load_courses(), course_id)

    if course is None:
        return error_response(
            code="course_not_found",
            message=f"Course {course_id} was not found.",
            status_code=404,
        )

    return jsonify(course), 200


@app.put("/api/courses/<int:course_id>")
def update_course(course_id: int):
    """Partially update an existing course."""
    if course_id <= 0:
        return error_response(
            code="invalid_course_id",
            message="course_id must be a positive integer.",
            status_code=400,
        )

    body = parse_json_body()

    try:
        validated = validate_course_fields(body, partial=True)
    except ValueError as exc:
        return parse_validation_error(exc)

    courses = load_courses()
    course = find_course(courses, course_id)

    if course is None:
        return error_response(
            code="course_not_found",
            message=f"Course {course_id} was not found.",
            status_code=404,
        )

    course.update(validated)
    save_courses(courses)

    return jsonify(course), 200


@app.delete("/api/courses/<int:course_id>")
def delete_course(course_id: int):
    """Delete an existing course."""
    if course_id <= 0:
        return error_response(
            code="invalid_course_id",
            message="course_id must be a positive integer.",
            status_code=400,
        )

    courses = load_courses()
    course = find_course(courses, course_id)

    if course is None:
        return error_response(
            code="course_not_found",
            message=f"Course {course_id} was not found.",
            status_code=404,
        )

    courses.remove(course)
    save_courses(courses)

    return "", 204


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
