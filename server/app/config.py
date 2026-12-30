import os


class Config:
    """Settings read from environment variables, so the same code runs anywhere."""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-change-me')
    SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SMTP_HOST = os.environ.get('SMTP_HOST', 'localhost')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '1025'))
    MAIL_FROM = os.environ.get('MAIL_FROM', 'no-reply@example.test')
    APP_BASE_URL = os.environ.get('APP_BASE_URL', 'http://localhost:3000')

    SESSION_COOKIE_NAME = 'session'
    SESSION_TTL_DAYS = 14
    COOKIE_SECURE = os.environ.get('COOKIE_SECURE', '0')

