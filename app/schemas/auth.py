
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    department: str | None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RegisterRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return value.strip()


class InvitationCreate(BaseModel):
    email: EmailStr
    department: str | None = Field(default=None, max_length=100)


class InvitationResponse(BaseModel):
    email: EmailStr
    invitation_token: str
    expires_at: datetime
