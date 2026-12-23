from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# 数据库引擎（连接池由 SQLAlchemy 自动管理）
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,   # 每次取连接前先探活，避免 MySQL 断开后报错
    pool_recycle=3600,    # 连接最长复用 1 小时
)

# SessionLocal 用来创建“一次请求一个数据库会话”
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """所有 ORM 模型都继承它，SQLAlchemy 才能识别表结构。"""


def get_db() -> Generator[Session]:
    """FastAPI 依赖注入：每个请求拿一个 Session，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
