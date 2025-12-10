from datetime import datetime
from typing import Optional, Dict, Literal

from pydantic import BaseModel, EmailStr


# -------------------------
# Auth / Token Schemas
# -------------------------


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int


# -------------------------
# User Schemas
# -------------------------


class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None


class PasswordChange(BaseModel):
    old_password: str
    new_password: str


# -------------------------
# Calculation Schemas
# -------------------------

OperationType = Literal["add", "sub", "mul", "div", "mod", "pow"]


class CalculationCreate(BaseModel):
    operand1: float
    operand2: float
    operation: OperationType


class CalculationRead(BaseModel):
    id: int
    operand1: float
    operand2: float
    operation: OperationType
    result: float
    created_at: datetime

    class Config:
        from_attributes = True


# -------------------------
# Reports Schemas
# -------------------------


class ReportSummary(BaseModel):
    total_calculations: int
    operation_counts: Dict[str, int]