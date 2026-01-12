from app.models.base import Base, TimestampMixin
from sqlalchemy import Column, Integer, String, Enum, DECIMAL,JSON
from sqlalchemy.orm import relationship

import enum


class StudentStatus(enum.Enum):
    active = "active"
    inactive = "inactive"
    completed = "completed"   
    trial = "trial"            


class Student(Base, TimestampMixin):
    __tablename__ = "student"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)
    status = Column(Enum(StudentStatus), default=StudentStatus.active)
    price_per_hour = Column(DECIMAL(10, 2), nullable=True, comment="单课时价格（元）")
    ext_info = Column(JSON, nullable=True, comment="扩展信息（如备注、上课时间）")
    remaining_balance = Column(DECIMAL(10, 2), default=0, comment="剩余余额（元）")
    recharge_records = relationship("StudentRechargeRecord", back_populates="student", cascade="all, delete-orphan")
    class_records = relationship("ClassRecord", back_populates="student", cascade="all, delete-orphan")