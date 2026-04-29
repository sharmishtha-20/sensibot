"""
models/user.py — Pydantic models for user data validation.

Pydantic models define the shape of data going in and out of the API.
MongoDB stores documents as dicts; these models validate them.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


# ─── Request Models (what client sends) ───────────────────────────────────────

class UserSignupRequest(BaseModel):
    """Data required to create a new account."""
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Alice",
                "email": "alice@example.com",
                "password": "securepassword123"
            }
        }


class UserLoginRequest(BaseModel):
    """Data required to log in."""
    email: EmailStr
    password: str


# ─── Response Models (what API returns) ───────────────────────────────────────

class UserResponse(BaseModel):
    """Safe user data returned to client (NO password hash)."""
    id: str
    name: str
    email: str
    role: UserRole
    created_at: datetime


class TokenResponse(BaseModel):
    """JWT token returned after login/signup."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Internal Model (stored in MongoDB) ───────────────────────────────────────

class UserInDB(BaseModel):
    """Full user document as stored in MongoDB."""
    name: str
    email: str
    hashed_password: str
    role: UserRole = UserRole.USER
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
