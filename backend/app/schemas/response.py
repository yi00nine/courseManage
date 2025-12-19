from pydantic import BaseModel
from typing import Generic, TypeVar, List, Optional

# 定义泛型类型
T = TypeVar('T')

# 统一响应模型
class ApiResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: Optional[T] = None

# 预定义响应类型
class SuccessResponse(ApiResponse[T]):
    code: int = 200
    message: str = "success"

class ErrorResponse(ApiResponse[None]):
    code: int = 500
    message: str = "error"

# 列表响应
class ListResponse(ApiResponse[List[T]]):
    code: int = 200
    message: str = "success"

# 创建成功响应
def success_response(data: T = None, message: str = "success") -> ApiResponse[T]:
    return ApiResponse(code=200, message=message, data=data)

# 创建错误响应
def error_response(message: str = "error", code: int = 500) -> ApiResponse[None]:
    return ApiResponse(code=code, message=message, data=None)