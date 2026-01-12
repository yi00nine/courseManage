from sqlalchemy.orm import Session
from app.models.recharge import StudentRechargeRecord, RechargeStatus
from app.schemas.recharge import StudentRechargeRecordCreate, StudentRechargeRecordUpdate
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.sql import func
import app.models as models

def get_recharge_records(db: Session, skip: int = 0, limit: int = 1000):
    return db.query(StudentRechargeRecord).order_by(StudentRechargeRecord.recharge_date.desc()).offset(skip).limit(limit).all()


def get_recharge_record(db: Session, recharge_id: int):
    return db.query(StudentRechargeRecord).filter(StudentRechargeRecord.id == recharge_id).first()


def create_recharge_record(db: Session, recharge: StudentRechargeRecordCreate):
    student = db.execute(
        select(models.Student)
        .where(models.Student.id == recharge.student_id)
        .with_for_update()          # MySQL/PostgreSQL 都会加行锁
    ).scalar_one_or_none()

    if not student:
        raise ValueError("学生不存在")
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
    recharge_amount = Decimal(recharge.recharge_hours) * Decimal(recharge.actual_price_per_hour)
    student.remaining_balance = (Decimal(student.remaining_balance or 0) + recharge_amount)
    db.flush()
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
    if not db_recharge:
        raise ValueError("充值记录不存在")
    
    student = db.execute(
            select(models.Student)
            .where(models.Student.id == db_recharge.student_id)
            .with_for_update()  # MySQL/PostgreSQL 行锁，阻塞其他事务修改该学生记录
        ).scalar_one_or_none()
        
    if not student:
        raise ValueError("学生不存在")
    recharge_amount = Decimal(db_recharge.recharge_hours) * Decimal(db_recharge.actual_price_per_hour)
    current_balance = Decimal(student.remaining_balance or 0)
    
    db.delete(db_recharge)
    student.remaining_balance = current_balance - recharge_amount

    db.commit()
    return db_recharge