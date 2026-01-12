from sqlalchemy.orm import Session
from app.models.record import ClassRecord, ClassStatus, DeductionType
from app.models.recharge import StudentRechargeRecord, RechargeStatus
from app.schemas.record import ClassRecordCreate, ClassRecordUpdate
from decimal import Decimal
from datetime import date
from sqlalchemy import select
from app import models
 
def get_class_records(db: Session, skip: int = 0, limit: int = 1000, start_date: str = None, end_date: str = None, month: str = None, status: str = None):
    query = db.query(ClassRecord).order_by(ClassRecord.class_date.desc())
    if start_date:
        query = query.filter(ClassRecord.class_date >= date.fromisoformat(start_date))
    if end_date:
        query = query.filter(ClassRecord.class_date <= date.fromisoformat(end_date))
    if status:
        query = query.filter(ClassRecord.status == status)
    if month:
        year, month_num = map(int, month.split('-'))
        query = query.filter(
            ClassRecord.class_date >= date(year, month_num, 1),
            ClassRecord.class_date < date(year + (month_num // 12), (month_num % 12) + 1, 1)
        )
    return query.offset(skip).limit(limit).all()


def get_class_record(db: Session, record_id: int):
    return db.query(ClassRecord).filter(ClassRecord.id == record_id).first()


def create_class_record(db: Session, record: ClassRecordCreate):
    student = db.execute(
        select(models.Student)
        .where(models.Student.id == record.student_id)
        .with_for_update()
    ).scalar_one_or_none()
    if not student:
        raise ValueError("学生不存在")
    total_amount = Decimal(record.hours) * Decimal(record.final_price_per_hour)

    if record.deduction_type == DeductionType.BALANCE:
        current_balance = Decimal(student.remaining_balance or 0)    
        student.remaining_balance = current_balance - total_amount

    db_record = ClassRecord(
        student_id=record.student_id,
        class_date=record.class_date,
        class_start=record.class_start,
        class_end=record.class_end,
        hours=record.hours,
        status=record.status,
        final_price_per_hour=record.final_price_per_hour,
        deduction_type=record.deduction_type,
        total_amount=total_amount,
        remark=record.remark
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


def update_class_record(db: Session, record_id: int, record: ClassRecordUpdate):
    db_record = db.query(ClassRecord).filter(ClassRecord.id == record_id).first()
    if not db_record:
        raise ValueError("课时记录不存在")
    student = db.execute(
        select(models.Student)
        .where(models.Student.id == db_record.student_id)
        .with_for_update()
    ).scalar_one_or_none()
    if not student:
        raise ValueError("学生不存在")
    old_amount = Decimal(db_record.total_amount)
    if db_record.deduction_type == DeductionType.BALANCE:
        student.remaining_balance = (Decimal(student.remaining_balance or 0) + old_amount)

    update_data = record.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_record, key, value)

    db_record.total_amount = Decimal(db_record.hours) * Decimal(db_record.final_price_per_hour)
    new_amount = db_record.total_amount
    if db_record.deduction_type == DeductionType.BALANCE:
        student.remaining_balance = (Decimal(student.remaining_balance or 0) - new_amount)
    db.commit()
    db.refresh(db_record)
    return db_record


def delete_class_record(db: Session, record_id: int):
    db_record = db.query(ClassRecord).filter(ClassRecord.id == record_id).first()
    if not db_record:
        raise ValueError("课时记录不存在")
    student = db.execute(
        select(models.Student)
        .where(models.Student.id == db_record.student_id)
        .with_for_update()
    ).scalar_one_or_none()
    if not student:
        raise ValueError("学生不存在")
    
    total_amount = Decimal(db_record.hours) * Decimal(db_record.final_price_per_hour)

    if db_record.deduction_type == DeductionType.BALANCE:
        current_balance = Decimal(student.remaining_balance or 0)    
        student.remaining_balance = current_balance + total_amount

    db.delete(db_record)
    db.commit()
    return db_record


    
    