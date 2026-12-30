from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, StringConstraints, field_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class LogIn(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=1,  # rules apply at registration, not here, to avoid revealing anything to someone guessing
        max_length=128,
    )

    @field_validator('email')
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class RegisterIn(BaseModel):
    email: EmailStr
    name: Name
    password: str

    @field_validator('email')
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class VerifyEmailIn(BaseModel):
    token: str = Field(min_length=1, max_length=200)
