from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Calculation, User
from ..schemas import CalculationCreate, CalculationRead
from ..services.calculations import compute_result

router = APIRouter(prefix="/calculations", tags=["calculations"])


@router.post("/", response_model=CalculationRead)
def create_calculation(
    calc_in: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = compute_result(calc_in.operand1, calc_in.operand2, calc_in.operation)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    calc = Calculation(
        user_id=current_user.id,
        operand1=calc_in.operand1,
        operand2=calc_in.operand2,
        operation=calc_in.operation,
        result=result,
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc


@router.get("/", response_model=List[CalculationRead])
def list_my_calculations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calcs = (
        db.query(Calculation)
        .filter(Calculation.user_id == current_user.id)
        .order_by(Calculation.created_at.desc())
        .all()
    )
    return calcs