# ConcertMemoirs Backend

基于 FastAPI + MySQL 的后端 API 项目。使用 Docker Compose 一键运行 MySQL 和后端服务，提供用户注册、登录（JWT）等接口。

## 技术栈

- **Web 框架**：FastAPI
- **数据库**：MySQL 8.4（Docker）+ SQLAlchemy 2 + PyMySQL
- **认证**：JWT（PyJWT）+ 密码哈希（pwdlib / Argon2）
- **配置**：pydantic-settings 读取 `.env`
- **依赖管理**：uv
- **容器化**：Docker / Docker Compose

## 服务概览

| 服务 | 容器名 | 镜像 / 构建 | 宿主机访问 | 启动行为 |
| --- | --- | --- | --- | --- |
| `app` | `concert-memoirs-app` | 由 `Dockerfile` 构建（`python:3.13-slim`） | http://127.0.0.1:8000 （`APP_PORT` 可改） | 容器内自动执行 `uv run fastapi dev main.py --host 0.0.0.0 --port 8000` |
| `mysql` | `concert-memoirs-mysql` | `mysql:8.4` | `127.0.0.1:3456` -> 容器 3306 | 首次启动初始化 `concert_memoirs` 库和 `users` 表 |

`docker compose up -d --build` 后两个容器都会自动启动并运行，宿主机无需再执行 `uv run` 或 `fastapi` 命令。

## 目录结构

```
.
├── main.py                  # 项目入口：from app.main import app
├── app/
│   ├── main.py              # FastAPI 实例、启动自动建表、注册路由
│   ├── core/
│   │   ├── config.py        # 读取 .env 配置
│   │   └── security.py      # 密码哈希/校验、生成 JWT
│   ├── db/session.py        # 数据库引擎、Session、get_db
│   ├── models/user.py       # users 表模型
│   ├── schemas/user.py      # 请求/响应模型
│   └── api/
│       ├── deps.py          # get_current_user，解析 Bearer token
│       └── routes/auth.py   # 注册、登录、当前用户接口
├── sql/init.sql             # 建库建表脚本（MySQL 容器首次启动自动执行）
├── Dockerfile               # 后端应用镜像
├── .dockerignore            # 构建镜像时忽略的文件
├── docker-compose.yml       # app（后端）+ mysql 两个服务的编排
├── .env                     # 本地实际配置（已 gitignore）
├── .env.example             # 配置模板
└── README.md
```

## 快速开始

### 1. 配置环境变量

```bash
cp .env.example .env
```

按本机情况修改 `.env`（至少确认 `SECRET_KEY`、`MYSQL_ROOT_PASSWORD`、`MYSQL_PASSWORD`、端口相关变量）。`.env` 同时在 Docker Compose 中用于变量替换，不要提交到 git。

### 2. 一键启动 MySQL + 后端

```bash
docker compose up -d --build
docker compose ps          # 等两个容器都显示 healthy
```

> 首次启动需要拉取 `python:3.13-slim`、安装 uv 与项目依赖，通常需要 1~3 分钟，期间 `app` 会先显示 `starting`，完成后变为 `healthy`。

- `mysql` 容器：首次启动自动创建数据库 `concert_memoirs` 并执行 `sql/init.sql` 建表
- `app` 容器：构建后自动运行 `uv run fastapi dev main.py --host 0.0.0.0 --port 8000`，无需在宿主机再执行命令；日志中会显示 `Uvicorn running on http://0.0.0.0:8000`

### 3. 访问后端

- 根路径：http://127.0.0.1:8000
- Swagger 文档：http://127.0.0.1:8000/docs
- ReDoc 文档：http://127.0.0.1:8000/redoc
- OpenAPI JSON：http://127.0.0.1:8000/openapi.json

容器启动日志会显示 `Uvicorn running on http://0.0.0.0:8000`；宿主机通过 `127.0.0.1:8000` 访问。

> 也可以在宿主机直接 `uv run fastapi dev` 调试（同样监听 8000），但此时要先停掉 `app` 容器（`docker compose stop app`），避免 8000 端口冲突；宿主机直连数据库走 `.env` 的 `DATABASE_URL`（`127.0.0.1:3456`）。

## 架构说明

- **app → mysql**：容器之间通过 Compose 内部网络通信，后端环境变量由 `docker-compose.yml` 注入，数据库地址为 `mysql:3306`（不是宿主机地址 `127.0.0.1:3456`）。
- **端口映射**：`app` 容器的 8000 映射到宿主机 `127.0.0.1:${APP_PORT:-8000}`；`mysql` 容器的 3306 映射到宿主机 `127.0.0.1:${FORWARD_DB_PORT:-3456}`。
- **代码热重载**：`.:/app` 挂载源码，修改 Python 文件后 `fastapi dev` 自动重载，无需重建镜像。
- **依赖隔离**：容器内 `.venv` 存放在命名卷 `venv` 中，不会误用宿主机 macOS 的 `.venv`；容器启动时执行 `uv sync --frozen` 同步依赖。
- **启动顺序**：`app` 依赖 `mysql` 的 `service_healthy`，MySQL 健康后才启动后端。

## 环境变量说明（`.env`）

`.env` 同时被两处读取：宿主机上的 pydantic-settings（运行 `uv run fastapi dev` 时），以及 Docker Compose 的 `${变量}` 替换。

| 变量 | 示例 / 默认 | 作用 | 说明 |
| --- | --- | --- | --- |
| `DATABASE_URL` | `mysql+pymysql://root:密码@127.0.0.1:3456/concert_memoirs?...` | 宿主机直连数据库的地址 | 仅宿主机运行后端时生效；容器内由 compose 注入指向 `mysql:3306` 的地址 |
| `SECRET_KEY` | 随机字符串 | JWT 签名密钥 | 生产环境务必更换，生成：`openssl rand -hex 32` |
| `ALGORITHM` | `HS256` | JWT 算法 | — |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token 有效期（分钟） | 默认 24 小时 |
| `APP_PORT` | `8000` | 后端宿主机端口 | 映射到 `app` 容器内的 8000 |
| `FORWARD_DB_PORT` | `3456` | MySQL 宿主机端口 | 映射到 `mysql` 容器内的 3306 |
| `MYSQL_DATABASE` | `concert_memoirs` | 数据库名 | 仅首次初始化数据卷时生效 |
| `MYSQL_USER` | `concert` | 应用数据库账号 | 仅首次初始化数据卷时生效 |
| `MYSQL_PASSWORD` | 见 `.env` | 应用账号密码 | 仅首次初始化数据卷时生效 |
| `MYSQL_ROOT_PASSWORD` | 见 `.env` | root 密码 | 仅首次初始化数据卷时生效 |

> 在 Docker 容器内，后端使用的是 compose 注入的 `DATABASE_URL=mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@mysql:3306/${MYSQL_DATABASE}?charset=utf8mb4`，会覆盖挂载进来的 `.env` 里的同名值。

## Docker 常用命令

> 以下命令都在项目根目录执行（`docker-compose.yml` 所在目录）。

### 启动与查看

```bash
# 首次启动 / 修改 Dockerfile 或依赖后：构建并启动全部服务
docker compose up -d --build

# 仅重启配置未变的服务（不会重新构建）
docker compose up -d

# 查看两个容器的状态、健康状态与端口映射
docker compose ps

# 单独查看健康状态（输出 healthy 表示就绪）
docker inspect --format '{{.State.Health.Status}}' concert-memoirs-mysql
docker inspect --format '{{.State.Health.Status}}' concert-memoirs-app

# 实时查看后端日志（含 fastapi dev / reload 日志）
docker compose logs -f app

# 实时查看 MySQL 日志
docker compose logs -f mysql

# 查看最近 100 行日志
docker compose logs --tail=100 app
```

### 启动、停止、重启

```bash
docker compose stop          # 停止两个容器（数据保留）
docker compose start         # 启动已停止的容器
docker compose restart       # 重启全部服务
docker compose restart app   # 只重启后端（会重新执行 uv sync）
docker compose restart mysql # 只重启 MySQL
```

### 重建与重置

```bash
# 修改 Dockerfile / pyproject.toml / uv.lock 后重建后端镜像并启动
docker compose up -d --build app

# 仅重建后端镜像（不重启）
docker compose build app

# 修改 .env / docker-compose.yml 后强制重建容器让新环境变量生效
docker compose up -d --force-recreate

# 删除容器和网络，数据卷保留（数据库数据和 venv 都还在）
docker compose down

# 删除容器 + 数据卷（清空数据库 + 清空容器 venv，下次启动重新初始化）
docker compose down -v

# 只删 venv 卷（不动数据库数据）：先停服务，再删卷，再启动
docker compose down
docker volume rm concertmemoirs-backend_venv
docker compose up -d
```

> `MYSQL_DATABASE`、`MYSQL_USER`、`MYSQL_PASSWORD`、`MYSQL_ROOT_PASSWORD` 只在**数据卷首次初始化**时生效；修改这些变量后需要 `docker compose down -v && docker compose up -d`。

### 进入容器与连接 MySQL

```bash
# 进入后端容器 shell（容器内可直接执行 uv / fastapi / python 命令）
docker exec -it concert-memoirs-app bash

# 在后端容器内执行命令示例
docker exec -it concert-memoirs-app uv run --frozen fastapi --version

# 进入 MySQL 容器 shell
docker exec -it concert-memoirs-mysql bash

# 进入容器内的 MySQL 命令行（密码从容器环境变量读取）
docker exec -it concert-memoirs-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" concert_memoirs'

# 从宿主机通过代理端口连接（需本机安装 mysql 客户端，会提示输入 root 密码，见 .env）
mysql -h127.0.0.1 -P3456 -uroot -p concert_memoirs

# 快速执行一条 SQL
docker exec concert-memoirs-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" concert_memoirs -e "SHOW TABLES;"'
```

### 备份与恢复

```bash
# 备份 concert_memoirs 到宿主机文件
docker exec concert-memoirs-mysql sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --databases concert_memoirs' > backup.sql

# 从备份文件恢复
docker exec -i concert-memoirs-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD"' < backup.sql
```

### 数据卷

```bash
# 查看数据卷（mysql_data 存数据库，venv 存后端容器依赖）
docker volume ls | grep concertmemoirs

# 查看数据卷详情（挂载点等）
docker volume inspect concertmemoirs-backend_mysql_data
docker volume inspect concertmemoirs-backend_venv
```

### Docker Desktop

```bash
open -a Docker              # macOS 启动 Docker Desktop
docker info                 # 确认 Docker 守护进程已就绪
docker compose version      # 查看 Compose 版本
```

## 数据库连接信息

| 项目 | 值 | 来源 |
| --- | --- | --- |
| 宿主机地址 | `127.0.0.1`（Navicat 填 `localhost`） | — |
| 宿主机端口 | `3456`（代理到 MySQL 容器内 3306） | `.env` 的 `FORWARD_DB_PORT` |
| 容器内地址 | `mysql:3306`（仅 Compose 网络内可用） | `docker-compose.yml` |
| 数据库 | `concert_memoirs` | `.env` 的 `MYSQL_DATABASE` |
| 应用账号 | `concert` / 见 `.env` 的 `MYSQL_PASSWORD` | `MYSQL_USER` / `MYSQL_PASSWORD` |
| root 账号 | `root` / 见 `.env` 的 `MYSQL_ROOT_PASSWORD` | `MYSQL_ROOT_PASSWORD` |
| 应用容器 | `concert-memoirs-app`，宿主机端口 `8000` | `APP_PORT` |
| MySQL 容器 | `concert-memoirs-mysql`，宿主机端口 `3456` | `FORWARD_DB_PORT` |
| 数据卷 | `concertmemoirs-backend_mysql_data`、`concertmemoirs-backend_venv` | `docker-compose.yml` |

说明：以上为本地开发配置，生产环境请更换密码并妥善保管 `.env`（`.env` 不提交到 git）。
