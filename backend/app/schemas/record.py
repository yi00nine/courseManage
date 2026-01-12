from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import date, time
from app.models.record import ClassStatus, DeductionType


class ClassRecordBase(BaseModel):
    student_id: int
    recharge_record_id: Optional[int] = None
    class_date: date
    class_start: Optional[time] = None
    class_end: Optional[time] = None
    hours: Optional[Decimal] = None
    status: ClassStatus = ClassStatus.scheduled
    deduction_type: DeductionType = DeductionType.NON_BALANCE
    final_price_per_hour: Optional[Decimal] = None
    remark: Optional[str] = None


class ClassRecordCreate(ClassRecordBase):
    pass


class ClassRecordUpdate(BaseModel):
    recharge_record_id: Optional[int] = None
    class_date: Optional[date] = None
    class_start: Optional[time] = None
    class_end: Optional[time] = None
    hours: Optional[Decimal] = None
    status: Optional[ClassStatus] = None
    deduction_type: DeductionType = DeductionType.NON_BALANCE
    final_price_per_hour: Optional[Decimal] = None
    remark: Optional[str] = None


class ClassRecord(ClassRecordBase):
    id: int
    total_amount: Decimal

    class Config:
        from_attributes = True