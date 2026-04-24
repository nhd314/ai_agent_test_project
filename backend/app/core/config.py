import os
from pydantic import BaseModel

class Settings(BaseModel):
    # API设置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # 数据库设置
    DATABASE_URL: str = "sqlite:///./agent.db"

    # 安全设置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS设置
    ALLOWED_HOSTS: list[str] = ["http://localhost:3000", "http://localhost:8080"]

    # OpenAI设置
    OPENAI_API_KEY: str = ""
    OPENAI_API_BASE: str = "https://api.openai.com/v1"

    # 通义千问设置
    QWEN_API_KEY: str = ""
    QWEN_API_BASE: str = "https://dashscope.aliyuncs.com/api/v1"

    # Redis设置
    REDIS_URL: str = "redis://localhost:6379"

# 创建设置实例
settings = Settings()