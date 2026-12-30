from datetime import UTC, datetime, timedelta

from flask import current_app
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError

from app.common.mailer import send_email
from app.common.security import generate_token, hash_password, hash_token, verify_password
from app.errors import ApiError
from app.extensions import db
from app.features.users.models import User, UserStatus

from .models import AuthToken, Session, TokenPurpose
from .schemas import LogIn, RegisterIn
from ..users.models import UserStatus

VERIFY_TTL = timedelta(hours=24)
# A real argon2 hash of a throwaway password, used to burn the same time
# when the email doesn't exist.
_DUMMY_HASH = hash_password('dummy-password-for-timing')

def _issue_token(user: User, purpose: TokenPurpose, ttl: timedelta) -> str:
    """Store the hash, return the raw token (which only ever goes in the email)."""
    raw_token = generate_token()
    db.session.add(
        AuthToken(
            user_id=user.id,
            purpose=purpose,
            token_hash=hash_token(raw_token),
            expires_at=datetime.now(UTC) + ttl,
        )
    )
    return raw_token

def _send_verification_email(user: User, raw_token: str) -> None:
    link = f'{current_app.config["APP_BASE_URL"]}/verify-email?token={raw_token}'
    send_email(
        user.email,
        'Verify your email',
        f'Hi {user.name},\n\nConfirm your email address:\n{link}\n\nThe link expires in 24 hours. If you did not sign up, ignore this message.',
    )

def _send_already_registered_email(user: User) -> None:
    link = f'{current_app.config["APP_BASE_URL"]}/login'
    send_email(
        user.email,
        'You have already have an account',
        f'Someone tried to register with this address. You can sign in here:\n{link}\n\n'
        'If it was not you, no action is needed.',
    )

def register_user(data: RegisterIn) -> None:
    existing = db.session.scalar(
        select(User).where(User.email == data.email)
    )
    if existing:
        if existing.status == UserStatus.PENDING_VERIFICATION:
            raw = _issue_token(existing, TokenPurpose.VERIFY_EMAIL, VERIFY_TTL)
            db.session.commit()
            _send_verification_email(existing, raw)
        else:
            _send_already_registered_email(existing)
        return

    user = User(
        email=data.email,
        name=data.name,
        password_hash=hash_password(data.password),
    )
    db.session.add(user)
    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return

    raw = _issue_token(user, TokenPurpose.VERIFY_EMAIL, VERIFY_TTL)
    db.session.commit()
    _send_verification_email(user, raw)

def verify_email(raw_token: str) -> None:
    now = datetime.now(UTC)
    token = db.session.scalar(
        select(AuthToken).where(
            AuthToken.token_hash == hash_token(raw_token),
            AuthToken.purpose == TokenPurpose.VERIFY_EMAIL,
            AuthToken.used_at.is_(None),
            AuthToken.expires_at > now,
        )
    )
    if token is None:
        raise ApiError(400, 'invalid_token', 'This link is invalid or has expired.')

    token.used_at = now
    user = db.session.get(User, token.user_id)
    if user and user.status == UserStatus.PENDING_VERIFICATION:
        user.status = UserStatus.ACTIVE
    db.session.commit()

def login(data: LogIn) -> tuple[User, str]:
    """Check credentials and return a raw session token for the cookie."""
    user = db.session.scalar(
        select(User).where(User.email == data.email)
    )

    email_pw_error = ApiError(401, 'invalid_credentials', 'Email or password is incorrect.')
    if user is None:
        verify_password(data.password, _DUMMY_HASH)
        raise email_pw_error

    if not verify_password(data.password, user.password_hash):
        raise email_pw_error

    if user.status !=UserStatus.ACTIVE:
        # Only reached with the right password, so this reveals nothing to a guesser.
        raise ApiError(403, 'account_not_active', 'Please verify your email before signing in.')

    raw_token = generate_token()
    ttl = timedelta(days=current_app.config["SESSION_TTL_DAYS"])
    expires_at = datetime.now(UTC) + ttl
    db.session.add(
        Session(
            user_id=user.id,
            expires_at=expires_at,
            token_hash=hash_token(raw_token)
        )
    )
    db.session.commit()
    return user, raw_token

def get_user_for_session(raw_token:str) -> User | None:
    session = db.session.scalar(
        select(Session).where(Session.token_hash == hash_token(raw_token)),
        Session.expires_at > datetime.now(UTC),
    )
    if session is None:
        return None

    user = db.session.scalar(User, session.user_id)
    return user if user and user.status == UserStatus.ACTIVE else None

def logout(raw_token:str) -> None:
    db.session.execute(delete(Session).where(Session.token_hash == hash_token(raw_token)))
    db.session.commit()