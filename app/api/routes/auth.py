from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentUser, DbSession
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserOut

router = APIRouter(prefix="/api/auth", tags=["认证"])


def _invalid_credentials() -> HTTPException:
    """登录失败统一返回 401，避免暴露用户名是否已注册。"""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="用户名或密码错误",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED, summary="用户注册")
def register(user_in: UserCreate, db: DbSession):
    """注册新用户：校验用户名是否重复，密码加密后入库。"""
    exists = db.scalar(select(User).where(User.user_name == user_in.user_name))
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")

    user = User(
        user_name=user_in.user_name,
        password=hash_password(user_in.password),  # 永不存明文密码
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # 并发注册同名用户时，由唯一索引兜底
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    db.refresh(user)
    return user


@router.post("/login", response_model=Token, summary="用户登录")
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
):
    """
    登录接口，接收表单字段 `username`（即 user_name）和 `password`。
    校验通过后返回 JWT，前端后续请求在请求头带上 `Authorization: Bearer <access_token>`。
    """
    user: User | None = db.scalar(select(User).where(User.user_name == form_data.username))

    # 先单独判断 None，类型检查器才能把后续的 user 收窄为 User
    if user is None:
        raise _invalid_credentials()
    if not verify_password(form_data.password, user.password):
        raise _invalid_credentials()
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号已被禁用")

    access_token = create_access_token(user_id=user.id, user_name=user.user_name)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserOut, summary="获取当前登录用户信息")
def read_me(current_user: CurrentUser):
    """需要登录才能访问：验证请求头里的 JWT 并返回当前用户。"""
    return current_user
