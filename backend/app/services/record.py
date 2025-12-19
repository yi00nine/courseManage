from sqlalchemy.orm import Session
from app.models.record import ClassRecord, ClassStatus
from app.models.recharge import StudentRechargeRecord, RechargeStatus
from app.schemas.record import ClassRecordCreate, ClassRecordUpdate
from decimal import Decimal
from datetime import date


def get_class_records(db: Session, skip: int = 0, limit: int = 100, start_date: str = None, end_date: str = None, month: str = None, status: str = None):
    query = db.query(ClassRecord)
    if start_date:
        query = query.filter(ClassRecord.class_date >= date.fromisoformat(start_date))
    if end_date:
        query = query.filter(ClassRecord.class_date <= date.fromisoformat(end_date))
    if status:
        query = query.filter(ClassRecord.status == status)
    return query.offset(skip).limit(limit).all()


def get_class_record(db: Session, record_id: int):
    return db.query(ClassRecord).filter(ClassRecord.id == record_id).first()


def create_class_record(db: Session, record: ClassRecordCreate):
    total_amount = record.hours * record.final_price_per_hour
    db_record = ClassRecord(
        student_id=record.student_id,
        class_date=record.class_date,
        class_start=record.class_start,
        class_end=record.class_end,
        hours=record.hours,
        status=record.status,
        final_price_per_hour=record.final_price_per_hour,
        total_amount=total_amount,
        remark=record.remark
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


def update_class_record(db: Session, record_id: int, record: ClassRecordUpdate):
    db_record = db.query(ClassRecord).filter(ClassRecord.id == record_id).first()
    if db_record:
        update_data = record.dict(exclude_unset=True)
        old_hours = db_record.hours
        for key, value in update_data.items():
            setattr(db_record, key, value)
        if 'hours' in update_data or 'final_price_per_hour' in update_data:
            db_record.total_amount = db_record.hours * db_record.final_price_per_hour
        db.commit()
        db.refresh(db_record)
    return db_record


def delete_class_record(db: Session, record_id: int):
    db_record = db.query(ClassRecord).filter(ClassRecord.id == record_id).first()
    if db_record:
        db.delete(db_record)
        db.commit()
    return db_record


    
    