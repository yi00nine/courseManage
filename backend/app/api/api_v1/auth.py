from fastapi import APIRouter, Depends, HTTPException
from app.schemas.response import ApiResponse, success_response
from app.core.config import settings
router = APIRouter()


@router.post("/login", response_model=ApiResponse[str])
# 从配置文件验证账号密码
def login(params: dict):
    print("Login attempt with params:", params)
    username = params.get("username")
    password = params.get("password")
    if username == settings.USER_NAME and password == settings.USER_PASSWORD:
        return success_response(data=settings.TEST_TOKEN, message="登录成功")
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
