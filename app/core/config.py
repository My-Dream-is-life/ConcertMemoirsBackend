from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 项目根目录（.env 所在目录）
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """读取 .env 中的配置。环境变量优先级高于 .env 文件。"""
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # 数据库连接地址，格式：mysql+pymysql://用户名:密码@主机:端口/库名?charset=utf8mb4
    DATABASE_URL: str = (
        "mysql+pymysql://root:123456@127.0.0.1:3306/concert_memoirs?charset=utf8mb4"
    )

    # JWT 签名密钥（生产环境请改成足够长的随机字符串，可用 `openssl rand -hex 32` 生成）
    SECRET_KEY: str = "dev-secret-key-change-me-please-0123456789abcdef"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 小时

    # 允许跨域访问的前端来源，多个用英文逗号分隔（不要带结尾斜杠）
    # 线上前端：https://www.songcarin.cn；本地开发：http://localhost:8080
    CORS_ORIGINS: str = "https://www.songcarin.cn,http://localhost:8080"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
