from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Calculation, User
from ..schemas import ReportSummary

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary", response_model=ReportSummary)
def get_usage_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # total
    total = (
        db.query(func.count(Calculation.id))
        .filter(Calculation.user_id == current_user.id)
        .scalar()
    )

    if total == 0:
        return ReportSummary(
            total_calculations=0,
            most_used_operation=None,
            average_operand1=None,
            average_operand2=None,
            average_result=None,
        )

    # most used operation
    op_row = (
        db.query(Calculation.operation, func.count(Calculation.id).label("cnt"))
        .filter(Calculation.user_id == current_user.id)
        .group_by(Calculation.operation)
        .order_by(func.count(Calculation.id).desc())
        .first()
    )
    most_used_operation = op_row[0] if op_row else None

    avg_row = (
        db.query(
            func.avg(Calculation.operand1),
            func.avg(Calculation.operand2),
            func.avg(Calculation.result),
        )
        .filter(Calculation.user_id == current_user.id)
        .one()
    )

    return ReportSummary(
        total_calculations=total,
        most_used_operation=most_used_operation,
        average_operand1=avg_row[0],
        average_operand2=avg_row[1],
        average_result=avg_row[2],
    )