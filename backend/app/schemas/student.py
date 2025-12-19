from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from app.models.student import StudentStatus


class StudentBase(BaseModel):
    name: str
    phone: Optional[str] = None
    status: StudentStatus = StudentStatus.active
    price_per_hour: Optional[Decimal] = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(StudentBase):
    pass


class Student(StudentBase):
    id: int
    remaining_balance: Optional[Decimal] = None
    latest_discount_price: Optional[Decimal] = None

    class Config:
        from_attributes = True