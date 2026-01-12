from app.models.base import Base, TimestampMixin
from sqlalchemy import Column, Integer, String, Enum, DECIMAL, Time, ForeignKey, Date
from sqlalchemy.orm import relationship

import enum


class ClassStatus(enum.Enum):
    scheduled = "scheduled"  # 待上课
    completed = "completed"  # 已完成
    cancelled = "cancelled"  # 被取消/鸽子
    
class DeductionType(enum.Enum):
    """扣费类型枚举"""
    BALANCE = "balance"          # 余额抵扣（从充值记录的课时/金额中扣除）
    NON_BALANCE = "non_balance"  # 非余额抵扣（如赠送课时、现金支付、免费等）

class ClassRecord(Base, TimestampMixin):
    __tablename__ = "class_record"
    __table_args__ = {"comment": "学生上课记录表"}

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, comment="关联学生ID")
    # 关联本次上课消耗的充值记录（核心）
    recharge_record_id = Column(Integer, ForeignKey("student_recharge_record.id"), nullable=True, comment="关联充值记录ID")
    class_date = Column(Date, nullable=False, comment="上课日期")
    class_start = Column(Time, nullable=True, comment="上课开始时间")
    class_end = Column(Time, nullable=True, comment="上课结束时间")
    hours = Column(DECIMAL(4, 1), nullable=True, comment="本次课时数")

    # 上课状态
    status = Column(Enum(ClassStatus), default=ClassStatus.scheduled, comment="上课状态：scheduled-待上课，completed-已完成，cancelled-被取消，postponed-延期")
    # 扣费类型
    deduction_type = Column(Enum(DeductionType), default=DeductionType.NON_BALANCE, comment="扣费类型：balance-余额抵扣，non_balance-非余额抵扣")

    # 最终扣费单价（存储快照，避免后续修改）
    final_price_per_hour = Column(DECIMAL(10, 2), nullable=True, comment="本次上课实际扣费单价（快照）")
    total_amount = Column(DECIMAL(10, 2), nullable=False, comment="本次上课总费用（hours * final_price_per_hour）")

    remark = Column(String(500), nullable=True, comment="备注")

    # 关联关系
    student = relationship("Student", back_populates="class_records")
    recharge_record = relationship("StudentRechargeRecord", back_populates="class_records")