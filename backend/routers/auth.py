"""
routers/auth.py — Authentication endpoints.

POST /auth/signup  — Create new account
POST /auth/login   — Login and get JWT token
GET  /auth/me      — Get current user info (protected)
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from bson import ObjectId

from models.user import UserSignupRequest, UserLoginRequest, TokenResponse, UserResponse, UserInDB
from middleware.auth_middleware import (
    hash_password, verify_password, create_access_token, get_current_user
)
from database import get_users_collection

router = APIRouter()


def user_to_response(user_doc: dict) -> UserResponse:
    """Convert MongoDB document to UserResponse model."""
    return UserResponse(
        id=str(user_doc["_id"]),
        name=user_doc["name"],
        email=user_doc["email"],
        role=user_doc.get("role", "user"),
        created_at=user_doc.get("created_at", datetime.utcnow())
    )


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(data: UserSignupRequest):
    """
    Create a new user account.
    
    Steps:
    1. Check email isn't already registered
    2. Hash the password
    3. Insert user into MongoDB
    4. Return JWT token so user is immediately logged in
    """
    users = get_users_collection()
    
    # Check for duplicate email
    existing = await users.find_one({"email": data.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists"
        )
    
    # Build user document
    user_doc = {
        "name": data.name,
        "email": data.email,
        "hashed_password": hash_password(data.password),
        "role": "user",
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Insert into MongoDB
    result = await users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    # Create JWT token
    token = create_access_token({"sub": str(result.inserted_id), "role": "user"})
    
    return TokenResponse(
        access_token=token,
        user=user_to_response(user_doc)
    )


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLoginRequest):
    """
    Log in with email and password.
    Returns JWT token on success.
    """
    users = get_users_collection()
    
    # Find user by email
    user = await users.find_one({"email": data.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check account is active
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )
    
    # Create JWT token
    token = create_access_token({"sub": str(user["_id"]), "role": user.get("role", "user")})
    
    return TokenResponse(
        access_token=token,
        user=user_to_response(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    """
    Get current logged-in user's information.
    Requires valid JWT token in Authorization header.
    """
    return user_to_response(current_user)
