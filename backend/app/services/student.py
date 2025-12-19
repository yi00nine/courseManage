from sqlalchemy.orm import Session
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentUpdate
from app.models.recharge import StudentRechargeRecord
from app.models.record import ClassRecord, ClassStatus
from decimal import Decimal


def get_students(db: Session, skip: int = 0, limit: int = 100):
    students = db.query(Student).offset(skip).limit(limit).all()
    result = []
    for student in students:
        # 计算总充值金额
        total_recharge = Decimal(0)

        valid_recharges = sorted(
            student.recharge_records,
            key=lambda x: x.created_at if hasattr(x, 'created_at') else x.recharge_date,
            reverse=True
        )
        # 2. 提取最新充值记录的优惠单价（无则用学生基础单价）
        latest_discount_price = None
        if valid_recharges:
            latest_recharge = valid_recharges[0]
            latest_discount_price = latest_recharge.actual_price_per_hour

        for recharge in student.recharge_records:
            price = recharge.actual_price_per_hour or student.price_per_hour or Decimal(0)
            total_recharge += recharge.recharge_hours * price
        
        # 计算总消费金额
        total_consumed = Decimal(0)
        for record in student.class_records:
            if record.status == ClassStatus.completed:
                total_consumed += record.total_amount
        
        remaining_balance = total_recharge - total_consumed
        
        student_dict = {
            "id": student.id,
            "name": student.name,
            "phone": student.phone,
            "status": student.status,
            "price_per_hour": student.price_per_hour,
            "remaining_balance": remaining_balance,
            "latest_discount_price": latest_discount_price
        }
        result.append(student_dict)
    return result


def get_student(db: Session, student_id: int):
    return db.query(Student).filter(Student.id == student_id).first()


def create_student(db: Session, student: StudentCreate):
    db_student = Student(**student.dict())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, student_id: int, student: StudentUpdate):
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if db_student:
        for key, value in student.dict().items():
            setattr(db_student, key, value)
        db.commit()
        db.refresh(db_student)
    return db_student


def delete_student(db: Session, student_id: int):
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if db_student:
        db.delete(db_student)
        db.commit()
    return db_student