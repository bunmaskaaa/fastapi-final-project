from enum import Enum
from typing import Optional, Dict
from pydantic import BaseModel, EmailStr


# =========================
# Operation Enum
# =========================

class OperationType(str, Enum):
    add = "add"
    sub = "sub"
    mul = "mul"
    div = "div"
    pow = "pow"
    mod = "mod"


# =========================
# Auth / User Schemas
# =========================

class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int

    class Config:
        # Pydantic v2 replacement for orm_mode = True
        from_attributes = True


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# =========================
# Calculation Schemas
# =========================

class CalculationBase(BaseModel):
    operand1: float
    operand2: float
    operation: OperationType  # use the enum


class CalculationCreate(CalculationBase):
    pass


class CalculationOut(CalculationBase):
    id: int
    result: float
    owner_id: int

    class Config:
        from_attributes = True


# Alias used by routers.calculations (tests expect this)
class CalculationRead(CalculationOut):
    pass


# =========================
# Reports / Summary Schemas
# =========================

class ReportSummary(BaseModel):
    total_calculations: int
    average_operand1: Optional[float] = None
    average_operand2: Optional[float] = None
    by_operation: Dict[str, int]