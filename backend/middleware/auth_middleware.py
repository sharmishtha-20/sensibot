"""
middleware/auth_middleware.py — JWT token creation and verification.

JWT (JSON Web Tokens) work like this:
1. User logs in → server creates a signed token with user info
2. Client stores the token and sends it in every request header
3. Server verifies the signature to confirm the token is genuine
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from config import get_settings
from database import get_users_collection

settings = get_settings()

# ─── Password Hashing ─────────────────────────────────────────────────────────
# bcrypt is a slow hash — intentionally slow to resist brute-force attacks
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ─── JWT Bearer scheme ────────────────────────────────────────────────────────
security = HTTPBearer()


def hash_password(password: str) -> str:
    """Convert plain text password to bcrypt hash."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if plain password matches the stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT token.
    
    data: payload to encode (usually {"sub": user_id, "role": "user"})
    expires_delta: how long until token expires
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(hours=settings.jwt_expire_hours))
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


def decode_token(token: str) -> dict:
    """
    Decode and verify a JWT token.
    Raises HTTPException if token is invalid or expired.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        return payload
    except JWTError:
        raise credentials_exception


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    FastAPI dependency — extracts and validates the JWT token from headers.
    
    Usage in route:
        @router.get("/protected")
        async def protected(user = Depends(get_current_user)):
            ...
    """
    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")
    
    users = get_users_collection()
    from bson import ObjectId
    user = await users.find_one({"_id": ObjectId(user_id)})
    
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


async def get_admin_user(current_user=Depends(get_current_user)):
    """
    Dependency for admin-only routes.
    Raises 403 if user is not an admin.
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user
