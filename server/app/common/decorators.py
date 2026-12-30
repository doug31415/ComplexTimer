from functools import wraps

from flask import current_app, request, g

from app.errors import ApiError

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        # imported here to avoid circular import between /common and /features
        from app.features.auth.service import get_user_for_session

        raw = request.cookies.get(current_app.config["SESSION_COOKIE_NAME"])
        user = get_user_for_session(raw) if raw else None
        if user is None:
            raise ApiError(401, 'not_authenticated', 'Please sign in.')
        g.user = user
        return view(*args, **kwargs)

    return wrapper

