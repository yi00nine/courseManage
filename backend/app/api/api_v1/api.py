from fastapi import APIRouter
from app.api.api_v1 import student, recharge, class_record

api_router = APIRouter()

api_router.include_router(student.router, prefix="/student", tags=["student"])
api_router.include_router(recharge.router, prefix="/recharge", tags=["recharge"])
api_router.include_router(class_record.router, prefix="/class_record", tags=["class_record"])