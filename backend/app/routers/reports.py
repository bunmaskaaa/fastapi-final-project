from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter()


@router.get("/summary")
def get_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Simple per-user calculation summary used by tests/test_reports.py.

    Response JSON shape:
    {
        "total_calculations": int,
        "most_used_operation": str | null
    }
    """

    calcs = (
        db.query(models.Calculation)
        .filter(models.Calculation.user_id == current_user.id)
        .all()
    )

    total = len(calcs)

    if total == 0:
        # First assertion in the test: total_calculations == 0
        # They don't check most_used_operation here, but we return null/None.
        return {
            "total_calculations": 0,
            "most_used_operation": None,
        }

    # Count operations: add, sub, mul, div, mod, pow, etc.
    op_counts = Counter(c.operation for c in calcs)

    # Pick the operation with the highest frequency
    most_used_operation = max(op_counts.items(), key=lambda kv: kv[1])[0]

    return {
        "total_calculations": total,
        "most_used_operation": most_used_operation,
    }