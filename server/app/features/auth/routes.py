from flask import jsonify, request

from . import bp, service
from .schemas import RegisterIn, VerifyEmailIn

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

