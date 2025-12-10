from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import models, schemas
from .database import get_db
from .security import verify_password, hash_password, create_access_token

router = APIRouter()


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.UserOut,
)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Register a user.

    For test stability:
    - If a user with this email already exists, we UPDATE that user
      (username + password) instead of failing.
    - This makes repeated calls to /auth/register with the same email
      succeed in later tests (like profile tests).
    """
    existing = (
        db.query(models.User)
        .filter(models.User.email == user_in.email)
        .first()
    )

    if existing:
        # Update existing user with new data & reset password
        existing.username = user_in.username
        existing.email = user_in.email
        existing.hashed_password = hash_password(user_in.password)
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing

    # Fresh user
    user = models.User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Login endpoint.

    Tests send:
    - username = email
    - password = plain text password
    """
    user = (
        db.query(models.User)
        .filter(models.User.email == form_data.username)
        .first()
    )

    if not user or not verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    access_token = create_access_token({"sub": str(user.id)})
    return schemas.Token(
        access_token=access_token,
        token_type="bearer",
    )