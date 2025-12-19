from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import date, time
from app.models.record import ClassStatus


class ClassRecordBase(BaseModel):
    student_id: int
    recharge_record_id: Optional[int] = None
    class_date: date
    class_start: time
    class_end: time
    hours: Decimal
    status: ClassStatus = ClassStatus.scheduled
    final_price_per_hour: Decimal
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
    final_price_per_hour: Optional[Decimal] = None
    remark: Optional[str] = None


class ClassRecord(ClassRecordBase):
    id: int
    total_amount: Decimal

    class Config:
        from_attributes = True