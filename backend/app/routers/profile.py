from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..security import hash_password, verify_password

# This router will be mounted in main.py with prefix="/profile"
# So the final paths will be:
#   GET  /profile/me
#   PUT  /profile/me
#   POST /profile/change-password
router = APIRouter(tags=["profile"])


@router.get("/me", response_model=schemas.UserOut)
def read_profile(current_user: models.User = Depends(get_current_user)):
    """
    Return the currently authenticated user's basic profile.
    """
    return current_user


@router.put("/me", response_model=schemas.UserOut)
def update_profile(
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Update the authenticated user's email / username.
    All fields are optional; only provided ones are updated.
    """
    if user_update.email is not None:
        current_user.email = user_update.email
    if user_update.username is not None:
        current_user.username = user_update.username

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


@router.post("/change-password")
def change_password(
    payload: PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Change password for the authenticated user.
    Verifies the current password and then stores a new hashed password.
    """
    # Verify existing password
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    # Hash and set new password
    current_user.hashed_password = hash_password(payload.new_password)

    db.add(current_user)
    db.commit()

    return {"detail": "Password changed successfully"}