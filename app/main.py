import logging

# 用于定义生命周期上下文管理器
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

# 导入路由模块
from app.api.router import api_router

# 数据库的基类和引擎
from app.db.session import Base, engine

# 导入模型，确保 Base.metadata 里注册了所有表
from app.models import user as user_model  # noqa: F401

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    # 启动时自动建表（表已存在则跳过）。生产环境建议改用 Alembic 做迁移
    Base.metadata.create_all(bind=engine)
    logger.info("应用启动完成: %s v%s", application.title, application.version)
    yield


app = FastAPI(
    title="ConcertMemoirs Backend",
    version="0.1.0",
    lifespan=lifespan,
)

# 跨域配置：仅放行指定前端来源（来自 CORS_ORIGINS，逗号分隔）
# PyCharm 对 Starlette 的 ParamSpec 中间件工厂类型推导有误，这里属误报（PY-70855）
# noinspection PyTypeChecker
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["系统"], summary="健康检查")
async def health() -> dict[str, str]:
    """供 Docker healthcheck 调用，返回 200 表示服务已就绪。"""
    return {"status": "ok"}


app.include_router(api_router)
