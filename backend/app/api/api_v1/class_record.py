from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from app.db.session import get_db
from app.schemas.record import ClassRecord, ClassRecordCreate, ClassRecordUpdate
from app.schemas.response import ApiResponse, ListResponse, success_response
from app.services.record import get_class_records, get_class_record, create_class_record, update_class_record, delete_class_record
from app.models.student import Student
router = APIRouter()


@router.get("/", response_model=ApiResponse[List[ClassRecord]])
def read_class_records(
    skip: int = 0, 
    limit: int = 1000, 
    start_date: str = None, 
    end_date: str = None, 
    month: str = None,
    status: str = None, 
    db: Session = Depends(get_db)
):
    records = get_class_records(db, skip=skip, limit=limit, start_date=start_date, end_date=end_date, month=month, status=status)
    return success_response(data=records, message="获取上课记录列表成功")


@router.post("/", response_model=ApiResponse[ClassRecord])
def create_new_class_record(record: ClassRecordCreate, db: Session = Depends(get_db)):
    try:
        new_record = create_class_record(db=db, record=record)
        return success_response(data=new_record, message="创建上课记录成功")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{record_id}", response_model=ApiResponse[ClassRecord])
def read_class_record(record_id: int, db: Session = Depends(get_db)):
    db_record = get_class_record(db, record_id=record_id)
    if db_record is None:
        raise HTTPException(status_code=404, detail="上课记录不存在")
    return success_response(data=db_record, message="获取上课记录成功")


@router.put("/{record_id}", response_model=ApiResponse[ClassRecord])
def update_existing_class_record(record_id: int, record: ClassRecordUpdate, db: Session = Depends(get_db)):
    db_record = update_class_record(db, record_id=record_id, record=record)
    if db_record is None:
        raise HTTPException(status_code=404, detail="上课记录不存在")
    return success_response(data=db_record, message="更新上课记录成功")


@router.delete("/{record_id}", response_model=ApiResponse[dict])
def delete_existing_class_record(record_id: int, db: Session = Depends(get_db)):
    db_record = delete_class_record(db, record_id=record_id)
    if db_record is None:
        raise HTTPException(status_code=404, detail="上课记录不存在")
    return success_response(data={"deleted": True}, message="删除上课记录成功")

# 统计每个月的金额
@router.get("/monthly-amounts/", response_model=ApiResponse[dict])
def get_monthly_amounts(db: Session = Depends(get_db)):
    try:
        monthly_amounts = {}
        records = get_class_records(db)
        for record in records:
            month = record.class_date.strftime("%Y-%m")
            if month not in monthly_amounts:
                monthly_amounts[month] = 0
            monthly_amounts[month] += record.total_amount
        return success_response(data=monthly_amounts, message="获取每月金额统计成功")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# 统计每个学生的上课金额
@router.get("/student-amounts/", response_model=ApiResponse[dict])
def get_student_amounts(db: Session = Depends(get_db)):
    try:
        student_amounts = {}
        student_ids = set()
        records = get_class_records(db)
        for record in records:
            student_id = record.student_id
            student_ids.add(student_id)
            if student_id not in student_amounts:
                student_amounts[student_id] = 0
            student_amounts[student_id] += record.total_amount

        student_id_to_name: Dict[int, str] = {}
        if student_ids:
            students = db.query(Student.id, Student.name).filter(Student.id.in_(student_ids)).all()
            # 构建 ID → 姓名的映射
            student_id_to_name = {stu.id: stu.name for stu in students}
        student_amounts_by_name: Dict[str, float] = {}
        for student_id, amount in student_amounts.items():
            student_name = student_id_to_name.get(student_id, f"学生ID {student_id}")
            student_amounts_by_name[student_name] = amount

        return success_response(data=student_amounts_by_name, message="获取每个学生金额统计成功")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))