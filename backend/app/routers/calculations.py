from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter()


@router.post("/", response_model=schemas.CalculationRead)
def create_calculation(
    calc_in: schemas.CalculationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Create a calculation for the current user.

    Used by:
    - tests/test_calculations.py
    - tests/test_reports.py
    """

    a = calc_in.operand1
    b = calc_in.operand2
    op = calc_in.operation

    # Implement operations directly so behavior is predictable
    if op == "add":
        result = a + b
    elif op == "sub":
        result = a - b
    elif op == "mul":
        result = a * b
    elif op == "div":
        if b == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot divide by zero",
            )
        result = a / b
    elif op == "mod":
        if b == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot mod by zero",
            )
        result = a % b
    elif op == "pow":
        result = a ** b
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported operation",
        )

    calc = models.Calculation(
        operand1=a,
        operand2=b,
        operation=op,
        result=result,
        user_id=current_user.id,  # your model uses user_id
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc