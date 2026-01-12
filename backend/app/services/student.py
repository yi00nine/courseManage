from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func, case
from app.models.student import Student, StudentStatus
from app.schemas.student import StudentCreate, StudentUpdate
from app.models.recharge import StudentRechargeRecord
from app.models.record import ClassRecord, ClassStatus, DeductionType
from decimal import Decimal


def get_students(db: Session, skip: int = 0, limit: int = 100):
    

    students = db.query(Student).filter(Student.status == StudentStatus.active).offset(skip).limit(limit).all()
    # result = []
    # for student in students:
    #     student_dict = {
    #         "id": student.id,
    #         "name": student.name,
    #         "phone": student.phone,
    #         "status": student.status,
    #         "price_per_hour": student.price_per_hour,
    #         "remaining_balance": student.remaining_balance,
    #         # "latest_discount_price": latest_discount_price
    #     }
    #     result.append(student_dict)
    # 根据状态排序
    # result.sort(key=lambda x: 0 if x["status"].value == "active" else 1)
    return students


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