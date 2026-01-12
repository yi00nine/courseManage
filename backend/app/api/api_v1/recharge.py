from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.recharge import StudentRechargeRecord, StudentRechargeRecordCreate, StudentRechargeRecordUpdate
from app.schemas.response import ApiResponse, ListResponse, success_response
from app.services.recharge import get_recharge_records, get_recharge_record, create_recharge_record, update_recharge_record, delete_recharge_record

router = APIRouter()


@router.get("/", response_model=ApiResponse[List[StudentRechargeRecord]])
def read_recharge_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    records = get_recharge_records(db, skip=skip, limit=limit)
    return success_response(data=records, message="获取充值记录列表成功")


@router.post("/", response_model=ApiResponse[StudentRechargeRecord])
def create_new_recharge_record(record: StudentRechargeRecordCreate, db: Session = Depends(get_db)):
    try:
        new_record = create_recharge_record(db=db, recharge=record)
        return success_response(data=new_record, message="创建充值记录成功")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{record_id}", response_model=ApiResponse[StudentRechargeRecord])
def read_recharge_record(record_id: int, db: Session = Depends(get_db)):
    db_record = get_recharge_record(db, record_id=record_id)
    if db_record is None:
        raise HTTPException(status_code=404, detail="充值记录不存在")
    return success_response(data=db_record, message="获取充值记录成功")


@router.put("/{record_id}", response_model=ApiResponse[dict])
def update_existing_recharge_record(record_id: int, record: StudentRechargeRecordUpdate, db: Session = Depends(get_db)):
    # 充值记录创建后无法修改
    return success_response(data={"updated": False}, message="充值记录创建后无法修改")


@router.delete("/{record_id}", response_model=ApiResponse[StudentRechargeRecord])
def delete_existing_recharge_record(record_id: int, db: Session = Depends(get_db)):
    record = delete_recharge_record(db, recharge_id=record_id)
    return success_response(data=record, message="删除充值记录成功")