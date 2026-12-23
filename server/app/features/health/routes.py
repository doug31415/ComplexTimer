from flask import jsonify, request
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


# delete for production
class EchoIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)


@bp.post('/echo')
def echo():
    data = EchoIn.model_validate(request.get_json())
    if data.name.lower() == 'teapot':
        raise ApiError(418, 'teapot', 'I am a teapot.')
    return jsonify(email=data.email, name=data.name)
