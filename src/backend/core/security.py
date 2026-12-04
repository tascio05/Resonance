from datetime import UTC, datetime, timedelta

from core.config import settings
from database.models import User, UserRole
from database.session import get_db
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/users/login")

ACCESS_TOKEN_EXPIRE_MINUTES = 120


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Create an access token for the authenticated user.

    Args:
        data: Validated user metadata.
        expires_delta: Setted expiration time for the JWT token.

    Returns:
        The encoded JWT access token.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, settings.ALGORITHM)
    return encoded_jwt


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """Decode a JWT access token and retrieve the corresponding active user.

    Args:
        token: Active JWT access token of the current user.
        db: Active SQLalchemy database session.

    Returns:
        The authenticated user ORM instance.

    Raises:
        HTTPException: 401 if the token is invvalid, expired or the user does not exist.
        HTTPException: 403 if the user account is inactive.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, settings.ALGORITHM)
        username: str | None = payload.get("sub")

        if not username:
            raise HTTPException(status_code=401, detail="Invalid Token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid Token")

    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid Token")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")

    return user


def required_role(required_role: UserRole):
    """Create a FastAPI dependency that enforces a specific user role.

    Args:
        required_role: The UserRole require to access the protected edpoint.

    Returns:
        A dependency callable that validates the current user's role.
    """

    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=403, detail=f"User is not a {required_role.value}"
            )
        return current_user

    return role_checker
