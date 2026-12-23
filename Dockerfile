FROM python:3.13-slim

# 不生成 .pyc、日志实时输出；uv 用 copy 模式避免容器内硬链接警告
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# 安装 uv 包管理器
RUN pip install --no-cache-dir uv

WORKDIR /app

# 先安装依赖，利用 Docker 构建缓存
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

# 复制项目源码（.env 通过 compose 的 environment 传入，不使用镜像里的 .env）
COPY . .

EXPOSE 8000

# 启动时同步依赖（代码通过 volume 挂载，依赖装进 named volume），再运行开发服务器
# host 必须是 0.0.0.0，宿主机才能访问容器内的 8000 端口
CMD ["sh", "-c", "uv sync --frozen && exec uv run --frozen fastapi dev main.py --host 0.0.0.0 --port 8000"]
