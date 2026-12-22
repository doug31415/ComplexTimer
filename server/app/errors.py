from flask import Flask, jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """Raise this anywhere; the handler below turns it into a JSON response."""

    def __init__(self, status: int, code: str, message: str, details=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details


def error_response(status: int, code: str, message: str, details=None):
    body = {'error': {'code': code, 'message': message}}
    if details:
        body['error']['details'] = details
    return jsonify(body), status


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(err: ApiError):
        return error_response(err.status, err.code, err.message, err.details)

    @app.errorhandler(ValidationError)
    def handle_validation_error(err: ValidationError):
        details = [
            {'field': '.'.join(str(p) for p in e['loc']), 'message': e['msg']}
            for e in err.errors()
        ]
        return error_response(422, 'validation_error', 'Invalid input.', details)

    @app.errorhandler(HTTPException)
    def handle_http_error(err: HTTPException):
        # Covers 404, 405, malformed JSON bodies, and so on.
        return error_response(err.code or 500, err.name.lower().replace(' ', '_'), err.description)

    @app.errorhandler(Exception)
    def handle_unexpected(err: Exception):
        app.logger.exception('Unhandled error')
        return error_response(500, 'internal_error', 'Something went wrong.')