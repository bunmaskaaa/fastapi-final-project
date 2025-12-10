from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..security import verify_password, hash_password

router = APIRouter()


@router.get("/me", response_model=schemas.UserOut)
def read_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Return the current user's profile.

    Used by:
    - test_read_profile
    """
    user = (
        db.query(models.User)
        .filter(models.User.id == current_user.id)
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@router.put("/me", response_model=schemas.UserOut)
def update_profile(
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Update the current user's email/username.

    Used by:
    - test_update_profile
    """
    user = (
        db.query(models.User)
        .filter(models.User.id == current_user.id)
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user_update.email is not None:
        user.email = user_update.email
    if user_update.username is not None:
        user.username = user_update.username

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    password_data: schemas.PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Change the current user's password.

    Expected behavior in tests:
    - Success: 204 NO CONTENT
    - Wrong old password: 400 BAD REQUEST
    """
    user = (
        db.query(models.User)
        .filter(models.User.id == current_user.id)
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Verify old password
    if not verify_password(password_data.old_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect",
        )

    # Set new password
    user.hashed_password = hash_password(password_data.new_password)
    db.add(user)
    db.commit()
    # 204: No content, so we don't return anything
    return