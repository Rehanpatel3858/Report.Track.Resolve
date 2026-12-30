"""
Authentication & Security Utilities for CivicResolve.
Provides bcrypt password hashing, JWT creation/verification with expiration,
and environment-based secret loading.
"""

import os
import secrets
import logging
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import HTTPException

logger = logging.getLogger("civicresolve.auth")

# Load backend/.env reliably regardless of current working directory
_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ENV_PATH = _BACKEND_DIR / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH)
else:
    load_dotenv()

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))

# Never hardcode a static secret in source code; use .env JWT_SECRET_KEY.
# If absent (e.g., isolated test runner without .env), generate an ephemeral per-process key.
_ENV_JWT_SECRET = os.getenv("JWT_SECRET_KEY", "").strip()
if not _ENV_JWT_SECRET:
    logger.warning("JWT_SECRET_KEY not found in environment/.env; using ephemeral runtime key.")
    _RUNTIME_FALLBACK_SECRET = secrets.token_urlsafe(48)
else:
    _RUNTIME_FALLBACK_SECRET = ""


def _get_jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET_KEY", "").strip()
    return secret if secret else _RUNTIME_FALLBACK_SECRET


def hash_password(password: str) -> str:
    """Hash a plain-text password with bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a stored bcrypt hash."""
    if not plain_password or not hashed_password:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(
    subject: str,
    role: str,
    email: str = "",
    name: str = "",
    department_id: Optional[str] = None,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create a signed JWT token with role, subject, and expiration."""
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=JWT_EXPIRE_MINUTES))
    payload: Dict[str, Any] = {
        "sub": subject,
        "role": role.lower(),
        "email": email,
        "name": name,
        "department_id": department_id,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, _get_jwt_secret(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(token, _get_jwt_secret(), algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token.")
