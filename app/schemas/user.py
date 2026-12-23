from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """注册时前端提交的数据。"""
    user_name: str = Field(min_length=3, max_length=50, description="用户名，3~50 位")
    password: str = Field(min_length=6, max_length=64, description="明文密码，至少 6 位")


class UserOut(BaseModel):
    """返回给前端的用户信息（绝对不包含 password）。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_name: str
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    """登录成功后返回的令牌。"""
    access_token: str
    token_type: str = "bearer"
