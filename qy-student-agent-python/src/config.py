from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 3000
    debug: bool = True

    # MySQL 数据库配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_db: str = "qy_student_agent"

    # LLM 配置(通义千问)
    dashscope_api_key: str = ""
    llm_model: str = "qwen-turbo"
    openai_api_base: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
