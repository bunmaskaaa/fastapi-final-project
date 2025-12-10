from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from . import schemas

# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration (for this project a hard-coded secret is fine)
SECRET_KEY = "super-secret-key-change-me"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


# -----------------------------------------------------------------------------
# PASSWORD HASHING / VERIFICATION
# -----------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Hash a plain password (used by profile + anywhere else)."""
    return pwd_context.hash(password)


def get_password_hash(password: str) -> str:
    """
    Backwards-compatible alias.
    Some files may import get_password_hash, others hash_password.
    Both do the same thing.
    """
    return hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify that a plain password matches its hash."""
    return pwd_context.verify(plain_password, hashed_password)


# -----------------------------------------------------------------------------
# JWT CREATION / DECODING
# -----------------------------------------------------------------------------

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT containing the given data.
    Expects `data` to contain a "sub" key with the user_id.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> schemas.TokenData:
    """
    Decode a JWT and return TokenData with user_id.
    Raises JWTError if token is invalid/expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        sub = payload.get("sub")
        if sub is None:
            raise JWTError("Token missing 'sub' claim")
        return schemas.TokenData(user_id=int(sub))
    except JWTError:
        # Let caller handle the JWTError (dependencies.py will turn it into 401)
        raise