from sqlalchemy.orm import Session
from app.models.recharge import StudentRechargeRecord, RechargeStatus
from app.schemas.recharge import StudentRechargeRecordCreate, StudentRechargeRecordUpdate
from decimal import Decimal


def get_recharge_records(db: Session, skip: int = 0, limit: int = 100):
    return db.query(StudentRechargeRecord).offset(skip).limit(limit).all()


def get_recharge_record(db: Session, recharge_id: int):
    return db.query(StudentRechargeRecord).filter(StudentRechargeRecord.id == recharge_id).first()


def create_recharge_record(db: Session, recharge: StudentRechargeRecordCreate):
    db_recharge = StudentRechargeRecord(
        student_id=recharge.student_id,
        recharge_date=recharge.recharge_date,
        recharge_hours=recharge.recharge_hours,
        actual_price_per_hour=recharge.actual_price_per_hour,
        total_hours=recharge.recharge_hours,
        used_hours=Decimal('0.0'),
        remaining_hours=recharge.recharge_hours,
        status=RechargeStatus.effective
    )
    db.add(db_recharge)
    db.commit()
    db.refresh(db_recharge)
    return db_recharge


def update_recharge_record(db: Session, recharge_id: int, recharge: StudentRechargeRecordUpdate):
    db_recharge = db.query(StudentRechargeRecord).filter(StudentRechargeRecord.id == recharge_id).first()
    if db_recharge:
        update_data = recharge.dict(exclude_unset=True)
        if 'recharge_hours' in update_data:
            update_data['total_hours'] = update_data['recharge_hours']
            update_data['remaining_hours'] = update_data['recharge_hours'] - db_recharge.used_hours
        for key, value in update_data.items():
            setattr(db_recharge, key, value)
        db.commit()
        db.refresh(db_recharge)
    return db_recharge


def delete_recharge_record(db: Session, recharge_id: int):
    db_recharge = db.query(StudentRechargeRecord).filter(StudentRechargeRecord.id == recharge_id).first()
    if db_recharge:
        db.delete(db_recharge)
        db.commit()
    return db_recharge