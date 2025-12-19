from pydantic import BaseModel
from typing import Optional
from app.models.recharge import RechargeStatus
from decimal import Decimal
from datetime import date


class StudentRechargeRecordBase(BaseModel):
    student_id: int
    recharge_date: date
    recharge_hours: Decimal
    actual_price_per_hour: Optional[Decimal] = None
    remark: Optional[str] = None


class StudentRechargeRecordCreate(BaseModel):
    student_id: int
    recharge_date: date
    recharge_hours: Decimal
    actual_price_per_hour: Optional[Decimal] = None


class StudentRechargeRecordUpdate(BaseModel):
    recharge_date: Optional[date] = None
    recharge_hours: Optional[Decimal] = None
    actual_price_per_hour: Optional[Decimal] = None
    remark: Optional[str] = None


class StudentRechargeRecord(StudentRechargeRecordBase):
    id: int
    total_hours: Decimal
    used_hours: Decimal
    remaining_hours: Decimal
    status: RechargeStatus

    class Config:
        from_attributes = True