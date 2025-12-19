from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.record import ClassRecord, ClassRecordCreate, ClassRecordUpdate
from app.schemas.response import ApiResponse, ListResponse, success_response
from app.services.record import get_class_records, get_class_record, create_class_record, update_class_record, delete_class_record

router = APIRouter()


@router.get("/", response_model=ApiResponse[List[ClassRecord]])
def read_class_records(
    skip: int = 0, 
    limit: int = 100, 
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