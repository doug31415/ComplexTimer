from flask import current_app, g, jsonify, make_response, request
from sqlalchemy.sql.functions import current_user

from app.common.decorators import login_required

from . import bp, service
from .schemas import RegisterIn, VerifyEmailIn, LogIn


@bp.post('/register')
def register():
    data = RegisterIn.model_validate(request.get_json())
    service.register_user(data)
    return jsonify(message="If that address can be registered, look for a confirmation email")

@bp.post('/verify-email')
def verify_email():
    data = VerifyEmailIn.model_validate(request.get_json())
    service.verify_email(data.token)
    return '', 204

def _user_json(user) -> dict:
    return {
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'role':user.role
    }

@bp.post('/login')
def login():
    data = LogIn.model_validate(request.get_json())
    user, raw = service.login(data)
    response = jsonify(user=_user_json(user))
    response.set_cookie(
        current_app.config["SESSION_COOKIE_NAME"],
        raw,
        max_age=current_app.config["SESSION_TTL_DAYS"],
        httponly=True,
        secure=current_app.config["COOKIE_SECURE"],
        samesite='Lax',
        path='/',
    )

    return response
