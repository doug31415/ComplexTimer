from flask import jsonify
from pydantic import BaseModel, EmailStr, Field

from app.errors import ApiError

from . import bp


@bp.get('/health')
def health():
    return jsonify(status='ok')


# Temporary: keeps the React page working until we replace it with real auth.
@bp.get('/hello')
def hello():
    return jsonify(message='Hi from the server!')