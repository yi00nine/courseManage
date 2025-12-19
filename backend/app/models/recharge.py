from app.models.base import Base, TimestampMixin
from sqlalchemy import Column, Integer, String, Enum, DECIMAL,JSON, ForeignKey, Date
from sqlalchemy.orm import relationship
import enum


# 充值状态枚举
class RechargeStatus(enum.Enum):
    effective = "effective"    # 生效中
    used_up = "used_up"        # 已用完      


class StudentRechargeRecord(Base, TimestampMixin):
    __tablename__ = "student_recharge_record"
    __table_args__ = {"comment": "学生充值记录表（含本次实际单价）"}

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, comment="关联学生ID")
    recharge_date = Column(Date, nullable=False, comment="充值日期")
    recharge_hours = Column(DECIMAL(4,1), nullable=False, comment="本次充值课时数（如：5.0）")
    
    # 核心字段：本次充值的实际单价（优先级 > 学生基础单价）
    # NULL 表示使用学生基础单价；有值则用该值（如充5次优惠后150元/节）
    actual_price_per_hour = Column(DECIMAL(10,2), nullable=True, comment="本次充值实际单价（NULL=使用基础单价）")
    
    # 课时使用情况
    total_hours = Column(DECIMAL(4,1), nullable=False, comment="本次充值总课时（=recharge_hours）")
    used_hours = Column(DECIMAL(4,1), default=0.0, comment="已使用课时")
    remaining_hours = Column(DECIMAL(4,1), nullable=False, comment="剩余课时（total_hours - used_hours）")
    
    # 充值状态&备注（可选）
    status = Column(Enum(RechargeStatus), default=RechargeStatus.effective, comment="充值状态")
    remark = Column(String(500), nullable=True, comment="充值备注")

    student = relationship("Student", back_populates="recharge_records")
    class_records = relationship("ClassRecord", back_populates="recharge_record")