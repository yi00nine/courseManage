from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.student import Student, StudentCreate, StudentUpdate
from app.schemas.response import ApiResponse, ListResponse, success_response, error_response
from app.services.student import get_students, get_student, create_student, update_student, delete_student

router = APIRouter()


@router.get("/", response_model=ApiResponse[List[Student]])
def read_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    students = get_students(db, skip=skip, limit=limit)
    return success_response(data=students, message="获取学生列表成功")


@router.post("/", response_model=ApiResponse[Student])
def create_new_student(student: StudentCreate, db: Session = Depends(get_db)):
    try:
        new_student = create_student(db=db, student=student)
        return success_response(data=new_student, message="创建学生成功")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{student_id}", response_model=ApiResponse[Student])
def read_student(student_id: int, db: Session = Depends(get_db)):
    db_student = get_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="学生不存在")
    return success_response(data=db_student, message="获取学生信息成功")


@router.put("/{student_id}", response_model=ApiResponse[Student])
def update_existing_student(student_id: int, student: StudentUpdate, db: Session = Depends(get_db)):
    db_student = update_student(db, student_id=student_id, student=student)
    if db_student is None:
        raise HTTPException(status_code=404, detail="学生不存在")
    return success_response(data=db_student, message="更新学生信息成功")


@router.delete("/{student_id}", response_model=ApiResponse[dict])
def delete_existing_student(student_id: int, db: Session = Depends(get_db)):
    db_student = delete_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="学生不存在")
    return success_response(data={"deleted": True}, message="删除学生成功")

