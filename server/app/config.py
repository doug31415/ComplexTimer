import os


class Config:
    """Settings read from environment variables, so the same code runs anywhere."""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-change-me')