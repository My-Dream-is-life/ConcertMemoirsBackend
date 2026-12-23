from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

# 密码哈希工具：recommended() 当前使用 Argon2（每次哈希自带随机盐，不可逆）
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """把明文密码加密成哈希值，用于存库。"""
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """校验明文密码和数据库里的哈希值是否匹配。"""
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(user_id: int, user_name: str, expires_delta: timedelta | None = None) -> str:
    """生成 JWT 访问令牌。"""
    expire = datetime.now(UTC) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": str(user_id),       # 用户 id
        "user_name": user_name,    # 用户名
        "exp": expire,             # 过期时间
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
